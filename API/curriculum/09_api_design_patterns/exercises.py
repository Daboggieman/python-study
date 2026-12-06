# API Exercise 09: API Design Patterns
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import base64
import hashlib
import json
import uuid


# TODO: Exercise 1  [lecture Part 1]
# Cursor functions: make_cursor(last_id) and read_cursor(cursor) --
# roundtrip must work; a garbage cursor must return None (never crash).
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2]
# The whitelist: SORTABLE = {"created": "created_at", "views": "views"};
# sort_clause(param) returns the column, defaults to "created_at" when
# param is None, and RAISES ValueError for anything unknown.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3]
# The RFC 9457 envelope: problem(status, title, detail) -> dict with the
# four standard fields. Assert the shape of one 404 you'd ship.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 4]
# The idempotency store: create_with_idempotency(key, payload) --
# first call creates and remembers; same key again replays the SAME
# response; different payload with the same key -> your choice, but
# DECIDE it in code (replay is the safe default; real APIs 422).
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 5]
# ETags: etag_of(payload) (sha256 of the sorted-keys JSON, 16 chars).
# Same body twice -> same tag; changed body -> different tag.
#
# YOUR CODE:


if __name__ == "__main__":
    try:
        # --- Exercise 1 checks [Part 1] ---
        c = make_cursor(1234)
        print("cursor ->", c, "->", read_cursor(c))      # expect: eyJpZCI6... -> 1234
        print("garbage ->", read_cursor("garbage"))      # expect: None
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")

    try:
        # --- Exercise 2 checks [Part 2] ---
        print("sort default ->", sort_clause(None))              # expect: created_at
        print("sort views ->", sort_clause("views"))             # expect: views
        try:
            sort_clause("password_hash; --")
            print("NOT refused?!")
        except ValueError as e:
            print("refused ->", e)
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")

    try:
        # --- Exercise 4 checks [Part 4] ---
        k = str(uuid.uuid4())
        a = create_with_idempotency(k, {"title": "order"})
        b = create_with_idempotency(k, {"title": "order"})
        print("idempotent retry ->", a == b)                     # expect: True (same response replayed)
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")

    try:
        # --- Exercise 5 checks [Part 5] ---
        body = {"id": 1, "title": "hello"}
        t1, t2 = etag_of(body), etag_of(body)
        print("etag stable ->", t1 == t2, "| changed ->", etag_of(body | {"title": "new"}) != t1)
        # expect: True True
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")
