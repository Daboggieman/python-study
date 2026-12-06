# API Solution 04: Consuming Real APIs
# The reference implementation of exercises.py. Run: python3 solution.py
# (needs `pip install requests` and internet for the live fake API)

import requests

BASE = "https://jsonplaceholder.typicode.com"


def exercise_1_nested():
    r = requests.get(f"{BASE}/users/1", timeout=10)
    r.raise_for_status()
    user = r.json()
    return user["address"]["city"], user["company"]["catchPhrase"]


def exercise_2_normalizer():
    def normalize_user(raw: dict) -> dict:
        """jsonplaceholder's shape -> ours. One function owns their quirks."""
        return {
            "id": raw["id"],
            "name": raw["name"],
            "email": raw["email"].lower(),
            "lat": float(raw["address"]["geo"]["lat"]),   # quirk 1: their lat is a STRING
            "phone": raw.get("phone", ""),                # quirk 2: may be missing
        }

    r = requests.get(f"{BASE}/users/1", timeout=10)
    r.raise_for_status()
    return normalize_user(r.json())


def exercise_3_paged_walk():
    total, page = [], 1
    while True:
        r = requests.get(f"{BASE}/posts", params={"_page": page, "_limit": 4}, timeout=10)
        r.raise_for_status()
        batch = r.json()
        if not batch:                       # an empty page = done
            break
        total.extend(batch)
        page += 1
    return len(total)


def exercise_4_past_the_end():
    r = requests.get(f"{BASE}/posts", params={"_page": 99, "_limit": 5}, timeout=10)
    return r.status_code, r.json()


def exercise_5_rate_headers():
    r = requests.get(f"{BASE}/posts/1", timeout=10)
    return {k: v for k, v in r.headers.items() if "rate" in k.lower()}
    # the fake sends them (lowercase): x-ratelimit-limit / -remaining / -reset


if __name__ == "__main__":
    print("ex1:", exercise_1_nested())
    print("ex2:", exercise_2_normalizer())
    # expect: {'id': 1, 'name': 'Leanne Graham', 'email': 'sincere@april.biz',
    #          'lat': -37.3159, 'phone': '1-770-736-8031 x56442'}
    print("ex3:", exercise_3_paged_walk())            # expect: 100
    print("ex4:", exercise_4_past_the_end())          # expect: (200, [])
    print("ex5:", exercise_5_rate_headers())          # expect: {}
