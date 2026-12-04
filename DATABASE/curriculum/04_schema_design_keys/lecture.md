# DATABASE 04: Schema Design — Keys & Constraints

**Prerequisite:** lessons 01–03 (you can insert, read, update, delete).
**By the end you will be able to:** design a schema that makes bad data *impossible* instead of unlikely — primary keys, the five constraints, foreign keys with real enforcement, one-to-many and many-to-many relationships, and the normalization move that kills duplicated data before it rots.

> **How to read this lesson.** Every code block is runnable. The engine's refusals (`IntegrityError`) are not obstacles — **each one is a bug your future program will never have.** Cause them on purpose.

---

## Part 0 — The One Problem This Lesson Solves

Your app grows: users write posts. The naive move is one big table:

| id | username | email        | post_title      | post_views |
|----|----------|--------------|-----------------|------------|
| 1  | ana      | ana@x.com    | Learning SQL    | 500        |
| 2  | ana      | ana@x.com    | Python tips     | 1200       |
| 3  | bodhi    | bodhi@x.com  | Hello world     | 10         |

Feel the wrongness: **ana's email is stored once per post.** Change her email and you must update every row — miss one and the table disagrees with *itself*. Store it wrong once at insert and the table contains a user who does not exist. These are called **update anomalies**, and they are the reason schema design is a skill and not a formality.

> **The core insight:** every fact is stored **exactly once**, at exactly one address. A user's email lives in the `users` table; a post references its author *by key*, never by copying the author's data. The schema's job is to make "stored twice" and "references nothing" impossible to write.

That insight has a name — **normalization** — and Part 5 walks it. First you need the tools it's built from: keys (Parts 1–2) and foreign keys (Parts 3–4).

---

## Part 1 — Primary Keys: The Address of a Row

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL)")
conn.executemany("INSERT INTO users (username) VALUES (?)", [("ana",), ("bodhi",)])
print(conn.execute("SELECT id, username FROM users").fetchall())
# [(1, 'ana'), (2, 'bodhi')]
```

You never assigned ids — the engine did. In SQLite, `INTEGER PRIMARY KEY` is a special, load-bearing phrase: **it is an alias for the rowid**, the integer every row secretly has anyway. Consequences worth knowing cold:

- Assignment is automatic (`max + 1`) and fast — no separate counter structure.
- The id is the physical address of the row: lookups by id are the fastest query SQLite can do.
- Delete the highest row and its id can be **reused** (lesson 03, Part 6). If ids must never repeat — URLs like `/users/4711` that may be bookmarked, event logs — add `AUTOINCREMENT` and the engine tracks the high-water mark forever.

Two rules for *choosing* a key:

1. **Surrogate beats natural.** A *natural* key is a real-world attribute that happens to be unique (email, national id). A *surrogate* key (`id`) exists only to be a key. Prefer surrogate — the real world changes emails; `id` never needs to change, so nothing referencing it ever breaks.
2. **Uniqueness of the natural attribute is still enforced — as a UNIQUE constraint**, not as the primary key (Part 2).

---

## Part 2 — The Five Constraints (The Bouncer)

Constraints are the schema's enforcement. Each one is one phrase in `CREATE TABLE`, and each one is a bug class deleted from your future:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("""
CREATE TABLE accounts (
    id       INTEGER PRIMARY KEY,                       -- 1. unique + non-null, automatic
    email    TEXT NOT NULL UNIQUE,                      -- 2. must exist  3. no two alike
    plan     TEXT NOT NULL DEFAULT 'free'
             CHECK (plan IN ('free', 'pro')),           -- 4. fill in   5. must be legal
    age      INTEGER CHECK (age IS NULL OR age >= 13)
)""")

ok = [
    ("a@x.com", "pro", 30),
    ("b@x.com", None, None),        # plan DEFAULTs to 'free'; age may be unknown
]
conn.executemany("INSERT INTO accounts (email, plan, age) VALUES (?, ?, ?)", ok)

for bad_sql, params in [
    ("INSERT INTO accounts (email) VALUES (?)", ("a@x.com",)),      # UNIQUE (email)
    ("INSERT INTO accounts (email, plan) VALUES (?, ?)", ("c@x.com", "gold")),  # CHECK
    ("INSERT INTO accounts (plan, age) VALUES ('pro', 5)", ()),     # CHECK (age)
    ("INSERT INTO accounts (plan, age) VALUES ('pro', 5)", ()),     # NOT NULL (email) — run to see
]:
    try:
        conn.execute(bad_sql, params)
    except sqlite3.IntegrityError as e:
        print("refused ->", e)
```

```text
refused -> UNIQUE constraint failed: accounts.email
refused -> CHECK constraint failed: plan IN ('free', 'pro')
refused -> CHECK constraint failed: age IS NULL OR age >= 13
refused -> NOT NULL constraint failed: accounts.email
```

