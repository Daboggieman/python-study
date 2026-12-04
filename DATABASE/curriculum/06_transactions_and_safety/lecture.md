# DATABASE 06: Transactions & Safety — All-or-Nothing, and the Attack

**Prerequisite:** lessons 02–05.
**By the end you will be able to:** group writes so they succeed or fail as one unit, use the `with conn:` block correctly (and know what it does that `close()` doesn't), choose `isolation_level` deliberately, and — the one security lesson in this module — build the classic SQL injection attack in a safe throwaway database, then make it structurally impossible.

> **How to read this lesson.** Every code block is runnable as-is — the attack demo runs on a throwaway in-memory database *you* own, which is how you should learn this: cause it, then kill it.

---

## Part 0 — The Two Problems This Lesson Solves

### 0.1 Half-done work

A bank transfer is two writes:

```python
conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")   # debit alice
conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")   # credit bob
```

Run it, and suppose the process dies — power cut, exception, Ctrl-C — **between the two statements**. Fifty units have left alice and arrived nowhere. The data is now a lie. There is no error; the database has no idea those two statements were *one thought*.

### 0.2 The string you glued in

Somewhere in lesson 02 you learned: values travel as parameters, never pasted into SQL. Here is the "why", for real.

> **The core insight:** a **transaction** makes a set of statements succeed or fail **as one unit** — and a **placeholder** makes data and code travel in separate lanes. These are the same discipline from two sides: the database promises *what it does* is atomic; the placeholder promise keeps *what you meant* unambiguous.

---

## Part 1 — The Transaction: BEGIN, COMMIT, ROLLBACK

```python
import sqlite3
conn = sqlite3.connect(":memory:", isolation_level=None)   # manual transactions — Part 4
conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)")
conn.execute("INSERT INTO accounts VALUES (1, 100), (2, 0)")

conn.execute("BEGIN")                                       # open one unit of work
conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
conn.execute("COMMIT")                                      # all three land, atomically
print(conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])   # 50
```

Between `BEGIN` and `COMMIT` the writes are **provisional** — visible to this connection, invisible to everyone else, and removable as a set. `ROLLBACK` removes the whole set in one call:

```python
conn.execute("BEGIN")
conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")   # provisional
conn.execute("ROLLBACK")                                    # the debit never happened
print(conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])   # 50 — unchanged
```

That is the undo button for lesson 03's missing-WHERE disasters — but only if the write happened *inside* a transaction you haven't committed yet.

The four-letter acronym for what you just used, and what each letter buys:

| Letter | Means | What it buys you |
|---|---|---|
| **A**tomicity | all-or-nothing | no half-done transfers — Part 0.1's fix |
| **Consistency** | constraints hold before AND after | a COMMIT can't leave a CHECK violated |
| **Isolation** | concurrent transactions don't see each other's half-work | two transfers don't interleave |
| **Durability** | committed = survives the power going out | `COMMIT` is the promise |

---

## Part 2 — `with conn:`: The Shape Real Code Uses

Typing BEGIN/COMMIT/ROLLBACK by hand is error-prone — Python has the shape built into the connection. **This is the answer to lecture 02's Predict box:** the connection's context manager does NOT close the connection.

```python
with conn:
    conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
    conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
# commits here — every statement in the block landed as one unit
```

| Block | What happens at the end |
|---|---|
| `with conn:` | **COMMIT** on success; **ROLLBACK** if an exception propagated — connection stays open |
| `with conn.close()` / `with closing(conn)` | closes the connection |

That split confuses everyone once: `with conn:` is a *transaction* manager, not a *resource* manager. If the process crashes mid-block, the un-committed work vanishes — which is exactly the guarantee you want (Part 0.1's fix, demonstrated properly in Part 3).

The rules that make `with conn:` safe to lean on: every statement in the block joins the same transaction; the commit happens **once**, at block exit (a loop of 5,000 inserts inside one `with` block commits once — the fast shape); and an exception anywhere in the block rolls back **everything**, which is the whole point.

### 2.1 The failed transaction, demonstrated

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)")
conn.execute("INSERT INTO accounts VALUES (1, 100), (2, 0)")

try:
    with conn:
        conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")   # provisional
        conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
        conn.execute("UPDATE accounts SET balance = 'oops' WHERE id = 2")          # fails
except sqlite3.OperationalError:
    pass                                        # the with block already rolled back
print(conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])   # 100
```

The debit rolled back with the crash — alice keeps her 50. That is atomicity as a lived experience, not a definition. (The third statement fails because a TEXT value fails INTEGER's type check — any exception works.)

---

## Part 3 — `isolation_level`: Three Modes, One Decision

`sqlite3.connect()` has a setting that decides who opens transactions — it is the difference between Part 1's two code blocks both working:

| Setting | Who opens transactions | When to use |
|---|---|---|
| `isolation_level=None` | **you** (`BEGIN` / `COMMIT` by hand) | scripts that need exact control; the queue/lock patterns in `RESOURCES/sql_cheatsheet.md` §42 |
| `isolation_level=""` *(the default)* | Python, implicitly before writes; you call `commit()` | the normal case; `with conn:` blocks |
| `conn.autocommit = True` | nobody — every statement commits instantly | risky; reads-only tools |

The default is right until you can name the reason you need another. Two defaults worth knowing cold, because they explain surprising behavior:

1. In the default mode, **reads do not open a transaction** — only writes do. A `SELECT` storm never blocks.
2. In the default mode, a DDL statement (`CREATE TABLE`) outside a `with` block commits immediately — which is why the schema-build blocks in every lesson so far never needed a `commit()`.

`BEGIN IMMEDIATE` — the write-lock-up-front form from the cheatsheet's §42 concurrency cookbook — is the advanced corner of this: SQLite allows many readers **or** one writer, and `BEGIN IMMEDIATE` queues you for the write lock politely instead of failing the moment two writers collide. You don't need it until two processes write the same file; when you do, `RESOURCES/sql_cheatsheet.md` §42 has the worked pattern.

---

## Part 4 — SQL Injection: Cause It, Then Kill It

The second problem from Part 0, built out fully. Everything below runs on a throwaway in-memory database **you** created — this is the safe way to learn the attack: see it work, then make it impossible.

### 4.1 The vulnerable version

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)")
conn.execute("INSERT INTO users VALUES (1, 'ana', 'argon2$abc...')")
conn.commit()

def login_vulnerable(conn, username, password_hash):
    # 💥 NEVER write this: the values are glued into the SQL text
    query = f"SELECT id FROM users WHERE username = '{username}' AND password_hash = '{password_hash}'"
    return conn.execute(query).fetchone()

# a normal user works:
print(login_vulnerable(conn, "ana", "argon2$abc..."))       # [(1,)]

# an attacker "logs in" knowing NO password:
row = login_vulnerable(conn, "ana' --", "anything")
print(row)                                                   # [(1,)]
```

