# DB Insert Many

Source: db_insert_many

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `bulk_insert(conn, rows)` where `rows` is a list of `(title, views)` tuples. Insert ALL of them with ONE `executemany` call (not a loop), commit, and return the total row count of the table.

Expected function
```python
def bulk_insert(conn, rows):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, views INTEGER)")
print(bulk_insert(conn, [("a", 1), ("b", 2), ("c", 3)]))
```

And its output :
```text
3
```
