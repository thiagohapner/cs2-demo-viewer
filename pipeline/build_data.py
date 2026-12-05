"""Combine extracted demo JSON files into viewer/all.js.

Usage:
    python pipeline/build_data.py data/m1.json data/m2.json [--alias "The One=1win"]

Map order in the viewer follows the order of the files given. Radar images and
their coordinate table come from pipeline/fetch_radars.py.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP_DATA = ROOT / "pipeline" / "map_data.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--alias", action="append", default=[], help='Team display alias, e.g. "The One=1win"')
    ap.add_argument("--out", default=str(ROOT / "viewer" / "all.js"))
    a = ap.parse_args()
    cal_all = json.loads(MAP_DATA.read_text())
    aliases = dict(x.split("=", 1) for x in a.alias)

    out = {}
    for order, f in enumerate(a.files, 1):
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
                    "rounds": [{k: r[k] for k in ("n", "dur", "winner", "score", "bomb", "nades", "kills", "players")}
                               for r in d["rounds"]]}
        last = d["rounds"][-1]["score"]
        print(f"{key}: {len(d['rounds'])} rounds, final {last}")
    Path(a.out).write_text("window.D=" + json.dumps(out, separators=(",", ":")) + ";")
    print(f"wrote {a.out} ({Path(a.out).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