```text
[(1,)]
[(1,)]
```

Read the attacker's username out loud as SQL: the query that arrives is

```sql
SELECT id FROM users WHERE username = 'ana' --' AND password_hash = 'anything'
```

`--` starts a comment — **everything after it vanishes**, including the password check. The attacker logged in with no password at all. And it gets worse: an attacker can chain a second statement (`'; DROP TABLE users; --`), read any table, or write. **The database cannot tell your SQL apart from theirs** — the username traveled in the same lane as the query.

### 4.2 The fix — the placeholder rule, with teeth

```python
def login_safe(conn, username, password_hash):
    # values travel as parameters; the query is fixed SQL, always
    query = "SELECT id FROM users WHERE username = ? AND password_hash = ?"
    return conn.execute(query, (username, password_hash))

print(login_safe(conn, "ana", "argon2$abc..."))             # [(1,)]
print(login_safe(conn, "ana' --", "anything"))              # []  <- it's just a weird username now
print(login_safe(conn, "' OR 1=1 --", "x"))                 # []  <- the classic attack, harmless
```

With placeholders, the attacker's text is a **value** — a username literally called `ana' --`, which matches nobody. The engine never parses it as SQL. The attack is structurally impossible, not just discouraged.

**The rule, with the reason attached:** data goes in parameters — `?`/`:name` with sqlite3, `%s` with psycopg, `$1` with asyncpg. What is *never* parameterized: table names, column names, ASC/DESC — structural pieces. Those come from **whitelists in your code**, never from user input (the pattern is built out in `RESOURCES/sql_cheatsheet.md` §39). One line, the whole security model: **values are parameters; structure is a whitelist.**

### 4.3 The audit habit

Grep your own code for the smell — Python strings adjacent to SQL:

```bash
grep -rnE 'execute\(f"|execute\(.*\+|\.format\(.*SELECT|SELECT.*%s.*%' your_project/
```

Every hit is a candidate: f-strings inside `execute(`, `+` concatenation, `.format()` on SQL, %-formatting. The only string pieces allowed through those shapes are ones your own code hard-codes (whitelisted structure) — and if you can't say that about a hit in five seconds, it's an injection until proven otherwise.

---

## Part 5 — Predict, Then Run

1. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:", isolation_level=None)
   conn.execute("CREATE TABLE t (x INTEGER)")
   conn.execute("BEGIN")
   conn.execute("INSERT INTO t VALUES (1)")
   conn.execute("ROLLBACK")
   print(conn.execute("SELECT COUNT(*) FROM t").fetchone()[0])
   ```
   *(The insert never committed — what's the count?)*

2. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (x INTEGER)")
   with conn:
       conn.execute("INSERT INTO t VALUES (1)")
   print(conn.execute("SELECT COUNT(*) FROM t").fetchone()[0])
   print(conn.in_transaction)
   ```
   *(The count — and is the connection still open?)*

3. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (x INTEGER)")
   conn.execute("INSERT INTO t VALUES (1)")          # note: no commit()
   print(conn.execute("SELECT COUNT(*) FROM t").fetchone()[0])
   ```
   *(Same connection, same statement — committed or not? What do you see, and why does it not contradict Part 1?)*

4. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
   conn.execute("INSERT INTO t VALUES (1, 'safe')")
   val = "1 OR 1=1"
   rows = conn.execute(f"SELECT * FROM t WHERE id = {val}").fetchall()   # 💥 glue
   print(rows)
   ```
   *(What came back — and what would the placeholder version return?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `0`. `ROLLBACK` removes the whole transaction; the insert never landed. This is the undo button for missing-WHERE disasters — *if* you're inside a transaction you haven't committed.
2. `1`, then `False`. The `with` block committed at exit; the connection is still open (`with conn:` is a transaction manager, not a closer). The count is 1 because the commit landed.
3. `1` — and the same connection sees its own uncommitted work (Part 1: provisional writes are "visible to this connection"). No contradiction: the *point* of the transaction is what OTHER connections see — and what survives a crash. This same script crashing before `commit()` would leave the table empty. Run it with a second connection to prove the invisibility: the second connection sees 0.
4. `[(1, 'safe')]` — `1 OR 1=1` glued into the SQL is always-true: the WHERE matched every row. The placeholder version binds the literal text `"1 OR 1=1"` as a value, which matches no integer id: `[]`. (This one is *numeric* injection — no quotes needed. Values of every type travel as parameters.)

</details>

---

## Part 6 — Cheat Sheet Summary

```python
conn = sqlite3.connect("app.db", isolation_level=None)   # manual: you BEGIN/COMMIT
conn.execute("BEGIN")
try:
    conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
    conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
    conn.execute("COMMIT")                                # both, or neither
except Exception:
    conn.execute("ROLLBACK")                              # the undo

# or — the shape real code uses (default isolation):
with conn:                                                # COMMIT at exit / ROLLBACK on error
    conn.execute(...)

# the security model, in one line:
conn.execute("SELECT id FROM users WHERE username = ? AND pw = ?", (u, p))
# values -> parameters. structure (table/column names, ASC/DESC) -> whitelists.
```

| Idea | One-line version |
|---|---|
| **Transaction** | BEGIN → provisional writes → COMMIT (all) or ROLLBACK (none) |
| **ACID** | atomic, consistent, isolated, durable — the four promises of COMMIT |
| `with conn:` | transaction manager — commits on success, rolls back on error, **does not close** |
| `isolation_level=None` | you own BEGIN/COMMIT; `""` (default) Python opens, you commit |
| Loop of N writes | inside one `with` block — commits once |
| **SQL injection** | glued values become SQL — `'; --'` ends the password check |
| **The fix** | placeholders always; structure from whitelists only |
| `BEGIN IMMEDIATE` | SQLite's polite queue for the write lock (cheatsheet §42) |

---

## Self-Check

- [ ] What are the four ACID promises, in your own words?
- [ ] What does `with conn:` do at the end of the block — both paths? Does it close the connection?
- [ ] When do you need `isolation_level=None`, and what does it change about BEGIN/COMMIT?
- [ ] The attacker's username `ana' --` — what does it do to the vulnerable query, character by character?
- [ ] What travels as parameters, and what travels as whitelists? (The one-line security model.)
- [ ] Why does the same connection see its own uncommitted writes, and what does a *second* connection see?

---

## 📚 Resources

- **Docs:** [Python `sqlite3` — transaction control](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.commit) — `isolation_level` and `autocommit`, from the source
- **Article:** [OWASP — SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) — Part 4, as the industry standard
- **YouTube:** [Computerphile — SQL Injection](https://www.youtube.com/watch?v=ciNHn38EyRc) — the attack on video
- **Docs:** [SQLite — locking and concurrency](https://www.sqlite.org/lockingv3.html) — when you reach `BEGIN IMMEDIATE`

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Roll back a transfer by hand with BEGIN/ROLLBACK, and prove both balances are untouched (Parts 1–2).
2. The `with conn:` block: success path commits, failure path rolls back — prove both (Part 2.1).
3. Watch the same connection see its own uncommitted write — and a second connection see nothing (Part 5.3).
4. Build the injection attack on a throwaway db: normal login, the `--` bypass, then kill it with placeholders (Part 4).
5. Run the audit `grep` from Part 4.3 over a deliberately vulnerable snippet file and read every hit.
