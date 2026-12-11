"""Linkwatch web server. It answers /health and /summary with JSON."""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

import linkwatch

HOST = "127.0.0.1"
DATA_FILE = os.environ.get("DATA_FILE", "data/links.log")


def handle(path, log_text):
    """Return (status code, body) for a request path. log_text is the content of the log file."""
    if path == "/health":
        return 200, json.dumps({"status": "ok", "seed": linkwatch.SEED})
    if path == "/summary":
        summary = linkwatch.summarize(linkwatch.read_log(log_text))
        return linkwatch.status_code(summary), linkwatch.to_json(summary)
    return 404, json.dumps({"error": "not found"})


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        with open(DATA_FILE, encoding="utf-8") as f:
            code, body = handle(self.path, f.read())
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))


def main():
    print(f"linkwatch seed {linkwatch.SEED} listening on port {linkwatch.APP_PORT}")
    HTTPServer((HOST, linkwatch.APP_PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
