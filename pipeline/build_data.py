"""Turn extracted demo JSON (data/*.json) into the viewer's match files.

Each match becomes viewer/matches/<match-id>.js, and viewer/matches/index.js lists
every match so the viewer can offer them. Both are plain <script> files so the
viewer keeps working when opened by double-click (file://).

Normally run through pipeline/update.py. Manual use:
    python pipeline/build_data.py data/m1.json data/m2.json --match team-a-vs-team-b
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP_DATA = ROOT / "pipeline" / "map_data.json"
ALIASES = ROOT / "pipeline" / "aliases.json"
MATCHES = ROOT / "viewer" / "matches"
PREFIX = "window.MATCHES=window.MATCHES||{};window.MATCHES[{id}]="


def load_aliases():
    return json.loads(ALIASES.read_text()) if ALIASES.exists() else {}


def build_maps(files, aliases):
    """One entry per map, in the order of the files given."""
    cal_all = json.loads(MAP_DATA.read_text())
    out = {}
    for order, f in enumerate(files, 1):
        d = json.loads(Path(f).read_text())
        m = d["map"]
        if m not in cal_all:
            raise SystemExit(f"No radar calibration for {m}. Run fetch_radars.py or add it to map_data.json.")
        if not (ROOT / "viewer" / "radars" / f"{m}.png").exists():
            raise SystemExit(f"Missing viewer/radars/{m}.png. Run pipeline/fetch_radars.py first.")
        c = cal_all[m]
        # square crop around where players actually walked, in radar pixels
        px = [(x - c["pos_x"]) / c["scale"] for x, y in d["bg"]]
        py = [(c["pos_y"] - y) / c["scale"] for x, y in d["bg"]]
        size = max(max(px) - min(px), max(py) - min(py)) + 60
        crop = [int((min(px) + max(px)) / 2 - size / 2), int((min(py) + max(py)) / 2 - size / 2), int(size)]
        teams = sorted({p["team"] for p in d["rounds"][0]["players"]}, key=str.lower)
        key = m.removeprefix("de_")
        if key in out:
            key = f"{key}{order}"
        out[key] = {"map": m, "label": key.capitalize() if key != "dust2" else "Dust2", "order": order,
                    "radar": f"radars/{m}.png", "cal": c, "crop": crop, "colors": d["colors"],
                    "teams": teams, "alias": {t: aliases[t] for t in teams if t in aliases},
                    "rounds": [{k: r[k] for k in ("n", "dur", "winner", "score", "bomb", "nades", "drops", "kills", "players")}
                               for r in d["rounds"]]}
        print(f"  {key}: {len(d['rounds'])} rounds, final {d['rounds'][-1]['score']}")
    return out


def write_match(match_id, files, aliases, added=None):
    maps = build_maps(files, aliases)
    first = next(iter(maps.values()))
    title = " vs ".join(first["alias"].get(t, t) for t in first["teams"])
    match = {"id": match_id, "title": title, "added": added or datetime.now().strftime("%Y-%m-%d"), "maps": maps}
    MATCHES.mkdir(parents=True, exist_ok=True)
    path = MATCHES / f"{match_id}.js"
    path.write_text(PREFIX.replace("{id}", json.dumps(match_id)) +json.dumps(match, separators=(",", ":")) + ";")
    print(f"  wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1e6:.1f} MB)")


def read_match(path):
    text = path.read_text()
    start = text.index("]=") + 2
    return json.loads(text[start:].rstrip().rstrip(";"))


def write_index():
    """List every match file, oldest first (the viewer opens the newest by default)."""
    items = []
    for path in sorted(MATCHES.glob("*.js")):
        if path.name == "index.js":
            continue
        m = read_match(path)
        items.append({"id": m["id"], "file": path.name, "title": m["title"], "added": m["added"],
                      "maps": [v["label"] for v in sorted(m["maps"].values(), key=lambda v: v["order"])]})
    items.sort(key=lambda x: (x["added"], x["id"]))
    (MATCHES / "index.js").write_text("window.MATCH_LIST=" + json.dumps(items, indent=1) + ";\n")
    print(f"index: {len(items)} match(es)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--match", required=True, help="match id, e.g. furia-vs-1win")
    a = ap.parse_args()
    write_match(a.match, a.files, load_aliases())
    write_index()


if __name__ == "__main__":
    main()
