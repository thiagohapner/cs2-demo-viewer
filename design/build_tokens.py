"""Build design/system/tokens.css from design/system/tokens.json and copy the viewer's CSS.

Run after re-syncing the design system from the artifact:
    uv run python design/build_tokens.py
It writes design/system/tokens.css, then copies tokens.css and components/bundle.css
into viewer/ds/ (the site only publishes viewer/, so the viewer loads those copies).
"""
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SYS = ROOT / "design" / "system"
d = json.loads((SYS / "tokens.json").read_text(encoding="utf-8"))


def val(v):
    # "{grey-mist}" references another token
    return re.sub(r"\{([a-z0-9-]+)\}", r"var(--\1)", str(v))


def theme_block(theme):
    out = []
    for t in d["color"]["tokens"]:
        v = t["value"]
        out.append(f"  --{t['name']}: {val(v[theme] if isinstance(v, dict) else v)};")
    for t in d["shadow"]["tokens"]:
        v = t["value"]
        out.append(f"  --{t['name']}: {val(v[theme] if isinstance(v, dict) else v)};")
    return out


lines = [
    "/* RadarLab tokens as CSS variables. Generated from tokens.json by design/build_tokens.py; do not edit by hand.",
    '   Light is the default theme; set data-theme="dark" on <html> for dark. */',
    ':root, [data-theme="light"] {', *theme_block("light"), "}",
    '[data-theme="dark"] {', *theme_block("dark"), "}",
    ":root {",
]
for group in ("spacing", "radius", "blur", "control", "map"):
    for t in d[group]["tokens"]:
        lines.append(f"  --{t['name']}: {val(t['value'])};")
for k, v in d["type"]["families"].items():
    lines.append(f"  --font-{k}: {v};")
lines.append("}")
(SYS / "tokens.css").write_text("\n".join(lines) + "\n", encoding="utf-8")

ds = ROOT / "viewer" / "ds"
ds.mkdir(exist_ok=True)
shutil.copyfile(SYS / "tokens.css", ds / "tokens.css")
shutil.copyfile(SYS / "components" / "bundle.css", ds / "components.css")
print("tokens.css rebuilt;", len(lines), "lines; viewer/ds updated")
