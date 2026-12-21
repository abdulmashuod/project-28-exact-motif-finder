"""Run the Exact Motif Finder web UI:   python ui/app.py

Starts a small server on this computer only (127.0.0.1) and opens your
browser. Standard library only; no extra packages needed.
Options: --port 8000   --no-browser
"""
import argparse
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui import service  # noqa: E402

STATIC = Path(__file__).resolve().parent / "static"
MAX_BODY = 2_000_000


class Handler(BaseHTTPRequestHandler):
    server_version = "MotifFinderUI/1.0"

    def log_message(self, *args):          # keep the terminal quiet
        pass

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj):
        self._send(code, json.dumps(obj).encode("utf-8"),
                   "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._send(200, (STATIC / "index.html").read_bytes(),
                       "text/html; charset=utf-8")
        elif path == "/api/health":
            self._json(200, {"ok": True})
        else:
            self._json(404, {"ok": False, "error": "Not found"})

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/search":
            return self._json(404, {"ok": False, "error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            return self._json(413, {"ok": False,
                                    "error": "Request is empty or too large."})
        try:
            payload = json.loads(self.rfile.read(length))
            sequence, motif = payload["sequence"], payload["motif"]
            if not isinstance(sequence, str) or not isinstance(motif, str):
                raise TypeError
        except (ValueError, KeyError, TypeError):
            return self._json(400, {"ok": False, "error": "Bad request."})
        self._json(200, service.run_search(
            sequence, motif, clean=bool(payload.get("clean", True)),
            trace=bool(payload.get("trace", True))))


def make_server(port: int = 8000) -> ThreadingHTTPServer:
    """Bind to localhost only; port 0 picks any free port."""
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)

    server = None
    for port in range(args.port, args.port + 11):
        try:
            server = make_server(port)
            break
        except OSError:
            continue
    if server is None:
        print(f"ERROR: no free port between {args.port} and {args.port + 10}.",
              file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Exact Motif Finder is running at {url}\nPress Ctrl+C to stop.")
    if not args.no_browser:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
