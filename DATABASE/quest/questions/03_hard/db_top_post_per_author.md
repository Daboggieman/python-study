# DB Top Post Per Author

Source: db_top_post_per_author

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `top_post_per_author(conn)` returning `[(username, title, views)]` — each author's single most-viewed post — from `users (id, username)` and `posts (id, author_id, title, views)`. Join, then `ROW_NUMBER() OVER (PARTITION BY author_id ORDER BY views DESC)` in a subquery, keep `rn = 1`. Order the result by username.

Expected function
```python
def top_post_per_author(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT)")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT, views INTEGER)")
conn.executemany("INSERT INTO users (username) VALUES (?)", [('ana',), ('bodhi',)])
conn.executemany("INSERT INTO posts (author_id, title, views) VALUES (?, ?, ?)",
                 [(1, 'Learning SQL', 500), (1, 'Python tips', 1200), (2, 'Hello world', 10)])
print(top_post_per_author(conn))
```

And its output :
```text
[('ana', 'Python tips', 1200), ('bodhi', 'Hello world', 10)]
```
