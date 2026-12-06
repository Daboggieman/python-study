# API Solution 03: requests — the Client Library
# The reference implementation of exercises.py. Run: python3 solution.py
# (needs `pip install requests` and internet for the live fake API)

import requests

BASE = "https://jsonplaceholder.typicode.com"


def exercise_1_five_verbs():
    out = {}
    r = requests.get(f"{BASE}/posts/1", timeout=10)
    out["GET"] = (r.status_code, type(r.json()).__name__)
    r = requests.post(f"{BASE}/posts", json={"title": "hi", "userId": 1}, timeout=10)
    out["POST"] = (r.status_code, r.json()["id"] >= 101)
    r = requests.put(f"{BASE}/posts/1", json={"title": "new"}, timeout=10)
    out["PUT"] = r.status_code
    r = requests.patch(f"{BASE}/posts/1", json={"title": "x"}, timeout=10)
    out["PATCH"] = r.status_code
    r = requests.delete(f"{BASE}/posts/1", timeout=10)
    out["DELETE"] = r.status_code
    return out


def exercise_2_params_built_in():
    r = requests.get(f"{BASE}/posts", params={"userId": 1, "_limit": 3}, timeout=10)
    return r.url, len(r.json())


def exercise_3_failures():
    out = {}
    r = requests.get(f"{BASE}/posts/999999", timeout=10)
    out["http_error"] = (r.status_code, r.ok)
    try:
        r.raise_for_status()
    except requests.exceptions.HTTPError as e:
        out["raised"] = str(e)[:30]
    try:
        requests.get("http://127.0.0.1:1/nothing", timeout=3)
    except requests.exceptions.ConnectionError:
        out["connection"] = "no server there"
    try:
        requests.get(f"{BASE}/posts/1", timeout=0.0001)
    except requests.exceptions.Timeout:
        out["timeout"] = "too slow"
    return out


def exercise_4_json_vs_data():
    a = requests.post(f"{BASE}/comments", data={"a": 1}, timeout=10)    # form-encoded
    b = requests.post(f"{BASE}/comments", json={"a": 1}, timeout=10)    # JSON body
    return a.status_code, b.status_code
    # a real JSON-expecting API would 422/400 the data= version; the fake accepts both


def exercise_5_elapsed():
    t1 = requests.get(f"{BASE}/posts/1", timeout=10).elapsed.total_seconds()
    t2 = requests.get(f"{BASE}/posts/1", timeout=10).elapsed.total_seconds()
    return t1, t2, "a single timing includes network dice -- average over many, trust percentiles"


if __name__ == "__main__":
    print("ex1:", exercise_1_five_verbs())
    # expect: GET (200, dict) / POST (201, True) / PUT 200 / PATCH 200 / DELETE 200
    print("ex2:", exercise_2_params_built_in())
    # expect: ('https://jsonplaceholder.typicode.com/posts?userId=1&_limit=3', 3)
    print("ex3:", exercise_3_failures())
    print("ex4:", exercise_4_json_vs_data())       # expect: (201, 201) -- see the note inside
    print("ex5:", exercise_5_elapsed())
