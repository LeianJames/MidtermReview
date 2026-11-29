"""Midterm Review: runs on the computer AND on an Android phone (Termux). Needs only Python + sympy.

    python app.py              then open http://localhost:8001 (opens by itself on the phone)
    python app.py --port 9000

Port 8001, so it can run at the same time as the matrix calculator (which uses 8000).
"""
import argparse
import json
import shutil
import subprocess
import sys
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from core import api

WEB = Path(__file__).parent / "web"
MAX_BODY = 100_000


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
                      ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")  # edits to web/ show up on a normal refresh
        super().end_headers()

    def log_message(self, fmt, *args):  # keep the Termux screen readable: only show errors
        if len(args) > 1 and str(args[1]).startswith(("4", "5")):
            super().log_message(fmt, *args)

    def _json(self, status: int, data) -> None:
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _api(self, fn, *args) -> None:
        try:
            self._json(200, fn(*args))
        except api.ApiError as e:
            self._json(e.status, {"detail": e.message})
        except Exception as e:  # never crash the server on a bad request
            self._json(500, {"detail": f"Server error: {e}"})

    def do_GET(self):
        # Always send the real file (never "304 Not Modified"). Otherwise Chrome can keep a file it saved
        # from a different app that once ran on the same localhost port, and the page breaks.
        for h in ("If-Modified-Since", "If-None-Match"):
            del self.headers[h]
        path = unquote(self.path.split("?")[0])
        if path == "/api/content":
            return self._api(api.content)
        if path.startswith("/api/lesson/"):
            return self._api(api.lesson, path.rsplit("/", 1)[-1])
        if path == "/api/proofs":
            return self._api(api.proofs)
        if path.startswith("/api/proof/"):
            return self._api(api.proof, path.rsplit("/", 1)[-1])
        if path.startswith("/api/question/"):
            return self._api(api.question, path.rsplit("/", 1)[-1])
        if path.startswith("/api/"):
            return self._json(404, {"detail": "Not found."})
        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self._json(413, {"detail": "Request too large."})
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"detail": "The request is not valid JSON."})
        path = self.path.split("?")[0]
        if path == "/api/check":
            return self._api(api.check, body)
        if path == "/api/solve":
            return self._api(api.solve, body)
        return self._json(404, {"detail": "Not found."})


def make_server(host="127.0.0.1", port=8001) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), partial(Handler, directory=str(WEB)))


def main() -> None:
    parser = argparse.ArgumentParser(description="Midterm Review")
    parser.add_argument("--port", type=int, default=8001)
    parser.add_argument("--host", default="127.0.0.1",
                        help="127.0.0.1 = only this device (default). 0.0.0.0 = also other devices on the Wi-Fi.")
    parser.add_argument("--no-open", action="store_true", help="don't open the browser")
    args = parser.parse_args()

    try:
        server = make_server(args.host, args.port)
    except OSError:
        print(f"Port {args.port} is busy: the review app is probably already running.")
        print(f"Just open http://localhost:{args.port} in Chrome, or use another port: python app.py --port 8002")
        sys.exit(1)
    threading.Thread(target=api.content, daemon=True).start()  # work out all solutions in the background
    url = f"http://localhost:{args.port}"
    print(f"Midterm Review is running: {url}")
    print("Leave this open. Press Ctrl+C to stop.")
    if not args.no_open:
        if shutil.which("termux-open-url"):
            subprocess.Popen(["termux-open-url", url])
        elif sys.platform != "linux":
            webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
