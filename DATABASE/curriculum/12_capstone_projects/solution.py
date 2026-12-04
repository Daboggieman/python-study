# DATABASE Capstone A: Blog CLI (reference solution)
# Run this script with: python3 solution.py
# (pipe it a menu script to see it work non-interactively:
#   printf "3\n6\nq\n" | python3 solution.py )

import sqlite3

DB = "blog.db"


def open_db(path):
    """Lesson 04's helper: every connection gets FK enforcement, FIRST."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")     # before any write (lesson 04 Part 3.1)
    return conn


def setup(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id       INTEGER PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        plan     TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')));
    CREATE TABLE IF NOT EXISTS posts (
        id        INTEGER PRIMARY KEY,
        author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        title     TEXT NOT NULL,
        views     INTEGER NOT NULL DEFAULT 0 CHECK (views >= 0),
        published INTEGER NOT NULL DEFAULT 0);
    """)
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        with conn:
            conn.executemany("INSERT INTO users (username, plan) VALUES (?, ?)",
                             [("ana", "pro"), ("bodhi", "free")])
            ana_id = conn.execute("SELECT id FROM users WHERE username = 'ana'").fetchone()[0]
            bodhi_id = conn.execute("SELECT id FROM users WHERE username = 'bodhi'").fetchone()[0]
            conn.executemany("INSERT INTO posts (author_id, title, views, published) VALUES (?, ?, ?, ?)",
                             [(ana_id, "Learning SQL", 500, 1),
                              (ana_id, "Python tips", 1200, 1),
                              (bodhi_id, "Hello world", 10, 0)])


def add_user(conn, username, plan):
    """Lesson 03 Part 1: INSERT with placeholders; the schema is the bouncer."""
    cur = conn.execute("INSERT INTO users (username, plan) VALUES (?, ?)", (username, plan))
    conn.commit()
    print(f"  added user {username} (id {cur.lastrowid})")


def add_post(conn, author_id, title, published):
    """Lessons 03+06: one transaction; the FK (pragma ON) refuses unknown authors."""
    with conn:
        cur = conn.execute(
            "INSERT INTO posts (author_id, title, published) VALUES (?, ?, ?)",
            (author_id, title, int(published)))
    print(f"  added post id {cur.lastrowid}")


def list_posts(conn):
    """Lesson 05 Part 1: the JOIN, rows by name."""
    for r in conn.execute("""
        SELECT p.id, p.title, u.username, p.views
        FROM posts p JOIN users u ON u.id = p.author_id
        ORDER BY p.views DESC"""):
        print(f"  [{r['id']}] {r['title']:16} by {r['username']:8} ({r['views']} views)")


def read_post(conn, post_id):
    """Lesson 03 Part 3: the read bumps views; computed UPDATE + receipt."""
    cur = conn.execute("UPDATE posts SET views = views + 1 WHERE id = ?", (post_id,))
    if cur.rowcount != 1:
        print(f"  no post {post_id}")
        return
    conn.commit()
    r = conn.execute("""
        SELECT p.title, p.views, u.username
        FROM posts p JOIN users u ON u.id = p.author_id
        WHERE p.id = ?""", (post_id,)).fetchone()
    print(f"  {r['title']} — {r['views']} views — by {r['username']}")


def delete_user(conn, username):
    """Lesson 04 Part 3.2: CASCADE deletes their posts; count them first."""
    row = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if row is None:
        print(f"  no user {username}")
        return
    post_count = conn.execute(
        "SELECT COUNT(*) FROM posts WHERE author_id = ?", (row["id"],)).fetchone()[0]
    conn.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()
    print(f"  deleted {username}; {post_count} post(s) went by CASCADE")


def stats(conn):
    """Lesson 05 Parts 2-3: the zero-count pattern -- everyone appears."""
    for r in conn.execute("""
        SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total
        FROM users u LEFT JOIN posts p ON p.author_id = u.id
        GROUP BY u.id, u.username
        ORDER BY total DESC"""):
        print(f"  {r['username']:8} posts={r['posts']} total_views={r['total']}")


def menu():
    print("\n1 add user | 2 add post | 3 list posts | 4 read post | "
          "5 delete user | 6 stats | q quit")
    try:
        return input("> ").strip()
    except EOFError:                 # Ctrl-D / piped input exhausted: quit politely
        print()
        return "q"


def main():
    conn = open_db(DB)
    setup(conn)
    while True:
        choice = menu()
        if choice == "q":
            break
        try:
            if choice == "1":
                username = input("username: ").strip()
                plan = input("plan [free/pro]: ").strip() or "free"
                add_user(conn, username, plan)
            elif choice == "2":
                author_id = int(input("author id: "))
                title = input("title: ").strip()
                published = input("published? [y/N]: ").strip().lower() == "y"
                add_post(conn, author_id, title, published)
            elif choice == "3":
                list_posts(conn)
            elif choice == "4":
                post_id = int(input("post id: "))
                read_post(conn, post_id)
            elif choice == "5":
                username = input("username to delete: ").strip()
                delete_user(conn, username)
            elif choice == "6":
                stats(conn)
        except sqlite3.IntegrityError as e:
            print("  schema refused:", e)
        except ValueError:
            print("  numbers, please.")
    conn.close()
    print("bye")


if __name__ == "__main__":
    main()
