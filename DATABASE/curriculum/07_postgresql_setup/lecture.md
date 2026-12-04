# DATABASE 07: PostgreSQL — Setup + `psycopg`

**Prerequisite:** lessons 01–06 (you know SQL; this lesson changes the engine under it).
**By the end you will have:** PostgreSQL installed and running, a database and a user of your own, `psycopg` (the modern Python driver) talking to it, and a clear map of everything that differs from SQLite.

> **This is a setup lesson.** It has install commands you run in a terminal, and code you run in Python. Nothing in it can be *pre-verified* for your machine — but each block states what success looks like, so you always know whether you're on track. Everything from lessons 01–06 that was marked portable works identically here.

---

## Part 0 — What Changes When the Database Becomes a Server

Until now the engine lived *inside* your Python process and the database was a file. PostgreSQL is a **server** — a separate program, usually on a separate machine, that many clients talk to at once. What you gain: true concurrent writers (lesson 06's SQLite corner cases dissolve), users and permissions (DCL), richer types, and a real replication/backup story. What you pay: installation, a running service, and network-shaped details (host, port, credentials).

The SQL you already know transfers essentially unchanged — `SELECT ... WHERE ... GROUP BY ... JOIN` is the same language. The differences are at the edges: setup, types, and a few dialect words. That is the design of this lesson: get the server running, then diff it against what you know.

---

## Part 1 — Install

**Ubuntu/Debian (apt):**

```bash
sudo apt update && sudo apt install postgresql
sudo systemctl status postgresql          # expect: active (running)
```

**Docker (the fastest clean install, and you know it from the DOCKER module):**

```bash
docker run --name pg -e POSTGRES_PASSWORD=secret -p 5432:5432 -d postgres:16
docker exec -it pg psql -U postgres -c "SELECT version();"
```

**macOS (Homebrew):**

```bash
brew install postgresql@16 && brew services start postgresql@16
```

Whichever route: the server listens on **port 5432** by default. `psql` is its command-line client — think of it as the database's own Python REPL.

### 1.1 Make yourself a database and a user

```bash
sudo -u postgres psql                     # log in as the superuser (Ubuntu apt route)
```

```sql
CREATE USER app_user WITH PASSWORD 'dev-password';   -- a user for YOUR app
CREATE DATABASE shop OWNER app_user;                 -- a database to work in
\q                                                    -- quit psql
```

Two words that don't exist in SQLite, because they couldn't: **`CREATE USER`** and **`GRANT`** (DCL from lesson 01's map — a server has *users*, an embedded file does not). A database name is a *namespace*: tables live inside one, and connecting always names one.

---

## Part 2 — `psycopg`: Connect From Python

```bash
pip install "psycopg[binary]"
```

```python
import psycopg

# the DSN — one string naming everything:
dsn = "postgresql://app_user:dev-password@localhost:5432/shop"
with psycopg.connect(dsn) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT version()")
        print(cur.fetchone()[0])
        # PostgreSQL 16.x (Ubuntu 24.04) on x86_64-pc-linux-gnu, ...
```

The DSN, part by part:

```text
postgresql://app_user:dev-password@localhost:5432/shop
└─scheme──┘└─user──┘└────password────┘└──host──┘└port┘└db┘
```

Two `with` blocks, each with a job: the **connection** block commits on success / rolls back on error (lesson 06's `with conn:`, now standard), the **cursor** block cleans up the statement handle. Data still travels as parameters — but note the style change:

```python
cur.execute("SELECT id FROM users WHERE username = %s", ("ana",))    # %s, not ?
cur.execute("SELECT id FROM users WHERE username = %(name)s", {"name": "ana"})  # named
```

`%s` (position) and `%(name)s` (label) — same rule as lesson 02, different symbol. The one-element tuple still needs its comma: `("ana",)`.

**The password gotcha** (this will bite you within a year): special characters in a password (`@ : /`) must be URL-encoded inside a DSN, or the parser eats them. Build the URL from parts instead — `sqlalchemy.engine.URL.create()` or `urllib.parse.quote_plus` — shown in `RESOURCES/sql_cheatsheet.md` §52.

---

## Part 3 — First Queries: The Same SQL, A Few New Words

```python
import psycopg

with psycopg.connect("postgresql://app_user:dev-password@localhost:5432/shop") as conn:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,   -- PG's auto key
                name TEXT NOT NULL,
                plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')),
                active BOOLEAN NOT NULL DEFAULT true                    -- a real boolean!
            )""")
        cur.execute("INSERT INTO users (name, plan) VALUES (%s, %s) RETURNING id",
                    ("ana", "pro"))
        new_id = cur.fetchone()[0]          # RETURNING — you know this from lesson 03
        conn.commit()                       # psycopg 3 does NOT autocommit by default
        cur.execute("SELECT id, name, active FROM users WHERE id = %s", (new_id,))
        print(cur.fetchone())               # (1, 'ana', True)
```

Line-by-line diff against lesson 03:

| SQLite (lesson 03) | PostgreSQL | Why |
|---|---|---|
| `INTEGER PRIMARY KEY` | `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY` | the SQL-standard spelling — lesson 03's "surrogate key", server edition |
| `0`/`1` booleans | `BOOLEAN`, `true`/`false` | a real boolean type |
| `RETURNING` (3.35+) | `RETURNING` | the same word — lesson 03's portable habit pays off |
| `conn.commit()` after default-mode writes | `conn.commit()` — **always** in psycopg 3 (no autocommit by default) | the driver's choice, not the server's |
| `?` placeholders | `%s` placeholders | driver convention |
| every connection sees its own file | **MVCC**: writers never block readers | the server difference that dissolves SQLite's one-writer rule |

`fetchone()`/`fetchall()`/iteration work exactly as lesson 02 taught. `INTEGRITYERROR` is spelled `psycopg.errors.UniqueViolation` (a subclass of `IntegrityError`) — the *message* is the same "duplicate key value violates unique constraint".

---

## Part 4 — The Type System: Where PG Is Richer

SQLite has five storage classes and bends types; PostgreSQL has dozens of exact ones. The ones you'll actually reach for:

| Need | SQLite | PostgreSQL |
|---|---|---|
| true/false | `INTEGER 0/1` | `BOOLEAN` |
| timestamps | `TEXT` + `datetime('now')` | `TIMESTAMPTZ` + `now()` — timezone-aware, arithmetic built in |
| unique identifiers | `INTEGER PRIMARY KEY` | `UUID` + `uuidv7()` (PG 18) / `gen_random_uuid()` |
| structured data | `TEXT` + JSON1 functions | `JSONB` — indexed, queryable: `data->>'name'` |
| lists of values | JSON in TEXT | `TEXT[]` arrays |
| case-insensitive match | `LIKE` (ASCII only) | `ILIKE` |
| auto ids | `INTEGER PRIMARY KEY` | `GENERATED ALWAYS AS IDENTITY` |

JSONB deserves a second look: SQLite's JSON1 (lesson 09 mentions it) stores JSON as text with functions; **JSONB is a real binary type with indexes** — `CREATE INDEX ON products USING gin(data)` makes "find products where data->>'color' = 'red'" an index seek. It is one of the quiet reasons PG became the default backend of the Python world: the document model is *available inside* the relational one when you need it.

---

## Part 5 — Configuration From the Environment

Never hard-code the DSN. The 12-factor rule: config lives in the environment.

```python
import os

DATABASE_URL = os.environ["DATABASE_URL"]        # set outside the code:
# export DATABASE_URL="postgresql://app_user:dev-password@localhost:5432/shop"

# For local development, a .env file + python-dotenv:
#   pip install python-dotenv
#   from dotenv import load_dotenv; load_dotenv()    # reads .env into the environment
```

Production additions, named now so they're not a surprise later: `?sslmode=require` in the DSN (encrypt the connection), connection pooling when an app has more than a handful of concurrent users (`psycopg_pool.ConnectionPool`), and rotating the password rather than pasting it. The full worked patterns live in `RESOURCES/sql_cheatsheet.md` §52.

---

## Part 6 — Predict, Then Run (with PG running)

1. ```python
   cur.execute("SELECT COUNT(*) FROM users")
   print(cur.fetchone()[0])
   ```
   *(Same shape as lesson 03 — what type comes back for a COUNT in psycopg?)*

2. ```python
   cur.execute("SELECT true, false")
   print(cur.fetchone())
   ```
   *(How does a PG BOOLEAN arrive in Python?)*

3. ```python
   cur.execute("SELECT %s", ("ana",))
   print(cur.fetchone())
   ```
   *(The placeholder rule, server edition — what arrives?)*

4. ```python
   cur.execute("SELECT now() = now()")
   ```
   *(Why might this not be exactly `True`? Hint: what does `now()` return — and how precisely?)*

<details>
<summary>Answers (verify on your machine once PG is up)</summary>

1. An `int` — psycopg 3 adapts PG integers to Python ints natively. (Older drivers sometimes returned strings for big numbers; psycopg 3 does not.)
2. `(True, False)` — real Python bools. This is one of the quiet quality-of-life upgrades from SQLite's 0/1.
3. `('ana',)` — a one-element tuple, same row-shape rule as lesson 02's `fetchone()`.
4. `now()` is the **transaction start time**, frozen for the whole transaction — so within one transaction it *is* `True`; in autocommit mode each statement is its own transaction and microsecond drift can make it `False`. Either way you learned something: PG timestamps are transaction-frozen, not wall-clock-per-statement.

</details>

---

## Part 7 — Cheat Sheet Summary

```bash
sudo apt install postgresql                 # or: docker run --name pg -e POSTGRES_PASSWORD=... postgres:16
sudo -u postgres psql                       # superuser shell
#   CREATE USER app_user WITH PASSWORD '...';
#   CREATE DATABASE shop OWNER app_user;
```

```python
import psycopg
with psycopg.connect("postgresql://user:pw@localhost:5432/shop") as conn:
    with conn.cursor() as cur:
        cur.execute("INSERT INTO users (name) VALUES (%s) RETURNING id", ("ana",))
        new_id = cur.fetchone()[0]
        conn.commit()                       # psycopg 3: no autocommit by default
        cur.execute("SELECT * FROM users WHERE id = %s", (new_id,))
        row = cur.fetchone()
```

| Idea | One-line version |
|---|---|
| Embedded → server | a service on port 5432; many clients; install + credentials |
| **psycopg 3** | the modern PG driver: `connect(dsn)`, `cursor()`, `execute(sql, params)` |
| DSN | `postgresql://user:password@host:5432/dbname` — encode special chars |
| `%s` / `%(name)s` | placeholders, PG style — same rule as `?`, different symbol |
| `GENERATED ALWAYS AS IDENTITY` | PG's auto key — the standard spelling of lesson 03's rowid idea |
| **MVCC** | writers never block readers — SQLite's one-writer rule, dissolved |
| `JSONB`, `UUID`, `TIMESTAMPTZ`, `BOOLEAN` | the four types you'll feel the lack of in SQLite |
| DCL exists here | `CREATE USER`, `GRANT`, `REVOKE` — server-only vocabulary |

---

## Self-Check

- [ ] Embedded vs client–server — one sentence each, and which gains/losses come with the move?
- [ ] What are the two DCL words that don't exist in SQLite?
- [ ] The DSN's six parts, in order? What happens to a password containing `@`?
- [ ] What does psycopg 3 do at the end of a `with conn:` block — and what must you NOT assume?
- [ ] Name four PG types SQLite lacks, and what each buys.
- [ ] What is MVCC, in one sentence?

---

## 📚 Resources

- **Docs:** [psycopg 3 — basic usage](https://www.psycopg.org/psycopg3/docs/basic/) — the official tutorial for Part 2–3
- **Docs:** [PostgreSQL Tutorial](https://www.postgresqltutorial.com/) — the server-side tour
- **Install:** [PostgreSQL — downloads](https://www.postgresql.org/download/) — every platform, official
- **YouTube:** [Amigoscode — PostgreSQL Course](https://www.youtube.com/watch?v=zw4s3Ey8jxk) — install + SQL on a real server
- **Article:** [Real Python — PostgreSQL with psycopg](https://realpython.com/psycopg3-postgresql-python/)

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It checks whether `psycopg` and the server are reachable, and walks you through the setup when they aren't:

1. Run the install commands from Part 1 (Ubuntu apt, or Docker).
2. Create the user + database from Part 1.1.
3. `pip install "psycopg[binary]"`, set `DATABASE_URL`, and run the Part 3 script.
4. Rebuild lesson 03's users/posts schema in PG and re-run two queries from lesson 05 against it — same SQL, new engine.
5. Deliberately insert a duplicate email and read the `UniqueViolation` message.
