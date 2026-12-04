# DB Create and Insert

Source: db_create_and_insert

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write a function `build(conn)` that receives an open sqlite3 connection. Create the table `words` with columns `id INTEGER PRIMARY KEY` and `word TEXT NOT NULL`, then insert the words `alpha` and `beta` using `?` placeholders, and return `fetchall()` of all rows.

Expected function
```python
def build(conn):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
print(build(conn))
```

And its output :
```text
[(1, 'alpha'), (2, 'beta')]
```
