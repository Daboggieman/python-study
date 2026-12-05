# DB Users With No Posts

Source: db_users_with_no_posts

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `users_without_posts(conn)` returning a list of `username` values for users who have written NO posts. Tables: `users (id, username)` and `posts (id, author_id, ...)`. Spell it with `NOT EXISTS` (immune to the NULL trap).

Expected function
```python
def users_without_posts(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT)")
conn.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER)")
conn.executemany("INSERT INTO users (username) VALUES (?)", [('ana',), ('bodhi',), ('dee',)])
conn.executemany("INSERT INTO posts (author_id) VALUES (?)", [(1,), (1,)])
print(users_without_posts(conn))
```

And its output :
```text
['bodhi', 'dee']
```
