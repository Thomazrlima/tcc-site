#!/usr/bin/env python3
"""HTTP smoke test over the verified locally reconstructed dist."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from urllib.request import urlopen
from pathlib import Path
import hashlib
import json
import re
ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / ".halftime-build/v177"
DIST = BUILD / "dist"
manifest = json.loads((BUILD / "Halftime-V177-dist-manifest.json").read_text())
expected = {r["path"]: r for r in manifest["files"]}
entry = (DIST / "index.html").read_text()
assert './shell-v177.mjs' in entry
static = re.findall(r'(?:src|href)="(\./[^"#?]+)', entry)
critical = [
    "index.html", "shell-v177.mjs", "engine-v177.mjs", "engine-fallback-v177.mjs",
    "engine-fallback-src-v177.mjs", "startup-pack-v136.mjs",
    "startup-v136-1.json.gz", "startup-v136-2.json.gz", "startup-v136-3.json.gz",
    "startup-v154-1.json.gz", "startup-v154-2.json.gz", "startup-v154-3.json.gz",
    "engine-data-v154.json.gz", "manifest.json"
]
files = sorted(set(critical) | {p.removeprefix("./") for p in static})
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(DIST)))
thread = Thread(target=srv.serve_forever, daemon=True)
thread.start()
try:
    for name in files:
        with urlopen(f"http://127.0.0.1:{srv.server_port}/{name}", timeout=15) as r:
            data = r.read()
            row = expected["dist/" + name]
            assert r.status == 200 and len(data) == row["bytes"]
            assert hashlib.sha256(data).hexdigest() == row["sha256"]
    print(f"HTTP 200 + SHA-256 verified for {len(files)} entry/dependency files")
finally:
    srv.shutdown()
    srv.server_close()
