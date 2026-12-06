# 🔌 API Cheatsheet

A one-page reference for this module. Pairs with `API/curriculum/` (lessons) and `API/quest/` (practice).

---

## 1. The Contract

| Term | One line |
|---|---|
| **API** | a contract: call shaped like *this*, answered shaped like *that* |
| **Client / Server** | the asker / the answerer — roles, not machines |
| Request slots | **method** (verb) · **URL** (noun + params) · **headers** (metadata) · **body** (payload) |
| Response slots | **status** (verdict) · headers · body |
| Stateless | the server remembers nothing — every request carries its own proof |

## 2. Methods — Verbs With Promises

| Method | Promise | Safe? | Idempotent? |
|---|---|---|---|
| `GET` | read only | ✅ | ✅ |
| `POST` | create; each call may add | ❌ | ❌ |
| `PUT` | full replace; same call twice = same result | ❌ | ✅ |
| `PATCH` | partial change | ❌ | not guaranteed |
| `DELETE` | remove; twice = still gone | ❌ | ✅ |

- **Safe** = changes nothing → cacheable, prefetchable. **Idempotent** = N calls = 1 call's *effect* → retries are safe.
- Retrying a POST needs an **idempotency key** (client-generated, server-deduped, first response replayed).

## 3. Status Codes — The Blame Line

| Family | Means | The names you'll use weekly |
|---|---|---|
| `2xx` | worked | `200` OK · `201` Created · `204` No Content (empty body) |
| `3xx` | redirection | `301/302` moved · `304` Not Modified (ETag hit) |
| `4xx` | **client's fault** | `400` malformed · `401` who are you · `403` I know — no · `404` not found · `422` unprocessable (FastAPI's validation) · `429` slow down |
| `5xx` | **server broke** | `500` internal — `detail` stays generic, never a stack trace |

`401` = unauthenticated ("who are you?") · `403` = unauthorized ("I know exactly who you are — no").

## 4. `requests` — the Client

```python
import requests
r = requests.get(url, params={...}, headers={...}, timeout=(3.05, 10))
r = requests.post(url, json={...}, timeout=10)   # json= = serialize + Content-Type (data= = FORM!)
r.status_code / r.ok / r.headers / r.text / r.json() / r.url / r.elapsed
r.raise_for_status()                             # raise HTTPError on 4xx/5xx — failures loud
# failures: HTTPError (answered, badly) | ConnectionError (no answer) | Timeout (slow)
# NEVER omit timeout= — a hung upstream must not hang your program.
```

## 5. The Robust Client — Three Laws

```python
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
                raise                            # 4xx: your bug — NEVER retry
            if attempt == retries:
                raise
        except requests.exceptions.Timeout:
            if attempt == retries:
                raise
        time.sleep(base_delay * 2 ** attempt)    # exponential: 0.2, 0.4, 0.8...
# with requests.Session() as s: pooled connections + shared headers — one per host
```

Retry: idempotent verbs + 429/5xx only. Never 4xx.

## 6. Building — the Three Jobs

| Job | stdlib (`http.server`) | Flask | FastAPI |
|---|---|---|---|
| **Route** | if/elif on `self.path` | `@app.get("/x/<int:id>")` | `@app.get("/x/{id}")` + typed params |
| **Parse** | Content-Length → rfile → json.loads | `request.get_json()` / `request.args` | Pydantic models — validation by declaration |
| **Respond** | `_send(code, payload)` helper | `return dict, 201` | `return dict` + `status_code=` |

- Parse failures → **400** with a reason. Catch THREE: `JSONDecodeError`, `KeyError`, **`TypeError`** (a JSON *string* body: `"not json"["title"]`).
- The error envelope, one shape forever: RFC 9457 — `{"type", "status", "title", "detail"}`.
- FastAPI: `422` on validation failure, `response_model` filters leaks, `/docs` is generated.

## 7. Auth & Tokens

| Scheme | Header | Note |
|---|---|---|
| API key | `X-API-Key: ...` | hash at rest; compare with `hmac.compare_digest` (NEVER `==` — timing leak) |
| Basic | `Authorization: Basic base64(user:pass)` | encoding ≠ encryption — safe only under HTTPS |
| Bearer | `Authorization: Bearer <token>` | signed + expiring — the modern default |

```python
sig = hmac.new(SECRET, body, hashlib.sha256).hexdigest()     # sign
hmac.compare_digest(sig, expected)                            # verify (timing-safe)
# JWT = header.payload.signature (base64url); HS256 = this exact HMAC
# decode ≠ verify: reading is base64, trust is the signature check
# check every request: sub (who) · exp (expiry) · scope (what they may do)
```

## 8. Webhooks — the Reverse Direction

```python
def verify_webhook(payload, timestamp, presented_sig, tolerance=300):
    if abs(time.time() - int(timestamp)) > tolerance:
        return False                          # replay protection: valid-but-stale dies FIRST
    expected = hmac.new(SECRET, timestamp.encode() + b"." + payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, presented_sig)
```

- The timestamp is signed **together with** the payload — a swap breaks the signature.
- The receiver's law: **2xx fast, process later** (queue it) — or their retries multiply your events.
- Delivery is **at-least-once** — dedupe on event id; make processing idempotent.

## 9. Design Patterns — the Six

| Pattern | Shape | Trade |
|---|---|---|
| Offset pagination | `?page=3&size=20` | random access ✅ / shifts mid-walk |
| Cursor pagination | `?after=<opaque>` | stable at depth ✅ / no jumping |
| Whitelisted structure | `SORTABLE[param] -> column` | values = params, structure = whitelist |
| Error envelope | RFC 9457 | one shape forever |
| Idempotency key | replay the first response | POST retries safe |
| ETag / 304 | fingerprint + If-None-Match | no re-download when unchanged |

## 10. The Five Habits This Module Teaches

1. **`timeout=` always** — on every call, forever.
2. **Status first, then body** — and `raise_for_status()` to make failures loud.
3. **Values are parameters; structure is whitelisted** — on BOTH sides of the wire.
4. **One error envelope, written once** (`errorhandler` / Pydantic) — and 500s stay generic.
5. **2xx fast, process later** — every slow job goes on a queue.
