# API 05: Building APIs — the Bare Server

**Prerequisite:** lessons 01–02 (the request/response shape; status codes).
**By the end you will be able to:** build a working JSON API with the standard library alone — routing, body parsing, status discipline, and an error envelope — and know exactly which parts Flask/FastAPI (lessons 06–07) will automate for you, because you've done them by hand once.

> **How to read this lesson.** Every code block is runnable, stdlib only. This is the hardest lesson to read and the easiest to appreciate later — every framework feature lands on scaffolding you built here.

---

## Part 0 — The Three Jobs, Now For Real

Lesson 01 named the server's three jobs: **route, parse, respond**. `http.server` does none of them for you — which is the point. One lesson of doing it by hand and the frameworks become a speed-up rather than a mystery. The API we build: a **notes store** — `GET /notes` (list), `GET /notes/<id>`, `POST /notes` (create), `DELETE /notes/<id>` — over an in-memory dict, speaking JSON with a consistent error envelope.

---

## Part 1 — Routing: Match (Method, Path)

The router is a decision, not magic:

```python
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

NOTES = {}                      # the "database": {id: note-dict}

class NotesAPI(BaseHTTPRequestHandler):
    def _send(self, code, payload=None):
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        if self.path == "/notes":                 # exact route: the collection
            self._send(200, list(NOTES.values()))
        elif self.path.startswith("/notes/"):     # prefix route: one item
            note_id = int(self.path.split("/")[-1])
            if note_id in NOTES:
                self._send(200, NOTES[note_id])
            else:
                self._send(404, {"error": f"note {note_id} not found"})
        else:
            self._send(404, {"error": "no such route"})
```

Read the routing rules — they're the whole idea: **exact match for collections** (`/notes`), **prefix match + parse for items** (`/notes/<id>`), **fall through to 404** for everything else. The `_send` helper is the response discipline (lesson 01's three slots) in one place: every answer sets Content-Type, Content-Length, and a JSON body — *including errors*. That consistency is the **error envelope** (Part 3).

> **Predict:** `GET /notes/abc` — what does `int("abc")` do to this server? *(Answer at the end of Part 2 — it's the 400 you're about to learn to send on purpose.)*

---

## Part 2 — Parsing: Bodies and Query Strings

A POST arrives with a body — but `http.server` hands you a **file-like stream and a length**, not a parsed dict:

```python
    # inside NotesAPI -- POST /notes
    def do_POST(self):
        if self.path != "/notes":
            self._send(404, {"error": "no such route"})
            return
        length = int(self.headers.get("Content-Length", 0))   # the body's size, from the header
        raw = self.rfile.read(length)                          # read EXACTLY that many bytes
        try:
            data = json.loads(raw)                             # may raise: bad JSON
            title = data["title"]                              # may raise: missing field...
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            # TypeError too: `{"title": "x"}` parsed fine, but the body was a
            # JSON *string* ("not json"), and `"not json"["title"]` is a TypeError
            self._send(400, {"error": f"bad request: {e}"})    # the client's fault -- 4xx
            return
        note_id = max(NOTES, default=0) + 1
        NOTES[note_id] = {"id": note_id, "title": title}
        self._send(201, NOTES[note_id])                        # created
```

Three parse-time rules, each now a line of code:

