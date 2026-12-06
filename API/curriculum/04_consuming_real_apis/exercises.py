# API Exercise 04: Consuming Real APIs
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: needs `pip install requests` and internet (hits
# jsonplaceholder.typicode.com -- free, no key).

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
    sys.exit(0)

import requests  # noqa: E402


# TODO: Exercise 1  [lecture Part 1]
# Nested JSON: GET /users/1 and print user["address"]["city"] and
# user["company"]["catchPhrase"].
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2]
# The normalizer: write normalize_user(raw) returning
#   {"id": ..., "name": ..., "email": ..., "lat": float, "phone": str}
# handling TWO quirks: lat arrives as a STRING; phone may be missing
# (use .get with a default). Fetch /users/1, run it, print the dict.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3.1]
# The pagination loop: walk /posts with _page/_limit=4 until an empty
# page; return the total count of posts collected. Print it.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 6.4]
# Prove the past-the-end page: GET /posts with _page=99 -- print the
# status AND the body.
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 4]
# Rate-limit headers: GET /posts/1 and print every header whose name
# contains "rate" (case-insensitive). Note (comment) what a real API
# would send here.
#
# YOUR CODE:


if __name__ == "__main__":
    # --- Exercise 1 checks [Part 1] ---
    r = requests.get(f"{BASE}/users/1", timeout=10)
    r.raise_for_status()
    user = r.json()
    print("city ->", user["address"]["city"])                      # expect: Gwenborough
    print("catchPhrase ->", user["company"]["catchPhrase"])

    # --- Exercise 4 checks [Part 6.4] ---
    r = requests.get(f"{BASE}/posts", params={"_page": 99, "_limit": 5}, timeout=10)
    print("past-the-end ->", r.status_code, r.json())              # expect: 200 []

    # --- Exercise 5 checks [Part 4] ---
    r = requests.get(f"{BASE}/posts/1", timeout=10)
    rate_headers = {k: v for k, v in r.headers.items() if "rate" in k.lower()}
    print("rate headers ->", rate_headers)
    # the fake DOES send them (lowercase names): x-ratelimit-limit / -remaining / -reset
