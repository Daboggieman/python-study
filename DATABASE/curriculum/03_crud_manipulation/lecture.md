# DATABASE 03: CRUD — Manipulating Data

**Prerequisite:** lesson 02 (`execute`, `fetchone`/`fetchall`, `row_factory`, placeholders).
**By the end you will be able to:** perform all four data operations — **C**reate, **R**ead, **U**pdate, **D**elete — from Python, insert many rows in one call, get ids back out of inserts, and avoid the two classic manipulation disasters (an `UPDATE` with no `WHERE`, and a `DELETE` with no `WHERE`).

> **How to read this lesson.** Every code block is runnable. **Predict** boxes demand a guess first. The seed used everywhere is a `users` table — build it once with the block in Part 1 and re-use the connection in your head across parts.

---

## Part 0 — The Four Verbs, Mapped to SQL

Everything your program will ever do to data is one of four verbs, and SQL has one keyword for each:

| Verb | SQL | Python shape | Returns |
|---|---|---|---|
| **Create** | `INSERT` | `conn.execute(sql, params)` | a cursor (with `lastrowid`) |
| **Read** | `SELECT` | `conn.execute(sql, params).fetchall()` | rows |
| **Update** | `UPDATE` | `conn.execute(sql, params)` | a cursor (with `rowcount`) |
| **Delete** | `DELETE` | `conn.execute(sql, params)` | a cursor (with `rowcount`) |

Three of the four are *writes*. Writes are the dangerous half — reading wrong just shows wrong data, writing wrong **replaces** data. That asymmetry is why this lesson spends most of its time on safety rails around INSERT/UPDATE/DELETE.

---

## Part 1 — CREATE: `INSERT`

The seed for the whole lesson:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute("""
CREATE TABLE users (
    id         INTEGER PRIMARY KEY,                 -- auto-assigned: 1, 2, 3...
    username   TEXT NOT NULL UNIQUE,
    email      TEXT NOT NULL UNIQUE,
    plan       TEXT NOT NULL DEFAULT 'free',
    views      INTEGER NOT NULL DEFAULT 0
)""")

cur = conn.execute("INSERT INTO users (username, email) VALUES (?, ?)", ("ana", "ana@x.com"))
print(cur.lastrowid)       # 1  <- the id the engine assigned to YOUR row
conn.execute("INSERT INTO users (username, email) VALUES (?, ?)", ("bodhi", "bodhi@x.com"))
conn.commit()
```

Notice what you did **not** supply: `id`, `plan`, `views`. The engine filled them in — `id` from the primary-key counter, the rest from their `DEFAULT`s. Insert only the columns that have no sensible default; let the schema do the rest.

### 1.1 Getting the new row's id — two ways

Python has asked "what's the new id?" for thirty years via the cursor:

```python
cur.lastrowid                     # 1 — Python-side, SQLite-specific
```

Modern SQL (SQLite 3.35+, PostgreSQL, MySQL 8 via different syntax) makes the row come *back out of* the statement:

```python
row = conn.execute(
    "INSERT INTO users (username, email) VALUES (?, ?) RETURNING id, username",
    ("cyrus", "cyrus@x.com")).fetchone()
print(row["id"], row["username"])     # 3 cyrus
```

`RETURNING` is the portable habit worth building: the same word works in PostgreSQL, and the pattern (write → get the generated data back in one round trip) transfers directly.

### 1.2 Many rows, one call: `executemany`

```python
people = [("dee", "dee@x.com"), ("eli", "eli@x.com"), ("fay", "fay@x.com")]
conn.executemany("INSERT INTO users (username, email) VALUES (?, ?)", people)
conn.commit()
print(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])   # 6
```

`executemany` takes the SQL **once** and the list of parameter-tuples — one round trip, one statement prepared. It is the difference between a loop that executes 3,000 inserts and one call: the loop re-parses the SQL every iteration; `executemany` does not. For bulk loading (CSV imports — `RESOURCES/sql_cheatsheet.md` §54 has the worked recipe) this is the tool.

**Predict:** what happens if one of the tuples in `people` has the wrong number of values — say two values where the INSERT needs three?
*(Answer at the end, with Part 6.)*

---

## Part 2 — READ: `SELECT` (the shapes you'll use hourly)

```python
# everything, everything-at-once:
rows = conn.execute("SELECT * FROM users").fetchall()

# chosen columns, filtered, sorted, capped — the four clauses to know cold:
rows = conn.execute("""
    SELECT username, views
    FROM users
    WHERE plan = 'free'
    ORDER BY views DESC
    LIMIT 3
""").fetchall()

# counting is just another SELECT:
n = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

