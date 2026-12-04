# DB Delete Row

Source: db_delete_row

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `delete_post(conn, post_id)` that deletes post `post_id` from `posts` (a `WHERE` is mandatory!), commits, and returns `cur.rowcount` (1 if a row was removed, 0 otherwise).

Expected function
```python
def delete_post(conn, post_id):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT)")
conn.execute("INSERT INTO posts (title) VALUES ('a')")
print(delete_post(conn, 1))
print(delete_post(conn, 1))
```

And its output :
```text
1
0
```