1. **Read `Content-Length` bytes, exactly** — the body is a stream; reading blind blocks or truncates.
2. **Every parse failure is a `400`, with the reason in the envelope** — the client's fault family (lesson 02's blame line), and the error message says *what* was bad. Catch **three** exceptions, not two: `json.JSONDecodeError` (not JSON at all), `KeyError` (JSON but missing the field), and **`TypeError`** (JSON but the wrong shape — a body of `"not json"` *is* valid JSON, a string, and `"not json"["title"]` is a TypeError, not a KeyError). Miss the third and a wrong-shaped body crashes the handler into a `500`.
3. **Query strings parse from `self.path`** — `urlparse(self.path).query` → `parse_qs` (lesson 02's tools, server-side: `parse_qs(parse_qs(...))` — no; exactly lesson 02: `parse_qs(urlparse(self.path).query)`).

And the Part 1 Predict answered: `int("abc")` raises `ValueError` — which escapes the handler and becomes an ugly `500` (the client's typo becomes *your* crash). The fix belongs where the parse happens:

```python
        try:
            note_id = int(self.path.split("/")[-1])
        except ValueError:
            self._send(400, {"error": "note id must be an integer"})
            return
```

**4xx with a reason, or 500 by accident** — that choice is yours every time a client sends something you didn't expect.

---

## Part 3 — Status Discipline + the Error Envelope

The full status table for this API — every route *chooses*:

| Situation | Code | Body |
|---|---|---|
| list ok | `200` | the list |
| one item found | `200` | the item |
| created | `201` | the created item (with its id) |
| deleted | `204` | **empty** |
| unknown route / unknown id | `404` | `{"error": "..."}` |
| bad JSON / missing field / bad id | `400` | `{"error": "..."}` |

Two disciplines in that table worth naming:

- **The error envelope:** every error is `{"error": "<human sentence>"}` — one shape, so the client's error handling is `if not r.ok: print(r.json()["error"])` and never a guess. Lesson 09 formalizes this; here it's just consistency.
- **`204` means nothing to read:** the DELETE answers with empty body — a client that tries `r.json()` on it gets `JSONDecodeError`. (Lesson 06's Flask makes this `return "", 204`; the emptiness is the point.)

---

## Part 4 — DELETE: The Idempotent Verb

```python
    def do_DELETE(self):                       # inside NotesAPI
        if self.path.startswith("/notes/"):
            try:
                note_id = int(self.path.split("/")[-1])
            except ValueError:
                self._send(400, {"error": "note id must be an integer"})
                return
            if NOTES.pop(note_id, None) is not None:
                self._send(204)                # removed -- and NOTHING to say back
            else:
                self._send(204)                # also 204: same state either way (lesson 02)
        else:
            self._send(404, {"error": "no such route"})
```

`NOTES.pop(id, None)` + `204` either way: deleting a missing note leaves the same state as deleting an existing one — **the idempotency property, server-side** (lesson 02's table, now honored in code). Whether the second delete says `204` or `404` is API style; that the *state* doesn't change is the contract that makes client retries safe.

---

## Part 5 — Predict, Then Run

1. `POST /notes` with body `{"title": "hello"}` — what status, what body?
2. `POST /notes` with body `not json` — what status, and which line sent it?
3. `POST /notes` with body `{"wrong_field": 1}` — status, and which except branch?
4. `GET /notes/5` when only note 1 exists — status and envelope?
5. `DELETE /notes/1` twice — two codes, one state. Which codes?

<details>
<summary>Answers (run the solution.py to confirm)</summary>

1. `201` with `{"id": 1, "title": "hello"}` — created, and the body carries the server-assigned id (the client needs it to touch this note again).
2. `400` — the body `"not json"` is valid JSON (a *string*), so `json.loads` succeeds and `"not json"["title"]` raises `TypeError` — caught by the third exception in the tuple; the envelope says `bad request: string indices must be integers...`. The client's fault, loudly — and not a crash.
3. `400` — `KeyError('title')` hit the same handler. Both parse failures land in one place; that's why they were caught together.
4. `404` with `{"error": "note 5 not found"}` — the envelope, not a bare code. A client can show the user *why*.
5. `204` then `204` (this lesson's choice), state unchanged — idempotent. Some APIs answer `404` on the second; both are defensible, the state is what's contracted.

</details>

---

## Part 6 — Cheat Sheet Summary

```python
class NotesAPI(BaseHTTPRequestHandler):
    def _send(self, code, payload=None):          # the response discipline, once
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body: self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)             # read EXACTLY Content-Length bytes
        try:
            data = json.loads(raw); title = data["title"]
        except (json.JSONDecodeError, KeyError) as e:
            self._send(400, {"error": f"bad request: {e}"}); return
        self._send(201, {...})                    # created
# routing: exact match for collections, prefix + parse for items, 404 the rest
# statuses: 200 read | 201 created | 204 deleted (EMPTY body) | 400 parse | 404 unknown
# the error envelope: {"error": "<sentence>"} -- one shape, everywhere
```

| Idea | One-line version |
|---|---|
| **Route** | match (method, path): exact for collections, prefix+parse for items |
| **Parse** | Content-Length → read → json.loads → field checks; every failure is a 400 with a reason |
| **Respond** | one `_send` helper: status + Content-Type + length + body |
| Error envelope | `{"error": "..."}` always — the client's error path is one shape |
| `204` | success with an EMPTY body — don't `.json()` it |
| Idempotent DELETE | missing-or-not, same state — retries are safe |
| 4xx with a reason | beats 500 by accident, every time |

---

## Self-Check

- [ ] The three jobs — route, parse, respond — and what each consumes and produces.
- [ ] Why read exactly `Content-Length` bytes from `rfile`?
- [ ] What's the difference between the 400 and 404 here — one sentence each, with an example.
- [ ] Why does DELETE answer 204, and what happens if a client calls `.json()` on it anyway?
- [ ] What is the error envelope, and what does it buy the client?

---

## 📚 Resources

- **Docs:** [http.server — BaseHTTPRequestHandler](https://docs.python.org/3/library/http.server.html#http.server.BaseHTTPRequestHandler) — every hook this lesson used
- **Docs:** [`urllib.parse`](https://docs.python.org/3/library/urllib.parse.html) — query strings, server-side
- **MDN:** [HTTP status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status) — Part 3's table, complete
- **Article:** [MDN — Designing APIs](https://developer.mozilla.org/en-US/docs/Web/API) — the bridge to lesson 09

---

## 🧠 Try It Yourself

Open `exercises.py` — the NotesAPI is started; your TODOs are the routes:

1. Finish `do_GET` (list + one-item + 404) and run the checks (Part 1).
2. Finish `do_POST` with the full parse discipline (Part 2).
3. Finish `do_DELETE` with the idempotent 204 (Part 4).
4. Add the bad-id 400: `GET /notes/abc` must answer `400`, not crash to `500` (Part 2's fix).
5. Send all five Part-5 predictions against your server and match the answers.
