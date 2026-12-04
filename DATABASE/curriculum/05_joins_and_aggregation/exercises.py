# DATABASE Exercise 05: Joins & Aggregation
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often. The seed below is loaded for you.

import sqlite3


def build_seed():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE,
                        plan TEXT NOT NULL DEFAULT 'free');
    CREATE TABLE posts (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL REFERENCES users(id),
                        title TEXT NOT NULL, views INTEGER NOT NULL DEFAULT 0);
    """)
    conn.executemany("INSERT INTO users (id, username, plan) VALUES (?, ?, ?)",
                     [(1, 'ana', 'pro'), (2, 'bodhi', 'free'), (3, 'cyrus', 'pro'), (4, 'dee', 'free')])
    conn.executemany("INSERT INTO posts (id, author_id, title, views) VALUES (?, ?, ?, ?)",
                     [(1, 1, 'Learning SQL', 500), (2, 1, 'Python tips', 1200),
                      (3, 1, 'draft', 0), (4, 2, 'Hello world', 10), (5, 3, 'Window functions', 800)])
    return conn


# TODO: Exercise 1  [lecture Part 1]
# INNER JOIN: username, title, views -- ordered by views DESC.
# Print each row. Dee must NOT appear (no posts to pair with).
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2]
# The zero-count pattern: LEFT JOIN + COUNT(p.id) + COALESCE(SUM(...), 0),
# grouped per user, ordered by total views DESC. Dee MUST appear with 0.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 2.1, 5]
# The anti-join TWO ways, same answer:
#   a) LEFT JOIN + WHERE p.id IS NULL
#   b) NOT EXISTS (SELECT 1 FROM posts ...)
# Both print ['dee'].
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 3]
# GROUP BY author_id with all five aggregates:
#   COUNT(*), SUM(views), AVG(views), MIN(views), MAX(views)
# Print one line per author.
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 4]
# HAVING: only authors with 2 or more posts (join users for the name).
# Then run the same filter as WHERE instead of HAVING -- print both
# results and write a one-line comment on why they differ.
#
# YOUR CODE:
# WHY THEY DIFFER (one line):


if __name__ == "__main__":
    conn = build_seed()

    # --- Exercise 2 checks [Part 2] ---
    rows = conn.execute("""
        SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total_views
        FROM users u LEFT JOIN posts p ON p.author_id = u.id
        GROUP BY u.id, u.username
        ORDER BY total_views DESC""").fetchall()
    for r in rows:
        print(f"  {r['username']:6} posts={r['posts']} views={r['total_views']}")
    # expect: ana 3/1700, cyrus 1/800, bodhi 1/10, dee 0/0  <- dee appears ONLY via LEFT JOIN

    # --- Exercise 3 checks [Part 2.1, 5] ---
    anti1 = conn.execute("""
        SELECT u.username FROM users u
        LEFT JOIN posts p ON p.author_id = u.id
        WHERE p.id IS NULL""").fetchall()
    anti2 = conn.execute("""
        SELECT u.username FROM users u
        WHERE NOT EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id)""").fetchall()
    print("anti-join a ->", [r["username"] for r in anti1])   # expect: ['dee']
    print("anti-join b ->", [r["username"] for r in anti2])   # expect: ['dee']

    # --- Exercise 5, part b checks [Part 4] ---
    try:
        conn.execute("""
            SELECT u.username, COUNT(p.id) AS posts
            FROM users u LEFT JOIN posts p ON p.author_id = u.id
            WHERE COUNT(p.id) >= 2
            GROUP BY u.id, u.username""").fetchall()
        print("WHERE COUNT -> ran?! (SQLite should refuse)")
    except sqlite3.OperationalError as e:
        print("WHERE COUNT ->", e)    # expect: misuse of aggregate: COUNT()
    conn.close()
