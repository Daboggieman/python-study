# DB Keyset Page

Source: db_keyset_page

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `next_page(conn, after_created, after_id, size)` returning a list of `id` values for published posts (`posts`: `id, title, views, published, created_at` — published is 0/1) strictly AFTER the cursor `(after_created, after_id)` in `(created_at, id)` order — the keyset pattern:

```sql
WHERE published = 1 AND (created_at > ? OR (created_at = ? AND id > ?))
ORDER BY created_at, id LIMIT ?
```

Expected function
```python
def next_page(conn, after_created, after_id, size):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, views INTEGER, published INTEGER, created_at TEXT)")
for i, ts in enumerate(["2026-11-01 09:00", "2026-11-02 10:00", "2026-11-03 11:00",
                        "2026-11-04 12:00", "2026-11-05 13:00"], start=1):
    conn.execute("INSERT INTO posts VALUES (?, ?, ?, ?, ?)", (i, f"p{i}", 10 * i, 1, ts))
print(next_page(conn, "2026-11-02 10:00", 2, 2))
```

And its output :
```text
[3, 4]
```
