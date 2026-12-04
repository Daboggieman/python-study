# DATABASE 02: SQLite with Python — `sqlite3`

**Prerequisite:** lesson 01 (what a database is), functions, tuples, dictionaries.
**By the end you will be able to:** open a database the right way, run every kind of SQL through one connection object, fetch results in the three shapes Python offers, get rows back as dictionaries instead of tuples, and pass data into queries safely with placeholders — including the one-character bug everyone hits in their first hour.

> **How to read this lesson.** Every code block is runnable as-is. **State** tables show what actually exists at that moment. **Predict** boxes demand a guess before you read on.

---

## Part 0 — The One Problem This Lesson Solves

Lesson 01 left you with this working line:

```python
rows = conn.execute("SELECT id, name, plan FROM users").fetchall()
# [(1, 'ana', 'pro'), (2, 'bodhi', 'free')]
```

Fine — but three practical questions are wide open, and every one of them has bitten every developer alive:

1. **What am I actually holding?** Tuples are position-only: `row[1]` is the name *because you wrote the columns in that order*. Change the SELECT's column order and every `row[1]` in your program silently becomes a different thing. You want names, not positions.
2. **How does data get IN?** You must never build SQL by string-concatenation (`f"... WHERE name = '{name}'"`) — lesson 06 shows exactly how that ends. What is the right way?
3. **What are all these objects?** `conn`, the thing `conn.execute` returns, `fetchall()` — which one holds the data, which one holds the link to the file, and which do you close?

Parts 1–5 answer all three, in order.

---

## Part 1 — The Connection Is the Handle

```python
import sqlite3

conn = sqlite3.connect("app.db")      # opens the file (creates it if missing)
# conn = sqlite3.connect(":memory:")  # or: a throwaway database in RAM
# ... use it ...
conn.close()
```

| Object | What it is | What it is not |
|---|---|---|
| **`conn`** (a `Connection`) | The open link between your program and the database file | The data itself |
| **Cursor** (what `conn.execute` hands back) | A moving pointer over one query's results | The link to the file |

You never "open a table" or "load the data" — a database is not a file format you parse. You hold one connection and *state facts and questions*; the engine does the reading and writing on disk. Closing the connection is how you say "done" — and in real code you will usually wrap it in a context manager instead, which lesson 06 covers properly (and `with conn:` does something subtler than closing — **Predict:** what might a `with conn:` block do that `conn.close()` doesn't? Lesson 06 answers it).

### 1.1 The database file, on disk

```python
import os, sqlite3

conn = sqlite3.connect("proof.db")
conn.execute("CREATE TABLE IF NOT EXISTS marker (id INTEGER PRIMARY KEY, v TEXT)")
conn.commit()
conn.close()
print(os.path.exists("proof.db"), os.path.getsize("proof.db") > 0)   # True True
os.remove("proof.db")                                                 # clean up
```

The file format is SQLite's own — it is not JSON, not CSV, not text. It is a binary page-file designed for random access, crash safety, and indexes. That is why you never read it with `open()` — only through the engine.

---

## Part 2 — `execute`: One Method for Every Kind of SQL

DDL, DML, DQL — every statement goes through the same door:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row          # rows become dict-like — Part 4

conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, plan TEXT)")
conn.execute("INSERT INTO users (name, plan) VALUES (?, ?)", ("ana", "pro"))
for row in conn.execute("SELECT id, name, plan FROM users"):
    print(row["id"], row["name"], row["plan"])
```

```text
1 ana pro
```

Two things to notice, because they cost people hours later:

**`conn.execute` returns a cursor, and a cursor is iterable.** `for row in conn.execute(...)` walks the results without building a list — the right tool when you only need each row once. `fetchall()` (Part 3) is the tool when you want the whole set at once.

**DDL and DML return no rows** — their cursors are empty. You fetch nothing after `CREATE TABLE` or `INSERT`; you execute them, you move on. (Later lessons show the two exceptions: `INSERT ... RETURNING` and lastrowid, where a *write* hands a value back.)

---

## Part 3 — The Three Fetches

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE nums (x INTEGER)")
conn.executemany("INSERT INTO nums VALUES (?)", [(1,), (2,), (3,)])
conn.commit()

one   = conn.execute("SELECT x FROM nums WHERE x = 2").fetchone()
few   = conn.execute("SELECT x FROM nums ORDER BY x LIMIT 2").fetchall()
batch = conn.execute("SELECT x FROM nums").fetchmany(2)
print(one, few, batch)
```

**Predict:** what does `one` contain — `2`, `(2,)`, `[(2,)]`, or something else?

| Method | Returns | Use it for |
|---|---|---|
| `fetchone()` | **one row** — a tuple, or `None` if nothing matched | lookups by key (`WHERE id = ?`) |
| `fetchall()` | a **list of rows** — `[]` when nothing matched | small result sets, menus |
| `fetchmany(n)` | the next **up-to-n rows** | streaming big tables a chunk at a time |

