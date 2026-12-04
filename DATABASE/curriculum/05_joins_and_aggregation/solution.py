# DATABASE Solution 05: Joins & Aggregation
# The reference implementation of exercises.py. Run: python3 solution.py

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


def exercise_1_inner_join():
    conn = build_seed()
    rows = conn.execute("""
        SELECT u.username, p.title, p.views
        FROM users u JOIN posts p ON p.author_id = u.id
        ORDER BY p.views DESC""").fetchall()
    conn.close()
    return [tuple(r) for r in rows]


def exercise_2_zero_counts():
    conn = build_seed()
    rows = conn.execute("""
        SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total_views
        FROM users u LEFT JOIN posts p ON p.author_id = u.id
        GROUP BY u.id, u.username
        ORDER BY total_views DESC""").fetchall()
    conn.close()
    return [tuple(r) for r in rows]


def exercise_3_antijoin_two_ways():
    conn = build_seed()
    a = [r["username"] for r in conn.execute("""
        SELECT u.username FROM users u
        LEFT JOIN posts p ON p.author_id = u.id
        WHERE p.id IS NULL""").fetchall()]
    b = [r["username"] for r in conn.execute("""
        SELECT u.username FROM users u
        WHERE NOT EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id)""").fetchall()]
    conn.close()
    return a, b


def exercise_4_five_aggregates():
    conn = build_seed()
    rows = conn.execute("""
        SELECT author_id, COUNT(*) AS n, SUM(views) AS total, AVG(views) AS avg_views,
               MIN(views) AS least, MAX(views) AS best
        FROM posts GROUP BY author_id""").fetchall()
    conn.close()
    return [tuple(r) for r in rows]


def exercise_5_having_vs_where():
    conn = build_seed()
    having = [tuple(r) for r in conn.execute("""
        SELECT u.username, COUNT(p.id) AS posts
        FROM users u LEFT JOIN posts p ON p.author_id = u.id
        GROUP BY u.id, u.username
        HAVING COUNT(p.id) >= 2""").fetchall()]
    try:
        conn.execute("""
            SELECT u.username, COUNT(p.id) AS posts
            FROM users u LEFT JOIN posts p ON p.author_id = u.id
            WHERE COUNT(p.id) >= 2
            GROUP BY u.id, u.username""").fetchall()
        where = "ran?!"
    except sqlite3.OperationalError as e:
        where = f"OperationalError: {e}"
    conn.close()
    return having, where


if __name__ == "__main__":
    print("ex1:", exercise_1_inner_join())
    # expect: 5 rows (one per pair), dee absent
    print("ex2:", exercise_2_zero_counts())
    # expect: [('ana', 3, 1700), ('cyrus', 1, 800), ('bodhi', 1, 10), ('dee', 0, 0)]
    print("ex3:", exercise_3_antijoin_two_ways())      # expect: (['dee'], ['dee'])
    print("ex4:", exercise_4_five_aggregates())
    # expect: [(1, 3, 1700, 566.67, 0, 1200), (2, 1, 10, 10.0, 10, 10), (3, 1, 800, ...)]
    print("ex5:", exercise_5_having_vs_where())
    # expect: ([('ana', 2)], "OperationalError: misuse of aggregate: COUNT()")
    # WHY THEY DIFFER: WHERE filters rows before groups exist; HAVING filters groups
