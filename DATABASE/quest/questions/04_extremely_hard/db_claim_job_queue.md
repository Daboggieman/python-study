# DB Claim Job Queue

Source: db_claim_job_queue

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `claim_job(conn, worker)` implementing an atomic job claim on `jobs (id INTEGER PRIMARY KEY, status TEXT DEFAULT 'pending', worker TEXT, created_at TEXT)`. In ONE statement, set `status = 'running', worker = ?` for the oldest pending job — but ONLY if it is still pending (the conditional UPDATE makes the claim atomic; `rowcount` tells you if you won it). Commit, and return the claimed job's id, or `None` when the queue is empty.

Expected function
```python
def claim_job(conn, worker):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, status TEXT DEFAULT 'pending', worker TEXT, created_at TEXT)")
conn.executemany("INSERT INTO jobs (created_at) VALUES (?)",
                 [("2026-12-04 10:00",), ("2026-12-04 10:01",), ("2026-12-04 10:02",)])
print(claim_job(conn, "w1"))
print(claim_job(conn, "w2"))
print(claim_job(conn, "w1"))
conn.execute("UPDATE jobs SET status = 'done'")
print(claim_job(conn, "w1"))
```

And its output :
```text
1
2
3
None
```
