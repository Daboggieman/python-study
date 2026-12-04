# DATABASE Solution 06: Transactions & Safety
# The reference implementation of exercises.py. Run: python3 solution.py

import os
import sqlite3
import tempfile


def make_accounts():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)")
    conn.execute("INSERT INTO accounts VALUES (1, 100), (2, 0)")
    return conn


def exercise_1_manual_txn():
    conn = make_accounts()
    conn.isolation_level = None            # manual transactions
    conn.execute("BEGIN")
    conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
    conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
    conn.execute("COMMIT")
    balances = [r[0] for r in conn.execute("SELECT balance FROM accounts ORDER BY id")]
    conn.close()
    return balances                        # ROLLBACK instead would leave (100, 0)


def exercise_2_with_conn_paths():
    conn = make_accounts()
    with conn:
        conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
        conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
    after_ok = conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0]
    try:
        with conn:
            conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
            raise RuntimeError("boom mid-transaction")
    except RuntimeError:
        pass
    after_fail = conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0]
    conn.close()
    return after_ok, after_fail


def exercise_3_visibility():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "vis.db")
        c1 = sqlite3.connect(path)
        c2 = sqlite3.connect(path)
        c1.execute("CREATE TABLE t (x INTEGER)")
        c1.execute("INSERT INTO t VALUES (1)")          # NO commit yet
        mine = c1.execute("SELECT COUNT(*) FROM t").fetchone()[0]     # sees own work
        theirs = c2.execute("SELECT COUNT(*) FROM t").fetchone()[0]   # sees committed only
        c1.commit()
        after_commit = c2.execute("SELECT COUNT(*) FROM t").fetchone()[0]
        c1.close(); c2.close()
        return mine, theirs, after_commit


def exercise_4_injection_lab():
    conn = make_accounts()
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)")
    conn.execute("INSERT INTO users VALUES (1, 'ana', 'argon2$abc')")
    conn.commit()

    def login_vulnerable(conn, username, password_hash):
        query = f"SELECT id FROM users WHERE username = '{username}' AND password_hash = '{password_hash}'"
        return conn.execute(query).fetchall()

    def login_safe(conn, username, password_hash):
        return conn.execute(
            "SELECT id FROM users WHERE username = ? AND password_hash = ?",
            (username, password_hash)).fetchall()

    results = {
        "vuln normal": login_vulnerable(conn, "ana", "argon2$abc"),
        "vuln bypass": login_vulnerable(conn, "ana' --", "wrong"),
        "safe normal": login_safe(conn, "ana", "argon2$abc"),
        "safe bypass": login_safe(conn, "ana' --", "wrong"),
        "safe or1=1": login_safe(conn, "' OR 1=1 --", "x"),
    }
    conn.close()
    return results


if __name__ == "__main__":
    print("ex1:", exercise_1_manual_txn())        # expect: [50, 50]
    print("ex2:", exercise_2_with_conn_paths())   # expect: (50, 50) -- failure rolled back
    print("ex3:", exercise_3_visibility())        # expect: (1, 0, 1)
    print("ex4:", exercise_4_injection_lab())
    # expect: vuln normal [(1,)] / vuln bypass [(1,)] / safe normal [(1,)] / safe bypass [] / safe or1=1 []
    # ex5: values -> parameters ; structure -> whitelists
