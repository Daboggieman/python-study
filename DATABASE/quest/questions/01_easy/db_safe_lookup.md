# DB Safe Lookup

Source: db_safe_lookup

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `find_user(conn, username)` that returns the `(id, username)` of the user with that username from `users` — using a `?` placeholder (NEVER an f-string) — or `None` when there is no such user.

Expected function
```python
def find_user(conn, username):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT)")
conn.execute("INSERT INTO users (username) VALUES ('ana')")
print(find_user(conn, "ana"))
print(find_user(conn, "ghost"))
```

And its output :
```text
(1, 'ana')
None
```