`one` is `(2,)` — a tuple with one element. **The trailing comma is not decoration**: `SELECT x FROM ...` still returns a row-shaped thing, and a row with one column is a one-element tuple. `2` alone would make single-column queries a special case; SQL never does special cases. When you want the bare value, index it: `fetchone()[0]`.

And the empty case, twice over so it sticks: **no matches → `fetchone()` gives `None`, `fetchall()` gives `[]`.** Never an error. The error case is different: a query against a table that does not exist raises `sqlite3.OperationalError: no such table` — a *you* problem, not a data problem.

---

## Part 4 — Rows with Names: `row_factory`

Part 0's complaint: `row[1]` is a position, and positions rot. The fix is one line on the connection:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row                     # <- from now on, all rows are Row objects

conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, plan TEXT)")
conn.execute("INSERT INTO users (name, plan) VALUES (?, ?)", ("ana", "pro"))
row = conn.execute("SELECT id, name, plan FROM users").fetchone()

print(row["name"], row["plan"])        # ana pro     <- by name
print(row[1])                          # ana         <- by position still works
print(dict(row))                       # {'id': 1, 'name': 'ana', 'plan': 'pro'}
print(list(row.keys()))                # ['id', 'name', 'plan']
```

`sqlite3.Row` is a tuple that also answers to column names — index access and name access both work, plus `.keys()`. Call `dict(row)` when you need a real dictionary (to send as JSON, say). Setting `row_factory` is per-connection and affects every fetch from then on — set it once, right after connecting, and your whole program gets named rows.

> **State:** after the four lines above, `row` is a `sqlite3.Row` — indexable like a tuple, addressable like a dict, never a bare tuple again.

---

## Part 5 — Placeholders: How Data Gets In

Values never get glued into the SQL text. They travel as parameters, in a tuple as the second argument:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")

# ? style — positions:
conn.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("ana", 30))

# :name style — labels, read best, order-proof:
conn.execute(
    "INSERT INTO users (name, age) VALUES (:name, :age)", {"name": "bodhi", "age": 25}
)
conn.commit()
print(conn.execute("SELECT * FROM users").fetchall())
# [(1, 'ana', 30), (2, 'bodhi', 25)]
```

Both styles do the same job. Positional `?` is shortest; named `:name` cannot be reordered into a bug and reads like a function call. Use named when there are more than about three values.

### 5.1 The one-character bug of your first hour

```python
name = "ana"
conn.execute("SELECT * FROM users WHERE name = ?", (name))        # 💥 ProgrammingError
```

```text
sqlite3.ProgrammingError: Incorrect number of bindings supplied.
The current statement uses 1, and there are 3 supplied.
```

Read that message closely, because it is confusing until you know one fact: **a Python string is a sequence of characters.** The second argument must be a sequence of *values*, and `(name)` is not a tuple — it is just `name` in parentheses, i.e. the string `"ana"`. So SQLite tries to bind **one value per character**: three characters, one placeholder, error.

The fix is one character of punctuation — the comma:

```python
conn.execute("SELECT * FROM users WHERE name = ?", (name,))       # ✅
```

`(name,)` is a one-element tuple; `(name)` is the bare string. The comma is the syntax; the parentheses are decoration.

And the truly insidious part — cause it deliberately:

```python
conn.execute("INSERT INTO t VALUES (?)", "x")     # a ONE-character string...
```

That **runs without error**, because one character happens to be exactly one binding. It works in your test, in your demo, in your notebook — and explodes the first time the value has two or more characters. A bug that only appears with longer data is the worst kind. The rule stands with no exceptions: **the second argument is always a sequence — `(value,)`, `[value]`, or a `:name` dict — never a bare string or number.**

You will forget this exactly once, read this exact `ProgrammingError`, and remember it forever. Everyone does.

### 5.2 Why the rule is absolute

Strings you glue in get interpreted as SQL. A user whose name is `'; DROP TABLE users; --` is not being cute — that is what an *untrusted input* attack looks like, and concatenation executes it (lesson 06 builds the full attack and the defense side by side). The placeholder rule — **data as parameters, always, no exceptions** — is not style. It is the security model.

---

## Part 6 — Predict, Then Run

1. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (a TEXT, b TEXT)")
   conn.execute("INSERT INTO t VALUES (?, ?)", ("x",))
   ```
   *(This one runs — two placeholders, two values in the tuple. Now try it without the comma and predict the exact error.)*

2. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (x INTEGER)")
   row = conn.execute("SELECT x FROM t").fetchone()
   print(row)
   ```
   *(Empty table — error, `()`, `None`, or something else?)*

3. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (x INTEGER)")
   conn.execute("INSERT INTO t VALUES (5)")
   row = conn.execute("SELECT x FROM t").fetchone()
   print(row * 2)
   ```
   *(Hint: what type is `row`? What does tuple-multiplication do?)*

4. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.row_factory = sqlite3.Row
   conn.execute("CREATE TABLE t (a INTEGER, b INTEGER)")
   conn.execute("INSERT INTO t VALUES (1, 2)")
   r = conn.execute("SELECT a, b FROM t").fetchone()
   print(r["a"], r["b"], r[0], r[1])
   ```
   *(All four values — and which access still works on a Row?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `sqlite3.ProgrammingError: Incorrect number of bindings supplied. The current statement uses 2, and there are 1 supplied.` — the Part 5.1 bug without the comma: `("x")` is the bare string `"x"`, treated as a one-character sequence. The rule: the second argument is always a sequence of values — `("x",)` with the comma.
2. `None`. An empty table gives `fetchone()` → `None`, `fetchall()` → `[]`. The distinction matters in code: `if row is None` for lookups, `if not rows` for lists.
3. `(5, 5)`. `row` is a tuple `(5,)`, and `(5,) * 2` is `(5, 5)` — tuple repetition, not arithmetic. This is *the* argument for `row_factory`: `(row[0]) * 2` would print `10`. Position-based access turned arithmetic into repetition, silently.
4. `1 2 1 2`. A Row answers to names *and* positions. Use names in real code — positions are how lesson 02's original complaint happens.

</details>

---

## Part 7 — Cheat Sheet Summary

```python
import sqlite3
conn = sqlite3.connect("app.db")            # file db (or ":memory:" for throwaway)
conn.row_factory = sqlite3.Row              # name-addressable rows — set it once, always

conn.execute("CREATE TABLE ...")            # DDL: no fetch, just execute
cur = conn.execute("INSERT ... VALUES (?, ?)", (val1, val2))   # DML: data as parameters
conn.commit()                               # make writes permanent (lesson 06)

row = conn.execute("SELECT ... WHERE id = ?", (7,)).fetchone()   # None if no match
rows = conn.execute("SELECT ...").fetchall()                     # [] if no match
for row in conn.execute("SELECT ..."):                           # iterate lazily
    print(row["col"], row[0])

conn.close()                                # release the handle
```

| Idea | One-line version |
|---|---|
| `connect("f.db")` vs `connect(":memory:")` | persistent file vs throwaway RAM db |
| **Connection** | the handle to the database — the only thing you close |
| **Cursor** | one query's result pointer; iterable; `conn.execute` returns one |
| `fetchone/fetchall/fetchmany` | row-or-None / list-of-rows / next-n-rows |
| Empty result | `None` (one) / `[]` (many) — never an error |
| `sqlite3.Row` + `row_factory` | rows addressable by name; `dict(row)` for a real dict |
| `?` / `:name` placeholders | the ONLY way values enter SQL — data as a second argument |
| One-element tuple | `(value,)` — the comma is the syntax, the parentheses are decoration |
| Bare string as params | treated as a sequence of CHARACTERS — 1 char works silently, more raises `ProgrammingError` |
| No such table | `sqlite3.OperationalError` — a code bug, unlike empty results |

---

## Self-Check

- [ ] What is the difference between a connection and a cursor?
- [ ] `fetchone()` on an empty result — what comes back? And `fetchall()`?
- [ ] How do you make rows addressable by column name, and where does that setting live?
- [ ] What is wrong with `conn.execute("SELECT * FROM t WHERE id = ?", (7))` — and what is the *insidious* version of the same bug with a one-character string?
- [ ] When do you call `fetchone()[0]`, and what does it give you?
- [ ] Why are placeholders non-negotiable? (One sentence — the full story is lesson 06.)

---

## 📚 Resources

- **Docs:** [Python `sqlite3` — the tutorial section](https://docs.python.org/3/library/sqlite3.html#sqlite3-tutorial) — the official short version of this lesson
- **Docs:** [`sqlite3.Row`](https://docs.python.org/3/library/sqlite3.html#sqlite3.Row) — Part 4, from the source
- **Real Python:** [Data Management with Python, SQLite, and SQLAlchemy](https://realpython.com/python-sqlite-sqlalchemy/) — the bridge to lesson 08
- **YouTube:** [Corey Schafer — SQLite Tutorial](https://www.youtube.com/watch?v=pd-0G0MigUA) — the same arc as lessons 02–03, on video

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Build a `:memory:` db with a `songs` table; fetch one, all, and print rows by *name* with `row_factory` (Parts 2–4).
2. Trigger the one-element-tuple `TypeError` on purpose, read it, then fix it (Part 5.1).
3. Prove `fetchone()` → `None` vs `fetchall()` → `[]` on the same empty query (Part 3).
4. Convert a `Row` to a dict and to a list of keys (Part 4).
5. Classify each `execute` call as DDL, DML, or DQL (Part 2).
