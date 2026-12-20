"""HTTP API for converting clip lengths to timecodes."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


def respond(target):
    url = urlsplit(target)
    if url.path == "/health":
        return 200, {"status": "ok", "version": os.getenv("APP_VERSION", "dev")}
    if url.path != "/duration":
        return 404, {"error": "unknown endpoint"}
    values = parse_qs(url.query, keep_blank_values=True).get("seconds", [])
    if len(values) != 1 or not (
        values[0].isascii() and values[0].isdigit() and len(values[0]) <= 6
    ):
        return 400, {"error": "expected one integer from 0 to 999999"}
    seconds = int(values[0])
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return 200, {"seconds": seconds, "timecode": f"{hours:02}:{minutes:02}:{secs:02}"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, data = respond(self.path)
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
