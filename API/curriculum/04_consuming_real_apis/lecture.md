# API 04: Consuming Real APIs

**Prerequisite:** lesson 03 (`requests` fluency).
**By the end you will be able to:** read an unfamiliar API's docs and get data out of it, normalize what comes back into shapes you own, walk paginated endpoints until they're exhausted, respect rate limits, and keep API keys out of your code — the working loop of every integration you'll ever write.

> **Setup:** lesson 03's `pip install requests`, plus internet. Everything below hits [jsonplaceholder.typicode.com](https://jsonplaceholder.typicode.com) — a free fake API (real HTTP, no key), the safest place to learn this.

---

## Part 0 — The Working Loop

Every API integration is the same four steps, whatever the product:

1. **Read the docs** — what endpoints exist, what auth they want, what their limits are. (The docs are the contract from lesson 01 — reading them is the work.)
2. **Authenticate** — most real APIs want proof you're you: an API key, a token (lesson 08 covers the machinery).
3. **Read data** — GET the endpoint, check status, parse JSON.
4. **Normalize** — turn *their* shape into *your* shape, and stop depending on theirs.

Steps 1–3 are lesson 03 with a different URL. This lesson is mostly step 4, plus the two real-world complications docs underplay: **pagination** (the data is bigger than one response) and **rate limits** (the server will cut you off).

---

## Part 1 — Reading an API, Live

```python
import requests
BASE = "https://jsonplaceholder.typicode.com"

r = requests.get(f"{BASE}/users/1", timeout=10)
r.raise_for_status()
user = r.json()
print(user["name"], "|", user["email"], "|", user["address"]["geo"]["lat"])
```

```text
Leanne Graham | Sincere@april.biz | -37.3159
```

Every API's response is nested JSON — the same dict/list machinery from `CURRICULUM/21_json_module`, deeper. Notice the *shape questions* a careful client asks about any new field: is it a dict or a list? Can it be null/missing? Is this a string that means a date? The docs answer; your tests confirm (and Part 2 makes the answers explicit).

### 1.1 List endpoints and their metadata

```python
r = requests.get(f"{BASE}/posts", params={"_page": 1, "_limit": 5}, timeout=10)
print(r.status_code, len(r.json()))
print(dict(r.headers).get("X-Total-Count"))       # 100 -- the fake API tells you the total
```

List endpoints usually answer a **list** plus metadata in **headers** (here: `X-Total-Count`). The headers-vs-body split is API-specific — this is exactly what the docs page tells you, and why lesson 03's `r.headers` matters.

---

## Part 2 — Normalization: Their Shape Is Not Your Shape

The rookie move is using `resp.json()` directly through your program. The professional move is a **normalizer** — one function per API that translates into dicts *you* control:

```python
import requests
from datetime import date

def normalize_user(raw: dict) -> dict:
    """jsonplaceholder's user shape -> ours. One function owns all their quirks."""
    return {
        "id": raw["id"],
        "name": raw["name"],
        "email": raw["email"].lower(),
        "lat": float(raw["address"]["geo"]["lat"]),      # their lat is a STRING
        "city": raw["address"]["city"],
    }

r = requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=10)
r.raise_for_status()
mine = normalize_user(r.json())
print(mine)
# {'id': 1, 'name': 'Leanne Graham', 'email': 'sincere@april.biz', 'lat': -37.3159, 'city': 'Gwenborough'}
```

Why this pays, concretely:

1. **Their quirks die in one place.** The string-lat (yes, the fake ships `"lat": "-37.3159"`) is converted once, here. When the API changes its shape next year — and it will — you edit one function, not forty call sites.
2. **Missing fields get defaults.** `raw.get("phone", "")` decides "what if they don't send it" once, on purpose.
3. **Your types are yours.** Their `"lat"` string → your float. Their ISO date string → your `date`. Parsing here, not at every use site.

> **Predict:** what does `float(raw["address"]["geo"]["lat"])` do the day the API starts sending a real number? *(Answer at the end of this part.)*

It keeps working — `float(-37.3159)` is `-37.3159`. A normalizer converting generously (accept string *or* number) survives upstream type changes; code that assumed the type directly is what breaks in production on someone else's deploy day.

---

## Part 3 — Pagination: Walking Until Done

APIs cap list responses — you must walk pages. Two conventions, and you'll meet both:

### 3.1 Page numbers

```python
import requests
BASE = "https://jsonplaceholder.typicode.com"

def all_users_paged():
    users, page = [], 1
    while True:
        r = requests.get(f"{BASE}/users", params={"_page": page, "_limit": 3}, timeout=10)
        r.raise_for_status()
        batch = r.json()
        if not batch:                        # an empty page = done
            break
        users.extend(batch)
        page += 1
    return users

print(len(all_users_paged()))                # 10
```

### 3.2 Cursors (the modern default)

The API hands you a *cursor* (an opaque token) instead of a page number; you send it back to get the next slice. The DATABASE module's keyset pagination (lesson 03 there) is the SQL-side twin of this — same idea: **never ask "page 4,072" of a moving table; ask "after this one".**

```python
# the shape (varies per API -- the docs tell you the field names):
def walk_cursor_api(first_url):
    url, results = first_url, []
    while url:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        body = r.json()
        results.extend(body["items"])
        url = body.get("next_cursor_url")     # None when exhausted
    return results
```

The loop shape is identical in both: **fetch, extend, advance-or-stop.** The only API-specific part is what "advance" means — `page + 1` or the cursor field they named in their docs.

---

## Part 4 — Rate Limits: Reading the Room

APIs limit how fast you may call. The signal arrives in headers:

```python
import requests
r = requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=10)
h = dict(r.headers)
print({k: h[k] for k in h if "rate" in k.lower()})
# {'x-ratelimit-limit': '3600000', 'x-ratelimit-remaining': '3599544',
#  'x-ratelimit-reset': '1791949795'}   <- even the fake API sends them (names vary per API)
```

The header *names* vary by API — `X-RateLimit-Limit` / `X-RateLimit-Remaining` / `X-RateLimit-Reset` are the common spelling, but always read the docs. The polite client's rules: read the remaining count, slow down before you hit zero, and when you *do* get `429` — honor the `Retry-After` header (seconds to wait) rather than hammering. Retrying a `429` immediately is the fastest way to a banned key (lesson 10's backoff loop handles this properly).

---

## Part 5 — API Keys: Out of Your Code

Real APIs authenticate with keys. The rule is the DATABASE module's 12-factor echo (lesson 07 there, §52 of the SQL cheatsheet): **keys live in the environment, never in code, never in git.**

```python
import os
# code:
API_KEY = os.environ["WEATHER_API_KEY"]        # KeyError on startup if unset -- GOOD: loud, early
headers = {"Authorization": f"Bearer {API_KEY}"}

# never this:
# API_KEY = "sk-live-51abc..."                  # one git push and the key is the world's
```

A committed key is a compromised key — scrapers watch public repos for exactly these strings, and the ban (or the bill) arrives within hours. If a key ever leaks: revoke it, then rotate it (in that order).

---

## Part 6 — Predict, Then Run

1. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=10)
   print(type(r.json()["address"]).__name__, type(r.json()["address"]["geo"]).__name__)
   ```

2. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/users", timeout=10)
   print(type(r.json()).__name__, len(r.json()))
   ```

3. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=10)
   print(r.json().get("nope"), r.json().get("nope", "default"))
   ```

4. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/posts",
                    params={"_page": 99, "_limit": 5}, timeout=10)
   print(r.status_code, r.json())
   ```

<details>
<summary>Answers (verify live on your machine)</summary>

1. `dict dict` — nested JSON: a user *has* an address, which *has* geo. The normalizer flattens this (Part 2) so the rest of your program never knows.
2. `list 10` — this endpoint returns ALL users unpaginated; but never rely on "all" — a list endpoint that fits in one response today is one growth spurt from paginating (Part 3's loop is the shape that doesn't care).
3. `None default` — `.get` with a default: the client-side answer to "what if they don't send the field" (Part 2's fact 2). Direct `["nope"]` would raise `KeyError` — your crash, their missing field.
4. `200 []` — a page past the end is an **empty success**, not an error. "No more data" is not "something broke" — the pagination loop of Part 3.1 *depends* on this exact behavior.

</details>

---

## Part 7 — Cheat Sheet Summary

```python
import os, requests
API_KEY = os.environ["SOME_API_KEY"]                    # keys from env, never from code
r = requests.get(url, headers={"Authorization": f"Bearer {API_KEY}"},
                 params={...}, timeout=10)
r.raise_for_status()
raw = r.json()                                          # then NORMALIZE:
def normalize(raw):                                     # one function owns their quirks
    return {"id": raw["id"], "lat": float(raw["address"]["geo"]["lat"]),
            "phone": raw.get("phone", "")}

# pagination: fetch -> extend -> advance-or-stop
while True:
    r = requests.get(url, params={"_page": page, "_limit": n}, timeout=10)
    r.raise_for_status()
    if not (batch := r.json()):
        break
    out.extend(batch); page += 1

# rate limits: X-RateLimit-Remaining (slow before zero); on 429: honor Retry-After
```

| Idea | One-line version |
|---|---|
| The working loop | docs → authenticate → read → **normalize** |
| The normalizer | one function per API owns their quirks — edit one place when they change |
| `.get(field, default)` | the client-side answer to their missing fields |
| Pagination | fetch → extend → advance-or-stop; pages OR cursors, same loop |
| Empty page | `200 []` — "done", not "broken" |
| Rate limits | read the headers; on 429 honor `Retry-After` |
| **API keys** | environment, never code, never git — leaked = revoke then rotate |

---

## Self-Check

- [ ] The four steps of every integration — and which one is "the work"?
- [ ] Why does a normalizer convert their `"lat"` string even though today it works as a string?
- [ ] The pagination loop in one line of pseudocode — and what "advance" means for pages vs cursors?
- [ ] What does a page past the end return — and which part of your loop depends on that?
- [ ] What do you do when you receive 429? And what do you never do?
- [ ] Where do API keys live, and what are the two moves when one leaks?

---

## 📚 Resources

- **Practice API:** [JSONPlaceholder](https://jsonplaceholder.typicode.com/) — this lesson's fake API; its guide page is a model of good API docs
- **Docs:** [requests — quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) — params and headers
- **Article:** [Real Python — Working with APIs in Python](https://realpython.com/api-integration-in-python/)
- **Directory:** [public-apis](https://github.com/public-apis/public-apis) — hundreds of free APIs to practice on (pick one with a no-key tier)

---

## 🧠 Try It Yourself

Open `exercises.py` — setup-aware; needs `pip install requests` and internet:

1. Fetch and print a nested field from `/users/1` (Part 1).
2. Build `normalize_user` with two quirks handled — string lat, missing phone (Part 2).
3. Walk `/users` with the paged loop until the empty page (Part 3.1).
4. Prove the past-the-end page is `200 []` (Part 6.4).
5. Read the rate-limit headers of a real call — present or absent, know where they'd be (Part 4).
