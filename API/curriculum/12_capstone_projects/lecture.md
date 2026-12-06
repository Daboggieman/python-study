# API 12: Capstone Projects — Everything, Together

**Prerequisite:** lessons 01–06 minimum; 08–11 for projects B and C.
**By the end you will have built:** a complete JSON API *and* its client (project A — runnable now), a typed todo API (project B), and a webhook receiver with signature verification (project C) — the three artifacts that make the module's ideas yours.

> **How capstones work here.** Project A has a starter (`exercises.py`) and a working reference (`solution.py`). Projects B and C are spec'd with milestones; B is verifiable with FastAPI's TestClient, C with plain `python3`.

---

## Project A — The Notes API, End to End (stdlib, runnable now)

Lesson 05's notes server, grown up, plus the client that lives against it.

**The server spec:**

- Routes: `GET /notes`, `GET /notes/<id>`, `POST /notes`, `PUT /notes/<id>` (full replace), `DELETE /notes/<id>`.
- The error envelope everywhere: `{"error": "<sentence>"}` — 400 (parse failures, *including* JSON-that-isn't-an-object), 404 (unknown route/id), 405 (known path, wrong method).
- `204` on DELETE, empty body, idempotent.
- State in memory (a dict) — persistence is yours to add as a stretch goal (sqlite3, the DATABASE module's lesson 02).

**The client spec** (a second file, `client.py`):

- One `Session`-shaped wrapper: a `call(method, path, body=None)` function returning `(status, parsed_or_None)` — lesson 03's rhythm, stdlib edition.
- A scenario that **proves the contract**: create → read → update → list → delete → read-again-404 → delete-again-204 (idempotency observed), plus all three error paths.

**Milestones:** routes (lesson 05) → error envelope (lesson 09) → the client scenario → the full green run.

**What it exercises:** lessons 01, 02, 05, 09 — routing, the wire, status discipline, envelopes.

---

## Project B — The Todo API, Typed (FastAPI)

Lesson 07's patterns applied to a domain of your own.

**The spec:**

- Pydantic models: `TodoIn` (title: str, done: bool = False, priority: int = 1 with a `le=5` bound), `Todo` (adds id).
- Routes: `POST /todos` (201), `GET /todos` (with `?done=` filter and `?limit=` capped at 100), `GET /todos/<id>` (404), `PATCH /todos/<id>` (partial update — a `TodoPatch` model where every field is Optional), `DELETE /todos/<id>` (204).
- `response_model=Todo` on every write — extra fields can't leak.
- A test file (TestClient) proving: the happy path, the 422s (missing title, priority 9, bad id), the PATCH partiality (untouched fields survive), the 404, the 204.

**Milestones:** models → routes → the four 422 shapes → the PATCH partiality test → run the dev server, open `/docs`, click your own API.

**What it exercises:** lessons 06, 07, 09 — the framework, the contracts, the status discipline.

---

## Project C — The Payment Webhook Receiver (stdlib)

Lessons 08 + 11 fused into one artifact: a receiver you'd actually trust.

**The spec:**

- `POST /hooks/payment` with Stripe-style headers: `X-Signature: t=<ts>,v1=<hmac>`.
- Verify: freshness window (300s) + `compare_digest` on `HMAC(secret, ts + b"." + payload)` (lesson 11's function, verbatim).
- On valid: `200` **immediately**, payload onto a queue; worker marks orders paid in a dict, **deduped by event id** (at-least-once — lesson 11).
- On invalid: `400 {"error": "bad signature"}` — and a test suite that sends: a valid webhook, a tampered payload, a stale one, a forged signature (no secret), and a duplicate event id.

**Milestones:** the verify function → the fast-ack handler → the dedupe worker → the five-case attack suite, all refusing correctly.

**What it exercises:** lessons 02, 05, 08, 11 — the wire, the receiver, the signatures, the trust.

---

## How to Choose What to Build First

Build **A** — it runs on your machine now and pairs a server with its client, which is the module's whole arc in two files. Build **B** when FastAPI is installed (TestClient verifies everything without a port). Build **C** when you want the security story under your hands.

| Project | Tooling | Lessons exercised | Runnable now? |
|---|---|---|---|
| A — Notes API + client | stdlib | 01, 02, 05, 09 | **yes** |
| B — Todo API | FastAPI | 06, 07, 09 | needs `pip install "fastapi[standard]"` |
| C — Webhook receiver | stdlib | 08, 11 | **yes** |

After the capstones: `RESOURCES/sql_cheatsheet.md` §39–43 (the REST-to-SQL patterns — your APIs will grow databases) and lesson 10's retry laws, now pointed at your own deployments.

---

## 📚 Resources

- **Docs:** [http.server](https://docs.python.org/3/library/http.server.html) · [Flask](https://flask.palletsprojects.com/) · [FastAPI](https://fastapi.tiangolo.com/) — the three server manuals
- **Article:** [Stripe — webhooks best practices](https://docs.stripe.com/webhooks) — project C's reference implementation, in production words
- **Docs:** [OpenAPI specification](https://spec.openapis.org/oag/latest.html) — what `/docs` generated, formalized

---

## 🧠 Try It Yourself

Open `exercises.py` — it is **project A's starter**: the server class, the store and the `_send` helper are written; the five route methods are TODOs, and `client.py`'s scenario is sketched. `solution.py` is the complete pair. Build, run, compare.
