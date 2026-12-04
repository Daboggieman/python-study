# 🗄️ DATABASE Cheatsheet

A one-page reference for this module. Pairs with `DATABASE/curriculum/` (lessons) and `DATABASE/quest/` (practice). For the deep, exhaustive SQL reference — 58 sections, every SQLite claim machine-verified — see [`RESOURCES/sql_cheatsheet.md`](../RESOURCES/sql_cheatsheet.md).

---

## 1. The Map

| Engine | Class | Ships with Python | Used for |
|---|---|---|---|
| **SQLite** | embedded (a file) | **yes** (`sqlite3`) | lessons 01–06, local apps, tests |
| **PostgreSQL** | client–server | no (`psycopg`) | the production default |
| **MySQL** | client–server | no (`pymysql`) | WordPress-era stacks |
| **MongoDB** | document NoSQL | no (`pymongo`) | catalogs, flexible shapes |
| **Redis** | key-value NoSQL | no (`redis-py`) | cache, sessions, queues |

The default: **relational, until you can name the reason for something else.**

## 2. sqlite3 — The Daily Driver

```python
import sqlite3
conn = sqlite3.connect("app.db")            # or ":memory:" for throwaway
conn.row_factory = sqlite3.Row              # rows addressable by NAME — set it once

conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, plan TEXT)")
cur = conn.execute("INSERT INTO users (name) VALUES (?)", ("ana",))
conn.commit()                               # writes are not real until committed

row = conn.execute("SELECT * FROM users WHERE id = ?", (1,)).fetchone()   # None if absent
rows = conn.execute("SELECT * FROM users").fetchall()                     # [] if absent
for r in conn.execute("SELECT id, name FROM users"):    # lazy iteration
    print(r["name"])
conn.close()
```

## 3. Values → Parameters, Always

```python
conn.execute("SELECT * FROM users WHERE name = ?", (name,))     # ? positional
conn.execute("... WHERE name = :name", {"name": name})          # :name labels
# NEVER: f"... WHERE name = '{name}'"    ← SQL injection (lesson 06)
```

| Gotcha | Truth |
|---|---|
| `(name)` vs `(name,)` | the comma makes the tuple; a bare string is a sequence of CHARACTERS |
| 1-char string as params | works silently — explodes with 2+ chars |
| multi-char string | `ProgrammingError: Incorrect number of bindings supplied` |

## 4. CRUD + Receipts

```python
cur = conn.execute("INSERT INTO users (name) VALUES (?)", ("ana",))
new_id = cur.lastrowid                            # or INSERT ... RETURNING id
conn.executemany("INSERT ...", list_of_tuples)    # bulk: one prepared statement
cur = conn.execute("UPDATE posts SET views = views + 1 WHERE id = ?", (pid,))
assert cur.rowcount == 1                          # the receipt: rows actually touched
cur = conn.execute("DELETE FROM users WHERE id = ?", (uid,))
```

- `UPDATE`/`DELETE` without `WHERE`: legal, total, silent — write the WHERE first, rehearse with `SELECT COUNT(*)`.
- `SET x = x + 1` in SQL: atomic — beats read-modify-write (race).

## 5. Schema: Keys & Constraints

```sql
CREATE TABLE posts (
    id        INTEGER PRIMARY KEY,        -- the rowid alias; AUTOINCREMENT = never reused
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    email     TEXT NOT NULL UNIQUE,       -- natural key lives as UNIQUE, not PK
    plan      TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro'))
);
```

- **The five constraints:** PK / NOT NULL / UNIQUE / DEFAULT / CHECK — five bug classes, deleted.
- `IntegrityError` = one exception for every refusal.
- **`PRAGMA foreign_keys = ON` on EVERY connection, before the first statement** — it's off by default, and a no-op inside an open transaction.
- ON DELETE: *(default)* refuse / `CASCADE` kill children / `SET NULL` detach.
- Junction table + composite PK = the only honest many-to-many.

