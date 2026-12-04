# DB Fetch Titles

Source: db_fetch_titles

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `titles(conn)` that returns a list of the `title` values from the `posts` table (columns: `id`, `title`, `views`), one string per row, ordered by `id`. Use a single SELECT.

Expected function
```python
def titles(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, views INTEGER)")
conn.execute("INSERT INTO posts (title, views) VALUES ('alpha post', 500), ('beta post', 10)")
print(titles(conn))
```

And its output :
```text
['alpha post', 'beta post']
```
