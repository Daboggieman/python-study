# API 10: Robust Clients — Timeouts, Retries, Sessions

**Prerequisite:** lessons 03–04 (`requests` fluency); lesson 02 (idempotency — it decides what you may retry).
**By the end you will be able to:** never hang, retry the *right* failures with exponential backoff (and honor `Retry-After`), and reuse connections with `Session` — the three habits that separate a client that works in the demo from one that survives production.

> **Setup:** lesson 03's `requests`. The flaky-server demos run against a local `http.server` you control — every code block is runnable offline.

---

## Part 0 — The Network Lies

In lesson 04 the network behaved. In production it doesn't: connections hang, servers return 500 for a second during deploys, rate limits close, and the request you sent *may have succeeded even though you never heard back*. Three laws cover almost all of it:

1. **Never wait forever** (`timeout=`, always).
2. **Retry what's safe to retry, with growing pauses** (idempotency decides what's safe — lesson 02's table).
3. **Reuse connections** (`requests.Session` — every call shares the pool).

Each law is one section. The demos use a deliberately flaky server you own:

```python
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class FlakyAPI(BaseHTTPRequestHandler):
    attempts = 0                                   # how many times /flaky has been hit

    def do_GET(self):
        FlakyAPI.attempts += 1
        if self.path == "/flaky" and FlakyAPI.attempts < 3:
            self.send_response(500)                # fails twice, then recovers
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/missing":
            self.send_response(404)                # a REAL 4xx -- the non-retry case
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = b'{"ok": true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
```

---

## Part 1 — The First Law: Never Wait Forever

Lesson 03 built the habit; here's the machinery behind it:

```python
# timeout is (connect, read) in seconds -- BOTH stages can hang:
requests.get(url, timeout=(3.05, 10))      # 3s to connect, 10s to read
requests.get(url, timeout=10)              # shorthand: both stages 10s
# requests.get(url)                         # 💥 no timeout -- a hung server hangs YOUR program
```

The two numbers name the two ways a call can hang: **connect** (the server is unreachable-slow — DNS, routing) and **read** (connected, but the answer never comes). One timeout value covers both; the tuple separates them. The rule stands: a hung upstream must not hang your program — timeout, then decide (retry, or fail loudly).

---

## Part 2 — The Second Law: Retry What's Safe, With Growing Pauses

Not every failure may be retried — **lesson 02's idempotency table decides**:

