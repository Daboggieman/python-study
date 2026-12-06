# API Solution 10: Robust Clients
# The reference implementation of exercises.py. Run: python3 solution.py
# (needs `pip install requests`; the flaky server is local stdlib)

import threading
import time
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer


class FlakyAPI(BaseHTTPRequestHandler):
    attempts = 0

    def do_GET(self):
        FlakyAPI.attempts += 1
        if self.path == "/flaky" and FlakyAPI.attempts < 3:
            self.send_response(500)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/retry-after":
            self.send_response(429)
            self.send_header("Retry-After", "1")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/missing":
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


# --- the retry loop [Part 2] ---
def get_with_retries(url, retries=3, base_delay=0.2):
    for attempt in range(retries + 1):
        try:
            r = requests.get(url, timeout=(3.05, 10))
            if r.status_code == 429:                          # rate limited:
                wait = r.headers.get("Retry-After")
                time.sleep(int(wait) if wait else base_delay * 2 ** attempt)
                continue
            r.raise_for_status()
            return r
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code < 500:
                raise                                          # 4xx: your bug -- never retry
            if attempt == retries:
                raise
        except requests.exceptions.Timeout:
            if attempt == retries:
                raise
        time.sleep(base_delay * 2 ** attempt)                  # exponential: 0.2, 0.4, 0.8...


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8905), FlakyAPI)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:8905"

    FlakyAPI.attempts = 0
    r = get_with_retries(f"{base}/flaky", retries=3)
    print("flaky beaten ->", r.status_code, "| server attempts:", FlakyAPI.attempts)
    # expect: 200 3

    FlakyAPI.attempts = 0
    try:
        get_with_retries(f"{base}/missing", retries=2)
    except requests.exceptions.HTTPError as e:
        print("404 not retried ->", e.response.status_code, "| attempts:", FlakyAPI.attempts)
    # expect: 404 1

    FlakyAPI.attempts = 0
    t0 = time.perf_counter()
    try:
        get_with_retries(f"{base}/retry-after", retries=1, base_delay=0.1)
    except requests.exceptions.HTTPError:
        pass
    print("Retry-After honored ->", time.perf_counter() - t0 >= 1.0)   # True

    with requests.Session() as s:                              # pooled + shared headers
        s.headers.update({"User-Agent": "solution-10/1.0"})
        for _ in range(2):
            print("session call ->", s.get(f"{base}/echo-ish", timeout=5).status_code)
    server.shutdown()
