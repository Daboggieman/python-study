# DB Junction Enrol

Source: db_junction_enrol

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `enrol(conn, student_id, course_id)` that inserts one row into the junction table `enrolments (student_id INTEGER, course_id INTEGER, PRIMARY KEY (student_id, course_id))` and commits. Return `True` on success; catch `sqlite3.IntegrityError` and return `False` when the pair is already enrolled (the composite PK refusing a duplicate).

Expected function
```python
def enrol(conn, student_id, course_id):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("""CREATE TABLE enrolments (
    student_id INTEGER, course_id INTEGER, PRIMARY KEY (student_id, course_id))""")
print(enrol(conn, 1, 1))
print(enrol(conn, 1, 2))
print(enrol(conn, 1, 1))
```

And its output :
```text
True
True
False
```