| Failure | Retry? | Why |
|---|---|---|
| timeout on a `GET`/`PUT`/`DELETE` | ✅ | idempotent: a retried call can't double-apply |
| timeout on a `POST` | ❌ without an idempotency key | the first attempt may have landed — a retry double-creates (lesson 09's pattern makes it safe) |
| `429` | ✅, after **`Retry-After`** | the server told you how long to wait |
| `5xx` | ✅, a few times | often transient (deploys, restarts) |
| `4xx` (other) | ❌ | your request is wrong — retrying sends the same wrong thing |

The backoff loop — the shape to memorize:

```python
import time
import requests

def get_with_retries(url, retries=3, base_delay=0.2):
    for attempt in range(retries + 1):
        try:
            r = requests.get(url, timeout=5)
            if r.status_code == 429:                    # rate limited:
                wait = int(r.headers.get("Retry-After", base_delay * 2 ** attempt))
                time.sleep(wait)                        # the server told us how long
                continue
            r.raise_for_status()                        # other 4xx/5xx -> HTTPError
            return r
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code < 500:
                raise                                   # 4xx: YOUR bug -- don't retry
            if attempt == retries:
                raise                                   # exhausted
        except requests.exceptions.Timeout:
            if attempt == retries:
                raise
        time.sleep(base_delay * 2 ** attempt)           # exponential backoff: 0.2, 0.4, 0.8...

# against the flaky server: fails twice (500), succeeds on the third attempt:
print(get_with_retries("http://127.0.0.1:8905/flaky").status_code)     # 200
```

Read the two pauses: **exponential backoff** (`base * 2^n` — 0.2, 0.4, 0.8...) gives a recovering server room to breathe; **`Retry-After`** replaces your guess with the server's number when it sends one. And the loop's most important line is a *non*-retry: a 4xx raises immediately — retrying your own bug is just faster failing.

### 2.1 The flaky server, proven

```python
# run the Part 0 server, then:
import requests
for path in ("/flaky", "/flaky"):
    r = get_with_retries(f"http://127.0.0.1:8905{path}")
    print(r.status_code)                        # 200 both times -- the loop ate the 500s
```

Two requests, four attempts total (each hit a 500 twice then a 200), your code none the wiser. That is the difference a retry loop makes: **transient failure below your business logic's notice.**

---

## Part 3 — The Third Law: `Session`

Every bare `requests.get` opens a fresh connection (TCP + TLS handshake — *expensive*, especially over HTTPS). A `Session` pools them:

```python
import requests

with requests.Session() as s:
    s.headers.update({"User-Agent": "python-study/1.0"})   # shared headers -- set once
    for page in range(3):
        r = s.get(f"https://jsonplaceholder.typicode.com/posts", params={"_page": page, "_limit": 5}, timeout=10)
        print(r.status_code, len(r.json()))                # 3 calls, pooled connections
```

Same four slots (lesson 02 — the Session changes none of them); it changes the *cost*: shared TCP/TLS handshakes, shared default headers, and one place to configure (the timeout can be set per-call — or `s.request` defaults via `HTTPAdapter`, the advanced corner). The habit: **any client making more than one call to the same host uses a Session.**

---

## Part 4 — Predict, Then Run

1. ```python
   # Part 2's loop against the flaky server:
   FlakyAPI.attempts = 0                     # reset the flakiness
   r = get_with_retries("http://127.0.0.1:8905/flaky", retries=3)
   print(r.status_code, FlakyAPI.attempts)
   ```
   *(The request succeeded on which attempt — and how many attempts did the server see?)*

2. ```python
   def delays(base=0.2, retries=4):
       return [round(base * 2 ** n, 2) for n in range(retries)]
   print(delays())
   ```
   *(The backoff schedule — what pauses, in order?)*

3. ```python
   # a 404 through the retry loop:
   FlakyAPI.attempts = 0
   try:
       get_with_retries("http://127.0.0.1:8905/missing", retries=2)
   except requests.exceptions.HTTPError as e:
       print("raised:", e.response.status_code)
   ```
   *(How many attempts did the server see — did the loop retry the 404?)*

4. ```python
   # the Session header:
   with requests.Session() as s:
       s.headers.update({"X-Tag": "lesson10"})
       r = s.get("http://127.0.0.1:8905/echo")     # a route that echoes X-Tag (Part 0's server, extended)
       print(r.json())
   ```
   *(The header set once — did it arrive on every call?)*

<details>
<summary>Answers (run against the lesson's flaky server)</summary>

1. `200 3` — the server saw three attempts (two 500s, then the 200); your caller saw one success. Transient failure, absorbed.
2. `[0.2, 0.4, 0.8, 1.6]` — exponential: each pause doubles. Cap it (a max delay) and add jitter in production so a thousand retrying clients don't stampede in sync.
3. `raised: 404` and the server saw **one** attempt — the loop raised immediately on the 4xx (the non-retry line): retrying your own bug is faster failing, not resilience. Compare #1's three attempts: the loop's whole intelligence is *which* failures it retries.
4. `{'x-tag': 'lesson10'}` — the Session's headers merged into every call. Set once, sent always.

</details>

---

## Part 5 — Cheat Sheet Summary

```python
import requests, time

def get_with_retries(url, retries=3, base_delay=0.2):
    for attempt in range(retries + 1):
        try:
            r = requests.get(url, timeout=(3.05, 10))
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", base_delay * 2 ** attempt)))
                continue
            r.raise_for_status()
            return r
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code < 500:
                raise                              # 4xx: your bug -- never retry
            if attempt == retries:
                raise
        except requests.exceptions.Timeout:
            if attempt == retries:
                raise
        time.sleep(base_delay * 2 ** attempt)      # exponential: 0.2, 0.4, 0.8...

with requests.Session() as s:                      # pooled connections + shared headers
    s.headers.update({"User-Agent": "my-app/1.0"})
    r = s.get(url, timeout=10)
```

| Law | The habit | The failure it prevents |
|---|---|---|
| **1. Timeout always** | `timeout=(3.05, 10)` — connect, read | a hung upstream hangs your program |
| **2. Retry safe failures** | idempotent verbs + 429/5xx, backoff + `Retry-After`; NEVER 4xx | transient blips become incidents; retrying your own bug |
| **3. Session** | one per host: pooled handshakes, shared headers | TLS handshake tax per call, config drift |

---

## Self-Check

- [ ] The two numbers in `timeout=(3.05, 10)` — which stage is which?
- [ ] Which failures do you retry, which never — and what decides?
- [ ] Why is retrying a 4xx never right?
- [ ] What does `Retry-After` replace in the backoff loop?
- [ ] What does a Session pool, and what does it share?

---

## 📚 Resources

- **Docs:** [requests — timeouts](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts) — Part 1's tuple
- **Article:** [Stripe — retries and idempotency](https://docs.stripe.com/api/idempotent_requests) — the production version of Part 2
- **Docs:** [MDN — Retry-After](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Retry-After) — the header's contract
- **Article:** [Google SRE — handling overloaded systems](https://sre.google/book/chapter-handling-overload/) — when retries help, when they kill

---

## 🧠 Try It Yourself

Open `exercises.py` — setup-aware; the flaky server is built, your retry loop is the TODO:

1. Write `get_with_retries` and defeat the flaky server (Part 2).
2. Prove the 4xx never retried: one attempt, loud raise (Part 4.3).
3. Honor a fake `Retry-After`: make the server send it and watch the loop wait (Part 2).
4. The Session: shared headers on three calls (Part 3).
5. Compute the backoff schedule; cap it; add jitter (Part 4.2).
