# DB Count By Plan

Source: db_count_by_plan

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `count_by_plan(conn)` returning a list of `(plan, count)` — one row per distinct plan in `users`, smallest plan name first. Aggregation: one GROUP BY.

Expected function
```python
def count_by_plan(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, plan TEXT)")
conn.executemany("INSERT INTO users (username, plan) VALUES (?, ?)",
                 [('a', 'pro'), ('b', 'free'), ('c', 'pro'), ('d', 'free')])
print(count_by_plan(conn))
```

And its output :
```text
[('free', 2), ('pro', 2)]
```
