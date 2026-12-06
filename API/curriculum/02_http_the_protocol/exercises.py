# API Exercise 02: HTTP — the Protocol
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import json
import urllib.error
import urllib.request
from urllib.parse import urlencode, parse_qs, urlparse


# TODO: Exercise 1  [lecture Part 0]
# The raw-exchange server: a handler whose do_GET prints the request
# line and every header it received (like the lecture), then answers a
# JSON body. Run it on port 8903 and call it -- read what YOUR client
# sends. (The __main__ block builds the server; YOUR do_GET is the TODO.)
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 1]
# Idempotency, for real. A tiny store server (dict in a class variable):
#   PUT /items/1  -> stores value, answers 201 first time, 200 after
#   DELETE /items/1 -> 204 if it was there, 404 after
# Call PUT twice, DELETE twice -- print the four status codes. Same
# STATE after each pair -- that is idempotency, observed.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 4]
# Query strings:
#   a) urlencode({"q": "cats & dogs", "page": "2"}) -- print it
#   b) parse_qs of that result -- print it
#   c) urlparse("https://api.x.dev:8443/v2/users/7?fields=name") --
#      print scheme, netloc, path, query
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 3]
# The Content-Type habit: add a handler route /html that answers
# Content-Type: text/html with a body of "<h1>oops</h1>". Client-side:
# check resp.headers["Content-Type"] BEFORE json.loads -- and print
# what json.loads does to an HTML body (catch the exception).
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 1]
# In comments, classify each request as safe / idempotent / neither:
#   GET  /users/7
#   PUT  /users/7    (full replacement)
#   POST /users      (create)
#   DELETE /users/7
#   POST /orders     (with an Idempotency-Key header -- lesson 09's fix)
#
# YOUR ANSWER:


if __name__ == "__main__":
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    # --- Exercise 1 + 4 handler (your do_GET bodies above; this is the scaffold) ---
    class RawHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/html":
                body = b"<h1>oops</h1>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            print("== received ==")
            print(self.requestline)
            for k, v in self.headers.items():
                print(f"  {k}: {v}")
            body = b'{"ok": true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = HTTPServer(("127.0.0.1", 8903), RawHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # --- Exercise 1 checks [Part 0] ---
    with urllib.request.urlopen("http://127.0.0.1:8903/x?a=1&b=2") as resp:
        print("client saw ->", resp.status, json.loads(resp.read()))

    # --- Exercise 3 checks [Part 4] ---
    print(urlencode({"q": "cats & dogs", "page": "2"}))       # q=cats+%26+dogs&page=2
    print(parse_qs(urlencode({"q": "cats & dogs", "page": "2"})))
    u = urlparse("https://api.x.dev:8443/v2/users/7?fields=name")
    print(u.scheme, u.netloc, u.path, u.query)

    # --- Exercise 4 checks [Part 3] ---
    with urllib.request.urlopen("http://127.0.0.1:8903/html") as resp:
        ctype = resp.headers["Content-Type"]
        print("Content-Type ->", ctype)
        if not ctype.startswith("application/json"):
            print("NOT JSON -- refusing to parse (the habit)")
    server.shutdown()
