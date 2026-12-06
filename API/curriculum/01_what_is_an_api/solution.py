# API Solution 01: What Is an API
# The reference implementation of exercises.py. Run: python3 solution.py

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


class EchoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({
            "path": self.path,                       # Exercise 1: the echo
            "date": "2026-12-04",                    # Exercise 4: a JSON "date"
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    server = HTTPServer(("127.0.0.1", 8901), EchoHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    # --- Exercise 1: the conversation [Part 1.1] ---
    with urllib.request.urlopen("http://127.0.0.1:8901/greet?name=ana") as resp:
        print("status ->", resp.status)                            # 200
        print("body ->", json.loads(resp.read()))                  # {'path': ..., 'date': ...}

    # --- Exercise 2: headers on the wire [Part 2] ---
    req = urllib.request.Request(
        "http://127.0.0.1:8901/greet?name=ana",
        headers={"User-Agent": "python-study/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        print("Content-Type ->", dict(resp.headers).get("Content-Type"))  # application/json

    # --- Exercise 3: the 501 [Part 4.4] ---
    req = urllib.request.Request("http://127.0.0.1:8901/greet", data=b"{}", method="POST")
    try:
        urllib.request.urlopen(req)
    except urllib.error.HTTPError as e:
        print("POST with no do_POST ->", e.code)                   # 501 (5xx: server-side gap)

    # --- Exercise 4: JSON dates are strings [Part 2.1] ---
    with urllib.request.urlopen("http://127.0.0.1:8901/greet") as resp:
        data = json.loads(resp.read())
        print("date arrives as ->", type(data["date"]).__name__)   # str
    # WHY: JSON has no date type -- APIs ship ISO 8601 strings; parsing is your job.

    server.shutdown()
    print("done")


if __name__ == "__main__":
    main()
