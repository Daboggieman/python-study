# 🗄️ DATABASE — Relational & Non-Relational Databases with Python

A dedicated module covering databases — both **relational** (SQL) and **non-relational** (NoSQL) — and every way to work with them from Python. Built in the same two-part style as the rest of this repo:

- **`curriculum/`** — 12 lessons. Each is a folder with `lecture.md` (a deep, first-principles walkthrough where every code block is runnable) + `exercises.py` (TODOs mapped to the lecture parts) + `solution.py` (a working reference answer).
- **`quest/`** — 24 practice problems in the same style as the root `python-quest/` folder, spread across four difficulty tiers (`01_easy` → `04_extremely_hard`), each with a question spec (`quest/questions/<tier>/`) and a starter answer stub (`quest/answers/`).
- **`resources/`** — `cheatsheet.md` (one-page reference for everything in this module) and `links.md` (every W3Schools/YouTube/article link used throughout, consolidated). For the deep, exhaustive SQL reference, see [`RESOURCES/sql_cheatsheet.md`](../RESOURCES/sql_cheatsheet.md) — 58 sections, every SQLite claim machine-verified.

## The One Big Idea

Databases exist to solve one problem: **your data must outlive your program, survive crashes, and answer questions fast — even when a thousand things read and write it at once.** Python variables die when the process dies; files lose every guarantee the moment two writers show up. Everything in this module flows from that.

## Curriculum Order

| # | Topic | Engine | Needs install? |
|---|---|---|---|
| 01 | What Is a Database, Really | SQLite (stdlib) | no |
| 02 | SQLite with Python — `sqlite3` | SQLite (stdlib) | no |
| 03 | CRUD: Manipulating Data | SQLite (stdlib) | no |
| 04 | Schema Design: Keys & Constraints | SQLite (stdlib) | no |
| 05 | Joins & Aggregation | SQLite (stdlib) | no |
| 06 | Transactions & Safety (incl. SQL injection) | SQLite (stdlib) | no |
| 07 | PostgreSQL Setup + psycopg | PostgreSQL | yes (guide included) |
| 08 | SQLAlchemy: SQL Toolkit & ORM | PostgreSQL/SQLite | yes (guide included) |
| 09 | The NoSQL Landscape | stdlib demos | no |
| 10 | MongoDB with Python — `pymongo` | MongoDB | yes (guide included) |
| 11 | Redis with Python — `redis-py` | Redis | yes (guide included) |
| 12 | Capstone Projects | all of the above | per project |

**Lessons 01–06 run on your machine right now** — SQLite ships inside Python's standard library, so every code block in those lessons executes with plain `python3`. Lessons 07, 08, 10 and 11 each start with a **Setup** section (install steps for Ubuntu/Debian, macOS and Docker), and their code blocks need that engine installed first.

## Suggested Study Flow

1. Read `curriculum/NN_topic/lecture.md`.
2. Complete `curriculum/NN_topic/exercises.py` (run it often — unfinished TODOs just print nothing).
3. Compare with `solution.py` **only after** your version works.
4. Solve the matching `quest/` problems (filenames are prefixed `db_`; tiers go easy → extremely hard).
5. Keep `resources/cheatsheet.md` open as a running reference while you work.

## Setup at a Glance

```bash
# SQLite — nothing to do. It is inside Python.

# PostgreSQL (Ubuntu/Debian)
sudo apt install postgresql
sudo -u postgres createuser --interactive

# SQLAlchemy (any OS, into your virtualenv)
pip install sqlalchemy

# MongoDB (Ubuntu) — see lesson 10 for the full guide
sudo apt install mongodb-org        # after adding the official repo

# Redis (Ubuntu)
sudo apt install redis-server
pip install redis

# Fastest alternative for ANY of them: Docker (you already have the DOCKER module)
docker run --name pg -e POSTGRES_PASSWORD=secret -p 5432:5432 -d postgres:16
```

Each setup lesson (07, 08, 10, 11) has the full, tested commands — the block above is just the map.

This module assumes you're comfortable with the fundamentals in the root `curriculum/` folder (functions, dicts, classes, file I/O) — start there first if you haven't already.
