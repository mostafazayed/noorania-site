#!/usr/bin/env python3
"""Local preview of docs/ that resolves /lesson-1 to lesson-1.html, as GitHub Pages does.

Run:  python3 serve.py   then open http://localhost:8791
"""
import http.server
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit

DOCS = Path(__file__).parent / "docs"
PORT = int(os.environ.get("PORT", "8791"))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DOCS), **kwargs)

    def send_head(self):
        path = unquote(urlsplit(self.path).path)
        target = DOCS / path.lstrip("/")
        if path != "/" and not target.exists() and (DOCS / (path.lstrip("/") + ".html")).exists():
            self.path = path + ".html"
        elif path != "/" and not target.exists():
            self.send_response(404)
            body = (DOCS / "404.html").read_bytes()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return None
        return super().send_head()


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
