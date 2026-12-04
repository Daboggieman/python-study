# DB Sessionize Events

Source: db_sessionize_events

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `sessions(conn, gap_seconds)` that groups an event log into sessions: a new session starts when an event is more than `gap_seconds` after the previous event **by the same user**. Table `events (id INTEGER PRIMARY KEY, user_id INTEGER, ts TEXT)` (ts is 'YYYY-MM-DD HH:MM:SS'). Return `[(user_id, session_no, hits)]` ordered by user_id then session_no — session_no starts at 0 per user. The pattern: LAG + a named WINDOW + a cumulative SUM.

Expected function
```python
def sessions(conn, gap_seconds):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER, ts TEXT)")
conn.executemany("INSERT INTO events (user_id, ts) VALUES (?, ?)",
                 [(1, "2026-12-04 10:00:00"), (1, "2026-12-04 10:20:00"),
                  (1, "2026-12-04 11:00:00"), (2, "2026-12-04 10:00:00"),
                  (2, "2026-12-04 14:00:00")])
print(sessions(conn, 1800))
```

And its output :
```text
[(1, 0, 2), (1, 1, 1), (2, 0, 1), (2, 1, 1)]
```
