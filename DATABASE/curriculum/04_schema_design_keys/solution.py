# DATABASE Solution 04: Schema Design — Keys & Constraints
# The reference implementation of exercises.py. Run: python3 solution.py

import sqlite3


def exercise_1_five_constraints():
    conn = sqlite3.connect(":memory:")
    conn.execute("""CREATE TABLE accounts (
        id    INTEGER PRIMARY KEY,
        email TEXT NOT NULL UNIQUE,
        plan  TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')))""")
    refusals = []
    attempts = [
        ("duplicate email", "INSERT INTO accounts (email) VALUES (?)", ("a@x.com",)),
        ("plan = gold", "INSERT INTO accounts (email, plan) VALUES (?, ?)", ("c@x.com", "gold")),
        ("email omitted", "INSERT INTO accounts (plan) VALUES ('pro')", ()),
    ]
    conn.execute("INSERT INTO accounts (email) VALUES (?)", ("a@x.com",))  # seed one
    for label, sql, params in attempts:
        try:
            conn.execute(sql, params)
            refusals.append((label, "no refusal?!"))
        except sqlite3.IntegrityError as e:
            refusals.append((label, str(e)))
    conn.close()
    return refusals


def exercise_2_pragma_gotcha():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, p_id REFERENCES parent(id))")
    conn.execute("INSERT INTO child (p_id) VALUES (7)")            # accepted: pragma OFF
    off_result = conn.execute("SELECT COUNT(*) FROM child WHERE p_id = 7").fetchone()[0]
    conn.execute("PRAGMA foreign_keys = ON")                       # trap: no-op inside the txn
    conn.commit()                                                  # end the txn first
    conn.execute("PRAGMA foreign_keys = ON")                       # now it applies
    try:
        conn.execute("INSERT INTO child (p_id) VALUES (7)")
        on_result = "accepted?!"
    except sqlite3.IntegrityError as e:
        on_result = str(e)
    conn.close()
    return off_result, on_result


def exercise_3_on_delete_policies():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")                       # before any DML
    results = {}
    for suffix, fk in [
        ("default", "REFERENCES p_default(id)"),
        ("cascade", "REFERENCES p_cascade(id) ON DELETE CASCADE"),
        ("setnull", "REFERENCES p_setnull(id) ON DELETE SET NULL"),
    ]:
        conn.execute(f"CREATE TABLE p_{suffix} (id INTEGER PRIMARY KEY)")
        conn.execute(f"CREATE TABLE c_{suffix} (id INTEGER PRIMARY KEY, p_id INTEGER {fk})")
        conn.execute(f"INSERT INTO p_{suffix} VALUES (1)")
        conn.execute(f"INSERT INTO c_{suffix} (p_id) VALUES (1)")
        try:
            conn.execute(f"DELETE FROM p_{suffix} WHERE id = 1")
            results[suffix] = conn.execute(f"SELECT COUNT(*) FROM c_{suffix}").fetchone()[0]
        except sqlite3.IntegrityError:
            results[suffix] = "delete refused, child intact"
    conn.close()
    return results


def exercise_4_junction():
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
    CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
    CREATE TABLE courses  (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
    CREATE TABLE enrolments (
        student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
        course_id  INTEGER NOT NULL REFERENCES courses(id)  ON DELETE CASCADE,
        PRIMARY KEY (student_id, course_id));
    """)
    conn.executemany("INSERT INTO students (name) VALUES (?)", [("ana",), ("bodhi",)])
    conn.executemany("INSERT INTO courses (title) VALUES (?)", [("SQL",), ("Python",)])
    conn.executemany("INSERT INTO enrolments VALUES (?, ?)", [(1, 1), (1, 2), (2, 1)])
    try:
        conn.execute("INSERT INTO enrolments VALUES (1, 1)")
        refusal = "no refusal?!"
    except sqlite3.IntegrityError as e:
        refusal = str(e)
    n = conn.execute("SELECT COUNT(*) FROM enrolments").fetchone()[0]
    conn.close()
    return n, refusal


def exercise_5_normalization_proof():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE wide (id INTEGER PRIMARY KEY, username TEXT, email TEXT, post_title TEXT)")
    conn.executemany("INSERT INTO wide (username, email, post_title) VALUES (?, ?, ?)",
                     [("ana", "ana@x.com", "Learning SQL"), ("ana", "ana@x.com", "Python tips")])
    wide_copies = conn.execute("SELECT COUNT(*) FROM wide WHERE email = 'ana@x.com'").fetchone()[0]
    conn.executescript("""
    CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, email TEXT NOT NULL UNIQUE);
    CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL REFERENCES users(id), title TEXT NOT NULL);
    """)
    conn.execute("INSERT INTO users (username, email) VALUES ('ana', 'ana@x.com')")
    conn.execute("INSERT INTO posts (author_id, title) VALUES (1, 'Learning SQL')")
    conn.execute("INSERT INTO posts (author_id, title) VALUES (1, 'Python tips')")
    norm_copies = conn.execute("SELECT COUNT(*) FROM users WHERE email = 'ana@x.com'").fetchone()[0]
    conn.close()
    return wide_copies, norm_copies


if __name__ == "__main__":
    for label, msg in exercise_1_five_constraints():
        print(f"{label:16} -> {msg}")
    # expect: UNIQUE constraint failed / CHECK failed (plan) / NOT NULL failed (email)
    print("ex2:", exercise_2_pragma_gotcha())          # expect: (1, 'FOREIGN KEY constraint failed')
    print("ex3:", exercise_3_on_delete_policies())
    # expect: default refused / cascade 0 / setnull 1
    print("ex4:", exercise_4_junction())
    # expect: (3, 'UNIQUE constraint failed: enrolments.student_id, enrolments.course_id')
    print("ex5:", exercise_5_normalization_proof())    # expect: (2, 1)
