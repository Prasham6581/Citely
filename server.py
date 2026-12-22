"""Small local-only JSON server shared by the examples. Run app.py."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/ui.js": ("ui.js", "text/javascript")}


def make_server(port, api, bind=True):
    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, mime="application/json"):
            data = json.dumps(body, ensure_ascii=True).encode() if mime == "application/json" else body
            self.send_response(status)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; object-src 'none'")
            self.end_headers()
            self.wfile.write(data)

        def local_request(self):
            host = "127.0.0.1:" + str(self.server.server_port)
            return (self.headers.get("Host") == host and
                    self.headers.get("Origin", "http://" + host) == "http://" + host)

        def do_GET(self):
            if not self.local_request():
                return self.send(403, {"error": "Open the address printed in Terminal."})
            if self.path not in ASSETS:
                return self.send(404, {"error": "Page not found."})
            name, mime = ASSETS[self.path]
            self.send(200, (ROOT / name).read_bytes(), mime)

        def do_POST(self):
            if not self.local_request() or self.headers.get_content_type() != "application/json":
                return self.send(403, {"error": "Use the local JSON API."})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 12_000_000:
                    raise ValueError("Request is empty or too large.")
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise ValueError("Expected a JSON object.")
                result = api(self.path, data)
            except ValueError as exc:
                return self.send(400, {"error": str(exc)})
            except (KeyError, TypeError, OverflowError, RecursionError):
                return self.send(400, {"error": "Invalid or missing fields."})
            except Exception:
                return self.send(500, {"error": "Local server error. Check the project folder and try again."})
            self.send(200, result)
    return ThreadingHTTPServer(("127.0.0.1", port), Handler, bind_and_activate=bind)


def run(port, api):
    with make_server(port, api) as server:
        print(f"Open http://127.0.0.1:{port} in your browser. Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
