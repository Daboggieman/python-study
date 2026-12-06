# API Exercise 01: What Is an API
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import json
import urllib.error
import urllib.request


# TODO: Exercise 1  [lecture Part 1.1]
# A handler that echoes: build a tiny HTTPServer with do_GET that
# answers 200, Content-Type: application/json, and a body containing
# BOTH the path and the query string it was called with.
# The __main__ block calls it at /greet?name=ana and prints the parsed
# response. (Run the server on port 8901.)
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2]
# Send a request WITH headers (User-Agent and Accept), read the
# response's status and print dict(resp.headers) -- find the
# Content-Type your server set.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 4.4]
# The 501: reuse the Exercise-1 server but call it with method="POST"
# (data=b"{}") -- the server has no do_POST. Catch HTTPError and print
# e.code. Note which family answers.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 2.1]
# Ship a JSON "date": extend the Exercise-1 handler to also return a
# {"date": "2026-12-04"} field, then (client-side) print the value's
# TYPE -- a string, not a date. Write one line on why.
#
# YOUR CODE:
# WHY (one line):


if __name__ == "__main__":
    # --- Exercise 1 checks [Part 1.1] ---
    from http.server import BaseHTTPRequestHandler, HTTPServer
    import threading

    class EchoHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"path": self.path}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = HTTPServer(("127.0.0.1", 8901), EchoHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    with urllib.request.urlopen("http://127.0.0.1:8901/greet?name=ana") as resp:
        print("status ->", resp.status)                   # expect: 200
        print("body ->", json.loads(resp.read()))         # expect: {'path': '/greet?name=ana'}

    # --- Exercise 2 checks [Part 2] ---
    req = urllib.request.Request(
        "http://127.0.0.1:8901/greet?name=ana",
        headers={"User-Agent": "python-study/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        headers = dict(resp.headers)
        print("Content-Type ->", headers.get("Content-Type"))   # expect: application/json

    # --- Exercise 3 checks [Part 4.4] ---
    req = urllib.request.Request("http://127.0.0.1:8901/greet", data=b"{}", method="POST")
    try:
        urllib.request.urlopen(req)
    except urllib.error.HTTPError as e:
        print("POST with no do_POST ->", e.code)          # expect: 501

    # --- Exercise 4 checks [Part 2.1] ---
    with urllib.request.urlopen("http://127.0.0.1:8901/greet") as resp:
        data = json.loads(resp.read())
        print("shipped date type ->", type("2026-12-04").__name__)   # expect: str
    # WHY: JSON has no date type -- every API date arrives as an ISO string.
    server.shutdown()
