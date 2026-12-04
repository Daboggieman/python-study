# DATABASE Exercise 04: Schema Design — Keys & Constraints
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import sqlite3


# TODO: Exercise 1  [lecture Part 2]
# Create the `accounts` table with all five constraints:
#   id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE,
#   plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro'))
# Then, inside try/except sqlite3.IntegrityError, attempt each refusal:
#   a) duplicate email        b) plan = 'gold'
#   c) plan omitted AND email omitted (one INSERT, no columns)
# Print every refusal message.
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 3.1]
# The pragma gotcha, demonstrated:
#   - CREATE parent/child tables where child references parent
#   - WITHOUT the pragma: insert a child whose p_id does not exist -> silence
#   - PRAGMA foreign_keys = ON, then the same insert -> IntegrityError
# Print what happened at each step.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3.2]
# Three ON DELETE policies, side by side:
#   build three parent/child pairs -- one with the default policy, one
#   ON DELETE CASCADE, one ON DELETE SET NULL -- insert one child into
#   each, delete all three parents, and count the surviving children.
# Print the three counts.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 4]
# Junction table: students, courses, enrolments (composite PK). Enrol
# ana in SQL and Python, bodhi in SQL. Then try to enrol ana in SQL
# again -- catch and print the refusal. (Check the message names the
# PRIMARY KEY, not a foreign key.)
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 5]
# Normalization, demonstrated: build the "wide" table from Part 0
# (id, username, email, post_title) with ana twice, then the normalized
# pair (users + posts with author_id). Prove email now lives in ONE
# place: SELECT COUNT(*) FROM <wide> WHERE email = 'ana@x.com'  -> 2,
# and the same count on the normalized users table -> 1.
#
# YOUR CODE:


if __name__ == "__main__":
    # --- Exercise 2 checks [Part 3.1] ---
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
    conn.execute("CREATE TABLE child (id INTEGER PRIMARY KEY, p_id REFERENCES parent(id))")
    conn.execute("INSERT INTO child (p_id) VALUES (7)")     # pragma OFF: silence
    print("orphan without pragma ->", conn.execute("SELECT p_id FROM child").fetchall())
    conn.execute("PRAGMA foreign_keys = ON")                # trap: NO-OP -- a txn is open!
    conn.commit()                                           # end the txn, then it works
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.execute("INSERT INTO child (p_id) VALUES (7)")
        print("orphan with pragma -> accepted (pragma was a no-op -- forgot the commit?)")
    except sqlite3.IntegrityError as e:
        print("orphan with pragma ->", e)                   # expect: FOREIGN KEY constraint failed

    # --- Exercise 3 checks [Part 3.2] ---
    for suffix, fk in [
        ("def", "REFERENCES p_def(id)"),
        ("cas", "REFERENCES p_cas(id) ON DELETE CASCADE"),
        ("set", "REFERENCES p_set(id) ON DELETE SET NULL"),
    ]:
        conn.execute(f"CREATE TABLE p_{suffix} (id INTEGER PRIMARY KEY)")
        conn.execute(f"CREATE TABLE c_{suffix} (id INTEGER PRIMARY KEY, p_id INTEGER {fk})")
        conn.execute(f"INSERT INTO p_{suffix} VALUES (1)")
        conn.execute(f"INSERT INTO c_{suffix} (p_id) VALUES (1)")
        try:
            conn.execute(f"DELETE FROM p_{suffix} WHERE id = 1")
        except sqlite3.IntegrityError as e:
            print(f"delete refused ({suffix}) ->", e)
    for suffix in ("def", "cas", "set"):
        n = conn.execute(f"SELECT COUNT(*) FROM c_{suffix}").fetchone()[0]
        print(f"children after delete ({suffix}) ->", n)    # def: 1 (refused), cas: 0, set: 1
    conn.close()
