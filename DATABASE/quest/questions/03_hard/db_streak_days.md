# DB Streak Days

Source: db_streak_days

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `streaks(conn)` returning `[(author_id, start, end, days)]` — each author's streaks of consecutive posting days. Tables: `posts (id, author_id, created_at TEXT)`. The trick (SQLite spelling): `CAST(julianday(d) AS INTEGER) - ROW_NUMBER() OVER (PARTITION BY author_id ORDER BY d)` is constant inside a streak; group by it. Order by author_id then start.

Expected function
```python
def streaks(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER, created_at TEXT)")
for ts in ["2026-11-01 09:00", "2026-11-02 10:00", "2026-11-04 12:00", "2026-11-05 09:00"]:
    conn.execute("INSERT INTO posts (author_id, created_at) VALUES (1, ?)", (ts,))
print(streaks(conn))
```

And its output :
```text
[(1, '2026-11-01', '2026-11-02', 2), (1, '2026-11-04', '2026-11-05', 2)]
```
