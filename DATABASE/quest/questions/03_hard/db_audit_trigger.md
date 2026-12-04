# DB Audit Trigger

Source: db_audit_trigger

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `audit_updates(conn)` that creates an audit trail: table `posts_audit (id INTEGER PRIMARY KEY, post_id INTEGER, op TEXT)` and a trigger `posts_audit_update AFTER UPDATE ON posts` inserting `(NEW.id, 'UPDATE')` on every update (posts: `id, title, views`). Then perform `UPDATE posts SET views = views + 1 WHERE id = 1` (seed: one post id 1), commit, and return the audit rows as `[(post_id, op)]`.

Expected function
```python
def audit_updates(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, views INTEGER)")
conn.execute("INSERT INTO posts (title, views) VALUES ('a', 500)")
print(audit_updates(conn))
```

And its output :
```text
[(1, 'UPDATE')]
```
