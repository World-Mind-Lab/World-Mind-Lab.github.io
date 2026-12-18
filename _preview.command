#!/bin/zsh
cd -- "${0:A:h}" || exit 1

exec python3 - <<'PY'
import errno
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

root = Path.cwd()
url = "http://127.0.0.1:8765/"
handler = partial(SimpleHTTPRequestHandler, directory=str(root))

try:
    server = ThreadingHTTPServer(("127.0.0.1", 8765), handler)
except OSError as error:
    if error.errno != errno.EADDRINUSE:
        raise
    try:
        with urlopen(url + "index.html", timeout=2) as response:
            same_site = response.read() == (root / "index.html").read_bytes()
    except OSError:
        same_site = False
    if same_site:
        print("Preview already running: " + url + "index.html#abstract", flush=True)
        raise SystemExit(0)
    raise SystemExit("Port 8765 is in use by another application.")

print("Preview: " + url + "index.html#abstract", flush=True)
print("Keep this terminal open. Press Control-C to stop.", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
finally:
    server.server_close()
PY
