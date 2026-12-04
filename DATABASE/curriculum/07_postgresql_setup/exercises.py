# DATABASE Exercise 07: PostgreSQL Setup
# Run this script with: python3 exercises.py
#
# This exercise file is SETUP-AWARE: it checks whether psycopg and a
# running PostgreSQL are reachable, and walks you through the setup
# (lecture.md Part 1) when they are not. Nothing here hard-fails.

import os
import sys

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://app_user:dev-password@localhost:5432/shop"
)


def psycopg_available():
    try:
        import psycopg  # noqa: F401
        return True
    except ImportError:
        return False


def server_reachable():
    try:
        import psycopg
        with psycopg.connect(DATABASE_URL, connect_timeout=3):
            return True
    except Exception:
        return False


def print_setup_guide():
    print("PostgreSQL is not reachable yet. The setup steps (lecture.md Part 1):\n")
    print("  1. Install:")
    print("       sudo apt install postgresql          # Ubuntu/Debian")
    print("       docker run --name pg -e POSTGRES_PASSWORD=secret -p 5432:5432 -d postgres:16")
    print("  2. Make a user and database:")
    print("       sudo -u postgres psql")
    print("         CREATE USER app_user WITH PASSWORD 'dev-password';")
    print("         CREATE DATABASE shop OWNER app_user;")
    print("  3. Install the driver and export the URL:")
    print('       pip install "psycopg[binary]"')
    print('       export DATABASE_URL="postgresql://app_user:dev-password@localhost:5432/shop"')
    print("  4. Run this script again.\n")


def main():
    if not psycopg_available():
        print("psycopg is not installed.")
        print('  pip install "psycopg[binary]"')
        print_setup_guide()
        return 1
    if not server_reachable():
        print("psycopg is installed, but the server is not reachable at:")
        print(f"  {DATABASE_URL}")
        print_setup_guide()
        return 1

    import psycopg

    print("Connected. Running the lecture Part 3 script against YOUR server.\n")
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            # --- the Part 3 script ---
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    name TEXT NOT NULL,
                    plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')),
                    active BOOLEAN NOT NULL DEFAULT true
                )""")
            cur.execute("INSERT INTO users (name, plan) VALUES (%s, %s) RETURNING id",
                        ("ana", "pro"))
            new_id = cur.fetchone()[0]
            conn.commit()
            cur.execute("SELECT id, name, active FROM users WHERE id = %s", (new_id,))
            print("inserted ->", cur.fetchone())          # expect: (1, 'ana', True)

            # --- duplicate email refusal (UniqueViolation) ---
            cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS email TEXT UNIQUE")
            conn.commit()
            cur.execute("UPDATE users SET email = 'ana@x.com' WHERE id = %s", (new_id,))
            cur.execute("INSERT INTO users (name, email) VALUES (%s, %s)",
                        ("copy", "ana@x.com"))
            try:
                conn.commit()
            except Exception as e:
                conn.rollback()
                print("refused ->", type(e).__name__, "|", e)
                # expect: UniqueViolation ... duplicate key value violates unique constraint

            # --- lesson 05 SQL, same engine ---
            cur.execute("SELECT COUNT(*) FROM users")
            print("count ->", cur.fetchone()[0])
    print("\nDone. Same SQL, new engine.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
