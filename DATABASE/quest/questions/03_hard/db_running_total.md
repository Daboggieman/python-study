# DB Running Total

Source: db_running_total

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `running_totals(conn)` returning `[(id, running)]` — a cumulative sum of `views` ordered by `id` — from the `posts` table (columns: `id, title, views`). One window function, every row kept (GROUP BY cannot do this).

Expected function
```python
def running_totals(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, views INTEGER)")
conn.executemany("INSERT INTO posts (views) VALUES (?)", [(500,), (1200,), (0,)])
print(running_totals(conn))
```

And its output :
```text
[(1, 500), (2, 1700), (3, 1700)]
```
