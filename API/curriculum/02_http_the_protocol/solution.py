# API Solution 02: HTTP — the Protocol
# The reference implementation of exercises.py. Run: python3 solution.py

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


# --- Exercise 2: the idempotency store [Part 1] ---
class StoreHandler(BaseHTTPRequestHandler):
    items = {}                                   # class variable: the "database"

    def do_PUT(self):
        if self.path.startswith("/items/"):
            item_id = self.path.split("/")[-1]
            existed = item_id in StoreHandler.items
            StoreHandler.items[item_id] = "value"
            self.send_response(200 if existed else 201)    # same call, 201 then 200
            self.send_header("Content-Length", "0")
            self.end_headers()

    def do_DELETE(self):
        if self.path.startswith("/items/"):
            item_id = self.path.split("/")[-1]
            if item_id in StoreHandler.items:
                del StoreHandler.items[item_id]
                self.send_response(204)                    # removed: no content
            else:
                self.send_response(404)                    # still gone: idempotent
            self.send_header("Content-Length", "0")
            self.end_headers()

    def do_GET(self):
        if self.path == "/html":                           # Exercise 4: the HTML trap
            body = b"<h1>oops</h1>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        body = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def exercise_3_query_strings():
    from urllib.parse import urlencode, parse_qs, urlparse
    built = urlencode({"q": "cats & dogs", "page": "2"})
    parsed = parse_qs(built)
    parts = urlparse("https://api.x.dev:8443/v2/users/7?fields=name")
    return built, parsed, (parts.scheme, parts.netloc, parts.path, parts.query)


def exercise_4_content_type_habit(base):
    with urllib.request.urlopen(f"{base}/html") as resp:
        ctype = resp.headers["Content-Type"]
        refused = ctype.startswith("application/json")     # the habit: check FIRST
        try:
            json.loads(resp.read())
            parse_result = "parsed?! (html parsed as json would fail)"
        except json.JSONDecodeError as e:
            parse_result = f"JSONDecodeError: {e.msg}"
        return ctype, refused, parse_result


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8903), StoreHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:8903"

    # --- Exercise 2: idempotency observed [Part 1] ---
    for n in (1, 2):
        req = urllib.request.Request(f"{base}/items/1", data=b"v", method="PUT")
        with urllib.request.urlopen(req) as resp:
            print(f"PUT #{n} ->", resp.status)             # 201, then 200
    for n in (1, 2):
        req = urllib.request.Request(f"{base}/items/1", method="DELETE")
        try:
            with urllib.request.urlopen(req) as resp:
                print(f"DELETE #{n} ->", resp.status)      # 204, then 404 -- same state
        except urllib.error.HTTPError as e:
            print(f"DELETE #{n} ->", e.code)

    # --- Exercise 3: query strings [Part 4] ---
    built, parsed, parts = exercise_3_query_strings()
    print("built:", built)          # q=cats+%26+dogs&page=2
    print("parsed:", parsed)        # {'q': ['cats & dogs'], 'page': ['2']}
    print("url parts:", parts)      # ('https', 'api.x.dev:8443', '/v2/users/7', 'fields=name')

    # --- Exercise 4: the Content-Type habit [Part 3] ---
    ctype, refused, parse_result = exercise_4_content_type_habit(base)
    print("Content-Type ->", ctype, "| json? ->", refused)
    print("parse anyway ->", parse_result)

    server.shutdown()
    # ex5 answers: GET safe+idempotent | PUT idempotent (not safe) | POST neither
    #              DELETE idempotent (not safe) | POST+key: retriable, not idempotent
