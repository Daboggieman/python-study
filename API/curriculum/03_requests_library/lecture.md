# API 03: `requests` — the Client Library

**Prerequisite:** lessons 01–02 (the four slots; the wire is text).
**By the end you will be able to:** send every verb with one call shape, pass params/headers/JSON bodies without hand-building anything, read a `Response` object fluently, and distinguish the three failure classes (HTTP error / connection error / timeout) — with the one `pip install` this lesson asks for.

> **Setup first:** `pip install requests`. It's the only install in this lesson, and it's the single most-downloaded Python package not in the stdlib — everything below assumes it.

---

## Part 0 — urllib Worked. Why a Library?

Lesson 01–02's `urllib` is honest, complete, and *loud*: request objects, handler objects, try/excepts around every call, manual encoding. `requests` keeps everything you learned (the four slots don't change) and collapses the ceremony:

```python
# the whole of lesson 01's client, in requests:
import requests
resp = requests.get("https://api.github.com/zen",
                    headers={"User-Agent": "python-study/1.0"},
                    timeout=10)
print(resp.status_code, resp.text[:30])
```

One call, keyword arguments with obvious names, real exceptions when things fail. **What does NOT change:** the method/URL/headers/body model from lesson 02 — `requests` is the same wire, tidier handwriting. That is the mental model to carry: **you already know HTTP; you're learning a friendlier pen.**

---

## Part 1 — The Four Verbs, One Call Shape

```python
import requests

base = "https://jsonplaceholder.typicode.com"    # a free fake API — real HTTP, no key

r = requests.get(f"{base}/posts/1", timeout=10)              # read
r = requests.post(f"{base}/posts", json={"title": "hi"}, timeout=10)      # create
r = requests.put(f"{base}/posts/1", json={"title": "new"}, timeout=10)    # replace
r = requests.patch(f"{base}/posts/1", json={"title": "x"}, timeout=10)    # partial
r = requests.delete(f"{base}/posts/1", timeout=10)                        # remove
```

Five verbs, one pattern: `requests.<verb>(url, ...)` — and note `json=` (not `data=`): passing `json=` serializes your dict **and sets `Content-Type: application/json`** in one move. Hand-rolling that pair (Part 2.1) is the classic mistake.

Every example above passes `timeout=`. **Never omit it** — without a timeout, a hung server hangs your program forever (lesson 10 makes this the first law of robust clients; build the habit now).

---

## Part 2 — Params, Headers, Bodies

```python
import requests
base = "https://jsonplaceholder.typicode.com"

# params: the query string, built and encoded FOR you (lesson 02's urlencode, built in):
r = requests.get(f"{base}/posts", params={"userId": 1, "_limit": 3}, timeout=10)
print(r.url)                                  # .../posts?userId=1&_limit=3 -- already encoded
print(len(r.json()))                          # 3

# headers: dict, merged with requests' sensible defaults:
r = requests.get(f"{base}/posts/1", headers={"Accept": "application/json"}, timeout=10)

# bodies: json= sends a dict as JSON (POST/PUT/PATCH):
r = requests.post(f"{base}/posts",
                  json={"title": "from python", "body": "...", "userId": 1}, timeout=10)
print(r.status_code, r.json())                # 201 {'id': 101, 'title': 'from python', ...}
```

The `params=` dict is lesson 02's rule enforced by the library: values are encoded, never glued. The `json=` shortcut is the request-side mirror of `Accept` — declare what you're sending, and let the library do the serialization.

### 2.1 `json=` vs `data=` — the classic mistake

```python
requests.post(url, data={"a": 1})     # sends FORM-encoded:  a=1&...  Content-Type: x-www-form-urlencoded
requests.post(url, json={"a": 1})     # sends JSON body:     {"a": 1}  Content-Type: application/json
```

Pass a dict to `data=` and the server receives a *form*, not JSON — the receiving API answers `422`/`400` and you stare at a dict that "looks right". The fix is one letter: `json=`.

---

## Part 3 — The Response Object

```python
import requests
r = requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=10)

r.status_code        # 200 — the verdict (lesson 02's families)
r.ok                 # True when status < 400
r.headers            # dict-like: r.headers["Content-Type"]
r.text               # the body as str
r.json()             # the body parsed — raises if it isn't JSON
r.url                # the final URL (after redirects)
r.elapsed            # how long the call took
```

The reading rhythm for every call, from lesson 01: **status first, then body** —

```python
r = requests.get(url, timeout=10)
if r.ok:                       # or: r.status_code == 200
    data = r.json()
else:
    print("failed:", r.status_code, r.text[:100])
```

`r.json()` on a non-JSON body raises `requests.exceptions.JSONDecodeError` — lesson 02's Content-Type habit, now with a specific exception.

---

## Part 4 — The Three Failure Classes

Every client call can fail three different ways, and the *shape* of the failure tells you what to do:

