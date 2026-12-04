# DB Schema Add Column

Source: db_schema_add_column

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `add_plan_column(conn)` that evolves a live schema: `ALTER TABLE users ADD COLUMN plan TEXT NOT NULL DEFAULT 'free'` (users: `id, username`), then sets user 1's plan to `'pro'`, commits, and returns `[(id, plan)]` for all users ordered by id.

Expected function
```python
def add_plan_column(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT)")
conn.executemany("INSERT INTO users (username) VALUES (?)", [('ana',), ('bodhi',)])
print(add_plan_column(conn))
```

And its output :
```text
[(1, 'pro'), (2, 'free')]
```
