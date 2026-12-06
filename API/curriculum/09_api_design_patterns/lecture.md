# API 09: API Design Patterns — Contracts That Hold Up

**Prerequisite:** lessons 02–06 (you've built and consumed APIs; this lesson is about the choices that make them survive).
**By the end you will be able to:** choose a pagination scheme deliberately, design filtering through whitelists, ship errors in a standard envelope, make POSTs retry-safe with idempotency keys, version an API, and cache with ETags — the six patterns every serious API converges on, each with its trade named.

> **How to read this lesson.** Every demo is runnable (stdlib + lesson 03's `requests` where a client is needed).

---

## Part 0 — Why Patterns and Not Rules

An API's users are strangers — you cannot fix their bugs, they cannot read your source. So the contract has to carry its own explanations: how to get the next page, why a request failed, whether retrying is safe, what changed when you shipped v2. These six patterns are the industry's shared answers; inventing your own is how APIs die by confusing their only users.

---

## Part 1 — Pagination: Offset vs Cursor

Two ways to say "give me the next slice" — and the choice is a real fork:

| | Offset (`?page=3&size=20`) | Cursor (`?after=eyJpZCI6...`) |
|---|---|---|
| Implementation | trivial: `LIMIT size OFFSET (page-1)*size` | the API encodes "after this item" as an opaque token |
| Random access ("jump to page 40") | ✅ yes | ❌ no — you must walk |
| Data changes mid-walk | ❌ rows shift: items repeat or vanish | ✅ stable — anchored to an item, not a position |
| Database cost at depth | `OFFSET 400000` reads and discards 400k rows | seeks the index: same cost at page 4 and page 4,000 |

The rule: **random access → offset; anything that walks (feeds, exports, syncs) → cursor.** The cursor's opacity is a feature — the client never parses it (lesson 04's walker passed it back untouched), so the server can change what's inside (the DATABASE module's keyset pattern — lesson 03 there — is the SQL-side twin):

```python
import base64, json

def make_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"id": last_id}).encode()).rstrip(b"=").decode()

def read_cursor(cursor: str) -> int | None:
    try:
        return json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))["id"]
    except Exception:
        return None                        # garbage cursor -> None -> 400, not a crash

cursor = make_cursor(41)
print(cursor, "->", read_cursor(cursor))   # eyJpZCI6IDQxfQ -> 41
print(read_cursor("garbage"))              # None
```

---

## Part 2 — Filtering & Sorting: Whitelists, Always

User-controlled *values* travel as parameters; user-controlled *structure* (which column to sort by) comes from a **whitelist in your code** — the DATABASE module's §39 rule, restated because it's the one API security pattern with a body count:

```python
SORTABLE = {"created": "created_at", "views": "views"}     # param -> column

def sort_clause(param: str | None) -> str:
    column = SORTABLE.get(param or "created")
    if column is None:
        raise ValueError(f"cannot sort by {param!r}")       # 400 -- loudly, at the edge
    return column

print(sort_clause("views"))        # views
try:
    sort_clause("password_hash; --")
except ValueError as e:
    print("refused:", e)           # refused: cannot sort by 'password_hash; --'
```

The check is one dict lookup. The failure it prevents is a client (or attacker) sorting by a column that exists but shouldn't be addressable — and the refusal is a 400 with a reason, lesson 05's discipline.

---

## Part 3 — Errors: One Envelope, Standardized

The industry converged on **RFC 9457 "problem details"** — the error envelope with standard fields:

```python
def problem(status: int, title: str, detail: str) -> dict:
    return {"type": "about:blank", "status": status, "title": title, "detail": detail}

# 400 -> {"type": "about:blank", "status": 400, "title": "Bad Request",
#         "detail": "note id must be an integer"}
```

`type` (a URI for machine-readability), `status`, `title` (stable, human), `detail` (this specific failure). Lesson 05's `{"error": "..."}` was the same instinct; RFC 9457 is its standardized form. The rule that matters most: **the shape never varies** — a client writes one error path, ever. (And a 500's `detail` says "internal error" — never echo stack traces to strangers; lesson 08's trust rule.)

---

## Part 4 — Idempotency Keys: The Retry-Safe POST

Lesson 02's table: `POST` is the one non-idempotent verb — and retries after a *timeout* are exactly when you need one ("did my order land, or not?"). The pattern: the client generates a key, the server dedupes on it:

```python
import uuid

def new_idempotency_key() -> str:
    return str(uuid.uuid4())              # client-side, per logical operation

# the server's side, in one dict:
seen: dict[str, dict] = {}                # key -> the FIRST response it saw

def create_with_idempotency(key: str, payload: dict) -> dict:
    if key in seen:
        return seen[key]                  # retry: replay the first answer (201, not a duplicate)
    response = {"id": len(seen) + 1, **payload}
    seen[key] = response
    return response

key = new_idempotency_key()
print(create_with_idempotency(key, {"title": "order"})["id"])
print(create_with_idempotency(key, {"title": "order"})["id"])   # same key -> same answer
# 1
# 1
```