All four refusals are the same exception — `sqlite3.IntegrityError` — with a message naming the exact constraint. That uniformity is a gift: one `except` clause in your Python catches every "the schema said no."

**The design question for every column is a question to you:** can this ever be unknown (`NULL`-able) or must it always exist (`NOT NULL`)? Default to `NOT NULL` — every nullable column is a branch your code must handle forever — and reach for `NULL` only when "unknown" is a real state (an optional age, a not-yet-shipped order date).

> **Predict:** why does `("b@x.com", None, None)` insert fine, when `plan` is `NOT NULL`?
> *(Answer in the footnote at the end of this part — check yourself first.)*

It inserts because you passed `None` for *age* (nullable — fine) but **omitted** `plan` entirely; `DEFAULT` fills an *omitted* column, not a `NULL` you explicitly handed it. `INSERT ... VALUES (?, NULL)` would refuse. Python's `None` and SQL's `NULL` travel together in placeholders — but omitting a column and passing NULL are different acts.

---

## Part 3 — Foreign Keys: Rows Pointing at Rows

The fix for Part 0's anomaly: two tables, and posts that *reference* their author:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("""
CREATE TABLE users (
    id       INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE
)""")
conn.execute("""
CREATE TABLE posts (
    id        INTEGER PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(id),
    title     TEXT NOT NULL,
    views     INTEGER NOT NULL DEFAULT 0
)""")
```

`REFERENCES users(id)` is the **foreign key** (FK): a promise that `author_id`, if present, names a real user. This is the *one-to-many* relationship — one user, many posts; each post has exactly one author — and it is the most common shape in every app you will ever build.

### 3.1 The gotcha that ruins people's week: enforcement is OFF by default

SQLite accepts `REFERENCES` in the schema and then, by default, **does not check it**. Watch:

```python
conn.execute("INSERT INTO posts (author_id, title) VALUES (?, ?)", (999, "orphan"))
print(conn.execute("SELECT author_id FROM posts").fetchall())   # [(999,)]  -- accepted!
```

No error. An orphan row — the exact thing the FK promised to prevent — inserted without a whisper. The switch is a per-connection pragma:

```python
conn.commit()                              # <- REQUIRED. See the trap below.
conn.execute("PRAGMA foreign_keys = ON")
conn.execute("INSERT INTO posts (author_id, title) VALUES (?, ?)", (998, "orphan 2"))
```

```text
sqlite3.IntegrityError: FOREIGN KEY constraint failed
```

**`PRAGMA foreign_keys = ON` — every connection, every time.** It is not stored in the file; it is a per-connection setting, so the pragma belongs in a one-line `open_db()` helper (lesson 06 builds exactly that). Forgetting it is the single most common SQLite bug in the wild.

And the trap hiding in that `commit()` — cause it deliberately, because it will eat your tests someday:

```python
conn.execute("INSERT INTO posts (author_id, title) VALUES (?, ?)", (999, "orphan"))   # txn opens
conn.execute("PRAGMA foreign_keys = ON")          # ... is a NO-OP. txn is open.
conn.execute("INSERT INTO posts (author_id, title) VALUES (?, ?)", (998, "orphan 2"))
# accepted! no error!
```

`PRAGMA foreign_keys` **does nothing inside an open transaction** — and with SQLite's default settings, your first `INSERT` already opened one. So "just run the pragma" fails silently whenever a write has happened first. The working patterns:

```python
# Pattern 1 — pragma immediately after connecting, before any write:
conn = sqlite3.connect("app.db")
conn.execute("PRAGMA foreign_keys = ON")

# Pattern 2 — end the open transaction first, then the pragma works:
conn.commit()
conn.execute("PRAGMA foreign_keys = ON")
```

The pragma is a per-connection setting, not a database property — every new connection starts with it OFF, even in the same file.

Two more pragma facts, since you'll debug them someday: `conn.execute("PRAGMA foreign_keys")` returns the current setting — `1` or `0` — useful for tests; and the pragma is a **no-op inside an open transaction**, which is the trap demonstrated above.

### 3.2 What happens to children when a parent dies: `ON DELETE`

```python
conn.execute("PRAGMA foreign_keys = ON")
# by default (NO ACTION): deleting a user with posts REFUSES:
try:
    conn.execute("DELETE FROM users WHERE id = 1")
except sqlite3.IntegrityError as e:
    print("default ->", e)          # FOREIGN KEY constraint failed
```

The default protects the children: you cannot delete a user who still has posts. Two alternatives change that, declared on the FK:

```sql
author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE   -- children die too
author_id INTEGER REFERENCES users(id)      ON DELETE SET NULL      -- children survive, detached
```

| Policy | On deleting the parent | Use when |
|---|---|---|
| *(default)* | refuse the delete | children are meaningless alone (a post with no author) |
| `CASCADE` | children deleted automatically | comments on a deleted post |
| `SET NULL` | children's FK becomes NULL | children outlive the link (order → deleted coupon) |

`CASCADE` is powerful and feared in equal measure — one `DELETE` can empty three tables. Declare it *deliberately*, and remember lesson 03's rule: rehearse with a `SELECT COUNT(*)` first.

---

## Part 4 — Many-to-Many: The Junction Table

Students and courses: a student takes many courses; a course holds many students. No column can store that — the answer is a **third table** whose job is only to hold the pairs:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.executescript("""
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE courses  (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE enrolments (
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id  INTEGER NOT NULL REFERENCES courses(id)  ON DELETE CASCADE,
    PRIMARY KEY (student_id, course_id)          -- composite PK: one row per pair, ever
)""")

conn.executemany("INSERT INTO students (name) VALUES (?)", [("ana",), ("bodhi",)])
conn.executemany("INSERT INTO courses (title) VALUES (?)", [("SQL",), ("Python",)])
conn.executemany("INSERT INTO enrolments VALUES (?, ?)", [(1, 1), (1, 2), (2, 1)])
conn.commit()

print(conn.execute("SELECT COUNT(*) FROM enrolments").fetchone()[0])   # 3
try:
    conn.execute("INSERT INTO enrolments VALUES (1, 1)")   # ana takes SQL... again?
except sqlite3.IntegrityError as e:
    print("refused ->", e)      # UNIQUE constraint failed: enrolments.student_id, enrolments.course_id
```

The composite primary key — two columns together as the key — gives you the "no duplicate pairs" rule for free. (Note the refusal is a *PRIMARY KEY* violation, not a foreign-key one — the composite key does this, no pragma required.)

**The anti-pattern this replaces**, because you will meet it in the wild: storing the relationship inside a column as `enrolled = "SQL,Python"`. It cannot be joined, cannot be counted, cannot be constrained — lesson 05's queries all become string surgery. A relationship is rows, not punctuation.

---

## Part 5 — Normalization: The Move, Then the Name

Part 0's big table violated the one-fact-one-place rule. The fix is a two-step move you will perform forever; the formal names (1NF, 2NF, 3NF) are just labels for how far you've walked it.

**Step 1 — no repeating groups: one value per cell.** A row `posts = "Learning SQL, Python tips"` (or columns `post1`, `post2`, `post3`) has no honest way to ask "how many posts does ana have?" Split each repeated thing into its **own row**: the one-to-many split of Part 3.

**Step 2 — every non-key column describes the key, the whole key, and nothing but the key.** In the big table, `email` describes *ana* — not the post row. Columns that belong to a different "thing" move to that thing's table, and a foreign key connects them. (`email` doesn't describe `post_views` either — same move.)

```text
BEFORE: one wide table                AFTER: two narrow tables + a key
+--+-----+-----------+------------+   users(id, username, email)
|id|name | email     | post_title |   posts(id, author_id -> users.id, title)
|--+-----+-----------+------------+   +----+-------+--------------+
| 1|ana  | ana@x.com | Learning   |   | id | title | author_id    |
| 2|ana  | ana@x.com | Python tips|   | 1  | Learning | 1         |
| 3|bodhi| bodhi@x.. | Hello world|   | 2  | Python   | 1         |
+--+-----+-----------+------------+   | 3  | Hello    | 2         |
email stored 2x, updateable wrongly   +----+-------+--------------+
                                      email stored once, joined on demand
```

The cost of normalization is a **join** to reassemble the pieces — that's lesson 05. The payoff is that no fact can disagree with itself. When *not* to normalize: derived values you'd sum on every page (store the total, update it carefully) and truly read-only blobs. Normalization is the default; denormalize with a nameable reason.

---

## Part 6 — Predict, Then Run

1. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY AUTOINCREMENT, v TEXT)")
   conn.executemany("INSERT INTO t (v) VALUES (?)", [("a",), ("b",)])
   conn.execute("DELETE FROM t WHERE id = 2")
   print(conn.execute("INSERT INTO t (v) VALUES ('c') RETURNING id").fetchone()[0])
   ```
   *(Lesson 03 said plain PKs can reuse — which word stops that?)*

2. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
   conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, p_id REFERENCES parent(id))")
   conn.execute("INSERT INTO child (p_id) VALUES (7)")
   ```
   *(Error or silence — and why?)*

3. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("CREATE TABLE t (plan TEXT NOT NULL DEFAULT 'free')")
   conn.execute("INSERT INTO t (plan) VALUES (NULL)")
   ```
   *(Same table, different act: omitted column vs explicit NULL.)*

4. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.execute("PRAGMA foreign_keys = ON")
   conn.execute("CREATE TABLE p (id INTEGER PRIMARY KEY)")
   conn.execute("CREATE TABLE c (id INTEGER PRIMARY KEY, p_id INTEGER REFERENCES p(id) ON DELETE CASCADE)")
   conn.execute("INSERT INTO p VALUES (1)")
   conn.execute("INSERT INTO c (p_id) VALUES (1)")
   conn.execute("DELETE FROM p WHERE id = 1")
   print(conn.execute("SELECT COUNT(*) FROM c").fetchone()[0])
   ```
   *(How many children survive a CASCADE delete?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `3`. `AUTOINCREMENT` keeps a high-water mark (in an internal `sqlite_sequence` table), so ids are never reused — the guarantee you want when ids leak into URLs and logs.
2. **Silence** — no error. `PRAGMA foreign_keys` was never turned on, so the REFERENCES clause is decorative. This is Part 3.1's gotcha; the fix is the pragma on every connection.
3. `IntegrityError: NOT NULL constraint failed: t.plan`. `DEFAULT` fills an **omitted** column; an explicit `NULL` is a value you supplied, and NULL is not `'free'`. (Contrast Part 2's `("b@x.com", None, None)`, which *omitted* `plan` — that's why it passed.)
4. `0`. `ON DELETE CASCADE` removed the child with the parent. Run the default-policy version and you get `IntegrityError` instead — the engine refuses to orphan the child.

</details>

---

## Part 7 — Cheat Sheet Summary

```python
conn.execute("""CREATE TABLE posts (
    id        INTEGER PRIMARY KEY,        -- surrogate key; AUTOINCREMENT to never reuse
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    email     TEXT NOT NULL UNIQUE,       -- natural key lives here, not as PK
    plan      TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')),
    age       INTEGER CHECK (age IS NULL OR age >= 13)
)""")
conn.execute("PRAGMA foreign_keys = ON")   # EVERY connection, BEFORE first statement
# junction table for many-to-many:
conn.execute("""CREATE TABLE enrolments (
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id  INTEGER NOT NULL REFERENCES courses(id)  ON DELETE CASCADE,
    PRIMARY KEY (student_id, course_id))""")
```

| Idea | One-line version |
|---|---|
| `INTEGER PRIMARY KEY` | the rowid alias — auto, fast, address-of-the-row |
| Surrogate vs natural key | `id` never changes; emails do — natural keys become UNIQUE constraints |
| The five constraints | PK / NOT NULL / UNIQUE / DEFAULT / CHECK — five bug classes, deleted |
| `IntegrityError` | one exception for every refusal — one except clause catches all |
| `REFERENCES` without the pragma | **decorative** — `PRAGMA foreign_keys = ON` every connection, and it's a no-op inside a txn |
| ON DELETE default vs CASCADE vs SET NULL | refuse / kill children / detach children |
| Junction table + composite PK | the only honest many-to-many; duplicates structurally impossible |
| Normalization | one fact, one place; the cost is a join (lesson 05) |

---

## Self-Check

- [ ] What does `INTEGER PRIMARY KEY` alias in SQLite, and what does AUTOINCREMENT change?
- [ ] Surrogate or natural key for `users.id` — and where does the email's uniqueness live?
- [ ] Name the five constraints and the bug class each one deletes.
- [ ] What must you execute on every connection before the FK enforcement is real — and when does that statement silently do nothing?
- [ ] Default ON DELETE behavior vs CASCADE vs SET NULL — when each?
- [ ] Why is `enrolled = "SQL,Python"` in a column never acceptable?

---

## 📚 Resources

- **Docs:** [SQLite — CREATE TABLE](https://www.sqlite.org/lang_createtable.html) — every constraint, from the source
- **Docs:** [SQLite — foreign keys](https://www.sqlite.org/foreignkeys.html) — Part 3 in full, including the pragma
- **Article:** [SQLite — rowid tables](https://www.sqlite.org/rowidtable.html) — why `INTEGER PRIMARY KEY` is special
- **YouTube:** [Database Design Course (FreeCodeCamp, first 3h)](https://www.youtube.com/watch?v=ztHopE5Wnpc) — normalization with many examples, when you want the formal version
- **Real Python:** [Data Management with Python, SQLite, and SQLAlchemy](https://realpython.com/python-sqlite-sqlalchemy/)

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Create the `accounts` table with all five constraints; trigger each refusal and read its message (Part 2).
2. Turn the FK pragma **off**, insert an orphan, then turn it **on** and watch the same insert fail (Part 3.1).
3. Test all three ON DELETE policies on identical parent/child pairs (Part 3.2).
4. Build the students/courses/enrolments junction; try the duplicate pair (Part 4).
5. Normalize the Part 0 wide table by hand on paper, then in SQL — and count where `email` lives afterwards (Part 5).