# unique values only:
plans = conn.execute("SELECT DISTINCT plan FROM users").fetchall()
```

The read side is lesson 05's whole topic (joins and aggregation live there). What belongs in *this* lesson is the Read half of CRUD mechanics: **reads are safe** — you can run them wrong a thousand times and the worst outcome is the wrong answer on screen. Reads never need `commit()`.

---

## Part 3 — UPDATE: change what's there

```python
cur = conn.execute("UPDATE users SET plan = 'pro' WHERE username = ?", ("dee",))
print(cur.rowcount)        # 1  <- how many rows the UPDATE actually touched

# updates can compute — no read-modify-write round trip needed:
conn.execute("UPDATE users SET views = views + 1 WHERE username = ?", ("ana",))

# several columns at once:
conn.execute("UPDATE users SET plan = ?, views = 0 WHERE username = ?", ("free", "eli"))
conn.commit()
```

`rowcount` is your receipt — **always read it when the UPDATE is supposed to hit exactly one row.** If it says `0`, the username didn't exist: better to know now than to wonder next week why the user says the change "didn't take".

The computed form (`SET views = views + 1`) deserves a second look: the read-modify-write alternative — SELECT the value, add 1 in Python, UPDATE it back — has a race between the read and the write (two request handlers doing it at the same moment both read 5, both write 6, one increment vanishes). The SQL form makes it one atomic operation. **Compute in the statement, not in Python**, whenever the new value depends on the old one.

### 3.1 The disaster you must have felt once, safely

```python
import shutil, tempfile, os
with tempfile.TemporaryDirectory() as tmp:
    db = os.path.join(tmp, "demo.db")
    c = sqlite3.connect(db)
    c.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, role TEXT)")
    c.executemany("INSERT INTO t (role) VALUES (?)", [("admin",), ("user",), ("user",)])
    c.commit()

    # the missing WHERE — the classic catastrophe, in a throwaway db:
    c.execute("UPDATE t SET role = 'banned'")     # no WHERE: EVERY row, silently
    print(c.execute("SELECT COUNT(*) FROM t WHERE role = 'banned'").fetchone()[0])  # 3
    c.close()
```

`UPDATE` (and `DELETE`) with no `WHERE` is legal SQL. The engine does not warn, because sometimes that is exactly what you mean ("reset everyone's login attempts"). Your defenses:

1. **Write the WHERE first.** Type `UPDATE users SET ... WHERE id = ?` before you fill in the SET.
2. **Rehearse with SELECT.** Run `SELECT COUNT(*) FROM users WHERE <the same WHERE>` first — the number it prints is the number of rows your UPDATE will destroy.
3. **Transactions (lesson 06)** — the undo button, when both of the above fail anyway.

---

## Part 4 — DELETE: remove rows

```python
cur = conn.execute("DELETE FROM users WHERE username = ?", ("eli",))
print(cur.rowcount)                                     # 1
conn.execute("DELETE FROM users WHERE views = 0 AND plan = 'free'")
conn.commit()
```

Same rules as UPDATE, doubled stakes: `DELETE FROM users` with no WHERE empties the table — and unlike `UPDATE`, the old values aren't even overwritten, they're *gone*. The same three defenses apply, plus one more: for data you might someday want back, the professional move is the **soft delete** — don't `DELETE`, set `deleted_at = now()` and filter it in every SELECT. Lesson 04 builds that schema; `resources/cheatsheet.md` shows the partial-unique-index trick that makes it clean.

---

## Part 5 — The Write Receipts: `lastrowid`, `rowcount`, `changes()`

Every write hands back a cursor carrying its receipt:

```python
cur = conn.execute("UPDATE users SET views = views + 10 WHERE plan = 'pro'")
print(cur.rowcount)                                          # rows touched by THIS statement
total = conn.execute("SELECT changes()").fetchone()[0]       # same number, SQL-side
```

`rowcount` is on the cursor (Python-side), `changes()` is SQL — same value after the statement runs. The habit that matters: **writes assert their own effect**. In real code:

```python
cur = conn.execute("UPDATE users SET plan = 'pro' WHERE id = ?", (user_id,))
if cur.rowcount != 1:
    raise LookupError(f"user {user_id} not found")   # fail loudly, at the scene
