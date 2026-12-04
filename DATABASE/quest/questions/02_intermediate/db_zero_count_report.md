# DB Zero Count Report

Source: db_zero_count_report

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `post_report(conn)` returning `[(username, posts, total_views)]` for ALL users — including those with zero posts, who must appear as `(name, 0, 0)`. Tables: `users (id, username)` and `posts (id, author_id, title, views)`. The pattern: LEFT JOIN + `COUNT(p.id)` (not COUNT(*)) + `COALESCE(SUM(...), 0)`, ordered by total views DESC then username.

Expected function
```python
def post_report(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT)")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT, views INTEGER)")
conn.executemany("INSERT INTO users (username) VALUES (?)", [('ana',), ('bodhi',), ('dee',)])
conn.executemany("INSERT INTO posts (author_id, title, views) VALUES (?, ?, ?)",
                 [(1, 'x', 500), (1, 'y', 300), (2, 'z', 10)])
print(post_report(conn))
```

And its output :
```text
[('ana', 2, 800), ('bodhi', 1, 10), ('dee', 0, 0)]
```
