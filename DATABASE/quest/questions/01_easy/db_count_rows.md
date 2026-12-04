# DB Count Rows

Source: db_count_rows

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `count_users(conn)` that returns the number of rows in `users` as an int — one SELECT, and remember the single-value fetch.

Expected function
```python
def count_users(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
conn.executemany("INSERT INTO users (name) VALUES (?)", [("a",), ("b",), ("c",), ("d",)])
print(count_users(conn))
```

And its output :
```text
4
```
