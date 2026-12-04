# DB Soft Delete Unique

Source: db_soft_delete_unique

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `re_register(conn, email)` for the soft-delete world: the `users` table has `id INTEGER PRIMARY KEY, email TEXT NOT NULL, deleted_at TEXT` and a **partial unique index** `CREATE UNIQUE INDEX ... ON users (email) WHERE deleted_at IS NULL`. User with `email` exists but soft-deleted (deleted_at set): allow re-registering the same email by inserting a fresh row. Return the number of LIVING (deleted_at IS NULL) rows with that email — 1 proves both the index and the soft delete work. Commit as needed.

Expected function
```python
def re_register(conn, email):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL, deleted_at TEXT)")
conn.execute("CREATE UNIQUE INDEX idx_alive ON users (email) WHERE deleted_at IS NULL")
conn.execute("INSERT INTO users (email) VALUES ('a@x.com')")
conn.execute("UPDATE users SET deleted_at = '2026-12-01' WHERE email = 'a@x.com'")
print(re_register(conn, "a@x.com"))
```

And its output :
```text
1
```