## 6. Joins & Aggregation

```sql
-- INNER: only pairs that exist
SELECT u.username, p.title FROM users u JOIN posts p ON p.author_id = u.id;
-- LEFT + the zero-count pattern (dee with 0 posts appears as 0, not 1):
SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total
FROM users u LEFT JOIN posts p ON p.author_id = u.id
GROUP BY u.id, u.username;
-- anti-join ("who has none"):
SELECT u.username FROM users u LEFT JOIN posts p ON p.author_id = u.id
WHERE p.id IS NULL;
-- filter rows with WHERE, filter GROUPS with HAVING:
SELECT author_id FROM posts GROUP BY author_id HAVING COUNT(*) >= 2;
```

- **The GROUP BY rule:** every SELECTed column is aggregated or grouped — or nonsense.
- `COUNT(col)` counts non-NULL values; `COUNT(*)` counts rows — LEFT JOIN needs the first.
- `NOT EXISTS` beats `NOT IN` (NULL trap).

## 7. Transactions & Safety

```python
with conn:                          # COMMIT at exit / ROLLBACK on error — does NOT close
    conn.execute(...)               # all statements in the block = one unit
```

| Mode | Who owns BEGIN/COMMIT |
|---|---|
| `isolation_level=None` | **you** — `BEGIN`, `COMMIT`, `ROLLBACK` by hand |
| `""` (default) | Python opens before writes; you `commit()` |

- ACID: atomic, consistent, isolated, durable.
- The security model: **values → parameters; structure (table/column names, ASC/DESC) → whitelists.**

## 8. Beyond SQLite

```python
# psycopg 3 (lesson 07): same SQL, %s placeholders, no autocommit by default
import psycopg
with psycopg.connect(dsn) as conn, conn.cursor() as cur:
    cur.execute("SELECT id FROM users WHERE name = %s", ("ana",))
    cur.fetchone()

# MongoDB (lesson 10): documents, no JOIN, _id = PK
from pymongo import MongoClient
db = MongoClient("mongodb://localhost:27017/")["shop"]
db.products.find_one({"sku": "x"})
db.products.update_one({"sku": "x"}, {"$set": {"price": 27}}, upsert=True)
db.products.aggregate([{"$group": {"_id": "$kind", "n": {"$sum": 1}}}])

# Redis (lesson 11): KV + TTL, rides NEXT TO your database
import redis
r = redis.Redis(decode_responses=True)
r.set("user:1", payload, ex=60)       # TTL — values that remove themselves
r.get("user:1"); r.incr("hits"); r.expire("hits", 60)
```

## 9. Dialect Quick Table

| Task | SQLite | PostgreSQL |
|---|---|---|
| Auto PK | `INTEGER PRIMARY KEY` | `GENERATED ALWAYS AS IDENTITY` |
| Placeholders | `?` / `:name` | `%s` / `%(name)s` |
| Boolean | `0`/`1` | `BOOLEAN` `true`/`false` |
| Timestamps | `TEXT` + `datetime('now')` | `TIMESTAMPTZ` + `now()` |
| Upsert | `ON CONFLICT ... DO UPDATE` | same |
| Current ts | `datetime('now')` | `now()` |
| Case-insensitive LIKE | `LIKE` (ASCII) | `ILIKE` |
| JSON | `TEXT` + JSON1 | `JSONB` (indexed) |
| FK enforcement | off until `PRAGMA foreign_keys=ON` | on |

## 10. The Five Habits This Module Teaches

1. **Placeholders, always** — values are parameters, structure is whitelists.
2. **`PRAGMA foreign_keys = ON`** — every connection, first statement.
3. **`row_factory = sqlite3.Row`** — names, not positions.
4. **Read your receipts** — `rowcount`, `lastrowid`, empty-result shapes.
5. **Write the WHERE first** — rehearse destructive SQL with `SELECT COUNT(*)`.
