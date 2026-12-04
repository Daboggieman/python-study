# DB Top N By Views

Source: db_top_n_by_views

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `top_n(conn, n)` returning a list of `(title, views)` for the `n` most-viewed **published** posts (`posts` has columns `id, author_id, title, views, published` — 1 means published), highest views first. Two clauses do the work.

Expected function
```python
def top_n(conn, n):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT, views INTEGER, published INTEGER)")
conn.executemany("INSERT INTO posts (author_id, title, views, published) VALUES (?, ?, ?, ?)",
                 [(1, 'a', 500, 1), (1, 'b', 900, 1), (1, 'draft', 1000, 0)])
print(top_n(conn, 2))
```

And its output :
```text
[('b', 900), ('a', 500)]
```
