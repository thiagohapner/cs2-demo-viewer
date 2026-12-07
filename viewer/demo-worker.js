// Background worker: turns one .dem file into one map of match data, in the browser.
// A JavaScript port of pipeline/extract.py + build_maps() in pipeline/build_data.py; the
// output is the same map object the viewer reads from viewer/matches/*.js.
//
// Message in:  {file: File, cal: {<map name>: {pos_x, pos_y, scale}}}
// Messages out: {progress: 0..1, stage: "..."}, then {map: {...}} or {error: "..."}

importScripts('parser/demoparser2.js?v=dev');

const SAMPLE = 32; // ticks between path samples (0.5 s at 64 tick)
const GRENADES = [['smoke', 'Smoke'], ['flash', 'Flash'], ['hegrenade', 'HE'], ['molotov', 'Molotov'],
  ['incendiary', 'Incendiary'], ['decoy', 'Decoy']];
// utility a player still holds, by inventory name -> [label, item_pickup name]
const HELD = {'Smoke Grenade': ['Smoke', 'smokegrenade'], 'Flashbang': ['Flash', 'flashbang'],
  'High Explosive Grenade': ['HE', 'hegrenade'], 'Molotov': ['Molotov', 'molotov'],
  'Incendiary Grenade': ['Incendiary', 'incgrenade'], 'Decoy Grenade': ['Decoy', 'decoy']};
const PROPS = ['X', 'Y', 'Z', 'last_place_name', 'team_name', 'team_clan_name', 'is_alive',
  'total_rounds_played', 'team_rounds_total', 'current_equip_value', 'inventory'];

let ready = null;
const progress = (p, stage) => postMessage({progress: p, stage});

// --- Python-compatible helpers -----------------------------------------------------------

// round(x, 1) as Python does it: exact halves go to the even digit. Values come from float32
// coordinates, so x * 10 is exact and the tie test is reliable.
function round1(x) {
  if (x == null || Number.isNaN(x)) return null;
  const y = x * 10, f = Math.floor(y);
  const r = y - f === 0.5 ? (f % 2 === 0 ? f : f + 1) : Math.round(y);
  return r / 10 || 0;
}
// round(ticks / 64, 1) with exact integer math
function secs(dt) {
  const n = dt * 5, q = Math.floor(n / 32), r = n - q * 32;
  return (r > 16 || (r === 16 && q % 2 !== 0) ? q + 1 : q) / 10;
}
const int = v => Math.trunc(v);
const raw = v => (v == null || Number.isNaN(v) ? null : v);
const clean = v => (v == null || Number.isNaN(v) ? null : Number.isInteger(v) ? v : round1(v));
const pyCmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0); // Python str ordering (code points)
const col = (m, k) => (m instanceof Map ? m.get(k) : m[k]);
const rows = list => list.map(r => (r instanceof Map ? Object.fromEntries(r) : r));

// --- the port ------------------------------------------------------------------------------

