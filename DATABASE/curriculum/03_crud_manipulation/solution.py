# DATABASE Solution 03: CRUD — Manipulating Data
# The reference implementation of exercises.py. Run: python3 solution.py

import sqlite3


def exercise_1_insert_shapes():
    conn = sqlite3.connect(":memory:")
    conn.execute("""CREATE TABLE users (
        id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE,
        plan TEXT NOT NULL DEFAULT 'free')""")
    cur = conn.execute("INSERT INTO users (username) VALUES (?)", ("ana",))
    lastrowid = cur.lastrowid
    row = conn.execute("INSERT INTO users (username) VALUES (?) RETURNING id, plan",
                       ("bodhi",)).fetchone()
    cyrus_plan = conn.execute(
        "INSERT INTO users (username) VALUES (?) RETURNING plan", ("cyrus",)).fetchone()[0]
    conn.close()
    return lastrowid, tuple(row), cyrus_plan


def exercise_2_bulk_insert():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT)")
    people = ["dee", "eli", "fay", "gus", "hal"]
    conn.executemany("INSERT INTO users (username) VALUES (?)", [(p,) for p in people])
    n = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()
    return n


def exercise_3_rowcount_receipts():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, plan TEXT)")
    conn.execute("INSERT INTO users (username, plan) VALUES ('dee', 'free')")

    hit = conn.execute("UPDATE users SET plan = 'pro' WHERE username = ?", ("dee",)).rowcount
    miss = conn.execute("UPDATE users SET plan = 'pro' WHERE username = ?", ("nobody",)).rowcount

    def update_by_id(conn, user_id, plan):
        cur = conn.execute("UPDATE users SET plan = ? WHERE id = ?", (plan, user_id))
        if cur.rowcount != 1:
            raise LookupError(f"user {user_id} not found")
        return cur.rowcount

    outcome = "raised" if _raises(lambda: update_by_id(conn, 999, "pro")) else "ok"
    conn.close()
    return hit, miss, outcome


def _raises(fn):
    try:
        fn()
        return False
    except LookupError:
        return True


def exercise_4_missing_where_disaster():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, role TEXT)")
    conn.executemany("INSERT INTO t (role) VALUES (?)", [("admin",), ("user",), ("user",)])
    conn.execute("UPDATE t SET role = 'banned'")     # the disaster: no WHERE
    n = conn.execute("SELECT COUNT(*) FROM t WHERE role = 'banned'").fetchone()[0]
    conn.close()
    return n


def exercise_5_soft_delete():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, deleted_at TEXT)")
    conn.executemany("INSERT INTO users (username) VALUES (?)", [("ana",), ("fay",)])
    conn.execute("UPDATE users SET deleted_at = ? WHERE username = ?", ("2026-12-04", "fay"))
    all_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    alive = conn.execute("SELECT COUNT(*) FROM users WHERE deleted_at IS NULL").fetchone()[0]
    conn.close()
    return all_count, alive


if __name__ == "__main__":
    print("ex1:", exercise_1_insert_shapes())    # expect: (1, (2, 'free'), 'free')
    print("ex2:", exercise_2_bulk_insert())      # expect: 5
    print("ex3:", exercise_3_rowcount_receipts())  # expect: (1, 0, 'raised')
    print("ex4:", exercise_4_missing_where_disaster())  # expect: 3 -- defenses: WHERE first;
    # rehearse with SELECT COUNT(*); wrap writes in a transaction (lesson 06)
    print("ex5:", exercise_5_soft_delete())      # expect: (2, 1)
