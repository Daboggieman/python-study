# DATABASE Exercise 02: sqlite3 with Python
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import sqlite3


# TODO: Exercise 1  [lecture Part 2]
# In a ":memory:" database, create a `songs` table:
#   id INTEGER PRIMARY KEY, title TEXT, artist TEXT, seconds INTEGER
# Insert three songs with ? placeholders (your choice of data), then
# SELECT all of them and print each row's fields by NAME (set row_factory).
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 5.1]
# Cause the string-is-a-sequence bug ON PURPOSE:
#   a) execute with a 1-CHARACTER string (no tuple) -- watch it SUCCEED silently
#   b) execute with a longer string (no tuple) inside try/except
#   c) print the exception type and message -- explain in a comment why
#      "there are 3 supplied" when you wrote no bindings at all
# Then write the fixed call as a comment.
#
# YOUR CODE:
# WHY 3 SUPPLIED (comment):
# THE FIX (as a comment):


# TODO: Exercise 3  [lecture Part 3]
# Prove the empty-result rule: on a table with no matching rows,
#   - fetchone() -> print the result and its type
#   - fetchall() -> print the result and its type
# Both must appear in the SAME printout so you can compare shapes.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 4]
# Fetch one song as a Row, then:
#   - print it addressed by name AND by position (both must work)
#   - convert it to a real dict and print that
#   - print list(row.keys())
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 2]
# Classify each statement (write DDL / DML / DQL as a comment next to it):
#   conn.execute("CREATE TABLE gigs (id INTEGER PRIMARY KEY, city TEXT)")
#   conn.execute("INSERT INTO gigs (city) VALUES ('Lagos')")
#   conn.execute("SELECT city FROM gigs")


# TODO: Exercise 6  [lecture Part 3]
# A lookup by key: fetch the song whose id is 2 using a placeholder.
# Print its title with fetchone() -- and remember the [0] for a
# single-column row. Then fetch id 999 and print what comes back.
#
# YOUR CODE:


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    # --- Exercise 1 checks [Part 2] ---
    conn.execute("CREATE TABLE songs (id INTEGER PRIMARY KEY, title TEXT, artist TEXT, seconds INTEGER)")
    conn.execute("INSERT INTO songs (title, artist, seconds) VALUES (?, ?, ?)",
                 ("Afroblue", "ana", 212))
    conn.execute("INSERT INTO songs (title, artist, seconds) VALUES (?, ?, ?)",
                 ("Nightcall", "bodhi", 258))
    conn.execute("INSERT INTO songs (title, artist, seconds) VALUES (?, ?, ?)",
                 ("Intro", "cyrus", 87))
    for row in conn.execute("SELECT id, title, artist, seconds FROM songs"):
        print(f"{row['id']} {row['title']:10} {row['artist']:6} {row['seconds']}s")

    # --- Exercise 3 checks [Part 3] ---
    row = conn.execute("SELECT title FROM songs WHERE seconds > 9999").fetchone()
    rows = conn.execute("SELECT title FROM songs WHERE seconds > 9999").fetchall()
    print("fetchone ->", row, type(row).__name__)    # expect: None NoneType
    print("fetchall ->", rows, type(rows).__name__)  # expect: [] list

    # --- Exercise 6 checks [Part 3] ---
    title = conn.execute("SELECT title FROM songs WHERE id = ?", (2,)).fetchone()
    print("song 2 ->", title[0])                     # expect: Nightcall
    missing = conn.execute("SELECT title FROM songs WHERE id = ?", (999,)).fetchone()
    print("song 999 ->", missing)                    # expect: None
    conn.close()

    # --- Exercise 2 checks [Part 5.1] ---
    demo = sqlite3.connect(":memory:")
    demo.execute("CREATE TABLE t (x TEXT)")
    demo.execute("INSERT INTO t VALUES (?)", "x")    # 1-char string: SILENTLY WORKS
    print("1-char string ->", demo.execute("SELECT * FROM t").fetchall())   # [('x',)]
    try:
        demo.execute("INSERT INTO t VALUES (?)", "abc")   # 3 chars -> 3 bindings
    except sqlite3.ProgrammingError as e:
        print("ProgrammingError ->", e)
    demo.close()