```python
import requests

# 1. HTTP errors — the server ANSWERED, badly (4xx/5xx):
r = requests.get("https://jsonplaceholder.typicode.com/posts/999999", timeout=10)
print(r.status_code)                             # 404 — an answer, just a bad one
r.raise_for_status()                             # raises HTTPError ONLY on 4xx/5xx

# 2. Connection errors — no answer at all:
try:
    requests.get("http://127.0.0.1:1/nothing", timeout=3)
except requests.exceptions.ConnectionError as e:
    print("no server there")

# 3. Timeouts — an answer, but too slow (or never):
try:
    requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=0.0001)
except requests.exceptions.Timeout:
    print("too slow -- retry? (lesson 10)")
```

| Failure | What happened | Your move |
|---|---|---|
| `HTTPError` (via `raise_for_status()`) | the server answered 4xx/5xx | read the body — it usually says what's wrong; fix the request (4xx) or alert (5xx) |
| `ConnectionError` | couldn't reach the server | check URL/network; maybe retry later |
| `Timeout` | reached it; too slow | retry with backoff (lesson 10) — the timeout did its job |

`raise_for_status()` is the habit that makes failures loud instead of silent — without it, a 500's body quietly becomes your parsed "data" and the bug surfaces three functions later.

---

## Part 5 — Predict, Then Run

1. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=10)
   print(r.status_code, r.ok, type(r.json()).__name__)
   ```

2. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/posts/999999", timeout=10)
   print(r.ok)
   try:
       r.raise_for_status()
   except requests.exceptions.HTTPError as e:
       print("raised:", str(e)[:40])
   ```

3. ```python
   import requests
   r = requests.post("https://jsonplaceholder.typicode.com/posts",
                     json={"title": "x"}, timeout=10)
   print(r.status_code, r.json()["id"] > 100)
   ```

4. ```python
   import requests
   r = requests.get("https://jsonplaceholder.typicode.com/posts/1", params={"_limit": "2"}, timeout=10)
   print(r.url.endswith("_limit=2"), len(r.json()))
   ```

<details>
<summary>Answers (verify on your machine — these hit a live API)</summary>

1. `200 True dict` — status, verdict, and the parsed body (a dict, because this endpoint returns one object; list endpoints parse to lists).
2. `False`, then `raised: 404 Client Error: Not Found for url: ...` — the 404 is a normal Response (`r.ok` False) until you *ask* it to raise. Silent-by-default, loud-on-demand.
3. `201 True` — the fake API assigns ids from 101 up, so a fresh post's id exceeds 100. (Real APIs may differ — this is the fake's rule.)
4. `True 2` — the params dict landed in the URL, encoded, and the API obeyed the limit. `r.url` is the debugging window into what you actually sent.

</details>

---

## Part 6 — Cheat Sheet Summary

```python
import requests
r = requests.get(url, params={...}, headers={...}, timeout=10)
r = requests.post(url, json={...}, timeout=10)      # json= = serialize + Content-Type
r = requests.put(url, json={...}, timeout=10)
r = requests.patch(url, json={...}, timeout=10)
r = requests.delete(url, timeout=10)

r.status_code / r.ok        # the verdict; ok = < 400
r.json() / r.text           # parsed body / raw body
r.headers["Content-Type"]   # check BEFORE r.json()
r.raise_for_status()        # raise HTTPError on 4xx/5xx — make failures loud
# failures: HTTPError (bad answer) | ConnectionError (no answer) | Timeout (slow)
# NEVER omit timeout=.
```

| Idea | One-line version |
|---|---|
| `requests.<verb>(url, ...)` | the whole library in one line |
| `json=` vs `data=` | JSON body vs form body — dict to `data=` is the classic mistake |
| `params=` | lesson 02's urlencode, built in — values encoded, never glued |
| Reading rhythm | status first (`r.ok`), then body |
| `raise_for_status()` | failures loud at the call site, not three functions later |
| Three failure classes | answered-badly / no-answer / too-slow — different moves each |
| **`timeout=` always** | a hung server must not hang your program |

---

## Self-Check

- [ ] What does `json=` do that `data=` doesn't — and what does the server receive if you mix them up?
- [ ] The reading rhythm for every response — status first, then what?
- [ ] What does `raise_for_status()` raise on, and what does it NOT touch?
- [ ] Name the three failure classes and one right move for each.
- [ ] Why is `timeout=` non-negotiable?

---

## 📚 Resources

- **Docs:** [requests — quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) — the official tutorial; this lesson in the author's words
- **Docs:** [requests — advanced](https://requests.readthedocs.io/en/latest/user/advanced/) — sessions and timeouts (lesson 10)
- **Practice API:** [JSONPlaceholder](https://jsonplaceholder.typicode.com/) — the free fake API this lesson uses
- **YouTube:** [Corey Schafer — requests](https://www.youtube.com/watch?v=tb8gHvYlCFs) — the library tour

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder — setup-aware (it checks for the package and prints the install line if missing):

1. Install, then run the Part 1 five verbs against JSONPlaceholder.
2. `params=` vs a hand-built query string — print `r.url` and compare (Part 2).
3. Trigger all three failure classes deliberately (Part 4).
4. The `json=` vs `data=` mistake, observed: send a dict to `data=` against a JSON-expecting local server and read the 400 (Part 2.1).
5. Time a call with `r.elapsed` — and one with a too-small `timeout`, caught.
