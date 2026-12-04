# 📚 DATABASE Learning Resources

Curated, time-tested resources for every topic in `DATABASE/curriculum/`. Each lesson also links its own topic-specific resources inline — this file is the consolidated master list.

## W3Schools — SQL Track
- [SQL Tutorial](https://www.w3schools.com/sql/) — the grammar itself, lesson by lesson
- [SQL CREATE TABLE](https://www.w3schools.com/sql/sql_create_table.asp)
- [SQL UPDATE](https://www.w3schools.com/sql/sql_update.asp) / [SQL DELETE](https://www.w3schools.com/sql/sql_delete.asp)
- [SQL Joins](https://www.w3schools.com/sql/sql_join.asp) — the visual Venn-diagram page (lesson 05)
- [SQL GROUP BY](https://www.w3schools.com/sql/sql_groupby.asp)

## Official Docs — the Source of Truth
- [Python `sqlite3` module](https://docs.python.org/3/library/sqlite3.html) — lessons 02–06 live here
- [SQLite — CREATE TABLE](https://www.sqlite.org/lang_createtable.html) — every constraint (lesson 04)
- [SQLite — foreign keys](https://www.sqlite.org/foreignkeys.html) — the pragma, ON DELETE policies
- [SQLite — rowid tables](https://www.sqlite.org/rowidtable.html) — why `INTEGER PRIMARY KEY` is special
- [SQLite — RETURNING](https://www.sqlite.org/lang_returning.html) — since 3.35
- [psycopg 3 — basic usage](https://www.psycopg.org/psycopg3/docs/basic/) — lesson 07
- [SQLAlchemy 2.0 — ORM tutorial](https://docs.sqlalchemy.org/en/20/tutorial/) — lesson 08
- [Alembic — tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html) — lesson 08 Part 5
- [PyMongo — tutorial](https://pymongo.readthedocs.io/en/stable/tutorial.html) — lesson 10
- [MongoDB — Aggregation Pipeline](https://www.mongodb.com/docs/manual/aggregation/) — lesson 10 Part 5
- [redis-py](https://redis-py.readthedocs.io/en/stable/) — lesson 11
- [Redis — data types](https://redis.io/docs/latest/develop/data-types/) — lesson 11 Part 3

## YouTube — Time-Tested Channels
- [Fireship — 7 Database Paradigms](https://www.youtube.com/watch?v=W2Z7GCL2f64) — the NoSQL landscape in 10 minutes (lessons 01, 09)
- [Corey Schafer — SQLite Tutorial](https://www.youtube.com/watch?v=pd-0G0MigUA) — lessons 02–03 on video
- [Amigoscode — PostgreSQL Course](https://www.youtube.com/watch?v=zw4s3Ey8jxk) — install + SQL on a real server (lesson 07)
- [Computerphile — SQL Injection](https://www.youtube.com/watch?v=ciNHn38EyRc) — lesson 06's attack on video
- [FreeCodeCamp — Database Design Course](https://www.youtube.com/watch?v=ztHopE5Wnpc) — normalization in depth (lesson 04)
- [Pretty Printed](https://www.youtube.com/@PrettyPrintedTutorials) — SQLAlchemy series, in order (lesson 08)
- [MongoDB University](https://www.youtube.com/@MongoDBUniversity) — the official MongoDB course channel (lesson 10)
- [Redis](https://www.youtube.com/@Redisinc) — official tutorials (lesson 11)

## Articles & References
- [Real Python — Data Management with Python, SQLite, and SQLAlchemy](https://realpython.com/python-sqlite-sqlalchemy/)
- [Real Python — PostgreSQL with psycopg](https://realpython.com/psycopg3-postgresql-python/)
- [OWASP — SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html) — lesson 06, as the industry standard
- [SQLite — locking and concurrency](https://www.sqlite.org/lockingv3.html) — when you reach `BEGIN IMMEDIATE`
- [SQLite — most widely deployed](https://www.sqlite.org/mostdeployed.html) — why "embedded" is everywhere
- [ACID vs BASE](https://www.mongodb.com/basics/acid-transactions) — the consistency trade (lesson 09)

## In This Repo
- [`RESOURCES/sql_cheatsheet.md`](../RESOURCES/sql_cheatsheet.md) — the deep, exhaustive SQL reference: 58 sections, every SQLite-runnable claim machine-verified (cookbook recipes, REST patterns, queues, multi-tenancy, EXPLAIN, 16 exercises)
- [`DATABASE/quest/questions/`](../quest/questions/) — 24 original problems, four difficulty tiers
