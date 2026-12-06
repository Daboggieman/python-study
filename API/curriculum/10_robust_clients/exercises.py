# API Exercise 10: Robust Clients
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: needs `pip install requests`. The flaky server is local
# (stdlib) -- everything runs offline.

import sys


def requests_available():
    try:
        import requests  # noqa: F401
        return True
    except ImportError:
        return False


if not requests_available():
    print("requests is not installed.")
    print("  pip install requests")
    sys.exit(0)

import requests  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from http.server import BaseHTTPRequestHandler, HTTPServer  # noqa: E402


class FlakyAPI(BaseHTTPRequestHandler):
    attempts = 0
    seen_headers = []                              # what the client sent (for Exercise 4)

    def do_GET(self):
        FlakyAPI.attempts += 1
        FlakyAPI.seen_headers.append(dict(self.headers))
        if self.path == "/flaky" and FlakyAPI.attempts < 3:
            self.send_response(500)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/retry-after":
            self.send_response(429)
            self.send_header("Retry-After", "1")   # the server's number
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/missing":
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/echo":
            body = (b'{"x-tag": "' + dict(self.headers).get("X-Tag", "").encode() + b'"}')
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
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


# TODO: Exercise 1  [lecture Part 2]
# get_with_retries(url, retries=3, base_delay=0.2):
#   - requests.get with timeout
#   - 429 -> sleep Retry-After (or backoff), continue
#   - raise_for_status; HTTPError on 4xx -> raise IMMEDIATELY (never retry)
#   - HTTPError on 5xx / Timeout -> retry with exponential backoff
#   - exhausted -> raise
#
# YOUR CODE:


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8905), FlakyAPI)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:8905"

    try:
        # --- Exercise 1 checks [Part 2] ---
        FlakyAPI.attempts = 0
        r = get_with_retries(f"{base}/flaky", retries=3)
        print("flaky beaten ->", r.status_code, "| server attempts:", FlakyAPI.attempts)
        # expect: 200 3  (two 500s absorbed)

        FlakyAPI.attempts = 0
        try:
            get_with_retries(f"{base}/missing", retries=2)
        except requests.exceptions.HTTPError as e:
            print("404 not retried ->", e.response.status_code, "| attempts:", FlakyAPI.attempts)
        # expect: 404 1  (raised immediately)

        FlakyAPI.attempts = 0
        t0 = time.perf_counter()
        try:
            get_with_retries(f"{base}/retry-after", retries=1, base_delay=0.1)
        except requests.exceptions.HTTPError:
            pass
        waited = time.perf_counter() - t0
        print("Retry-After honored ->", waited >= 1.0)     # expect: True (slept ~1s)
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")

    # --- Exercise 2: the Session [lecture Part 3] ---
    with requests.Session() as s:
        s.headers.update({"X-Tag": "lesson10"})
        for _ in range(2):
            r = s.get(f"{base}/echo", timeout=5)
            print("session header ->", r.json())           # {'x-tag': 'lesson10'} both times
    FlakyAPI.seen_headers.clear()
    server.shutdown()
