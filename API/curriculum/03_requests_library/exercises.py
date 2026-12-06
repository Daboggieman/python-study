# API Exercise 03: requests — the Client Library
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: if requests is not installed, this prints the install
# line and exits cleanly. Live examples hit jsonplaceholder.typicode.com
# (a free fake API -- real HTTP, no key needed).

import sys

BASE = "https://jsonplaceholder.typicode.com"


def requests_available():
    try:
        import requests  # noqa: F401
        return True
    except ImportError:
        return False


if not requests_available():
    print("requests is not installed.")
    print("  pip install requests")
    print("Then run this script again. (lecture.md Part 0)")
    sys.exit(0)

import requests  # noqa: E402


# TODO: Exercise 1  [lecture Part 1]
# The five verbs against BASE: GET /posts/1, POST /posts (json=),
# PUT /posts/1, PATCH /posts/1, DELETE /posts/1. Print each
# status_code. Always pass timeout=10.
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2]
# params= vs hand-built: fetch BASE/posts?userId=1&_limit=3 with a
# params dict, print r.url and len(r.json()). Then the same with an
# f-string-built query string -- same result HERE, but (comment) what
# breaks when a param contains '&' or spaces?
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 4]
# The three failure classes, deliberately:
#   a) HTTPError: GET BASE/posts/999999, print r.status_code, then
#      r.raise_for_status() inside try/except
#   b) ConnectionError: GET http://127.0.0.1:1/nothing (timeout=3)
#   c) Timeout: GET BASE/posts/1 with timeout=0.0001
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 2.1]
# json= vs data=: POST to BASE/comments with data={"a": 1} and print
# the status the fake API answers (the server expected JSON fields).
# Then the same body with json= -- print both status codes.
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 3]
# r.elapsed: time two calls to BASE/posts/1 and print r.elapsed --
# which was faster, and why is a single timing never the whole story?
#
# YOUR CODE:


if __name__ == "__main__":
    # --- Exercise 1 checks [Part 1] ---
    r = requests.get(f"{BASE}/posts/1", timeout=10)
    print("GET ->", r.status_code, type(r.json()).__name__)   # 200 dict
    r = requests.post(f"{BASE}/posts", json={"title": "hi", "userId": 1}, timeout=10)
    print("POST ->", r.status_code, r.json().get("id", 0) >= 101)   # 201 True
    r = requests.patch(f"{BASE}/posts/1", json={"title": "x"}, timeout=10)
    print("PATCH ->", r.status_code)                          # 200
    r = requests.delete(f"{BASE}/posts/1", timeout=10)
    print("DELETE ->", r.status_code)                         # 200 (fake API: 200, real ones: 204)

    # --- Exercise 3 checks [Part 4] ---
    r = requests.get(f"{BASE}/posts/999999", timeout=10)
    print("404 ->", r.status_code, r.ok)                      # 404 False
    try:
        r.raise_for_status()
    except requests.exceptions.HTTPError as e:
        print("raised ->", str(e)[:30])                       # 404 Client Error...
    try:
        requests.get("http://127.0.0.1:1/nothing", timeout=3)
    except requests.exceptions.ConnectionError:
        print("ConnectionError -> no server there")
    try:
        requests.get(f"{BASE}/posts/1", timeout=0.0001)
    except requests.exceptions.Timeout:
        print("Timeout -> too slow")

    # --- Exercise 4 checks [Part 2.1] ---
    r = requests.post(f"{BASE}/comments", data={"a": 1}, timeout=10)
    print("data= ->", r.status_code)                          # 201 (fake accepts anything -- real: 422)
    r = requests.post(f"{BASE}/comments", json={"a": 1}, timeout=10)
    print("json= ->", r.status_code)                          # 201
