"""Download CS2 radar images and their coordinate table from the awpy-data project.

Usage:
    python pipeline/fetch_radars.py [--tag 2000951]

Writes viewer/radars/<map>.png, pipeline/map_data.json and its copy for the browser,
viewer/radars/maps.json.
Source: https://github.com/pnxenopoulos/awpy-data (releases).
"""
import argparse
import io
import json
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "pnxenopoulos/awpy-data"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "cs2-demo-viewer"})
    with urllib.request.urlopen(req) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", help="awpy-data release tag (default: latest)")
    a = ap.parse_args()
    tag = a.tag or json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))["tag_name"]
    base = f"https://github.com/{REPO}/releases/download/{tag}"
    print("release", tag)
    table = get(f"{base}/map_data.json")
    (ROOT / "pipeline" / "map_data.json").write_bytes(table)
    radars = ROOT / "viewer" / "radars"
    radars.mkdir(parents=True, exist_ok=True)
    (radars / "maps.json").write_bytes(table)
    with zipfile.ZipFile(io.BytesIO(get(f"{base}/images.zip"))) as z:
        for n in z.namelist():
            if n.startswith("radars/") and n.endswith(".png") and "_lower" not in n:
                (radars / Path(n).name).write_bytes(z.read(n))
                print("  ", Path(n).name)


if __name__ == "__main__":
    main()
