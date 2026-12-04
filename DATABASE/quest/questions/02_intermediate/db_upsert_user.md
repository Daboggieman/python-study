# DB Upsert User

Source: db_upsert_user

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `upsert_plan(conn, username, plan)` that inserts the user if the username is new and updates their plan if it exists — ONE statement using `INSERT ... ON CONFLICT (username) DO UPDATE SET plan = excluded.plan` (the users table has `username TEXT UNIQUE`). Commit, and return the user's final plan as a string.

Expected function
```python
def upsert_plan(conn, username, plan):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, plan TEXT NOT NULL DEFAULT 'free')")
conn.execute("INSERT INTO users (username) VALUES ('dee')")
print(upsert_plan(conn, "dee", "pro"))
print(upsert_plan(conn, "ziggy", "free"))
```

And its output :
```text
pro
free
```
