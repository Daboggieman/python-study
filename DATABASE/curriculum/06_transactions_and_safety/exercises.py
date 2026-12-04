# DATABASE Exercise 06: Transactions & Safety
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import sqlite3


def make_accounts():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)")
    conn.execute("INSERT INTO accounts VALUES (1, 100), (2, 0)")
    return conn


# TODO: Exercise 1  [lecture Part 1]
# Manual transaction: with isolation_level=None,
#   BEGIN; debit alice 50; credit bob 50; COMMIT
# print both balances. Then (comment) what would ROLLBACK instead
# of COMMIT have left?
#
# YOUR CODE:
# ROLLBACK WOULD LEAVE (comment):


# TODO: Exercise 2  [lecture Part 2 - 2.1]
# The with-conn block, both paths:
#   a) success: with conn: transfer 50 from 1 to 2 -- print balances after
#   b) failure: with conn: transfer 50, then a statement that raises --
#      catch it, and print alice's balance (must be untouched)
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 5.3]
# Prove transaction visibility:
#   - default connection: INSERT a row, no commit
#   - same connection: SELECT COUNT(*) -- print it
#   - SECOND connection to the same ":memory:"... (it can't -- use a
#     temp FILE database instead) -- SELECT COUNT(*) there -- print it
#   - back on the first: commit(); print the second connection's count
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 4]
# The injection lab, on a throwaway db:
#   - users(id, username, password_hash) with one user ana
#   - write login_vulnerable(conn, username, pw) that f-string-glues values
#   - log in as "ana' --" with a wrong password -- print the row you get
#   - write login_safe with placeholders -- the same attack prints []
#   - also try "  ' OR 1=1 --  " on both
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 4.3]
# Write the one-line security model as a comment:
#   values -> ______  ;  structure -> ______
#
# YOUR ANSWER (comment):


if __name__ == "__main__":
    # --- Exercise 2 checks [Part 2] ---
    conn = make_accounts()
    with conn:
        conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
        conn.execute("UPDATE accounts SET balance = balance + 50 WHERE id = 2")
    print("after ok transfer ->", conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])
    try:
        with conn:
            conn.execute("UPDATE accounts SET balance = balance - 50 WHERE id = 1")
            raise RuntimeError("boom mid-transaction")
    except RuntimeError:
        pass
    print("after failed txn ->", conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])
    print("conn still open?", conn.in_transaction is not None)

    # --- Exercise 4 checks [Part 4] ---
    conn = make_accounts()
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)")
    conn.execute("INSERT INTO users VALUES (1, 'ana', 'argon2$abc')")
    conn.commit()

    def login_vulnerable(conn, username, password_hash):
        query = f"SELECT id FROM users WHERE username = '{username}' AND password_hash = '{password_hash}'"
        return conn.execute(query).fetchall()

    def login_safe(conn, username, password_hash):
        query = "SELECT id FROM users WHERE username = ? AND password_hash = ?"
        return conn.execute(query, (username, password_hash)).fetchall()

    print("vuln normal login ->", login_vulnerable(conn, "ana", "argon2$abc"))   # [(1,)]
    print("vuln bypass ->", login_vulnerable(conn, "ana' --", "wrong"))          # [(1,)]
    print("safe normal login ->", login_safe(conn, "ana", "argon2$abc"))         # [(1,)]
    print("safe bypass ->", login_safe(conn, "ana' --", "wrong"))                # []
    print("safe OR 1=1 ->", login_safe(conn, "' OR 1=1 --", "x"))                # []
    conn.close()
