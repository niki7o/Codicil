"""Serves the built React app without the API, from the data snapshot. Standard library only.

    cd frontend && npm run build && cd ..
    python3 scripts/offline.py            # http://127.0.0.1:8080

Use it when the backend cannot run (for example at the demo). The page shows that it uses the
saved copy of the data. Page addresses such as /search are answered with index.html.
"""
import functools, http.server, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DIST = os.path.join(ROOT, "frontend", "dist")
PAGES = {"/", "/search", "/examples", "/guide", "/how", "/limits"}
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?", 1)[0].split("#", 1)[0] in PAGES:
            self.path = "/index.html"
        super().do_GET()

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        super().end_headers()


if not os.path.isfile(os.path.join(DIST, "index.html")):
    sys.exit("frontend/dist is missing. Run: cd frontend && npm run build")
if not os.path.isfile(os.path.join(DIST, "data", "snapshot.json")):
    sys.exit("The data snapshot is missing. Run: python3 scripts/export_snapshot.py, then build again")
server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Handler, directory=DIST))
print(f"Codicil (saved data) on http://127.0.0.1:{PORT}  Stop with Ctrl+C")
server.serve_forever()
