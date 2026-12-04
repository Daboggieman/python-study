# DATABASE Capstone A: Blog CLI (starter)
# Run this script with: python3 exercises.py
#
# The menu loop, schema and seed are DONE. The six operations are TODOs,
# each mapped to a lesson. Build yours; solution.py is the reference.

import sqlite3

DB = "blog.db"          # a real file: your work survives between runs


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
    # seed once (safe to re-run):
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


# TODO: add_user(conn, username, plan)  [lesson 03 Part 1, lesson 06]
#   INSERT with ? placeholders; print cur.lastrowid; commit via the caller.
#   Duplicate username? Let the IntegrityError happen and print a friendly
#   message -- the schema refused, which is a FEATURE (lesson 04 Part 2).
#
# YOUR CODE:


# TODO: add_post(conn, author_id, title, published)  [lessons 03, 06]
#   One `with conn:` block that inserts the post AND bumps nothing else.
#   Unknown author_id? The FK refuses (if the pragma is on!) -- catch it.
#
# YOUR CODE:


# TODO: list_posts(conn)  [lesson 05 Part 1]
#   JOIN posts to users: title, username, views -- ordered views DESC.
#   Print rows addressed BY NAME (row_factory is already set).
#
# YOUR CODE:


# TODO: read_post(conn, post_id)  [lesson 03 Part 3]
#   A read bumps the view count: UPDATE views = views + 1 WHERE id = ?,
#   THEN SELECT the post. Print title, views, and the author's name
#   (yes, that's two queries or a JOIN -- your call; assert rowcount==1
#   on the UPDATE, and handle a missing id without crashing).
#
# YOUR CODE:


# TODO: delete_user(conn, username)  [lesson 04 Part 3.2]
#   DELETE FROM users WHERE username = ?. Their posts vanish by CASCADE.
#   Print how many posts disappeared (count them BEFORE the delete).
#
# YOUR CODE:


# TODO: stats(conn)  [lesson 05 Parts 2-3]
#   The zero-count pattern: LEFT JOIN + COUNT(p.id) + COALESCE,
#   GROUP BY user -- every user appears, even with 0 posts.
#
# YOUR CODE:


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
        # every value below travels as a parameter -- lesson 06's rule
        try:
            if choice == "1":
                username = input("username: ").strip()
                plan = input("plan [free/pro]: ").strip() or "free"
                # YOUR CODE calls add_user(conn, username, plan)
                pass
            elif choice == "2":
                author_id = int(input("author id: "))
                title = input("title: ").strip()
                published = input("published? [y/N]: ").strip().lower() == "y"
                # YOUR CODE calls add_post(conn, author_id, title, published)
                pass
            elif choice == "3":
                # YOUR CODE calls list_posts(conn)
                pass
            elif choice == "4":
                post_id = int(input("post id: "))
                # YOUR CODE calls read_post(conn, post_id)
                pass
            elif choice == "5":
                username = input("username to delete: ").strip()
                # YOUR CODE calls delete_user(conn, username)
                pass
            elif choice == "6":
                # YOUR CODE calls stats(conn)
                pass
        except sqlite3.IntegrityError as e:
            print("  schema refused:", e)
        except ValueError:
            print("  numbers, please.")
    conn.close()
    print("bye")


if __name__ == "__main__":
    main()