The client retries with the *same* key; the server replays the first response instead of creating twice. This is how payment APIs make "the network timed out — retry?" safe. The expiry question (keys live for how long?) is the server's documented choice — 24h is common.

---

## Part 5 — Versioning and Caching

**Versioning** — the contract will change; plan the change: **path versioning** (`/v1/users`, `/v2/users`) is the common spelling: both versions live side by side, v1 keeps its promises, v2 breaks them loudly in a new space. (Header versioning — `API-Version: 2` — is the terser alternative; pick one, document it, never silently change behavior under a URL.)

**ETag caching** — the read path's gift: the server stamps each response with a fingerprint; the client asks "still this?" instead of re-downloading:

```python
import hashlib, json

def etag_of(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]

body = {"id": 1, "title": "hello"}
tag = etag_of(body)
print(tag)
# client sends:  If-None-Match: <tag>
# server: same tag -> 304 Not Modified (no body); changed -> 200 + new tag
```

`304` is lesson 02's family-3xx at work: no body, no re-download, cache stays valid. The DATABASE/API pattern pair: ETag for reads, idempotency keys for writes — both make the network's failures survivable.

---

## Part 6 — Predict, Then Run

1. ```python
   # Part 1's functions:
   print(read_cursor(make_cursor(1234)))
   ```
2. ```python
   print(sort_clause(None))               # the default
   ```
3. ```python
   import json
   p = problem(404, "Not Found", "note 5 not found")
   print(sorted(p))
   ```
4. ```python
   # Part 4's store, a THIRD call with the same key:
   key = "fixed-key"
   create_with_idempotency(key, {"title": "a"})
   create_with_idempotency(key, {"title": "a"})
   print(create_with_idempotency(key, {"title": "DIFFERENT"})["title"])
   ```
   *(Same key, different payload — what does the server answer, and why is that the safe choice?)*
5. ```python
   print(etag_of({"a": 1}) == etag_of({"a": 1}))
   ```

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `1234` — the cursor round-trips: opaque to the client, structured inside.
2. `"created_at"` — the default sort, chosen by the whitelist (`param or "created"`), so clients that send nothing get a defined order.
3. `['detail', 'status', 'title', 'type']` — the RFC 9457 envelope's four fields, one shape every time.
4. `"a"` — the FIRST response is replayed even though the payload differs. That is the safe choice: a retry with a *changed* body is a client bug, and re-executing it could double-charge. (Real APIs answer `422 Unprocessable Entity` for key-reuse-with-different-payload — worth knowing the strictness exists.)
5. `True` — same content, same fingerprint (`sort_keys=True` makes it order-independent). Different content → different tag → the client's cached copy is stale → 200 with the new body.

</details>

---

## Part 7 — Cheat Sheet Summary

| Pattern | The shape | The trade |
|---|---|---|
| **Offset pagination** | `?page=3&size=20` | random access ✅ / shifts mid-walk, costly deep |
| **Cursor pagination** | `?after=<opaque>` | stable, cheap at depth ✅ / no jumping |
| **Filter whitelist** | `SORTABLE[param] -> column` | the structure-security line: values are params, structure is whitelisted |
| **Error envelope (RFC 9457)** | `{"type","status","title","detail"}` | one shape forever; 500s stay generic |
| **Idempotency key** | client-generated, server-deduped | retries safe on POST; reuse-with-different-payload = 422 |
| **Versioning** | `/v1/`, `/v2/` side by side | old promises kept; breaking changes live loudly |
| **ETag / 304** | fingerprint + `If-None-Match` | no re-download when unchanged |

---

## Self-Check

- [ ] Offset vs cursor — pick one for a "jump to page" UI, one for a sync job, and say why.
- [ ] What does the whitelist replace, and what family of attack does it close?
- [ ] The four RFC 9457 fields — and what must a 500's `detail` never contain?
- [ ] Walk the idempotency retry: timeout, retry with the same key — what does the server answer?
- [ ] Why version in the path rather than silently changing behavior?

---

## 📚 Resources

- **Article:** [RFC 9457 — Problem Details](https://www.rfc-editor.org/rfc/rfc9457) — Part 3's standard, short and readable
- **Article:** [Stripe — Idempotency keys](https://stripe.com/docs/idempotency-keys) — the pattern in production, by the API that perfected it
- **Docs:** [MDN — HTTP caching: ETag](https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching) — Part 5's ETag flow
- **Article:** [The GitHub REST API — versioning](https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api) — a real API's versioning story

---

## 🧠 Try It Yourself

Open `exercises.py`. It follows the parts above in order:

1. Build the cursor functions and round-trip ids through them (Part 1).
2. Build the sortable whitelist; refuse a malicious sort param with a 400-shaped message (Part 2).
3. Ship an RFC 9457 envelope from a function; assert its shape (Part 3).
4. Build the idempotency store; replay a retry; reuse the key with a different payload and decide your answer (Part 4).
5. Compute an ETag twice for the same body, once for a changed body (Part 5).