```

That three-line pattern (write → check rowcount → raise) replaces an entire class of "mysterious missing updates" bugs.

---

## Part 6 — Predict, Then Run

1. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
   cur = conn.execute("INSERT INTO t (v) VALUES ('a')")
   print(cur.lastrowid)
   cur = conn.execute("INSERT INTO t (v) VALUES ('b')")
   print(cur.lastrowid)
   ```
   *(Two numbers — which, and why the second isn't 1?)*

2. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
   cur = conn.execute("UPDATE t SET v = 'x' WHERE id = 99")
   print(cur.rowcount)
   ```
   *(Affects nothing — error, -1, 0?)*

3. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
   conn.executemany("INSERT INTO t (v) VALUES (?)", [("a",), ("b",)])
   print(conn.execute("SELECT COUNT(*) FROM t").fetchone()[0])
   ```
   *(What do you get — and what single character would break this call?)*

4. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
   conn.execute("INSERT INTO t (v) VALUES ('a')")
   row = conn.execute("INSERT INTO t (v) VALUES ('b') RETURNING id, v").fetchone()
   print(dict(zip(("id", "v"), row)))
   ```
   *(What dict?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `1` then `2`. SQLite assigns each new row `max(existing id) + 1`. The counter never restarts mid-session — but note the fine print: delete the *highest* row and the id gets **reused** (rows 1,2,3 → delete 3 → next insert gets 3 again). Add the `AUTOINCREMENT` keyword and ids become strictly monotonic, never reused. IDs identifying rows *forever* is why soft delete (Part 4) beats delete-and-hope.
2. `0`. Zero rows matched, zero rows changed, no error. That is exactly why the `rowcount != 1` assertion pattern works — "nothing happened" is a *value*, and you can demand it be 1.
3. `2`. And the breaking character is the comma in `("a",)` — remove it and you pass the bare string `"a"`, which (lesson 02, Part 5.1) binds one value per character. It happens to work here by accident; with `"ab"` it would be a `ProgrammingError`.
4. `{'id': 2, 'v': 'b'}` — `RETURNING` hands the generated values back out of the write, and `dict(zip(...))` labels them. With `row_factory = sqlite3.Row` you'd write `dict(row)` instead — Part 1.1's portable habit.

</details>

---

## Part 7 — Cheat Sheet Summary

```python
# CREATE
cur = conn.execute("INSERT INTO users (name) VALUES (?)", ("ana",))
new_id = cur.lastrowid                                  # or INSERT ... RETURNING id
conn.executemany("INSERT INTO users (name) VALUES (?)", many_rows)   # bulk
# READ
rows = conn.execute("SELECT cols FROM t WHERE ? ORDER BY ? LIMIT ?", ...).fetchall()
# UPDATE
cur = conn.execute("UPDATE users SET views = views + 1 WHERE id = ?", (uid,))
assert cur.rowcount == 1, f"user {uid} vanished"        # the write receipt
# DELETE
cur = conn.execute("DELETE FROM users WHERE id = ?", (uid,))
conn.commit()                                           # writes are not real until committed
```

| Idea | One-line version |
|---|---|
| Insert only non-default columns | let the schema fill `id`, `DEFAULT`s |
| `cur.lastrowid` / `RETURNING` | the new row's id — legacy vs modern |
| `executemany(sql, list_of_tuples)` | many rows, one prepared statement |
| `cur.rowcount` | how many rows the last write touched — **read it** |
| `SET x = x + 1` in SQL | atomic compute; beats read-modify-write (race) |
| `UPDATE`/`DELETE` without WHERE | legal, total, silent — write the WHERE first, rehearse with SELECT COUNT |
| Soft delete | `deleted_at` column instead of DELETE — reversibility |
| `conn.commit()` | the moment a write becomes permanent |

---

## Self-Check

- [ ] What do you insert when a column has a `DEFAULT` — and what fills `id`?
- [ ] `lastrowid` vs `RETURNING id` — which is portable, and why prefer the portable one?
- [ ] When is `executemany` worth it over a loop? (What does the loop redo each time?)
- [ ] What does `rowcount == 0` after an UPDATE tell you, and what do you do about it?
- [ ] Name the three defenses against a missing WHERE.
- [ ] Why is `SET views = views + 1` better than reading, adding, writing back?

---

## 📚 Resources

- **Docs:** [`sqlite3` — cursors](https://docs.python.org/3/library/sqlite3.html#cursor-objects) — `lastrowid`, `rowcount` live here
- **W3Schools:** [SQL UPDATE](https://www.w3schools.com/sql/sql_update.asp) / [SQL DELETE](https://www.w3schools.com/sql/sql_delete.asp)
- **Article:** [SQLite RETURNING clause](https://www.sqlite.org/lang_returning.html) — since 3.35
- **YouTube:** [Corey Schafer — SQLite Tutorial](https://www.youtube.com/watch?v=pd-0G0MigUA) — covers this lesson's CRUD arc

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Insert users with defaults, catch `lastrowid`, and read it back with `RETURNING` (Part 1).
2. Bulk-insert with `executemany` and verify the count (Part 1.2).
3. Update with a computed SET and assert on `rowcount` — including the miss case (Parts 3, 5).
4. Reproduce the missing-WHERE disaster in a throwaway db, then delete exactly one row with a rehearsed WHERE (Parts 3.1, 4).
5. Soft-delete a user and prove a plain SELECT still sees them — then add the `WHERE deleted_at IS NULL` and prove it doesn't (Part 4).
