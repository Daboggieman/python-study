# DATABASE Solution 01: What Is a Database
# The reference implementation of exercises.py. Run: python3 solution.py

import os
import sqlite3
import tempfile


def exercise_1_memory_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, pages INTEGER)")
    conn.execute("INSERT INTO books (title, pages) VALUES (?, ?)", ("Fluent Python", 792))
    conn.execute("INSERT INTO books (title, pages) VALUES (?, ?)", ("The Hobbit", 310))
    rows = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return rows


def exercise_2_file_db_survives():
    with tempfile.TemporaryDirectory() as tmp:
        db_path = os.path.join(tmp, "hits.db")
        c1 = sqlite3.connect(db_path)
        c1.execute("CREATE TABLE IF NOT EXISTS hits (id INTEGER PRIMARY KEY, n INTEGER)")
        c1.execute("INSERT INTO hits (n) VALUES (?)", (1,))
        c1.commit()                      # make the write permanent
        c1.close()
        c2 = sqlite3.connect(db_path)    # brand-new connection, same file
        count = c2.execute("SELECT COUNT(*) FROM hits").fetchone()[0]
        c2.close()
        return count


def exercise_3_schema_refuses_null():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE members (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    try:
        conn.execute("INSERT INTO members (id, name) VALUES (1, NULL)")
    except sqlite3.IntegrityError as e:
        conn.close()
        return str(e)
    conn.close()
    return None


def exercise_5_empty_result():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE quiet (x INTEGER)")
    rows = conn.execute("SELECT * FROM quiet WHERE x > 100").fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    print("ex1:", exercise_1_memory_db())
    # expect: [(1, 'Fluent Python', 792), (2, 'The Hobbit', 310)]
    print("ex2:", exercise_2_file_db_survives())            # expect: 1
    print("ex3:", exercise_3_schema_refuses_null())
    # expect: NOT NULL constraint failed: members.name
    print("ex5:", exercise_5_empty_result())                # expect: []
    # ex5 rule: a query matching zero rows returns [], never None, never an error.
    # ex4 answers: document / JSON / key-value / blobs / relational / embedded
