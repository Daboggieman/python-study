# DATABASE 05: Joins & Aggregation — Asking Real Questions

**Prerequisite:** lesson 04 (you can design two tables connected by a foreign key).
**By the end you will be able to:** reassemble normalized tables with joins, keep the left side with LEFT JOIN, aggregate with GROUP BY and the five aggregates, filter groups with HAVING (and know why WHERE can't), and nest queries with subqueries — the working set for every real reporting question.

> **How to read this lesson.** Every code block is runnable. The seed is the users/posts pair from lesson 04 — a two-table schema, which is exactly the shape joins exist for.

---

## Part 0 — The One Problem This Lesson Solves

Lesson 04's payoff: every fact stored once. The bill for that: **the facts are in two tables, and your question is about one screen.** "Username and their post titles" is a question about users *and* posts — neither table can answer it alone. The wide table of lesson 04 answered it instantly (all the data in one place) and was wrong for every deeper reason.

> **The core insight:** a JOIN reassembles what normalization split apart — and the *key* is the seam. `JOIN posts ON posts.author_id = users.id` says: for each pair of rows where the foreign key names the primary key, glue them into one wide row.

The seed, once, for the whole lesson:

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.executescript("""
CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, plan TEXT NOT NULL DEFAULT 'free');
CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL REFERENCES users(id),
                    title TEXT NOT NULL, views INTEGER NOT NULL DEFAULT 0);
CREATE TABLE comments (id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES posts(id),
                       user_id INTEGER NOT NULL REFERENCES users(id), body TEXT NOT NULL);
""")
conn.executemany("INSERT INTO users (id, username, plan) VALUES (?, ?, ?)",
                 [(1, 'ana', 'pro'), (2, 'bodhi', 'free'), (3, 'cyrus', 'pro'), (4, 'dee', 'free')])
conn.executemany("INSERT INTO posts (id, author_id, title, views) VALUES (?, ?, ?, ?)",
                 [(1, 1, 'Learning SQL', 500), (2, 1, 'Python tips', 1200), (3, 1, 'draft', 0),
                  (4, 2, 'Hello world', 10), (5, 3, 'Window functions', 800)])
conn.commit()
```

Dee has no posts. That absence is load-bearing — keep it in mind for Part 2.

---

## Part 1 — INNER JOIN: the reassembly

```python
rows = conn.execute("""
    SELECT u.username, p.title, p.views
    FROM users u
    JOIN posts p ON p.author_id = u.id
    ORDER BY p.views DESC
""").fetchall()
for r in rows:
    print(f"  {r['username']:6} {r['title']:18} {r['views']}")
```

```text
  bodhi  Hello world        10
  ana    draft              0
  ana    Learning SQL       500
  ana    Window functions   800
  cyrus  Python tips        1200
```

Read the SQL as a paragraph: *"from the pairing of users and posts where the post's `author_id` names the user's `id`, show username, title, views."* The letters `u` and `p` are **aliases** — short names for the tables, mandatory in real queries (without them every column reference needs the full table name). Dee never appears: an **INNER** JOIN keeps only the pairs that exist, and dee has no posts to pair with.

**Predict:** how many rows does the query return if ana has 3 posts, bodhi 1, cyrus 1, dee 0?
`5` — one output row per *pair*, not per user. The join is a pairing machine; the output is the pairs.

---

## Part 2 — LEFT JOIN: keep the left side

INNER JOIN hides users with no posts — but "all users *including* those with zero posts" is the more common question in the wild:

```python
rows = conn.execute("""
    SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total_views
    FROM users u
    LEFT JOIN posts p ON p.author_id = u.id
    GROUP BY u.id, u.username
    ORDER BY total_views DESC
""").fetchall()
for r in rows:
    print(f"  {r['username']:6} posts={r['posts']} views={r['total_views']}")
```

```text
  ana    posts=3 views=1700
  cyrus  posts=1 views=800
  bodhi  posts=1 views=10
  dee    posts=0 views=0
```

`LEFT JOIN` keeps every row of the **left** table (users) even when no post pairs with it — the missing columns come back as NULL, the missing *count* as 0. Three moves in that query deserve their own lines, because together they are the single most-reused reporting pattern in SQL:

1. **`COUNT(p.id)`, not `COUNT(*)`.** `COUNT(*)` counts *rows* — and a LEFT JOIN gives dee one row (all NULLs). `COUNT(p.id)` counts non-NULL values of the joined column — dee's NULL contributes nothing. Same table, different question: `COUNT(*)` would say dee has 1 post.
2. **`COALESCE(SUM(...), 0)`.** Dee's SUM is NULL (no rows to sum); `COALESCE(x, 0)` turns "no value" into `0`. A summary line saying `views=None` is a bug your users will report as "the app shows None".
3. **`GROUP BY u.id, u.username`.** The rule (Part 3) says: group by every column you SELECT that isn't an aggregate. Grouping by the id and displaying the username pairs with it.

### 2.1 The anti-join: finding what is NOT there

"Which users have never written a post?" — the pattern is LEFT JOIN + IS NULL:

```python
rows = conn.execute("""
    SELECT u.username
    FROM users u
    LEFT JOIN posts p ON p.author_id = u.id
    WHERE p.id IS NULL
""").fetchall()
print([r["username"] for r in rows])     # ['dee']
```

The NULL from the failed pairing *is* the signal: where no post matched, `p.id` is NULL. This shape — LEFT JOIN, filter the NULLs — answers every "find the ones without X" question you will ever be asked. (`NOT EXISTS` is the other spelling — Part 5.)

---

## Part 3 — GROUP BY: collapse rows into summaries

```python
rows = conn.execute("""
    SELECT author_id, COUNT(*) AS n, SUM(views) AS total, AVG(views) AS avg_views,
           MIN(views) AS least, MAX(views) AS best
    FROM posts
    GROUP BY author_id
""").fetchall()
for r in rows:
    print(f"  author {r['author_id']}: {r['n']} posts, {r['total']} total, avg {r['avg_views']:.0f}")
```

```text
  author 1: 3 posts, 1700 total, avg 567
  author 2: 1 posts, 10 total, avg 10
  author 3: 1 posts, 1 total, avg 800
```

`GROUP BY author_id` collapses the rows into one **group per author**; the aggregates summarize each group. Five aggregates cover almost everything: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`.

**The one rule that produces half of all SQL errors:** every column you SELECT must be either **inside an aggregate** or **in the GROUP BY**. `SELECT username, COUNT(*) FROM posts GROUP BY author_id` — what username would a group of three posts have? Undefined; SQLite picks one arbitrarily; PostgreSQL refuses outright. Group by the key (`author_id`), and if you need the name, join it in and group by both (`GROUP BY u.id, u.username` — Part 2's pattern).

---

## Part 4 — HAVING: filtering groups

WHERE filters *rows* — before grouping. To filter *groups* ("only authors with 2+ posts"), the clause is **HAVING**, and it runs after:

```python
rows = conn.execute("""
    SELECT u.username, COUNT(p.id) AS posts
    FROM users u LEFT JOIN posts p ON p.author_id = u.id
    GROUP BY u.id, u.username
    HAVING COUNT(p.id) >= 2
""").fetchall()
print([r["username"] for r in rows])     # ['ana']
```

| Clause | Filters | Runs | Can use aggregates? |
|---|---|---|---|
| `WHERE` | individual rows | before grouping | no |
| `HAVING` | whole groups | after grouping | yes |

The order of operations is worth having once: `FROM` → `JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`. Every clause can only see what the previous one produced — which is why WHERE can't see aggregates (groups don't exist yet) and HAVING can.

---

## Part 5 — Subqueries: a query inside a query

Three shapes, one at a time:

```python
# 1. Scalar — a single value used where a value belongs:
rows = conn.execute("""
    SELECT title, views FROM posts
    WHERE views > (SELECT AVG(views) FROM posts)
""").fetchall()

# 2. IN — membership in a computed set:
rows = conn.execute("""
    SELECT username FROM users
    WHERE id IN (SELECT author_id FROM posts WHERE views > 700)
""").fetchall()

# 3. EXISTS — the anti-join, spelled as a question:
rows = conn.execute("""
    SELECT username FROM users u
    WHERE NOT EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id)
""").fetchall()
print([r["username"] for r in rows])     # ['dee']
```

`EXISTS` asks "does at least one matching row exist?" and stops at the first — it is usually the clearest spelling of "the ones without X", and it cannot be confused by NULLs the way `IN` can (the `NOT IN` + NULL trap is a classic: `NOT IN (1, 2, NULL)` matches *nothing*, because NULL comparisons are never true). **Prefer `NOT EXISTS` for "not in" questions** — same answer, no trap.

---

## Part 6 — Predict, Then Run

1. ```python
   import sqlite3
   conn = sqlite3.connect(":memory:")
   conn.executescript("""
   CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);
   CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER, views INTEGER);
   INSERT INTO users VALUES (1, 'ana'), (2, 'bo');
   INSERT INTO posts VALUES (1, 1, 500), (2, 1, 300);
   """)
   rows = conn.execute("""
       SELECT u.name, COUNT(p.id) FROM users u
       LEFT JOIN posts p ON p.author_id = u.id GROUP BY u.id""").fetchall()
   print(rows)
   ```
   *(Two rows — what counts, and what would COUNT(*) give bo instead?)*

2. ```python
   # same seed as above
   rows = conn.execute("""
       SELECT u.name FROM users u
       LEFT JOIN posts p ON p.author_id = u.id
       WHERE p.id IS NULL""").fetchall()
   print(rows)
   ```

3. ```python
   # same seed
   rows = conn.execute("SELECT author_id, SUM(views) FROM posts GROUP BY author_id").fetchall()
   print(rows)
   ```
   *(What shape, and which author appears even though... check the seed.)*

4. ```python
   # same seed
   try:
       rows = conn.execute("SELECT name, COUNT(*) FROM posts GROUP BY author_id").fetchall()
   except Exception as e:
       print(type(e).__name__, e)
   ```
   *(Does SQLite refuse, or quietly answer something meaningless?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `[('ana', 2), ('bo', 0)]`. `COUNT(p.id)` counts non-NULL joined values: ana 2, bo 0. `COUNT(*)` would count bo's one all-NULL row and say **1** — the classic lie (Part 2.1).
2. `[('bo',)]` — the anti-join: the user whose pairing produced nothing. `p.id IS NULL` is only true where no post matched.
3. `[(1, 800), (2, 300)]` — one row per group. (Author 1 has two posts: 500+300=800.) The shape is always (group key, aggregates) — one row per group.
4. **No exception** — SQLite quietly returns `[(  'ana', 2)]`-shaped nonsense: it picks an arbitrary `name` from the group. PostgreSQL raises `column must appear in the GROUP BY clause`. SQLite's silence is why the rule matters more here: the engine won't catch it, so you must.

</details>

---

## Part 7 — Cheat Sheet Summary

```python
# INNER: only pairs that exist
conn.execute("SELECT u.username, p.title FROM users u JOIN posts p ON p.author_id = u.id")
# LEFT: every left row, NULL-padded + the zero-count pattern
conn.execute("""
  SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total
  FROM users u LEFT JOIN posts p ON p.author_id = u.id
  GROUP BY u.id, u.username""")
# anti-join: who has none
conn.execute("""
  SELECT u.username FROM users u LEFT JOIN posts p ON p.author_id = u.id
  WHERE p.id IS NULL""")
# groups: filter rows with WHERE, filter groups with HAVING
conn.execute("""... GROUP BY author_id HAVING COUNT(*) >= 2 ...""")
# subqueries: scalar / IN / EXISTS
conn.execute("SELECT title FROM posts WHERE views > (SELECT AVG(views) FROM posts)")
```

| Idea | One-line version |
|---|---|
| **JOIN ... ON key** | reassemble normalized tables; output is one row per *pair* |
| Aliases (`u`, `p`) | short table names — write them like you breathe |
| **LEFT JOIN** | keep the left side; missing right = NULL |
| `COUNT(col)` vs `COUNT(*)` | non-NULL values vs rows — LEFT JOIN + zero-counts needs the first |
| `COALESCE(x, 0)` | turn NULL into 0 in summaries |
| Anti-join | LEFT JOIN + `WHERE right.id IS NULL` — the "has no X" pattern |
| The GROUP BY rule | every SELECTed column is aggregated or grouped — or nonsense |
| `WHERE` vs `HAVING` | rows before grouping vs groups after |
| `NOT EXISTS` > `NOT IN` | same answer; immune to the NULL trap |

---

## Self-Check

- [ ] What does an INNER JOIN output one row *per*? And a LEFT JOIN guarantee about the left table?
- [ ] Why does the zero-count pattern use `COUNT(p.id)` — what does `COUNT(*)` count for a user with no posts?
- [ ] State the one GROUP BY rule that produces most SQL errors.
- [ ] WHERE vs HAVING — what does each filter, and when does each run?
- [ ] Which anti-join spelling is immune to the NULL trap?
- [ ] What does `COALESCE(SUM(x), 0)` fix?

---

## 📚 Resources

- **W3Schools:** [SQL Joins](https://www.w3schools.com/sql/sql_join.asp) — the visual Venn-diagram page
- **Docs:** [SQLite — SELECT grammar](https://www.sqlite.org/lang_select.html#groupby) — GROUP BY, HAVING, and the clause order, from the source
- **Article:** [Real Python — Python SQL](https://realpython.com/python-sqlite-sqlalchemy/) — joins from Python, in the capstone section
- **YouTube:** [Corey Schafer — SQLite Tutorial](https://www.youtube.com/watch?v=pd-0G0MigUA) — includes a join walkthrough

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. INNER JOIN posts to users, ordered by views (Part 1).
2. The zero-count pattern with LEFT JOIN + COUNT(p.id) + COALESCE — dee must appear with 0 (Part 2).
3. The anti-join two ways: LEFT JOIN + IS NULL, and NOT EXISTS — same answer (Parts 2.1, 5).
4. GROUP BY + the five aggregates per author (Part 3).
5. HAVING: only authors with 2+ posts; then the same with WHERE — and watch it mean something else (Part 4).
