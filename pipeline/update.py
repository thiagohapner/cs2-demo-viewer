"""Process new demos and refresh the viewer's match files. This is the one command to run.

Usage:
    python pipeline/update.py            # everything in demos/
    python pipeline/update.py --rebuild  # also rebuild matches whose demos are already processed

Name demos  <team-a>-vs-<team-b>-m<N>-<map>.dem  so maps of the same match are grouped
(e.g. furia-vs-1win-m1-cache.dem, furia-vs-1win-m2-dust2.dem). A demo without -m<N>-
becomes a match of its own.

A demo is processed once into data/<demo>.json; after that the .dem file can be deleted
and the match stays in the viewer.
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_data import MATCHES, ROOT, load_aliases, write_index, write_match  # noqa: E402
from extract import extract  # noqa: E402

DEMOS = ROOT / "demos"
DATA = ROOT / "data"
PART = re.compile(r"^(?P<match>.+)-m(?P<n>\d+)-[^-]+$")


def match_of(stem):
    """(match id, map number) from a demo name."""
    m = PART.match(stem)
    return (m["match"], int(m["n"])) if m else (stem, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="rebuild every match found in data/")
    a = ap.parse_args()
    DEMOS.mkdir(exist_ok=True)

    demos = sorted(DEMOS.glob("*.dem"))
    changed = set()
    for dem in demos:
        out = DATA / f"{dem.stem}.json"
        if out.exists() and out.stat().st_mtime >= dem.stat().st_mtime:
            continue
        print(f"\nProcessing {dem.name} (a few minutes for a full map)...")
        extract(dem, out)
        changed.add(match_of(dem.stem)[0])

    # every processed map, grouped by match
    parts = {}
    for js in DATA.glob("*.json"):
        mid, n = match_of(js.stem)
        parts.setdefault(mid, []).append((n, js))
    # also rebuild any match whose viewer file is missing (e.g. an earlier run stopped halfway)
    todo = set(parts) if a.rebuild else changed | {m for m in parts if not (MATCHES / f"{m}.js").exists()}

    if not todo:
        print("No demos in demos/. Nothing to do." if not demos else "All demos in demos/ are already in the viewer.")
    aliases = load_aliases()
    for mid in sorted(todo):
        files = [js for n, js in sorted(parts[mid])]
        dates = [d.stat().st_mtime for d in demos if match_of(d.stem)[0] == mid] or [files[0].stat().st_mtime]
        print(f"\nMatch {mid}:")
        write_match(mid, files, aliases, added=datetime.fromtimestamp(min(dates)).strftime("%Y-%m-%d"))
    write_index()


if __name__ == "__main__":
    main()
