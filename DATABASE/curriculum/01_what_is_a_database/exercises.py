# DATABASE Exercise 01: What Is a Database
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block at the bottom runs the checks and prints
# what to expect, so run it often to track progress.

import json
import os
import sqlite3
import tempfile


# TODO: Exercise 1  [lecture Part 3]
# Build a throwaway database in RAM:
#   - connect with ":memory:"
#   - CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, pages INTEGER)
#   - insert two books: ("Fluent Python", 792) and ("The Hobbit", 310)
#   - SELECT everything and print it
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 3.1]
# A file database survives between connections:
#   - connect to a real file (use the DB_PATH prepared below)
#   - CREATE TABLE IF NOT EXISTS hits (id INTEGER PRIMARY KEY, n INTEGER)
#   - INSERT one row with n = 1, then commit
#   - close the connection, open a SECOND connection to the same file,
#     and SELECT COUNT(*) -- the row you inserted with the first
#     connection must still be there
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 1.1]
# Let the schema refuse bad data:
#   - CREATE TABLE members (id INTEGER PRIMARY KEY, name TEXT NOT NULL)
#   - try to INSERT a row with name = NULL inside a try/except
#   - print the exception type and message -- read it out loud
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 2]
# No code -- fill in the answers as comments:
#
#   MongoDB is a ________ database: it stores ________-like documents.
#   Redis is a ________-________ database: it maps keys to ________.
#   PostgreSQL and MySQL are ________ databases: tables, rows, and SQL.
#   SQLite is the only ________ engine (runs inside your process, no server).
#
# YOUR ANSWER:


# TODO: Exercise 5  [lecture Part 5.2]
# By experiment: what does fetchall() return for a query that matches
# zero rows? Write a SELECT with a WHERE that matches nothing and print
# the result. Then write a one-line comment stating the rule.
#
# YOUR CODE:
# YOUR ANSWER (one line):


if __name__ == "__main__":
    # --- Exercise 1 checks [Part 3] ---
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, pages INTEGER)")
    conn.execute("INSERT INTO books (title, pages) VALUES (?, ?)", ("Fluent Python", 792))
    conn.execute("INSERT INTO books (title, pages) VALUES (?, ?)", ("The Hobbit", 310))
    rows = conn.execute("SELECT * FROM books").fetchall()
    print("books ->", rows)                  # expect: [(1, 'Fluent Python', 792), (2, 'The Hobbit', 310)]
    conn.close()

    # --- Exercise 2 checks [Part 3.1] ---
    with tempfile.TemporaryDirectory() as tmp:
        db_path = os.path.join(tmp, "hits.db")
        c1 = sqlite3.connect(db_path)
        c1.execute("CREATE TABLE IF NOT EXISTS hits (id INTEGER PRIMARY KEY, n INTEGER)")
        c1.execute("INSERT INTO hits (n) VALUES (?)", (1,))
        c1.commit()
        c1.close()
        c2 = sqlite3.connect(db_path)
        count = c2.execute("SELECT COUNT(*) FROM hits").fetchone()[0]
        print("count from second connection ->", count)   # expect: 1
        c2.close()

    # --- Exercise 3 checks [Part 1.1] ---
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE members (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    try:
        conn.execute("INSERT INTO members (id, name) VALUES (1, NULL)")
    except sqlite3.IntegrityError as e:
        print("schema refused ->", e)        # expect: NOT NULL constraint failed: members.name

    # --- Exercise 5 checks [Part 5.2] ---
    conn.execute("CREATE TABLE quiet (x INTEGER)")
    print("empty result ->", conn.execute("SELECT * FROM quiet WHERE x > 100").fetchall())
    conn.close()
