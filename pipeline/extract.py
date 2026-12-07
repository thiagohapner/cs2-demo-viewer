"""Parse one CS2 demo (.dem) into a JSON file the viewer can use.

Usage:
    python pipeline/extract.py path/to/match.dem [--out data/match.json]

Per round it stores, for every player: path (sampled every 0.5 s), areas visited,
loadout and equipment value; every grenade (thrower, flight path, landing spot);
every kill; and the bomb plant/defuse. It also stores each player's in-game
teammate color and a cloud of positions used to fit the radar crop.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from demoparser2 import DemoParser

# utility a player still holds, by inventory name -> (label, item_pickup name)
HELD = {"Smoke Grenade": ("Smoke", "smokegrenade"), "Flashbang": ("Flash", "flashbang"),
        "High Explosive Grenade": ("HE", "hegrenade"), "Molotov": ("Molotov", "molotov"),
        "Incendiary Grenade": ("Incendiary", "incgrenade"), "Decoy Grenade": ("Decoy", "decoy")}
SAMPLE = 32  # ticks between path samples (0.5 s at 64 tick)
GRENADES = {"smoke": "Smoke", "flash": "Flash", "hegrenade": "HE", "molotov": "Molotov",
            "incendiary": "Incendiary", "decoy": "Decoy"}


def clean(v):
    if isinstance(v, float) and np.isnan(v):
        return None
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return round(float(v), 1)
    return v


def extract(demo, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)

    p = DemoParser(str(demo))
    mapname = p.parse_header()["map_name"]
    print(f"{demo}: {mapname}")

    ticks = p.parse_ticks(["X", "Y", "Z", "last_place_name", "team_name", "team_clan_name", "is_alive",
                           "active_weapon_name", "total_rounds_played", "team_rounds_total",
                           "current_equip_value", "balance", "inventory"]).sort_values("tick")
    fe_ticks = p.parse_event("round_freeze_end").sort_values("tick").tick.tolist()
    maxtick = int(ticks.tick.max())

    # a round ends when total_rounds_played increments
    trp = ticks.groupby("tick").total_rounds_played.max()
    rounds = []
    for i, st in enumerate(fe_ticks):
        after = trp[(trp.index > st) & (trp > i)]
        rounds.append((i + 1, int(st), int(after.index[0]) if len(after) else maxtick))

    deaths = p.parse_event("player_death", player=["X", "Y", "Z", "last_place_name", "team_name"])
    plants = p.parse_event("bomb_planted", player=["X", "Y", "last_place_name"])
    defuses = p.parse_event("bomb_defused", player=["X", "Y", "last_place_name"])
    gr = p.parse_grenades()
    gr = gr[gr.grenade_type.str.contains("Projectile")]

    # Deliberate drops: a grenade leaves a living player's inventory without being thrown (no
    # grenade weapon_fire from them shortly before). The teammate who picks up the same kind of
    # grenade next is the receiver. Same rules as viewer/demo-worker.js.
    fires = p.parse_event("weapon_fire")
    fires = fires[fires.weapon.fillna("").str.contains("grenade|flash|molotov|decoy")]
    thrown = fires.groupby("user_name").tick.apply(list).to_dict()
    pickups = p.parse_event("item_pickup").sort_values("tick")
    drops_all, held = [], {}
    for r in ticks.itertuples():
        cnt = {}
        for w in (r.inventory if r.inventory is not None else []):
            if w in HELD:
                cnt[w] = cnt.get(w, 0) + 1
        pv = held.get(r.name)
        if pv and pv[1] and r.is_alive == True:
            for w, c in pv[0].items():
                if cnt.get(w, 0) < c and not any(-32 < r.tick - f < 320 for f in thrown.get(r.name, [])):
                    pk = pickups[(pickups.tick > r.tick) & (pickups.tick < r.tick + 64 * 15) &
                                 (pickups.user_name != r.name) & (pickups.item == HELD[w][1])]
                    drops_all.append({"tick": int(r.tick), "by": r.name, "type": HELD[w][0], "x": int(r.X), "y": int(r.Y),
                                      "to": pk.iloc[0].user_name if len(pk) else None})
        held[r.name] = (cnt, r.is_alive == True)

    # teammate colors (stable within a map)
    col = p.parse_ticks(["CCSPlayerController.m_iCompTeammateColor"], ticks=[fe_ticks[min(2, len(fe_ticks) - 1)]])
    colors = dict(zip(col.name, col["CCSPlayerController.m_iCompTeammateColor"]))

    # landing spots are named after the nearest place any player stood
    alive = ticks[(ticks.is_alive == True) & ticks.X.notna()]
    sample = alive.iloc[::8]
    P = sample[["X", "Y", "Z"]].to_numpy()
    names = sample.last_place_name.to_numpy()

    def place_at(x, y, z):
        d = (P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2 + ((P[:, 2] - z) * 2) ** 2
        return names[int(d.argmin())]

    bg = alive.iloc[::4]
    result = {"map": mapname, "colors": colors, "rounds": [],
              "bg": sorted({(int(x) // 24 * 24, int(y) // 24 * 24) for x, y in zip(bg.X, bg.Y)})}

    for rn, st, en in rounds:
        seg = ticks[(ticks.tick >= st) & (ticks.tick <= en)]
        s0 = seg[seg.tick == seg.tick.min()]
        sides = {r.team_name: r.team_clan_name for r in s0.itertuples()}
        send = ticks[ticks.tick == ticks.tick[ticks.tick >= min(en + 8, maxtick)].min()]
        sc0 = s0.groupby("team_clan_name").team_rounds_total.max().to_dict()
        sc1 = send.groupby("team_clan_name").team_rounds_total.max().to_dict()
        winner = next((k for k in sc1 if sc1.get(k, 0) > sc0.get(k, 0)), None)

        players = []
        for name, g in seg.groupby("name"):
            g = g[g.tick % SAMPLE == 0]
            first = g.iloc[0]
            al = g[g.is_alive == True]
            places = []
            for pl in al.last_place_name:
                if pl and "Spawn" not in pl and (not places or places[-1] != pl):
                    places.append(pl)
            inv = [w for w in (first.inventory if first.inventory is not None else []) if "knife" not in w.lower()]
            players.append({"name": name, "side": first.team_name, "team": first.team_clan_name,
                            "equip": clean(first.current_equip_value), "inv": inv, "places": places,
                            "path": [[int(r.tick - st), int(r.X), int(r.Y)] for r in al.itertuples()]})

        nades = []
        for _, g in gr[(gr.tick >= st) & (gr.tick <= en)].groupby("grenade_entity_id"):
            g = g.dropna(subset=["x"]).sort_values("tick")
            if len(g) < 2:
                continue
            s, e = g.iloc[0], g.iloc[-1]
            typ = str(s.grenade_type).lower()
            kind = next((v for k, v in GRENADES.items() if k in typ), s.grenade_type)
            side = s0[s0.name == s["name"]].team_name.iloc[0] if s["name"] in set(s0.name) else None
            step = g.iloc[::max(1, len(g) // 20)]
            nades.append({"type": kind, "by": s["name"], "side": side, "t": round((s.tick - st) / 64, 1),
                          "from": place_at(s.x, s.y, s.z), "to": place_at(e.x, e.y, e.z),
                          "x0": int(s.x), "y0": int(s.y), "x1": int(e.x), "y1": int(e.y),
                          "traj": [[int(r.x), int(r.y)] for r in step.itertuples()] + [[int(e.x), int(e.y)]]})
        nades.sort(key=lambda n: n["t"])
        s0side = dict(zip(s0.name, s0.team_name))
        drops = [{"t": round((d["tick"] - st) / 64, 1), "by": d["by"], "side": s0side.get(d["by"]), "type": d["type"],
                  "x": d["x"], "y": d["y"], "to": d["to"]} for d in drops_all if st <= d["tick"] <= en]

        kills = [{"t": round((r.tick - st) / 64, 1), "killer": clean(r.attacker_name), "victim": r.user_name,
                  "weapon": r.weapon, "hs": bool(r.headshot), "vx": clean(r.user_X), "vy": clean(r.user_Y),
                  "vplace": r.user_last_place_name, "vside": r.user_team_name}
                 for r in deaths[(deaths.tick >= st) & (deaths.tick <= en + 64 * 6)].itertuples()]

        bomb = None
        pl = plants[(plants.tick >= st) & (plants.tick <= en)]
        if len(pl):
            r = pl.iloc[0]
            bomb = {"t": round((r.tick - st) / 64, 1), "by": r.user_name, "place": r.user_last_place_name,
                    "x": clean(r.user_X), "y": clean(r.user_Y)}
            dd = defuses[(defuses.tick >= st) & (defuses.tick <= en + 64)]
            if len(dd):
                bomb["defused_by"] = dd.iloc[0].user_name

        result["rounds"].append({"n": rn, "dur": round((en - st) / 64, 1), "sides": sides, "winner": winner,
                                 "score": sc1, "players": players, "nades": nades, "drops": drops, "kills": kills, "bomb": bomb})
        print(f"  round {rn:>2}: {winner} wins  {sc1}")

    out.write_text(json.dumps(result, separators=(",", ":")))
    print(f"wrote {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("demo")
    ap.add_argument("--out")
    a = ap.parse_args()
    extract(a.demo, a.out or Path("data") / (Path(a.demo).stem + ".json"))


if __name__ == "__main__":
    main()
