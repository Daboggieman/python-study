# DATABASE 01: What Is a Database, Really?

**Prerequisite:** functions, loops, dictionaries, file reading/writing (`open()`, `json`).
**By the end you will be able to:** say precisely what a database is and what problem it solves that plain files cannot, read a table schema out loud, tell relational from non-relational databases and name the four NoSQL families, and create your first database with Python — no loose ends left for later lessons.

> **How to read this lesson.** Every code block is runnable — SQLite ships inside Python's standard library, so this entire lesson needs zero installs. When you see a **Predict** box, cover the output with your hand and guess before reading on. That guessing step is where the learning happens.

---

## Part 0 — The One Problem Databases Exist To Solve

Don't start with the definition. Start with the pain.

### 0.1 Your data dies with your program

You already know how to keep data in variables:

```python
users = [{"name": "ana", "plan": "pro"}, {"name": "bodhi", "plan": "free"}]
```

Run the program — it works. Close the program — **everything is gone**. Variables live in memory, and memory evaporates when the process ends. So you reach for files:

```python
import json
json.dump(users, open("users.json", "w"))        # save
users = json.load(open("users.json"))            # load
```

This genuinely works, and for small scripts it is the right answer. Three cracks show up as the program grows.

**Crack 1 — two writers destroy the file.** Suppose your app becomes popular enough to run twice at once (two terminal windows, or a web server handling two requests). Both open `users.json`, both write — the second write silently overwrites whatever the first just saved. There is no error. Data just evaporates.

**Crack 2 — every question is hand-written code.** "Which users signed up this month?" "How many are on the pro plan?" "Show me the 10 most recent." Each question means another loop, another `if`, another temporary list. One thousand questions → one thousand little hand-rolled scans.

**Crack 3 — a crash mid-write corrupts everything.** `json.dump` writes the file top to bottom. If the power dies (or you hit Ctrl-C) halfway through, you have half a file. JSON does not load. All of it — gone, not just the last record.

### 0.2 The insight

> **The core insight:** a database is a program whose *only job* is to keep data safe on disk and answer questions about it fast — with guarantees that plain files cannot make: it allows many readers and safely serializes writers, it answers questions with a dedicated *query language* instead of loops, and it never leaves the file half-written.

That program (the **database engine**) runs either inside your own process or as a separate server you connect to. The data lives in **tables**, and you talk to it in a language called **SQL**.

---

## Part 1 — Tables, Rows, Columns, Schema

A relational database stores data in **tables** — grids of rows and columns, like a very disciplined spreadsheet:

| id | name  | plan | created_at          |
|----|-------|------|---------------------|
| 1  | ana   | pro  | 2026-01-10 09:00:00 |
| 2  | bodhi | free | 2026-02-15 14:30:00 |

Four words, defined once:

- **Column** (also *field*): one attribute, with one fixed type — `name` is always text, `id` is always an integer. Decided at creation, enforced forever.
- **Row** (also *record*): one actual thing — user #1, user #2. A row is a complete unit; it is inserted, updated, and deleted as one.
- **Primary key** (**PK**): the column that uniquely identifies each row — `id`. Two rows can have the same name; they can never have the same id. Every table gets one.
- **Schema** (also *DDL*, *shape*): the declaration of what tables and columns exist. Declared **once, up front**, and the engine enforces it on every insert — you cannot sneak a row in with a typo'd column or a text value where a number belongs.

That last line is the answer to Crack 1's cousin from OOP 01 (the `describe({"nmae": "Rex"})` bug): a database makes the shape *someone else's job to enforce*, not your discipline to maintain.

### 1.1 Your first look at a real schema

