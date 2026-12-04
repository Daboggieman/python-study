# DATABASE Exercise 03: CRUD — Manipulating Data
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import sqlite3


# TODO: Exercise 1  [lecture Part 1 - 1.1]
# In a ":memory:" db create:
#   users (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE,
#          plan TEXT NOT NULL DEFAULT 'free')
#   - insert ('ana',) and print cur.lastrowid
#   - insert ('bodhi',) with INSERT ... RETURNING id, plan and print the row
#   - insert ('cyrus',) and SELECT it: what did plan default to?
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 1.2]
# Bulk-insert these five usernames with ONE executemany call:
#   dee, eli, fay, gus, hal
# Then SELECT COUNT(*) and print it.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3, 5]
#   - UPDATE the user 'dee' to plan 'pro' and assert cur.rowcount == 1
#   - UPDATE user 'nobody' (doesn't exist) and print cur.rowcount
#   - write the raise-if-missed pattern from Part 5 for a UPDATE by id
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 3.1]
# The disaster, safely: in a ":memory:" db with table t(id, role) holding
# three rows, run UPDATE t SET role = 'banned' -- deliberately without a
# WHERE -- and print how many rows it hit. Then (comment) name the two
# defenses from the lecture.
#
# YOUR CODE:
# DEFENSES (comment):


# TODO: Exercise 5  [lecture Part 4]
# Soft delete: ALTER TABLE users ADD COLUMN deleted_at TEXT; then
#   - set deleted_at = '2026-12-04' for user 'fay'
#   - SELECT COUNT(*) FROM users              -- fay is still counted
#   - SELECT COUNT(*) FROM users WHERE deleted_at IS NULL   -- now not
# Print both counts.
#
# YOUR CODE:


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE users (
        id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE,
        plan TEXT NOT NULL DEFAULT 'free')""")

    # --- Exercise 1 checks [Part 1] ---
    cur = conn.execute("INSERT INTO users (username) VALUES (?)", ("ana",))
    print("lastrowid ->", cur.lastrowid)             # expect: 1
    row = conn.execute("INSERT INTO users (username) VALUES (?) RETURNING id, plan",
                       ("bodhi",)).fetchone()
    print("RETURNING ->", row["id"], row["plan"])    # expect: 2 free

    # --- Exercise 3 checks [Part 3, 5] ---
    conn.execute("INSERT INTO users (username) VALUES ('dee')")   # seed dee first
    cur = conn.execute("UPDATE users SET plan = 'pro' WHERE username = ?", ("dee",))
    print("update dee rowcount ->", cur.rowcount)    # expect: 1
    cur = conn.execute("UPDATE users SET plan = 'pro' WHERE username = ?", ("nobody",))
    print("update nobody rowcount ->", cur.rowcount) # expect: 0

    # --- Exercise 5 checks [Part 4] ---
    conn.executemany("INSERT INTO users (username) VALUES (?)",
                     [("eli",), ("fay",)])
    conn.execute("ALTER TABLE users ADD COLUMN deleted_at TEXT")
    conn.execute("UPDATE users SET deleted_at = ? WHERE username = ?", ("2026-12-04", "fay"))
    all_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    alive = conn.execute("SELECT COUNT(*) FROM users WHERE deleted_at IS NULL").fetchone()[0]
    print("all rows ->", all_count, "| alive ->", alive)   # expect: 5 | 4
    conn.close()
