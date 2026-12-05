"""Check the browser match builder against the Python pipeline.

Runs viewer/demo-worker.js on a demo in Edge (or Chrome) and compares the result with the same
map in a match file built by Python. Use it after rebuilding the parser (parser/build.sh).

    uv run --with playwright python parser/check.py demos/furia-vs-1win-m1-cache.dem cache
    uv run --with playwright python parser/check.py <demo> <map key> [viewer/matches/<match>.js]
"""
import sys, json, threading, http.server, functools, socketserver
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
demo, key = sys.argv[1], sys.argv[2]
match_file = Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "viewer/matches/furia-vs-1win.js"
RUN = """async () => {
  const cal = await (await fetch('/__cal.json')).json();
  const w = new Worker('demo-worker.js');
  const t0 = performance.now(); const log = [];
  const map = await new Promise((ok, no) => {
    w.onmessage = e => { if (e.data.map) ok(e.data.map); else if (e.data.error) no(new Error(e.data.error)); else log.push([+((performance.now() - t0) / 1000).toFixed(1), e.data.stage]); };
    w.onerror = e => no(new Error(e.message));
    w.postMessage({file: window.__file, cal});
  });
  return {secs: +((performance.now() - t0) / 1000).toFixed(1), log, map};
}"""
cal = (ROOT / "pipeline/map_data.json").read_bytes()
class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm", ".js": "text/javascript"}
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == "/__cal.json":
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(cal); return
        super().do_GET()
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 8767), functools.partial(Q, directory=str(ROOT / "viewer")))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge"); pg = b.new_page(); pg.set_default_timeout(900000)
    pg.on("console", lambda m: print("  [console]", m.text[:200]) if "404" not in m.text and "ERR_FILE" not in m.text else None)
    pg.goto("http://127.0.0.1:8767/index.html")
    pg.evaluate("() => { const i = document.createElement('input'); i.type='file'; i.id='__f'; document.body.appendChild(i); }")
    pg.set_input_files("#__f", demo)
    pg.evaluate("() => { window.__file = document.getElementById('__f').files[0]; }")
    r = pg.evaluate(RUN)
    b.close()
srv.shutdown()
print("time", r["secs"], "s; stages", r["log"])
js = r["map"]
text = match_file.read_text(encoding="utf-8")
py = json.loads(text[text.index("]=") + 2:].rstrip().rstrip(";"))["maps"][key]

diffs = []
def cmp(a, b, path):
    if len(diffs) > 40: return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: diffs.append(f"{path}.{k}: only in {'python' if k in a else 'browser'}")
            else: cmp(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): diffs.append(f"{path}: length python {len(a)} browser {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)): cmp(x, y, f"{path}[{i}]")
    elif a != b and not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and float(a) == float(b)):
        diffs.append(f"{path}: python {a!r} browser {b!r}")
for k in ["map", "label", "radar", "cal", "crop", "colors", "teams", "rounds"]:
    cmp(py.get(k), js.get(k), k)
print("Differences:", len(diffs) if len(diffs) <= 40 else "more than 40")
print("\n".join(diffs[:40]))
sys.exit(1 if diffs else 0)