```sql
CREATE TABLE users (
    id       INTEGER PRIMARY KEY,
    name     TEXT NOT NULL,
    plan     TEXT NOT NULL DEFAULT 'free',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

Read it as a paragraph: *"a table named `users` exists; every row must have an integer `id` that uniquely identifies it, a non-empty `name`, a `plan` that defaults to `'free'`, and a `created_at` that defaults to right now."* From this moment on, the engine refuses anything that breaks the paragraph.

---

## Part 2 — Relational vs Non-Relational

SQL is not the only kind of database. The umbrella term for everything else is **NoSQL** ("not only SQL"), and it comes in four main families. You should know the whole map before you learn the deepest corner of it.

| Family | Stores data as | Typical engines | Classic use |
|---|---|---|---|
| **Relational** (SQL) | tables of rows, declared schema, SQL queries | **SQLite**, **PostgreSQL**, MySQL | the default for app data: users, orders, posts |
| **Document** | JSON-like documents, flexible shape | **MongoDB**, CouchDB | catalogs, content, rapidly-changing shapes |
| **Key-value** | giant dictionary: key → blob | **Redis**, DynamoDB | caching, sessions, leaderboards, queues |
| **Wide-column / Graph** | sparse columns across rows / nodes+edges | Cassandra / Neo4j | time-series at huge scale / relationships |

The honest answer to "which one should I use?" for the first years of your career: **relational, until you can name the reason you need something else.** Postgres-style engines handle documents too (JSON columns, lesson 09); the relational model is the safe default for app data, and every ORMs and analytics tool speaks it. MongoDB and Redis win in specific, nameable situations — flexible/catalog shapes for documents, sub-millisecond lookups and caching for key-value — and lessons 09–11 teach you to name them.

Two vocabulary pairs worth fixing now, because everyone mixes them up:

- **SQL** is the *query language*; **SQLite, PostgreSQL, MySQL** are *engines* (programs) that speak dialects of it. "SQLite vs SQL" is a category error — like confusing English with a particular English teacher.
- **ACID** (lesson 06) describes the *transaction guarantees* relational engines give you; NoSQL engines often trade some of it for speed and scale ("BASE"). You don't need the details yet — you need to know the trade exists.

### 2.1 Where each one physically lives

A third axis the family table hides: **where the engine runs**.

- **Embedded** — the engine is a library inside your own process, the database is a plain file. *SQLite is the only database in this class you'll ever meet.* Zero setup, zero admin; Python carries it in the standard library.
- **Client–server** — the engine is a separate program (often on another machine); your Python program connects over the network with a driver. PostgreSQL, MySQL, MongoDB, Redis all work this way. You gain concurrent access from many processes and machines; you pay with a server to install, configure, and keep alive.

This is why lessons 01–06 use SQLite (runs anywhere, no install) and 07+ graduate you to servers.

---

## Part 3 — Your First Database, Right Now

Enough theory. The following is a complete, working database program using nothing but the standard library:

```python
import sqlite3

conn = sqlite3.connect(":memory:")          # a throwaway database, entirely in RAM
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, plan TEXT)")
conn.execute("INSERT INTO users (name, plan) VALUES (?, ?)", ("ana", "pro"))
conn.execute("INSERT INTO users (name, plan) VALUES (?, ?)", ("bodhi", "free"))

rows = conn.execute("SELECT id, name, plan FROM users").fetchall()
print(rows)
# [(1, 'ana', 'pro'), (2, 'bodhi', 'free')]

conn.close()
```

Four lines of interest:

1. `sqlite3.connect(":memory:")` — opens a database. `":memory:"` means "keep it in RAM, don't create a file" — perfect for experiments and tests. Pass a filename (`"app.db"`) and you get a real, persistent database file on disk.
2. `conn.execute("CREATE TABLE ...")` — declares the schema.
3. `conn.execute("INSERT ... VALUES (?, ?)", ("ana", "pro"))` — inserts a row. **The `?` placeholders are not decoration** — lesson 06 shows the catastrophic bug their absence invites. For now: values always travel as the second argument, never pasted into the SQL string.
4. `conn.execute("SELECT ...").fetchall()` — asks a question; returns plain Python tuples.

Look at what you did **not** do: no loops, no dict-building, no file handling. You declared a shape, stated two facts, asked one question. That is the working style of every lesson in this module.

### 3.1 The file is the database

Swap `":memory:"` for a filename and the data outlives the program — run this twice:

```python
import sqlite3, os

db = "first.db"
conn = sqlite3.connect(db)
conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT)")
conn.execute("INSERT INTO notes (text) VALUES (?)", ("written on a run",))
conn.commit()                                # make the write permanent — lesson 06 explains
print("rows now:", conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0])
conn.close()
print("file on disk:", os.path.exists(db), "-", os.path.getsize(db), "bytes")
```

**Predict:** what does `rows now:` print on the second run — `1` or `2`?

It prints `2`. `CREATE TABLE IF NOT EXISTS` does nothing the second time (the table is already there), and each run adds one row. The database file persisted between two completely separate runs of the program. That is the whole point of lesson 01, demonstrated in nine lines.

---

## Part 4 — The Map of SQL Itself

Every SQL keyword you will ever type belongs to one of five families. You do not need to memorize this — you need to have seen it once, so new keywords land in the right drawer:

| Family | Job | Keywords |
|---|---|---|
| **DDL** — Data Definition | declare the shape | `CREATE`, `ALTER`, `DROP` |
| **DML** — Data Manipulation | change the data | `INSERT`, `UPDATE`, `DELETE` |
| **DQL** — Data Query | read the data | `SELECT` |
| **TCL** — Transaction Control | group work safely | `BEGIN`, `COMMIT`, `ROLLBACK` |
| **DCL** — Data Control | who may do what | `GRANT`, `REVOKE` (server engines only — SQLite has no users) |

This module walks that map in order: DDL in lesson 04, DML in lesson 03, DQL in lesson 05, TCL in lesson 06. DCL is a PostgreSQL topic (lesson 07) — it only exists where there are users to grant things to.

---

## Part 5 — Predict, Then Run

Write your predicted output next to each one *before* running it.

1. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (x INTEGER)")
   conn.execute("INSERT INTO t VALUES (10)")
   print(conn.execute("SELECT * FROM t").fetchall())
   ```
   *(What is the exact shape of the output — a list of what?)*

2. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (x INTEGER)")
   print(conn.execute("SELECT * FROM t").fetchall())
   ```
   *(An empty table — an error, `None`, or something else?)*

3. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
   conn.execute("INSERT INTO users (name) VALUES ('ana')")
   conn.execute("INSERT INTO users (name) VALUES ('ana')")   # same name, on purpose
   print(conn.execute("SELECT * FROM users").fetchall())
   ```
   *(Two rows or an error? Which column decides?)*

4. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
   conn.execute("INSERT INTO users (id, name) VALUES (1, NULL)")
   ```
   *(What happens, and which word in the schema is responsible?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `[(1, 10)]` — a list of tuples, one tuple per row, in column order. `fetchall()` is just "give me every result row."
2. `[]` — an empty list. Not an error, not `None`: a question with no answers returns zero rows, and zero rows is `[]`. Distinguish this from "no table" (an error) and "no such column" (an error).
3. Two rows, ids `1` and `2` — the **primary key** must be unique, and the *name* column never promised anything. Uniqueness is decided by the key, not by the data looking duplicated.
4. `sqlite3.IntegrityError: NOT NULL constraint failed: users.name` — the schema refused the row. This is the engine doing for free what you would hand-code as `if not name: raise` — except it holds for *every* writer, in *every* program, forever.

</details>

---

## Part 6 — Cheat Sheet Summary

| Idea | One-line version |
|---|---|
| **Database engine** | A program whose job is: keep data safe on disk, answer questions fast |
| **Table / row / column** | Grid of data; a row is one thing, a column one attribute with a fixed type |
| **Primary key** | The column that uniquely identifies a row — every table gets one |
| **Schema** | The declared shape; the engine enforces it on every insert |
| **SQL** | The query language. **SQLite/PostgreSQL/MySQL** are engines (programs) that speak it |
| **Relational** | Tables + schema + SQL — the default choice for app data |
| **NoSQL families** | Document (MongoDB), key-value (Redis), wide-column, graph |
| **Embedded vs client–server** | Engine as a library in your process (SQLite) vs a separate server (everything else) |
| `:memory:` | A throwaway database in RAM — perfect for experiments and tests |
| `?` placeholders | The ONLY way values travel into SQL (lesson 06 shows why) |
| `conn.commit()` | Makes a write permanent on disk |

---

## Self-Check

You've got this lesson if you can answer these without scrolling up:

- [ ] Name the three cracks in the plain-file approach, in your own words.
- [ ] What is the difference between SQL and SQLite?
- [ ] What does a primary key guarantee?
- [ ] What are the four NoSQL families, and one engine for each?
- [ ] Why does lesson 01–06 use SQLite instead of PostgreSQL?
- [ ] What does `fetchall()` return when a query matches zero rows?

---

## 📚 Resources

- **W3Schools:** [SQL Tutorial](https://www.w3schools.com/sql/) — the grammar itself
- **YouTube:** [Fireship — SQL Explained in 100 Seconds](https://www.youtube.com/watch?v=5hr6oL8mn8s) — the map of Part 4 in under two minutes
- **YouTube:** [Fireship — 7 Database Paradigms](https://www.youtube.com/watch?v=W2Z7GCL2f64) — the best 10-minute tour of the Part 2 landscape
- **Article:** [SQLite — Most Widely Deployed Database](https://www.sqlite.org/mostdeployed.html) — why "embedded" is everywhere
- **Docs:** [Python `sqlite3` module](https://docs.python.org/3/library/sqlite3.html) — skim now, live here for lessons 02–06

---

## 🧠 Try It Yourself

Now open `exercises.py` in this folder and work through it. It follows the parts above in order:

1. Build a `:memory:` database with a `books` table and confirm two objects read it consistently (Part 3).
2. Prove that a file database persists across two connections (Part 3.1).
3. Feel the schema refuse bad data — and read the error out loud (Part 1.1).
4. Classify six real database products into the Part 2 families.
5. Answer the "empty result" question by experiment (Part 5.2).
