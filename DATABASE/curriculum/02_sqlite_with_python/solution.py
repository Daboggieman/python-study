# DATABASE Solution 02: sqlite3 with Python
# The reference implementation of exercises.py. Run: python3 solution.py

import sqlite3


def build_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE songs (id INTEGER PRIMARY KEY, title TEXT, artist TEXT, seconds INTEGER)")
    conn.execute("INSERT INTO songs (title, artist, seconds) VALUES (?, ?, ?)",
                 ("Afroblue", "ana", 212))
    conn.execute("INSERT INTO songs (title, artist, seconds) VALUES (?, ?, ?)",
                 ("Nightcall", "bodhi", 258))
    conn.execute("INSERT INTO songs (title, artist, seconds) VALUES (?, ?, ?)",
                 ("Intro", "cyrus", 87))
    return conn


def exercise_1_and_4():
    conn = build_db()
    out = []
    for row in conn.execute("SELECT id, title, artist, seconds FROM songs"):
        out.append(dict(row))                      # Row -> real dict (Part 4)
    keys = list(out[0].keys())
    conn.close()
    return out, keys


def exercise_2_trigger_the_bug():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (x TEXT)")
    out = {}
    conn.execute("INSERT INTO t VALUES (?)", "x")     # 1-char string: SILENTLY works
    out["one_char"] = conn.execute("SELECT * FROM t").fetchall()
    try:
        conn.execute("INSERT INTO t VALUES (?)", "abc")   # 3 chars = 3 bindings for 1 slot
    except sqlite3.ProgrammingError as e:
        out["three_char"] = f"ProgrammingError: {e}"
    conn.close()
    return out


def exercise_3_empty_shapes():
    conn = build_db()
    one = conn.execute("SELECT title FROM songs WHERE seconds > 9999").fetchone()
    many = conn.execute("SELECT title FROM songs WHERE seconds > 9999").fetchall()
    conn.close()
    return one, many


def exercise_6_lookup_by_key():
    conn = build_db()
    title = conn.execute("SELECT title FROM songs WHERE id = ?", (2,)).fetchone()
    missing = conn.execute("SELECT title FROM songs WHERE id = ?", (999,)).fetchone()
    conn.close()
    return title[0], missing


if __name__ == "__main__":
    rows, keys = exercise_1_and_4()
    for r in rows:
        print(r)
    print("keys:", keys)
    # expect: [{'id': 1, 'title': 'Afroblue', 'artist': 'ana', 'seconds': 212}, ...]
    print(exercise_2_trigger_the_bug())
    # expect: {'one_char': [('x',)], 'three_char': 'ProgrammingError: Incorrect number of
    #          bindings supplied. The current statement uses 1, and there are 3 supplied.'}
    # fix: ("abc",) -- the comma. A bare string is a sequence of CHARACTERS.
    print(exercise_3_empty_shapes())
    # expect: (None, [])  -- NoneType for one, list for many
    print(exercise_6_lookup_by_key())
    # expect: ('Nightcall', None)
    # ex5 answers: CREATE TABLE = DDL, INSERT = DML, SELECT = DQL
