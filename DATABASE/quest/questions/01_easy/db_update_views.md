# DB Update Views

Source: db_update_views

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `bump_views(conn, post_id, n)` that adds `n` to the `views` of post `post_id` in the `posts` table — with ONE computed UPDATE (no SELECT first). Commit, and return `cur.rowcount` (1 when the post exists, 0 when it does not).

Expected function
```python
def bump_views(conn, post_id, n):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, views INTEGER)")
conn.execute("INSERT INTO posts (title, views) VALUES ('a', 500)")
print(bump_views(conn, 1, 5))
print(bump_views(conn, 99, 5))
```

And its output :
```text
1
0
```
