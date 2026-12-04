# DATABASE 12: Capstone Projects — Everything, Together

**Prerequisite:** lessons 01–06 minimum; 09–11 for projects B and C.
**By the end you will have built:** a working blog CLI on SQLite (project A — fully runnable on your machine now), and two spec'd projects (B and C) that graduate to the engines from lessons 10–11.

> **How capstones work here.** Project A has a starter (`exercises.py`) and a working reference (`solution.py`) — build yours first, diff after. Projects B and C are specs with milestones and hints; their solutions are sketches, because you have to wire a real server to run them.

---

## Project A — Blog CLI (SQLite, runnable now)

A menu-driven command-line blog: users, posts, and every habit from lessons 01–06 in one program.

**The spec:**

- Schema: `users` (id, username UNIQUE, plan with CHECK) and `posts` (id, author_id FK, title, views, published) — lesson 04's constraints, all five.
- `PRAGMA foreign_keys = ON` **before the first statement** — lesson 04's trap, and it's load-bearing here: deleting a user cascades to their posts.
- Seed: two users, three posts (one draft).
- Menu loop: **1** add user, **2** add post, **3** list posts (title + author, JOIN), **4** read a post (by id, +1 views with a computed UPDATE), **5** delete a user (CASCADE demo), **6** stats (posts per user, GROUP BY), **q** quit.
- Every user-supplied value travels as a parameter (lesson 06) — including in the menu numbers.
- Multi-statement operations (add user + welcome post) run in one `with conn:` block (lesson 06).

**Milestones:**

1. Schema + seed, run once — then comment the seeding out (`IF NOT EXISTS` everywhere so re-runs are safe).
2. Read-only menu (list, stats) — lesson 05's joins in a loop.
3. Write operations with receipts (`rowcount` assertions, lesson 03).
4. The delete + CASCADE, demonstrated on a user with posts.
5. The whole thing survives: no crashes on bad input, no SQL injection-shaped bugs (test the view/read prompt with `1 OR 1=1` as *text* — it must be harmless).

**What it exercises:** lessons 02 (placeholders, row_factory), 03 (CRUD + receipts), 04 (constraints + FK + pragma), 05 (joins + groups), 06 (`with conn:`, parameters).

---

## Project B — Product Catalog (MongoDB)

A catalog CLI where **every product has a different shape** — the document model's win, from lesson 09/10.

**The spec:**

- Collection `products`; documents like `{"sku": "shirt-m", "kind": "shirt", "sizes": ["S","M"], "price": 25}` and `{"sku": "phone-128", "kind": "phone", "storage": 128, "price": 699}` — no schema negotiation, by design.
- Menu: add product (shape follows the kind), find by sku, find by any field, update price with `$set`, the aggregation report (average price per kind, `$group`), delete.
- A unique index on `sku` (lesson 10's Part 6) — and the duplicate attempt, caught as `DuplicateKeyError`.
- Seed five products across three kinds.

**Milestones:** connection + seed → the two find paths (by key, by field) → updates with the matched/modified receipt → the pipeline report → the unique index + duplicate refusal.

**Hints:** the projection `{"_id": 0}` for clean menus; `update_many({"kind": "shirt"}, {"$set": {"sale": True}})` for a bulk sale; the pipeline stages from lesson 10 Part 5 verbatim.

---

## Project C — The Cached Read Layer (SQLite + Redis)

The most production-shaped of the three: SQLite holds the truth, **Redis rides in front of it** — lesson 11's cache-aside over lesson 03's CRUD.

**The spec:**

- SQLite `users` table (lesson 04's constraints) — the database of record.
- `get_user_cached(user_id)`: Redis first (key `user:{id}`, `ex=60`), miss → SQL → write back (lesson 11 Part 4, verbatim).
- A demo loop proving the cache: two reads of the same user → one SQL query (time both or log both); update the user in SQL → the cache is **stale** for up to 60s → then `cache.delete(key)` after the update (cache invalidation — the hard part, stated here so it's not a surprise later).
- The rate-limit counter (lesson 11 Part 5) on the CLI loop: 5 commands per 10 seconds, then a polite refusal.

**Milestones:** both engines connected → the miss path → the hit path (prove one SQL query total for two reads) → invalidation after update → the rate limiter on the loop.

**Hints:** `decode_responses=True` (lesson 11's first fact); JSON-serialize the user dict for the Redis value; the stale-read demo is the *point* of the project — watch it happen, then fix it with the delete.

---

## How to Choose What to Build First

Build **A** — it runs on your machine now and exercises six lessons at once. Build **B** and **C** when their engines are installed (each lecture's Setup section has the commands; Docker is the fastest route and you have the DOCKER module).

| Project | Engine | Lessons exercised | Runnable now? |
|---|---|---|---|
| A — Blog CLI | SQLite | 02, 03, 04, 05, 06 | **yes** |
| B — Catalog | MongoDB | 09, 10 | needs MongoDB |
| C — Cached reads | SQLite + Redis | 03, 04, 09, 11 | needs Redis |

After the capstones, the natural next steps live in `RESOURCES/sql_cheatsheet.md`: §38's cookbook recipes (gaps & islands, sessionization), §39–43 (REST patterns, queues, multi-tenancy), and the 16 exercises in §55 with hidden answers.

---

## 📚 Resources

- **Real Python:** [Data Management with Python, SQLite, and SQLAlchemy](https://realpython.com/python-sqlite-sqlalchemy/) — the full-stack tour, capstone-adjacent
- **Docs:** [sqlite3](https://docs.python.org/3/library/sqlite3.html) · [pymongo](https://pymongo.readthedocs.io/en/stable/) · [redis-py](https://redis-py.readthedocs.io/en/stable/) — the three driver manuals
- **Book:** [SQLite Docs — Indexes](https://www.sqlite.org/queryplanner.html) — when your capstone gets slow

---

## 🧠 Try It Yourself

Open `exercises.py` — it is **project A's starter**: the menu loop, schema and seed are written; the six menu operations are TODOs mapped to lessons. `solution.py` is the complete working CLI. Build, run, compare.
