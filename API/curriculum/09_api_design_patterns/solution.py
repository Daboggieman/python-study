# API Solution 09: API Design Patterns
# The reference implementation of exercises.py. Run: python3 solution.py

import base64
import hashlib
import json
import uuid


# --- Exercise 1: cursors [Part 1] ---
def make_cursor(last_id: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"id": last_id}).encode()).rstrip(b"=").decode()


def read_cursor(cursor: str) -> int | None:
    try:
        return json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))["id"]
    except Exception:
        return None                       # garbage cursor -> None -> the caller answers 400


# --- Exercise 2: the whitelist [Part 2] ---
SORTABLE = {"created": "created_at", "views": "views"}


def sort_clause(param: str | None) -> str:
    column = SORTABLE.get(param or "created")
    if column is None:
        raise ValueError(f"cannot sort by {param!r}")
    return column


# --- Exercise 3: RFC 9457 [Part 3] ---
def problem(status: int, title: str, detail: str) -> dict:
    return {"type": "about:blank", "status": status, "title": title, "detail": detail}


# --- Exercise 4: idempotency [Part 4] ---
seen: dict[str, dict] = {}


def create_with_idempotency(key: str, payload: dict) -> dict:
    if key in seen:
        return seen[key]                  # retry: replay the FIRST response (safe default)
    response = {"id": len(seen) + 1, **payload}
    seen[key] = response
    return response


# --- Exercise 5: ETags [Part 5] ---
def etag_of(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]


if __name__ == "__main__":
    c = make_cursor(1234)
    print("cursor ->", c, "->", read_cursor(c))          # eyJpZCI6MTIzNH0 -> 1234
    print("garbage ->", read_cursor("garbage"))          # None

    print("sort default ->", sort_clause(None))          # created_at
    print("sort views ->", sort_clause("views"))         # views
    try:
        sort_clause("password_hash; --")
    except ValueError as e:
        print("refused ->", e)

    p = problem(404, "Not Found", "note 5 not found")
    print("envelope ->", sorted(p) == ["detail", "status", "title", "type"])

    k = str(uuid.uuid4())
    a = create_with_idempotency(k, {"title": "order"})
    b = create_with_idempotency(k, {"title": "order"})
    c2 = create_with_idempotency(k, {"title": "DIFFERENT"})   # key reuse, changed payload
    print("retry replayed ->", a == b, "| reuse answered ->", c2["title"])
    # expect: True 'order' -- the FIRST response is replayed (the safe choice)

    body = {"id": 1, "title": "hello"}
    t1, t2 = etag_of(body), etag_of(body)
    print("etag stable ->", t1 == t2, "| changed ->", etag_of(body | {"title": "new"}) != t1)