function build(bytes, cal) {
  const P = wasm_bindgen;
  const header = P.parseHeader(bytes);
  const mapname = col(header, 'map_name');
  const c = cal[mapname];
  if (!c) throw new Error(`No radar for ${mapname} yet.`);

  progress(0.05, 'Reading player positions');
  const T = P.parseTicks(bytes, PROPS, undefined, undefined, true);
  const tk = col(T, 'tick'), N = tk.length;
  const X = col(T, 'X'), Y = col(T, 'Y'), Z = col(T, 'Z'), place = col(T, 'last_place_name'),
    side = col(T, 'team_name'), alive = col(T, 'is_alive'),
    trpC = col(T, 'total_rounds_played'), trt = col(T, 'team_rounds_total'),
    equip = col(T, 'current_equip_value'), inv = col(T, 'inventory'), name = col(T, 'name');
  // rows in tick order (stable)
  const idx = Array.from({length: N}, (_, i) => i).sort((a, b) => tk[a] - tk[b]);

  progress(0.55, 'Reading rounds and kills');
  const fe = rows(P.parseEvent(bytes, 'round_freeze_end')).map(r => r.tick).sort((a, b) => a - b);
  let maxtick = -Infinity;
  for (let i = 0; i < N; i++) if (tk[i] > maxtick) maxtick = tk[i];

  // a round ends when total_rounds_played increments
  const trp = new Map(); // tick -> max total_rounds_played, ascending ticks
  for (const i of idx) {
    const t = tk[i], v = trpC[i], cur = trp.get(t);
    if (!trp.has(t) || (v != null && (cur == null || v > cur))) trp.set(t, v);
  }
  const trpTicks = [...trp.keys()];
  const rounds = fe.map((st, i) => {
    const t = trpTicks.find(x => x > st && trp.get(x) > i);
    return [i + 1, st, t ?? maxtick];
  });

  const deaths = rows(P.parseEvent(bytes, 'player_death', ['X', 'Y', 'Z', 'last_place_name', 'team_name']));
  const plants = rows(P.parseEvent(bytes, 'bomb_planted', ['X', 'Y', 'last_place_name']));
  const defuses = rows(P.parseEvent(bytes, 'bomb_defused', ['X', 'Y', 'last_place_name']));

  progress(0.65, 'Reading grenades');
  const G = P.parseGrenades(bytes, undefined, undefined, undefined, true);
  const gType = col(G, 'grenade_type'), gId = col(G, 'grenade_entity_id'), gTick = col(G, 'tick'),
    gx = col(G, 'x'), gy = col(G, 'y'), gz = col(G, 'z'), gName = col(G, 'name');
  const gr = [];
  for (let i = 0; i < gType.length; i++) if (gType[i] && gType[i].includes('Projectile')) gr.push(i);

  // Deliberate drops: a grenade leaves a living player's inventory without being thrown
  // (no grenade weapon_fire from them shortly before). Deaths are excluded because the player
  // must still be alive. The teammate who picks up the same kind of grenade next is the receiver.
  const fires = rows(P.parseEvent(bytes, 'weapon_fire')).filter(r => /grenade|flash|molotov|decoy/.test(r.weapon || ''));
  const thrownBy = new Map();
  for (const r of fires) { if (!thrownBy.has(r.user_name)) thrownBy.set(r.user_name, []); thrownBy.get(r.user_name).push(r.tick); }
  const pickups = rows(P.parseEvent(bytes, 'item_pickup')).sort((a, b) => a.tick - b.tick);
  const dropsAll = [], held = new Map();
  for (const i of idx) {
    const n = name[i], cnt = {};
    for (const w of inv[i] || []) if (HELD[w]) cnt[w] = (cnt[w] || 0) + 1;
    const pv = held.get(n);
    if (pv && pv.alive && alive[i] === true) {
      for (const w in pv.cnt) if ((cnt[w] || 0) < pv.cnt[w]) {
        const t = tk[i];
        if ((thrownBy.get(n) || []).some(f => t - f > -32 && t - f < 320)) continue;
        const pk = pickups.find(r => r.tick > t && r.tick < t + 64 * 15 && r.user_name !== n && r.item === HELD[w][1]);
        dropsAll.push({tick: t, by: n, type: HELD[w][0], x: int(X[i]), y: int(Y[i]), to: pk ? pk.user_name : null});
      }
    }
    held.set(n, {cnt, alive: alive[i] === true});
  }

  progress(0.8, 'Building rounds');
  // teammate colors (stable within a map)
  const colors = {};
  const ct = rows(P.parseTicks(bytes, ['CCSPlayerController.m_iCompTeammateColor'],
    new Int32Array([fe[Math.min(2, fe.length - 1)]]), undefined, false));
  for (const r of ct) colors[r.name] = r['CCSPlayerController.m_iCompTeammateColor'];

  // landing spots are named after the nearest place any player stood
  const aliveIdx = idx.filter(i => alive[i] === true && X[i] != null && !Number.isNaN(X[i]));
  const sample = aliveIdx.filter((_, k) => k % 8 === 0);
  const SX = Float64Array.from(sample, i => X[i]), SY = Float64Array.from(sample, i => Y[i]),
    SZ = Float64Array.from(sample, i => Z[i]), SN = sample.map(i => place[i]);
  function placeAt(x, y, z) {
    let best = Infinity, bi = 0;
    for (let k = 0; k < SX.length; k++) {
      const dx = SX[k] - x, dy = SY[k] - y, dz = (SZ[k] - z) * 2, d = dx * dx + dy * dy + dz * dz;
      if (d < best) { best = d; bi = k; }
    }
    return SN[bi];
  }

  const bgSet = new Map();
  aliveIdx.forEach((i, k) => {
    if (k % 4) return;
    const bx = Math.floor(int(X[i]) / 24) * 24, by = Math.floor(int(Y[i]) / 24) * 24;
    bgSet.set(bx + ',' + by, [bx, by]);
  });
  const bg = [...bgSet.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);

  // row positions per tick, for "rows at tick t"
  const tickStart = new Map();
  idx.forEach((i, k) => { if (!tickStart.has(tk[i])) tickStart.set(tk[i], k); });
  const atTick = t => { const out = []; for (let k = tickStart.get(t); k < N && tk[idx[k]] === t; k++) out.push(idx[k]); return out; };
  const firstIdxAtOrAfter = t => { let lo = 0, hi = N; while (lo < hi) { const m = (lo + hi) >> 1; if (tk[idx[m]] < t) lo = m + 1; else hi = m; } return lo; };
  // Teams. Pro demos name them (team_clan_name, e.g. "FURIA"). Matchmaking and Premier demos
  // leave it empty, so there the lineups are found from the sides: whoever is CT in round 1 is
  // one team, and later each round's sides are matched to the teams by the known players on
  // them (that follows the halftime swap and players who join late). The team is then named
  // after its first player alphabetically ("Team Dude"), so two games of the same evening
  // don't look like the same two teams and get merged into one match.
  const clanRaw = col(T, 'team_clan_name');
  const clan = Array.from({length: N}, (_, i) => clanRaw[i]);
  const PLAYING = s => s === 'CT' || s === 'TERRORIST';
  if (idx.some(i => PLAYING(side[i]) && !clan[i])) {
    const teamOf = new Map(); // player name -> 0 | 1
    for (const [, st] of rounds) {
      const k = firstIdxAtOrAfter(st);
      if (k >= N) continue;
      const s0 = atTick(tk[idx[k]]).filter(i => PLAYING(side[i]));
      const votes = {CT: [0, 0], TERRORIST: [0, 0]};
      for (const i of s0) if (teamOf.has(name[i])) votes[side[i]][teamOf.get(name[i])]++;
      const ctTeam = votes.CT[0] + votes.TERRORIST[1] >= votes.CT[1] + votes.TERRORIST[0] ? 0 : 1;
      for (const i of s0) if (!teamOf.has(name[i])) teamOf.set(name[i], side[i] === 'CT' ? ctTeam : 1 - ctTeam);
    }
    const label = [0, 1].map(t => {
      const names = [...teamOf].filter(([, v]) => v === t).map(([n]) => n).sort(pyCmp);
      return names.length ? `Team ${names[0]}` : `Team ${t ? 'B' : 'A'}`;
    });
    for (let i = 0; i < N; i++) if (!clan[i] && teamOf.has(name[i])) clan[i] = label[teamOf.get(name[i])];
  }
  const maxBy = (list, key) => { // groupby team_clan_name max team_rounds_total, keys sorted
    const o = {};
    for (const i of list) { const k = clan[i]; if (!k) continue; if (!(k in o) || trt[i] > o[k]) o[k] = trt[i]; }
    return Object.fromEntries(Object.keys(o).sort(pyCmp).map(k => [k, o[k]]));
  };

  // grenade rows grouped by entity, sorted by entity id
  const byEnt = new Map();
  for (const i of gr) { const e = gId[i]; if (!byEnt.has(e)) byEnt.set(e, []); byEnt.get(e).push(i); }
  const ents = [...byEnt.keys()].sort((a, b) => a - b);

  const out = {map: mapname, colors, rounds: [], bg};
  for (const [rn, st, en] of rounds) {
    const a = firstIdxAtOrAfter(st), z = firstIdxAtOrAfter(en + 1);
    const seg = idx.slice(a, z);
    const s0 = seg.length ? atTick(tk[seg[0]]) : [];
    const sides = {};
    for (const i of s0) sides[side[i]] = clan[i];
    const sendK = firstIdxAtOrAfter(Math.min(en + 8, maxtick));
    const send = sendK < N ? atTick(tk[idx[sendK]]) : [];
    const sc0 = maxBy(s0), sc1 = maxBy(send);
    const winner = Object.keys(sc1).find(k => sc1[k] > (sc0[k] ?? 0)) ?? null;

    const byName = new Map();
    for (const i of seg) { if (!byName.has(name[i])) byName.set(name[i], []); byName.get(name[i]).push(i); }
    const players = [];
    for (const n of [...byName.keys()].sort(pyCmp)) {
      const g = byName.get(n).filter(i => tk[i] % SAMPLE === 0);
      if (!g.length) continue;
      const first = g[0], al = g.filter(i => alive[i] === true);
      const places = [];
      for (const i of al) { const pl = place[i]; if (pl && !pl.includes('Spawn') && places.at(-1) !== pl) places.push(pl); }
      players.push({name: n, side: side[first], team: clan[first], equip: clean(equip[first]),
        inv: (inv[first] || []).filter(w => !w.toLowerCase().includes('knife')), places,
        path: al.map(i => [tk[i] - st, int(X[i]), int(Y[i])])});
    }

    const s0names = new Map(); // first row per name in s0
    for (const i of s0) if (!s0names.has(name[i])) s0names.set(name[i], side[i]);
    const nades = [];
    for (const e of ents) {
      const g = byEnt.get(e).filter(i => gTick[i] >= st && gTick[i] <= en && gx[i] != null && !Number.isNaN(gx[i]))
        .sort((p, q) => gTick[p] - gTick[q]);
      if (g.length < 2) continue;
      const s = g[0], f = g.at(-1), typ = String(gType[s]).toLowerCase();
      const kind = (GRENADES.find(([k]) => typ.includes(k)) || [0, gType[s]])[1];
      const by = gName[s], step = Math.max(1, Math.floor(g.length / 20));
      const traj = g.filter((_, k) => k % step === 0).map(i => [int(gx[i]), int(gy[i])]);
      traj.push([int(gx[f]), int(gy[f])]);
      nades.push({type: kind, by, side: s0names.has(by) ? s0names.get(by) : null, t: secs(gTick[s] - st),
        from: placeAt(gx[s], gy[s], gz[s]), to: placeAt(gx[f], gy[f], gz[f]),
        x0: int(gx[s]), y0: int(gy[s]), x1: int(gx[f]), y1: int(gy[f]), traj});
    }
    nades.sort((p, q) => p.t - q.t);
    const drops = dropsAll.filter(d => d.tick >= st && d.tick <= en).map(d => ({t: secs(d.tick - st), by: d.by,
      side: s0names.has(d.by) ? s0names.get(d.by) : null, type: d.type, x: d.x, y: d.y, to: d.to}));

    const kills = deaths.filter(r => r.tick >= st && r.tick <= en + 64 * 6).map(r => ({
      t: secs(r.tick - st), killer: r.attacker_name ?? null, victim: r.user_name, weapon: r.weapon,
      hs: !!r.headshot, vx: raw(r.user_X), vy: raw(r.user_Y), vplace: r.user_last_place_name,
      vside: r.user_team_name}));

    let bomb = null;
    const pl = plants.find(r => r.tick >= st && r.tick <= en);
    if (pl) {
      bomb = {t: secs(pl.tick - st), by: pl.user_name, place: pl.user_last_place_name,
        x: clean(pl.user_X), y: clean(pl.user_Y)};
      const dd = defuses.find(r => r.tick >= st && r.tick <= en + 64);
      if (dd) bomb.defused_by = dd.user_name;
    }
    out.rounds.push({n: rn, dur: secs(en - st), sides, winner, score: sc1, players, nades, drops, kills, bomb});
  }

  // --- build_maps(): radar crop and teams ---------------------------------------------------
  const px = bg.map(([x]) => (x - c.pos_x) / c.scale), py = bg.map(([, y]) => (c.pos_y - y) / c.scale);
  const mn = a => a.reduce((m, v) => Math.min(m, v), Infinity), mx = a => a.reduce((m, v) => Math.max(m, v), -Infinity);
  const size = Math.max(mx(px) - mn(px), mx(py) - mn(py)) + 60;
  const crop = [int((mn(px) + mx(px)) / 2 - size / 2), int((mn(py) + mx(py)) / 2 - size / 2), int(size)];
  const teams = [...new Set(out.rounds[0].players.map(p => p.team))]
    .sort((p, q) => pyCmp(String(p).toLowerCase(), String(q).toLowerCase()));
  const key = mapname.replace(/^de_/, '');
  // label: "Dust2", "Ancient Night", "Office" (no de_/cs_/ar_ prefix)
  const label = key === 'dust2' ? 'Dust2' : mapname.replace(/^(de|cs|ar)_/, '').split('_')
    .map(w => w[0].toUpperCase() + w.slice(1).toLowerCase()).join(' ');
  return {map: mapname, key, label,
    radar: `radars/${mapname}.png`, cal: c, crop, colors, teams,
    rounds: out.rounds.map(r => ({n: r.n, dur: r.dur, winner: r.winner, score: r.score, bomb: r.bomb,
      nades: r.nades, drops: r.drops, kills: r.kills, players: r.players}))};
}

onmessage = async e => {
  try {
    ready ??= wasm_bindgen({module_or_path: 'parser/demoparser2_bg.wasm?v=dev'});
    await ready;
    progress(0.01, 'Opening demo');
    const bytes = new Uint8Array(await e.data.file.arrayBuffer());
    postMessage({map: build(bytes, e.data.cal)});
  } catch (err) {
    postMessage({error: String(err && err.message || err)});
  }
};
