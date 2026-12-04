# DB Row To Dict

Source: db_row_to_dict

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `user_dict(conn, user_id)` that fetches one user from `users` (columns: `id`, `username`, `plan`) by id using a `?` placeholder, and returns it as a **dict** (not a tuple) — or `None` when no such user exists.

Expected function
```python
def user_dict(conn, user_id):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, plan TEXT)")
conn.execute("INSERT INTO users (username, plan) VALUES ('ana', 'pro')")
print(user_dict(conn, 1))
print(user_dict(conn, 99))
```

And its output :
```text
{'id': 1, 'username': 'ana', 'plan': 'pro'}
None
```
