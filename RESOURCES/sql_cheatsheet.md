# 🗄️ SQL & Python Cheatsheet

A comprehensive quick-reference for SQL and every way SQL meets Python — Python 3.12+, SQLite 3.45+ (stdlib), PostgreSQL 15–18.

Companion to [python_cheatsheet.md](python_cheatsheet.md). Dialect badges on lines that are **not** portable:

```sql
-- SQLite    : only works in SQLite
-- PostgreSQL: only works in PostgreSQL
-- MySQL     : only works in MySQL
-- (no badge) : works in all three
```

---

## Table of Contents

**Part A — SQL itself**
1. [What SQL is](#1-what-sql-is) · 2. [Data types](#2-data-types) · 3. [Create: databases, schemas, tables, constraints](#3-create-databases-schemas-tables-constraints) · 4. [ALTER & DROP](#4-alter--drop) · 5. [INSERT, upsert, RETURNING](#5-insert-upsert-returning) · 6. [SELECT fundamentals](#6-select-fundamentals) · 7. [Operators, predicates & NULL logic](#7-operators-predicates--null-logic) · 8. [Built-in functions](#8-built-in-functions) · 9. [Aggregation: GROUP BY & HAVING](#9-aggregation-group-by--having) · 10. [Joins](#10-joins) · 11. [Set operations](#11-set-operations) · 12. [Subqueries](#12-subqueries) · 13. [CTEs incl. recursive](#13-ctes-common-table-expressions) · 14. [Window functions](#14-window-functions) · 15. [Views](#15-views) · 16. [Indexes & query performance](#16-indexes--query-performance) · 17. [Transactions & isolation](#17-transactions--isolation) · 18. [Users, roles & permissions](#18-users-roles--permissions) · 19. [JSON storage](#19-json-storage) · 20. [Dates & times](#20-dates--times) · 21. [Full-text search](#21-full-text-search) · 22. [Schema design & normalization](#22-schema-design--normalization) · 23. [Classic SQL pitfalls](#23-classic-sql-pitfalls)

**Part B — SQL meets Python**
24. [DB-API 2.0 (PEP 249)](#24-db-api-20-pep-249--the-contract) · 25. [sqlite3 (stdlib)](#25-sqlite3-stdlib--your-daily-driver) · 26. [PostgreSQL with psycopg 3](#26-postgresql-with-psycopg-3) · 27. [Other engines](#27-other-engines-cheat-table) · 28. [SQLAlchemy 2.0](#28-sqlalchemy-20) · 29. [pandas / DuckDB / Polars](#29-pandas--duckdb--polars) · 30. [SQL injection & safe composition](#30-sql-injection--safe-composition) · 31. [App patterns: pools, transactions, N+1](#31-app-patterns-pools-transactions-n1) · 32. [Migrations with Alembic](#32-migrations-with-alembic) · 33. [Testing SQL from Python](#33-testing-sql-from-python) · 34. [Performance in the Python layer](#34-performance-in-the-python-layer) · 35. [Python-side pitfalls](#35-python-side-pitfalls) · 36. [Version matrix: when features arrived](#36-version-matrix-when-features-arrived) · 37. [Worked example: users & posts, end to end](#37-worked-example-users--posts-end-to-end)

**Part C — Patterns & operations**
38. [SQL cookbook: practical query recipes](#38-sql-cookbook-practical-query-recipes) · 39. [REST-to-SQL: queries that serve list endpoints](#39-rest-to-sql-queries-that-serve-list-endpoints) · 40. [Auth: users, sessions, roles and row scoping](#40-auth-users-sessions-roles-and-row-scoping) · 41. [Job queues and the outbox pattern](#41-job-queues-and-the-outbox-pattern) · 42. [SQLite concurrency cookbook](#42-sqlite-concurrency-cookbook) · 43. [Multi-tenancy patterns](#43-multi-tenancy-patterns) · 44. [Triggers, audit trails and stored procedures](#44-triggers-audit-trails-and-stored-procedures) · 45. [Partitioning and advanced DDL](#45-partitioning-and-advanced-ddl) · 46. [Choosing keys: identity vs UUID](#46-choosing-keys-identity-vs-uuid) · 47. [Sargability: keeping indexes usable](#47-sargability-keeping-indexes-usable) · 48. [Reading EXPLAIN output](#48-reading-explain-output) · 49. [Operations: backups, vacuum, slow queries, replicas](#49-operations-backups-vacuum-slow-queries-replicas) · 50. [Dialect master table](#50-dialect-master-table)

**Part D — Deeper Python, practice & reference**
51. [More driver patterns: LISTEN/NOTIFY, pipeline, adapters](#51-more-driver-patterns-listennotify-pipeline-adapters) · 52. [Configuration from the environment](#52-configuration-from-the-environment) · 53. [Observability from Python](#53-observability-from-python) · 54. [CSV import and export recipes](#54-csv-import-and-export-recipes) · 55. [Exercises with hidden answers](#55-exercises-with-hidden-answers) · 56. [Glossary](#56-glossary) · 57. [Go deeper](#57-go-deeper) · 58. ["I need to do X" quick nav](#58-i-need-to-do-x-quick-nav)

---

# Part A — SQL itself

## 1. What SQL is

SQL (Structured Query Language) is the standard language for relational databases: data lives in **tables** (rows × columns), each row is identified by a **primary key**, tables reference each other with **foreign keys**. SQL is *declarative* — you state **what** you want, the database decides **how** to get it (that plan is visible with `EXPLAIN`).

The five sublanguages (all the keywords you'll ever type fall in one of these):

| Family | Job | Keywords |
|---|---|---|
| **DDL** — Data Definition | shape of the data | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| **DML** — Data Manipulation | change the data | `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| **DQL** — Data Query | read the data | `SELECT` |
| **DCL** — Data Control | who may do what | `GRANT`, `REVOKE` |
| **TCL** — Transaction Control | group work safely | `BEGIN`, `COMMIT`, `ROLLBACK`, `SAVEPOINT` |

Dialect reality: SQL has a standard (ISO/IEC 9075) but every engine adds its own dialect. In practice you'll meet:

| Engine | Where you'll meet it | Notes |
|---|---|---|
| **SQLite** | stdlib of Python, phones, Electron, servers | serverless: the DB **is** the file; world's most deployed DB |
| **PostgreSQL** | default backend of the Python/web world | the "everything's built in" engine; what production APIs use |
| **MySQL / MariaDB** | WordPress, legacy stacks | MySQL 8.0/8.4 LTS + 9.x innovation line |
| **DuckDB** | analytics inside Python | like SQLite but columnar, reads Parquet/CSV directly |

This sheet teaches portable SQL first and flags dialect differences inline.

### Case sensitivity — three different rules, learn them once

```sql
-- Keywords:     NOT case sensitive.  select ... FROM ...  is legal but ugly.
-- Identifiers:  created as written, but lookups fold differently:
--   PostgreSQL folds UNQUOTED identifiers to lowercase: Users == users
--   MySQL: case sensitivity follows the OS filesystem (varies!)
--   SQLite: ASCII case-insensitive for unquoted, per SQL standard
-- String VALUES are always case sensitive:  'ana' <> 'Ana'
```

### Comments and quoting

```sql
-- line comment
/* block
   comment */

SELECT 'a string', 'it''s escaped', "an identifier (PG/SQLite)", `mysql identifier`;
-- PostgreSQL: '...' strings, "..." = exact-case identifiers, never for values
-- MySQL:      "..." is ALSO a string by default; identifiers use backticks
-- SQLite:     '...' strings, "..." identifiers (tolerates '...' as identifier when unambiguous)
```

## 2. Data types

Rule of thumb: PostgreSQL has the richest set; SQLite has only 5 storage classes but accepts any type name (with "affinity" rules); MySQL sits between.

### Numbers

```sql
CREATE TABLE nums (
  small  SMALLINT,          -- ±32,768
  medium INTEGER,           -- ±2.1 billion (the default choice)
  big    BIGINT,            -- ±9.2 quintillion (IDs that could grow huge)
  exact  NUMERIC(10, 2),    -- EXACT decimal, 10 digits, 2 after the point → MONEY
  approx REAL,              -- 4-byte float, approximate
  dble   DOUBLE PRECISION,  -- 8-byte float, approximate
  -- SQLite accepts all the names above; everything numeric is INTEGER or REAL
  -- under the hood (affinity), with NUMERIC affinity trying to convert.
  -- MySQL calls DOUBLE PRECISION just DOUBLE and adds TINYINT/MEDIUMINT.
);
```

**The money rule:** never store money in `REAL`/`FLOAT`/`DOUBLE` — binary floats can't represent `0.1` exactly, so totals drift. Use `NUMERIC`/`DECIMAL` (Postgres/MySQL), or store integer *cents* (works everywhere, fastest, and what you'll do in SQLite). In Python, `NUMERIC` comes back as `decimal.Decimal` — exact but slower; SQLite `REAL` comes back as `float`.

### Text

```sql
CREATE TABLE texts (
  short_code VARCHAR(10),   -- PG/MySQL: limit enforced. MySQL REQUIRES a length.
  bio        TEXT,          -- PG/SQLite: unbounded, the normal choice.
  -- VARCHAR in PG is TEXT with a limit; TEXT is never slower in PG.
  -- SQLite treats VARCHAR(10) and TEXT identically (no length enforcement).
  code_utf8  TEXT,          -- all engines store UTF-8; MySQL: utf8mb4 (NOT utf8!)
);
```

### Booleans, binary, UUID

```sql
CREATE TABLE flags (
  active  BOOLEAN,               -- PG: true/false. SQLite: INTEGER 0/1 (no bool type).
                                 -- MySQL: BOOLEAN = TINYINT(1), prints as 1/0.
  avatar  BLOB,                  -- raw bytes (SQLite: BLOB; PG: BYTEA; MySQL: BLOB)
  id      UUID,                  -- PostgreSQL: real 16-byte UUID type
  id_txt  TEXT                   -- SQLite/MySQL: store UUIDs as TEXT or BLOB(16)
  -- PostgreSQL 18 adds uuidv7(): time-ordered UUIDs → better index locality than uuidv4
);
```

### Dates & times

```sql
CREATE TABLE events (
  happened_at  TIMESTAMP,          -- date + time, no zone (PG). MySQL: DATETIME.
  happened_tz  TIMESTAMPTZ,        -- PG: date + time + timezone-aware (UTC internally).
  just_day     DATE,               -- calendar date
  just_time    TIME,               -- time of day
  duration     INTERVAL,           -- PostgreSQL: real duration type ('1 day 2 hours')
  created_ms   BIGINT              -- SQLite convention: unix epoch milliseconds
  -- SQLite has NO date type: store TEXT ISO-8601 ('2026-12-04T10:00:00Z')
  -- or INTEGER unix epoch; use the date functions to compute (section 20).
  -- The timezone rule for servers: store UTC (timestamptz), convert at the edge.
);
```

### Semi-structured & fancy types

```sql
CREATE TABLE modern (
  meta      JSONB,       -- PostgreSQL: binary JSON, indexable, deduplicated keys
  meta_txt  JSON,        -- SQLite/MySQL: JSON stored as text with validation+helpers
  tags      TEXT[],      -- PostgreSQL: arrays of anything ('{"a","b"}')
  status    order_state, -- PostgreSQL: CREATE TYPE order_state AS ENUM ('new','paid','shipped');
  -- MySQL has its own ENUM('new','paid','shipped') column type.
  -- SQLite pattern: TEXT + CHECK (status IN ('new','paid','shipped')).
  price_cents INTEGER    -- the portable "money" type
);
```

## 3. Create: databases, schemas, tables, constraints

```sql
-- Databases (server engines; SQLite needs nothing — a file IS the database)
CREATE DATABASE shop;                 -- PostgreSQL / MySQL
CREATE SCHEMA billing;                -- PostgreSQL: a namespace inside a database
SET search_path TO billing, public;   -- PostgreSQL: which schemas to look in
```

### CREATE TABLE with every constraint

```sql
CREATE TABLE users (
  id          INTEGER PRIMARY KEY,              -- simplest PK (SQLite: alias of rowid)
  -- PostgreSQL production choice: id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY
  -- (SQL-standard auto-increment; serial is the older PG shortcut)
  email       TEXT NOT NULL UNIQUE,             -- uniqueness enforced by an index
  username    TEXT NOT NULL CHECK (length(username) >= 3),
  age         INTEGER CHECK (age IS NULL OR (age >= 13 AND age < 150)),
  plan        TEXT NOT NULL DEFAULT 'free',
  bio         TEXT DEFAULT NULL,
  balance_cents BIGINT NOT NULL DEFAULT 0 CHECK (balance_cents >= 0),
  created_at  TIMESTAMP NOT NULL DEFAULT now()  -- PostgreSQL
  -- SQLite:  DEFAULT CURRENT_TIMESTAMP
  -- MySQL:   DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE posts (
  id          INTEGER PRIMARY KEY,
  author_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  --        ^ FOREIGN KEY: the backbone of relational integrity
  title       TEXT NOT NULL,
  slug        TEXT NOT NULL,
  views       INTEGER NOT NULL DEFAULT 0,
  published   BOOLEAN NOT NULL DEFAULT false,
  created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (author_id, slug)                      -- table-level constraint: composite
  -- CONSTRAINT posts_author_slug_key UNIQUE (author_id, slug)  -- named version
);
```

### Foreign key actions — what happens to children

```sql
CREATE TABLE posts2 (
  author_id INTEGER REFERENCES users(id)
    ON DELETE CASCADE    -- delete the user → their posts vanish too
    ON UPDATE CASCADE,   -- PK change propagates
  -- other options: ON DELETE SET NULL | SET DEFAULT | RESTRICT | NO ACTION
  -- RESTRICT/NO ACTION: refuse to delete the parent while children exist
  -- (NO ACTION allows deferral; RESTRICT checks immediately — PG)
  --
  -- ⚠️ SQLite DOES NOT ENFORCE foreign keys unless you switch them on
  --    in EVERY connection: PRAGMA foreign_keys = ON;
  --    (it's off by default for backwards compatibility — classic gotcha)
);
```

### Generated columns & identity

```sql
-- Generated: computed from other columns, stored or virtual
CREATE TABLE items (
  price_cents  INTEGER NOT NULL,
  qty          INTEGER NOT NULL,
  total_cents  INTEGER GENERATED ALWAYS AS (price_cents * qty) STORED,
  -- SQLite 3.31+: yes (VIRTUAL or STORED). MySQL 5.7+: yes. PG 12+: yes.
  id           INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY  -- PG 10+
);
```

### SQLite extras

```sql
CREATE TABLE strict_typed (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  score REAL
) STRICT;              -- SQLite 3.37+: actually enforce the declared types
                       -- (default SQLite is famously permissive about types)

CREATE TABLE lookup (
  k TEXT PRIMARY KEY,
  v TEXT
) WITHOUT ROWID;       -- store the table clustered by the PK itself (small lookups)
```

## 4. ALTER & DROP

```sql
ALTER TABLE users ADD COLUMN phone TEXT;                    -- add
ALTER TABLE users ADD COLUMN phone TEXT DEFAULT NULL;       -- add with default
ALTER TABLE users RENAME COLUMN phone TO tel;               -- rename
ALTER TABLE users DROP COLUMN tel;                          -- drop (SQLite 3.35+)
ALTER TABLE users RENAME TO accounts;                       -- rename table
ALTER TABLE users ALTER COLUMN bio SET NOT NULL;            -- PostgreSQL/MySQL
ALTER TABLE users ALTER COLUMN bio TYPE TEXT;               -- PostgreSQL
ALTER TABLE users MODIFY COLUMN bio TEXT;                   -- MySQL syntax
ALTER TABLE users ADD CONSTRAINT users_email_key UNIQUE (email);  -- named constraint
-- SQLite: DROP COLUMN since 3.35, but still no ADD CONSTRAINT / ALTER COLUMN TYPE —
-- the SQLite workaround is the "12-step recreate": create new table, copy, drop, rename.

DROP TABLE IF EXISTS posts;      -- remove table (+data)
DROP DATABASE IF EXISTS shop;    -- remove everything (server engines)
TRUNCATE TABLE posts;            -- empty a table fast, keep its definition
                                 -- (SQLite: no TRUNCATE — use DELETE FROM posts)
```

## 5. INSERT, upsert, RETURNING

```sql
-- Single row
INSERT INTO users (email, username, age) VALUES ('ana@example.com', 'ana', 21);

-- Multi-row (one statement = one round trip = much faster than N statements)
INSERT INTO users (email, username) VALUES
  ('bo@example.com', 'bo'),
  ('cy@example.com', 'cy'),
  ('di@example.com', 'di');

-- Insert from another table
INSERT INTO users_archive (email, username)
  SELECT email, username FROM users WHERE plan = 'free';

-- Insert with defaults / positional (column order matters — fragile, avoid in prod)
INSERT INTO users DEFAULT VALUES;
INSERT INTO users VALUES (NULL, 'ed@example.com', 'ed', NULL, 'free', NULL, 0, now());

-- RETURNING: get back what the database generated (ids, timestamps) — huge for APIs
INSERT INTO users (email, username) VALUES ('ef@example.com', 'ef')
  RETURNING id, created_at;          -- PostgreSQL & SQLite 3.35+; MySQL: no (use lastrowid)

-- UPSERT — "insert, or update if the key already exists"
INSERT INTO users (email, username, plan)
VALUES ('ana@example.com', 'ana', 'pro')
ON CONFLICT (email) DO UPDATE SET plan = excluded.plan;
--   ^ the row you tried to insert, referred to as "excluded"
ON CONFLICT (email) DO NOTHING;      -- or: silently skip duplicates

-- PostgreSQL 15+: SQL-standard MERGE (SQLite: no; MySQL: no)
MERGE INTO users AS u
USING (VALUES ('ana@example.com', 'ana', 'pro')) AS new(email, username, plan)
ON u.email = new.email
WHEN MATCHED THEN UPDATE SET plan = new.plan
WHEN NOT MATCHED THEN INSERT (email, username, plan) VALUES (new.email, new.username, new.plan);

-- MySQL dialect: INSERT ... ON DUPLICATE KEY UPDATE (similar job, different spelling)
```

## 6. SELECT fundamentals

```sql
SELECT * FROM users;                          -- every column (fine to explore; avoid in prod)
SELECT email, username FROM users;            -- projection: chosen columns
SELECT email AS addr FROM users;              -- alias (AS optional)
SELECT email FROM users AS u;                 -- table alias

SELECT email FROM users
WHERE plan = 'pro'                            -- filter rows
ORDER BY created_at DESC                      -- sort: DESC newest first (ASC default)
LIMIT 10                                      -- first 10 only
OFFSET 20;                                    -- skip 20 (rows 21–30; see pagination note, 16)

SELECT DISTINCT plan FROM users;              -- unique values only
SELECT DISTINCT ON (author_id) author_id, title, created_at  -- PostgreSQL: first row
FROM posts ORDER BY author_id, created_at DESC;               -- per group (top-1-per-group)

-- ORDER BY details
SELECT * FROM posts ORDER BY views DESC NULLS LAST;   -- PostgreSQL: control NULL placement
SELECT * FROM posts ORDER BY 2;                       -- by 2nd column (works; unreadable; avoid)
SELECT email FROM users ORDER BY email COLLATE NOCASE; -- SQLite: case-insensitive sort
```

**Every `SELECT` reads in this logical order** (you write FROM→…→ORDER BY, the engine *evaluates* it in this order — which is why you can't use a column alias in `WHERE`):

```sql
FROM → JOIN → WHERE → GROUP BY → HAVING → SELECT (aliases born here) → DISTINCT → ORDER BY → LIMIT
```

## 7. Operators, predicates & NULL logic

```sql
-- Comparison: =  <>  (or !=)  <  <=  >  >=
SELECT * FROM users WHERE plan <> 'free';

-- Logic: AND  OR  NOT   (precedence: NOT > AND > OR — parenthesize to be safe)
SELECT * FROM users WHERE plan = 'pro' AND (age >= 18 OR verified);

-- Concatenation
SELECT first_name || ' ' || last_name AS full_name FROM profiles;  -- || in PG/SQLite
SELECT CONCAT(first_name, ' ', last_name) FROM profiles;           -- MySQL (PG has CONCAT too)

-- Pattern matching
SELECT * FROM users WHERE email LIKE '%@example.com';   -- % = any run, _ = one char
SELECT * FROM users WHERE email NOT LIKE 'support%';
SELECT * FROM users WHERE name ILIKE '%ana%';           -- PostgreSQL: case-insensitive LIKE
SELECT * FROM users WHERE name LIKE '%ana%' COLLATE NOCASE;  -- SQLite: same job
SELECT * FROM files WHERE path GLOB '*.py';             -- SQLite: Unix-style wildcards

SELECT * FROM logs WHERE msg ~ 'timeout|failed';        -- PostgreSQL: regex
SELECT * FROM logs WHERE msg !~ 'debug';                -- not matching regex

-- Lists and ranges
SELECT * FROM users WHERE plan IN ('free', 'trial');
SELECT * FROM posts WHERE created_at BETWEEN '2026-01-01' AND '2026-12-31';

-- NULL: there is only ONE correct test
SELECT * FROM users WHERE bio IS NULL;         -- ✅
SELECT * FROM users WHERE bio IS NOT NULL;     -- ✅
-- SELECT * FROM users WHERE bio = NULL;       -- ❌ never true (NULL is not equal to anything)
```

### Three-valued logic — the NULL mental model

`NULL` means *unknown*, not zero/empty. Any comparison with `NULL` yields **unknown** (a third truth value), and `WHERE` keeps only rows that are **true**:

```sql
-- bio = 'x'  → true/false/unknown ; bio <> 'x' → also unknown when bio IS NULL
SELECT * FROM users WHERE bio <> 'x';      -- ⚠️ rows with NULL bio are MISSING here too!
SELECT * FROM users WHERE bio IS DISTINCT FROM 'x';  -- PostgreSQL: true NULL-aware compare

-- The classic trap: NOT IN with a NULL in the list
--   x NOT IN (1, 2, NULL)  →  unknown for EVERY x  →  returns zero rows, silently
SELECT * FROM users WHERE id NOT IN (SELECT author_id FROM posts);  -- 💥 if posts has
                                        -- any NULL author_id: empty result, no error
-- Safe forms:
SELECT * FROM users WHERE id NOT IN (SELECT author_id FROM posts WHERE author_id IS NOT NULL);
SELECT * FROM users u WHERE NOT EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id);  -- ✅
```

### Casting

```sql
SELECT CAST('42' AS INTEGER);         -- portable
SELECT '42'::INTEGER;                 -- PostgreSQL shorthand (::)
SELECT 7 / 2;                         -- = 3 in PG/SQLite: integer division!
SELECT 7.0 / 2;                       -- = 3.5 (force float by making one side a float)
SELECT 7 / 2.0;
```

## 8. Built-in functions

### Conditional & NULL handling

```sql
SELECT COALESCE(bio, '(no bio)') FROM users;          -- first non-NULL (portable, everywhere)
SELECT NULLIF(status, '') FROM items;                 -- NULL if equal ('' → NULL)
SELECT COALESCE(NULLIF(status, ''), 'unknown') FROM items;  -- the combo: '' means unknown
SELECT GREATEST(views, 0), LEAST(views, 100) FROM posts;    -- PostgreSQL/MySQL
```

### CASE — SQL's if/else

```sql
-- Searched CASE (the flexible form)
SELECT username,
  CASE
    WHEN age < 13 THEN 'kid'
    WHEN age < 20 THEN 'teen'
    WHEN age IS NULL THEN 'unknown'
    ELSE 'adult'
  END AS age_band
FROM users;

-- Simple CASE (equality only)
SELECT CASE plan WHEN 'pro' THEN 1 WHEN 'free' THEN 0 ELSE -1 END AS rank FROM users;

-- CASE inside aggregates = conditional counting (a daily-driver pattern)
SELECT
  COUNT(*)                                         AS all_users,
  COUNT(*) FILTER (WHERE plan = 'pro')             AS pro_users,      -- PostgreSQL 9.4+
  SUM(CASE WHEN plan = 'pro' THEN 1 ELSE 0 END)    AS pro_users_portable  -- works everywhere
FROM users;
```

### Strings

```sql
SELECT UPPER('hi'), LOWER('HI'), LENGTH('hi'), TRIM('  hi  ');
SELECT SUBSTR('database', 1, 4);        -- 'data' (1-indexed; position, length)
SELECT POSITION('@' IN email) FROM users;   -- index of first '@' (0 if absent)
SELECT REPLACE('a-b-c', '-', '+');      -- 'a+b+c'
SELECT REVERSE('abc'), REPEAT('ab', 3); -- MySQL/PG: 'cba', 'ababab'
SELECT SPLIT_PART('a,b,c', ',', 2);     -- PostgreSQL: 'b'
SELECT FORMAT('%s has %s points', 'ana', 7);  -- PG/MySQL printf-style
SELECT LEFT('hello', 2), RIGHT('hello', 2);   -- 'he', 'lo' (PG/MySQL/SQLite 3.46+)
SELECT 'a' || 'b';                            -- concat (PG/SQLite); MySQL needs CONCAT()
```

### Numbers

```sql
SELECT ROUND(3.14159, 2), ABS(-5), MOD(10, 3);
SELECT FLOOR(3.7), CEIL(3.2);           -- 3, 4
SELECT RANDOM();                        -- PostgreSQL: [0,1); SQLite: RANDOM() in [-2^63, 2^63)
SELECT RAND();                          -- MySQL
```

### Dates & times

```sql
SELECT now(), CURRENT_DATE, CURRENT_TIME;             -- PostgreSQL (MySQL: NOW())
SELECT CURRENT_TIMESTAMP;                             -- portable

-- PostgreSQL
SELECT DATE_TRUNC('month', now());                    -- 2026-12-01 00:00:00
SELECT EXTRACT(YEAR FROM now()), EXTRACT(DOW FROM now());  -- 2026, day-of-week
SELECT now() + INTERVAL '7 days';                     -- arithmetic
SELECT AGE(TIMESTAMP '2026-01-01', TIMESTAMP '1990-06-15');  -- duration between

-- SQLite (dates = TEXT/INTEGER; functions convert and format)
SELECT date('now'), datetime('now'), time('now');
SELECT strftime('%Y-%m', created_at) FROM posts;      -- '2026-12'
SELECT date('now', '-7 days');                        -- a week ago
SELECT date(created_at, '+1 month') FROM posts;
SELECT unixepoch('now');                              -- seconds since 1970 (SQLite 3.38+)
SELECT strftime('%s','now') * 1000;                   -- epoch milliseconds
-- MySQL: DATE_ADD(NOW(), INTERVAL 7 DAY), DATE_FORMAT(d, '%Y-%m'), YEAR(d), DATEDIFF(...)
```

## 9. Aggregation: GROUP BY & HAVING

```sql
-- Collapse rows into one row per group
SELECT plan, COUNT(*) AS n
FROM users
GROUP BY plan;

-- WHERE filters rows BEFORE grouping; HAVING filters groups AFTER
SELECT author_id, COUNT(*) AS post_count
FROM posts
WHERE published                          -- only published posts enter the grouping
GROUP BY author_id
HAVING COUNT(*) >= 5                     -- only authors with ≥5 such posts survive
ORDER BY post_count DESC;
```

### The aggregate toolbox

```sql
SELECT COUNT(*), COUNT(bio), COUNT(DISTINCT plan) FROM users;
--   COUNT(*)      = all rows (even all-NULL ones)
--   COUNT(col)    = rows where col IS NOT NULL
--   COUNT(DISTINCT col) = distinct non-NULL values

SELECT SUM(views), AVG(views), MIN(views), MAX(views) FROM posts;
SELECT AVG(views)::NUMERIC(10,2) FROM posts;   -- PostgreSQL: tame the float digits

-- Strings: aggregate into a list (dialect spelling differs)
SELECT author_id, GROUP_CONCAT(title)        FROM posts GROUP BY author_id;  -- SQLite/MySQL(1 arg)
SELECT author_id, STRING_AGG(title, ', ')    FROM posts GROUP BY author_id;  -- PostgreSQL
SELECT author_id, GROUP_CONCAT(title SEPARATOR ', ') FROM posts GROUP BY author_id;  -- MySQL

-- Group by expressions (e.g. by month)
SELECT date_trunc('day', created_at) AS day, COUNT(*) FROM posts
GROUP BY day ORDER BY day;              -- PostgreSQL
SELECT strftime('%Y-%m-%d', created_at) AS day, COUNT(*) FROM posts
GROUP BY day ORDER BY day;              -- SQLite

-- GROUPING SETS / ROLLUP: several granularities in one pass (PostgreSQL/MySQL ROLLUP)
SELECT plan, age, COUNT(*) FROM users GROUP BY GROUPING SETS ((plan), (age), ());
SELECT plan, COUNT(*) FROM users GROUP BY ROLLUP (plan);
```

**Rule:** every `SELECT` column must be either in an aggregate or in the `GROUP BY` — the engine can't know which single value to show for a column that varies inside a group. (SQLite/MySQL historically allowed it and pick an arbitrary row; PostgreSQL refuses — the strict behavior is the correct one.)

## 10. Joins

Mental model without Venn diagrams: **`FROM` builds every pairing (Cartesian product), `ON` keeps the pairings that match, `LEFT JOIN` additionally keeps unmatched left rows padded with NULLs.**

```sql
-- INNER JOIN: only the pairings that match (default JOIN = INNER)
SELECT u.username, p.title
FROM users u
JOIN posts p ON p.author_id = u.id;

-- LEFT JOIN: every user, even ones with no posts (p.* becomes NULL for them)
SELECT u.username, p.title
FROM users u
LEFT JOIN posts p ON p.author_id = u.id;

-- RIGHT JOIN: every post, even with no valid author (PG/MySQL; SQLite: no — flip the tables)
SELECT u.username, p.title
FROM users u
RIGHT JOIN posts p ON p.author_id = u.id;

-- FULL OUTER JOIN: everything from both sides (PostgreSQL; SQLite/MySQL: no)
SELECT u.username, p.title
FROM users u
FULL OUTER JOIN posts p ON p.author_id = u.id;

-- CROSS JOIN: every × every (rare; the explicit version of the comma join)
SELECT a.name, b.name FROM users a CROSS JOIN users b;

-- Join on several columns / USING
SELECT * FROM a JOIN b ON a.x = b.x AND a.y = b.y;
SELECT * FROM a JOIN b USING (x, y);      -- same-named columns; one x,y in the output
```

### The joins you'll actually use most

```sql
-- Count per group INCLUDING empty groups (the "users with post count" classic)
SELECT u.username, COUNT(p.id) AS posts
FROM users u
LEFT JOIN posts p ON p.author_id = u.id
GROUP BY u.id, u.username;
--   ⚠️ COUNT(p.id) not COUNT(*): with COUNT(*) every empty user shows 1 (the NULL-padded row)

-- ANTI-JOIN: rows in A with NO match in B — two correct spellings
SELECT u.* FROM users u
LEFT JOIN posts p ON p.author_id = u.id
WHERE p.id IS NULL;                                        -- the LEFT JOIN spelling
SELECT u.* FROM users u
WHERE NOT EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id);  -- usually faster + NULL-safe

-- SELF-JOIN: a table joined to itself (needs aliases) — e.g. each user and their referrer
SELECT u.username, r.username AS referrer
FROM users u
LEFT JOIN users r ON r.id = u.referred_by;

-- PostgreSQL: join in UPDATE / DELETE
UPDATE posts SET views = 0
FROM users u WHERE posts.author_id = u.id AND u.plan = 'free';
DELETE FROM posts
USING users u WHERE posts.author_id = u.id AND u.banned;
```

**Join-key NULL gotcha:** `NULL = NULL` is unknown, so a row with `NULL` in the join key never matches anything — not even another NULL-keyed row.

## 11. Set operations

```sql
SELECT email FROM users
UNION        SELECT email FROM admins;    -- deduped union (slower: dedup is a sort/hash)
UNION ALL    SELECT ...                   -- keeps duplicates (fast; usually what you want)
INTERSECT    SELECT ...                   -- rows in both
EXCEPT       SELECT ...                   -- rows in first, not in second (MySQL: MINUS in Oracle)
```

Rules: same number of columns in every arm, compatible types, `ORDER BY`/`LIMIT` go at the very end and apply to the whole result.

```sql
-- e.g. symmetric difference of two id sets
SELECT id FROM new_table
UNION ALL
SELECT id FROM old_table
GROUP BY id HAVING COUNT(*) = 1;
```

## 12. Subqueries

```sql
-- Scalar subquery: one value
SELECT username, (SELECT COUNT(*) FROM posts p WHERE p.author_id = u.id) AS posts
FROM users u;

-- Table subquery (derived table): a query used as a FROM
SELECT band, COUNT(*) FROM (
  SELECT CASE WHEN age < 18 THEN 'minor' ELSE 'adult' END AS band FROM users
) t GROUP BY band;                       -- ⚠️ the subquery needs an alias (t)

-- IN / EXISTS: membership tests
SELECT * FROM users WHERE id IN (SELECT author_id FROM posts);
SELECT * FROM users u WHERE EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id);
--   IN       : database materializes the inner list (fine when small, NULL trap — section 7)
--   EXISTS   : stops at first match; NULL-safe; usually the better default for correlated checks

-- Correlated subquery: references the outer row (runs per row — can be slow)
SELECT u.username FROM users u
WHERE (SELECT COUNT(*) FROM posts p WHERE p.author_id = u.id) > 10;

-- LATERAL (PostgreSQL): subquery can see the current row of the FROM — "for each, compute"
SELECT u.username, top.title
FROM users u
LEFT JOIN LATERAL (
  SELECT title FROM posts p WHERE p.author_id = u.id
  ORDER BY p.created_at DESC LIMIT 3
) top ON true;                           -- top 3 posts per user
```

## 13. CTEs (Common Table Expressions)

A CTE is a named, temporary result for one statement — read from top to bottom like a pipeline. Better than a pile of nested subqueries.

```sql
WITH active AS (                    -- define
  SELECT * FROM users WHERE plan <> 'free'
),
their_posts AS (                    -- another, can reference the first
  SELECT p.* FROM posts p JOIN active a ON p.author_id = a.id
)
SELECT a.username, COUNT(tp.id) AS n       -- use
FROM active a JOIN their_posts tp ON tp.author_id = a.id
GROUP BY a.username;
```

### Recursive CTE — walk a hierarchy (org chart, threads, graphs)

```sql
-- All reports under boss id=1, with depth
WITH RECURSIVE reports AS (
  SELECT id, name, manager_id, 0 AS depth
  FROM employees WHERE manager_id = 1          -- seed: start row(s)
  UNION ALL
  SELECT e.id, e.name, e.manager_id, r.depth + 1
  FROM employees e
  JOIN reports r ON e.manager_id = r.id        -- step: expand one level per pass
)
SELECT * FROM reports ORDER BY depth;
-- ⚠️ a recursive CTE with no terminating condition loops forever — keep the step acyclic
-- (cycle guard: track visited ids in an array and stop when one reappears — PostgreSQL)

-- PostgreSQL 12+: MATERIALIZED forces the CTE to compute once (default is inlined since 12)
WITH big AS MATERIALIZED (SELECT ... FROM huge_table WHERE ...) SELECT ...;
```

## 14. Window functions

Window functions aggregate **across** rows but **keep** every row — the thing `GROUP BY` can't do. Anatomy: `f() OVER (PARTITION BY … ORDER BY …)`.

```sql
SELECT username, plan,
  ROW_NUMBER() OVER (PARTITION BY plan ORDER BY created_at) AS rn
FROM users;
--   PARTITION BY : the "window" (like GROUP BY groups, but rows stay separate)
--   ORDER BY     : order within the window (matters for ranking/offset functions)
```

### Ranking — the top-N-per-group toolkit

```sql
SELECT * FROM (
  SELECT u.username, p.title, p.views,
         ROW_NUMBER() OVER (PARTITION BY u.id ORDER BY p.views DESC) AS rn
  FROM users u JOIN posts p ON p.author_id = u.id
) ranked
WHERE rn <= 3;              -- 3 most-viewed posts per user
-- ROW_NUMBER(): 1,2,3,4      arbitrary tie order
-- RANK():        1,2,2,4      ties share rank, then a gap
-- DENSE_RANK():  1,2,2,3      ties share rank, no gap
-- NTILE(4):      buckets 1-4 (quartiles)
```

### Offsets & neighbors

```sql
SELECT day, revenue,
  LAG(revenue)  OVER (ORDER BY day) AS prev_day,         -- previous row's value
  LEAD(revenue) OVER (ORDER BY day) AS next_day,         -- next row's value
  revenue - LAG(revenue) OVER (ORDER BY day) AS delta    -- day-over-day change
FROM daily_stats;

SELECT name, score,
  FIRST_VALUE(score) OVER (ORDER BY score DESC) AS top_score
FROM players;
```

### Aggregates as windows — running totals

```sql
SELECT day, revenue,
  SUM(revenue) OVER (ORDER BY day) AS running_total,               -- cumulative
  SUM(revenue) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS week_ma,
  AVG(revenue) OVER (PARTITION BY plan) AS plan_avg                -- per-group average, all rows kept
FROM sales;
-- Frames: ROWS BETWEEN <n> PRECEDING AND <m> FOLLOWING — exact row counts
--         RANGE ... — value-based (default with ORDER BY: range to first peer)
-- Window functions run AFTER GROUP BY/HAVING; filter them via a subquery/CTE
-- (DuckDB adds a QUALIFY clause for this directly; SQLite 3.25+/PG both fine with subquery)
```

## 15. Views

```sql
CREATE VIEW active_users AS
SELECT id, username, email FROM users WHERE plan <> 'free' AND deleted_at IS NULL;

SELECT * FROM active_users WHERE username LIKE 'a%';   -- query it like a table
CREATE OR REPLACE VIEW active_users AS ...;            -- redefine (PostgreSQL/MySQL)

-- Materialized view: the result is COMPUTED AND STORED (PostgreSQL; SQLite/MySQL: no)
CREATE MATERIALIZED VIEW monthly_stats AS
SELECT date_trunc('month', created_at) AS month, COUNT(*) AS n
FROM posts GROUP BY 1;
REFRESH MATERIALIZED VIEW monthly_stats;               -- you own the staleness
REFRESH MATERIALIZED VIEW CONCURRENTLY monthly_stats;  -- without blocking readers (needs UNIQUE index)
-- A plain view recomputes every query; a materialized one is a snapshot you refresh.
```

## 16. Indexes & query performance

An index is a sorted lookup structure (B-tree) beside the table: turn a full scan (read every row) into a seek. Costs: writes get slower, disk grows.

```sql
CREATE INDEX idx_posts_author        ON posts (author_id);              -- FKs want indexes
CREATE UNIQUE INDEX idx_users_email  ON users (email);                  -- also enforces uniqueness
CREATE INDEX idx_posts_created       ON posts (created_at DESC);
CREATE INDEX idx_posts_pub_created   ON posts (published, created_at);  -- composite
CREATE INDEX idx_posts_unpub_created ON posts (created_at) WHERE NOT published;  -- partial (PG/SQLite)
CREATE INDEX idx_users_email_lc      ON users (lower(email));           -- expression (PG/SQLite)
CREATE INDEX idx_posts_cover         ON posts (author_id) INCLUDE (title); -- covering, PG 11+
CREATE INDEX idx_users_meta          ON users USING gin (meta);         -- PG: JSONB / arrays / trigram
DROP INDEX CONCURRENTLY idx_old;                                        -- PostgreSQL: no write lock
ANALYZE posts;                       -- refresh planner statistics (PG/MySQL: ANALYZE, SQLite: ANALYZE)
```

### Composite index column order rule

An index on `(published, created_at)` serves: filters/equalities on `published`, then ranges on `created_at` **within** a published value. It does **not** help a query filtering only `created_at` (leading-column rule). Think "phone book: sorted by last name, then first — findable by last name, not by first name."

### EXPLAIN — seeing the plan

```sql
EXPLAIN SELECT * FROM posts WHERE author_id = 7;          -- plan without running
EXPLAIN ANALYZE SELECT * FROM posts WHERE author_id = 7;  -- plan + real timings (it RUNS the query)
-- Read for: Seq Scan (full table read) vs Index Scan / Index Only Scan (seek),
-- rows estimates vs actual rows (a big gap = stale statistics or a bad plan), sorts, nested loops.
-- SQLite: EXPLAIN QUERY PLAN SELECT ...;
-- MySQL:  EXPLAIN SELECT ...; (EXPLAIN ANALYZE exists since MySQL 8.0.18)
```

### Pagination — OFFSET vs keyset

```sql
-- OFFSET: simple, but the engine still reads all skipped rows; page 10,000 is slow
SELECT * FROM posts ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 200000;
-- Keyset (cursor): constant speed at any depth — needs a sortable, unique tiebreaker
SELECT * FROM posts
WHERE (created_at, id) < ('2026-11-30T10:00:00', 4815)   -- PG row compare
ORDER BY created_at DESC, id DESC LIMIT 20;
-- then the next page's cursor = the last row's (created_at, id). This is what
-- "cursor pagination" in APIs means under the hood.
```

## 17. Transactions & isolation

A transaction makes a group of statements **all-or-nothing** (ACID: Atomic, Consistent, Isolated, Durable).

```sql
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 500 WHERE id = 1;
UPDATE accounts SET balance_cents = balance_cents + 500 WHERE id = 2;
COMMIT;                       -- both or neither. If anything failed:
ROLLBACK;                     -- forget everything since BEGIN

SAVEPOINT before_risky;
DELETE FROM posts WHERE views = 0;
ROLLBACK TO before_risky;     -- undo part of a transaction
RELEASE before_risky;
```

### Isolation levels — what concurrent transactions can see

| Level | Dirty reads | Non-repeatable reads | Phantom rows | Notes |
|---|---|---|---|---|
| READ UNCOMMITTED | possible | possible | possible | almost nobody uses it |
| READ COMMITTED | no | possible | possible | **PostgreSQL default** |
| REPEATABLE READ | no | no | possible* | MySQL default (*PG's RR actually snapshots → no phantoms) |
| SERIALIZABLE | no | no | no | **SQLite default**; PG offers it (conflicts → retry) |

```sql
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;   -- PostgreSQL/MySQL, inside BEGIN

-- Pessimistic locking: read with intent to modify
BEGIN;
SELECT * FROM accounts WHERE id = 1 FOR UPDATE;  -- other writers BLOCK until commit
UPDATE accounts SET balance_cents = balance_cents - 500 WHERE id = 1;
COMMIT;

-- SQLite specifics: one writer at a time, database-wide.
-- WAL mode (write-ahead log) lets readers run alongside one writer:
PRAGMA journal_mode = WAL;
PRAGMA busy_timeout = 5000;     -- wait up to 5s for the lock instead of failing instantly
```

**Deadlocks** (two transactions each holding what the other needs) are broken by the engine killing one — plan is: touch rows in a **consistent order**, keep transactions **short**, and **retry** on deadlock/serialization errors from your application.

## 18. Users, roles & permissions

```sql
-- PostgreSQL
CREATE ROLE app_user LOGIN PASSWORD '…';          -- a login role ("user")
GRANT SELECT, INSERT, UPDATE ON posts TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
REVOKE DELETE ON posts FROM app_user;
ALTER ROLE app_user SET search_path = billing, public;
CREATE ROLE readonly LOGIN PASSWORD '…';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly;

-- MySQL
CREATE USER 'app_user'@'%' IDENTIFIED BY '…';
GRANT SELECT, INSERT, UPDATE ON shop.* TO 'app_user'@'%';
FLUSH PRIVILEGES;

-- Principle: the application connects with an account that can do only what it needs.
-- Never point production code at a superuser.
-- PostgreSQL also has Row-Level Security (RLS): policies per row per role
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_orders ON orders FOR SELECT
  USING (user_id = current_setting('app.user_id')::int);  -- per-request user id, set by the app
```

## 19. JSON storage

```sql
-- PostgreSQL JSONB (binary, indexable — the one to use; JSON = text copy, validates only)
SELECT meta->'theme'                FROM users;   -- JSON object/array value
SELECT meta->>'theme'               FROM users;   -- as TEXT ('>' twice = text, no quotes)
SELECT meta#>'{prefs,lang}'         FROM users;   -- path into nested objects
SELECT meta#>>'{prefs,lang}'        FROM users;   -- path as text
SELECT * FROM users WHERE meta @> '{"pro": true}';       -- containment (indexable with GIN)
SELECT * FROM users WHERE meta ? 'theme';                -- key exists
SELECT jsonb_set(meta, '{theme}', 'dark') FROM users;    -- returns modified JSONB
SELECT jsonb_array_elements(meta->'tags');               -- explode an array to rows
SELECT * FROM users WHERE meta->>'age' ~ '^\d+$';        -- text ops on JSON values

-- SQLite (JSON1 functions; keys are paths)
SELECT json_extract(meta, '$.theme') FROM users;
SELECT json_extract(meta, '$.prefs.lang') FROM users;
SELECT * FROM users WHERE EXISTS (SELECT 1 FROM json_each(users.meta, '$.tags')
                                  WHERE value = 'admin');
-- SQLite 3.38+ makes -> and ->> work like PostgreSQL's.

-- MySQL: same -> / ->> operators as PG's text forms; JSON functions share names with SQLite.
-- Indexing JSON (PostgreSQL): GIN on the column, or an expression index on the hot path:
CREATE INDEX idx_users_theme ON users ((meta->>'theme'));
```

## 20. Dates & times

The rules that prevent 3 a.m. incidents:

1. **Store timestamps in UTC** — PostgreSQL `TIMESTAMPTZ` (stores UTC, renders in the session zone), SQLite as ISO-8601 UTC text or epoch integer.
2. `TIMESTAMP` *without* time zone in PG does **not** convert anything — it's a wall clock. Use `TIMESTAMPTZ` for events.
3. A `DATE` is a calendar date (no zone); a `TIME` interval between dates is an `INTERVAL`.

```sql
-- PostgreSQL
SELECT now(), now() AT TIME ZONE 'Africa/Lagos', now() AT TIME ZONE 'UTC';
SELECT created_at::date FROM posts;                        -- cast to day
SELECT EXTRACT(EPOCH FROM now()) AS unix_seconds;
SELECT * FROM posts WHERE created_at >= now() - INTERVAL '30 days';
SELECT DATE_TRUNC('week', created_at) FROM posts;          -- Monday of that week
SELECT created_at + INTERVAL '1 month 2 days 3 hours' FROM posts;

-- SQLite: text in, text out, modifiers chain
SELECT datetime('now'), datetime('now', 'utc'), unixepoch();
SELECT datetime('now', '-7 days', 'start of month', '+1 month', '-1 day');
SELECT julianday('now') - julianday(created_at) FROM posts;  -- fractional days between
-- MySQL: NOW(), UTC_TIMESTAMP(), DATE_SUB(NOW(), INTERVAL 7 DAY), TIMESTAMPDIFF(...)
```

**Python note:** PostgreSQL `TIMESTAMPTZ` comes back from psycopg as timezone-*aware* `datetime`; SQLite `TEXT`/`INTEGER` timestamps come back as plain strings/ints — you parse them yourself (or `detect_types`, section 25). Naive vs aware datetimes that mix silently is a top-tier bug source.

## 21. Full-text search

```sql
-- PostgreSQL (stemming + ranking built in)
ALTER TABLE posts ADD COLUMN search tsvector
  GENERATED ALWAYS AS (to_tsvector('english', coalesce(title,'') || ' ' || coalesce(body,''))) STORED;
CREATE INDEX idx_posts_search ON posts USING gin(search);
SELECT title FROM posts WHERE search @@ websearch_to_tsquery('english', 'quick fox');
SELECT ts_rank(search, websearch_to_tsquery('english', 'quick fox')) AS score, title
FROM posts WHERE search @@ websearch_to_tsquery('english', 'quick fox')
ORDER BY score DESC;
-- fuzzy matching: pg_trgm extension + GIN index + similarity(a,b) > 0.3

-- SQLite: FTS5 virtual table (a separate index table you keep in sync with triggers or code)
CREATE VIRTUAL TABLE posts_fts USING fts5(title, body, content='posts', content_rowid='id');
SELECT rowid, snippet(posts_fts, -1, '[', ']', '…', 10) FROM posts_fts
WHERE posts_fts MATCH 'quick NEAR fox' ORDER BY rank;
```

## 22. Schema design & normalization

Normalization = one fact, stored once. The classic progression:

- **1NF** — values are atomic: no comma-separated lists in a column (`tags = "sql,python"` ❌ → a `post_tags` join table ✅)
- **2NF** — 1NF + every non-key column depends on the **whole** key (in `(order_id, product_id)`, `product_name` doesn't depend on the pair, only on `product_id` → move it out)
- **3NF** — 2NF + no non-key column depends on another non-key column (storing both `zip` and `city` where `city` is determined by `zip` ❌)

```sql
-- M:N relationships: a join table with a composite PK
CREATE TABLE post_tags (
  post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
  tag_id  INTEGER REFERENCES tags(id)  ON DELETE CASCADE,
  PRIMARY KEY (post_id, tag_id)      -- one pairing, exactly once
);

-- Conveniences that belong in schema design:
CREATE TABLE notifications (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL,
  payload     JSONB NOT NULL DEFAULT '{}',     -- flexible per-kind data
  read_at     TIMESTAMPTZ,                     -- NULL = unread (never a second bool + a time)
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

Naming conventions the whole industry drifts around: `snake_case`, plural table names (`users`), `id` for the PK, `<singular>_id` for FKs (`user_id`), boolean names that read as questions (`is_active`, `has_paid`), timestamps named `created_at`/`updated_at`, join tables alphabetical (`post_tags`), no reserved words as names. Surrogate PKs (`id`) everywhere is the safe default; natural keys (emails, slugs) get a `UNIQUE` constraint instead.

**When to denormalize:** after measuring. A cached `posts.comment_count` beats recounting on every page render — but it must be maintained (trigger or app logic) and that cost is real. Measure, then denormalize the specific hot path.

## 23. Classic SQL pitfalls

```sql
-- 1. NULL poison: any comparison with NULL is unknown (NOT IN + NULL subquery = empty set — §7)
-- 2. Money as float: 0.1 + 0.2 != 0.3. NUMERIC or integer cents. Always.
-- 3. Integer division: 7/2 = 3. Make one side a float.
-- 4. LIMIT without ORDER BY: "any 10 rows" — order is NOT guaranteed, ever.
-- 5. GROUP BY + bare column: which value of the ungrouped column did you want? (PG refuses; SQLite picks one silently)
-- 6. SELECT *: breaks when the schema changes, drags unindexed TOAST columns, hides intent. Name your columns.
-- 7. LIKE without escaping user input: % and _ are wildcards — escape them or users' searches misbehave.
-- 8. WHERE on a window function: windows evaluate after WHERE — filter via subquery/CTE.
-- 9. Implicit comma-joins: FROM a, b WHERE a.x = b.x — an INNER JOIN with forgotten rows if the WHERE misses a pair. Write JOIN ... ON.
-- 10. COUNT(*) on the joined table counts NULL-padded rows (§10). COUNT(joined.col).
-- 11. Timezones: storing local wall-clock times. UTC, timestamptz, convert at display.
-- 12. TRUNCATE in dev "to reset": it's DDL — it commits in some engines and skips row triggers.
-- 13. Trusting SQLite FKs: PRAGMA foreign_keys = ON, per connection, or they don't exist (§3).
-- 14. OFFSET pagination deep pages: reads everything before the offset. Keyset (§16).
-- 15. Case-sensitive search on mixed-case data: LIKE is case-sensitive in PG (ILIKE), insensitive in SQLite for ASCII, configurable in MySQL. Test with real data.
```

# Part B — SQL meets Python

## 24. DB-API 2.0 (PEP 249) — the contract

Every Python SQL driver (sqlite3, psycopg, mysql-connector, pyodbc…) implements one standard interface: **DB-API 2.0**. Learn it once, use it everywhere.

```python
import sqlite3                       # or psycopg, pymysql…

conn = sqlite3.connect("app.db")     # 1. connect() → a Connection (one session to the DB)
cur = conn.cursor()                  # 2. cursor() → a Cursor (runs statements, holds results)

cur.execute("SELECT 1")              # 3. execute — one statement, optionally with params
cur.executemany("INSERT INTO t VALUES (?)", rows)   # same statement, N param sets
conn.executescript("…; …; …;")       # sqlite3 only: a whole multi-statement script

row = cur.fetchone()                 # 4. fetch — one row / N rows / everything left
rows = cur.fetchmany(50)
rows = cur.fetchall()
for row in cur: ...                  # cursors are iterable (streams row by row)

conn.commit()                        # 5. commit (make changes permanent) …
conn.rollback()                      #    … or rollback (undo since the last commit)
cur.close(); conn.close()            # 6. release (prefer context managers — see below)
print(cur.lastrowid)                 # id of the row the last INSERT created
print(cur.rowcount)                  # rows touched by the last statement (fetch count for SELECT)
```

**Paramstyle differs per driver** — the #1 mixup when switching engines:

| Driver | Positional | Named |
|---|---|---|
| sqlite3 | `?` (`qmark`) | `:name` |
| psycopg 2/3 | `%s` (`pyformat`) | `%(name)s` |
| MySQL (connector, PyMySQL) | `%s` (`format`) | `%(name)s` |
| pyodbc / SQL Server | `?` | — |

```python
# sqlite3     :  cur.execute("… WHERE id = ?", (42,))
#                cur.execute("… WHERE name = :name", {"name": "ana"})
# psycopg 3   :  cur.execute("… WHERE id = %s", (42,))
#                cur.execute("… WHERE name = %(name)s", {"name": "ana"})
# Params are ALWAYS a tuple/dict as the second argument — never string-formatted in.
```

Exceptions, common to all DB-API drivers: `Error` (base) → `InterfaceError`, `DatabaseError` → `DataError`, `OperationalError` (locked, connection lost), `IntegrityError` (constraint violated — UNIQUE/FK/CHECK), `InternalError`, `ProgrammingError` (bad SQL, unknown column).

## 25. sqlite3 (stdlib) — your daily driver

No install, no server — the database is a file (or memory). This is where every Python project starts.

```python
import sqlite3

# --- Connect -------------------------------------------------------------
conn = sqlite3.connect("app.db")              # file (created if missing)
conn = sqlite3.connect(":memory:")            # in-memory (vanishes with the process)
conn = sqlite3.connect("file:app.db?mode=ro", uri=True)   # read-only (URI mode)
conn = sqlite3.connect("app.db", timeout=5.0) # seconds to wait on a lock

# Python 3.12+ added the explicit autocommit parameter (PEP 249 style):
conn = sqlite3.connect("app.db", autocommit=True)   # every statement commits immediately
conn = sqlite3.connect("app.db", autocommit=False)  # explicit begin/commit, modern style
# default autocommit=LEGACY_TRANSACTION_CONTROL = the old implicit-transaction behavior:
#   a transaction starts before DML, commits on conn.commit(), and DDL/SELECT autocommit.
# Legacy equivalent (pre-3.12 spelling): isolation_level=None (autocommit) / "DEFERRED" / …
print(sqlite3.sqlite_version)                 # engine version: 3.45.1 here

# --- Every connection: switch FKs on, prefer WAL for concurrency ----------
conn.execute("PRAGMA foreign_keys = ON")      # off by default — this line is not optional
conn.execute("PRAGMA journal_mode = WAL")     # readers + 1 writer concurrently
conn.execute("PRAGMA busy_timeout = 5000")    # wait 5s on locks instead of 'database is locked'

# --- Row factories: from tuples to nicer things ---------------------------
conn.row_factory = sqlite3.Row                # rows become dict-like AND tuple-like
row = conn.execute("SELECT id, username FROM users WHERE id = ?", (1,)).fetchone()
print(row["username"], row[1], dict(row))     # all three work

conn.row_factory = sqlite3.Row                # or a namedtuple / dataclass of your own:
# from dataclasses import make_dataclass; User = make_dataclass("User", ["id", "username"])
# conn.row_factory = lambda cur, r: User(**dict(zip([c[0] for c in cur.description], r)))

# --- CRUD -----------------------------------------------------------------
cur = conn.execute(
    "INSERT INTO users (email, username) VALUES (?, ?)",
    ("ana@example.com", "ana"),
)
print(cur.lastrowid)                          # the generated id
conn.commit()                                 # ⚠️ without this, your INSERT vanishes

conn.executemany(
    "INSERT INTO posts (author_id, title) VALUES (?, ?)",
    [(1, "first"), (1, "second"), (2, "third")],          # list of param tuples
)
conn.commit()

rows = conn.execute(
    """SELECT u.username, COUNT(p.id) AS posts
        FROM users u LEFT JOIN posts p ON p.author_id = u.id
        GROUP BY u.id ORDER BY posts DESC""",
).fetchall()

conn.execute("UPDATE users SET plan = ? WHERE id = ?", ("pro", 1))
conn.execute("DELETE FROM posts WHERE id = ?", (7,))
conn.commit()

# --- Errors are exceptions -------------------------------------------------
try:
    conn.execute("INSERT INTO users (email, username) VALUES (?, ?)",
                 ("ana@example.com", "dupe"))     # UNIQUE violated
except sqlite3.IntegrityError as e:
    print("constraint:", e)

# --- Types: what comes back ------------------------------------------------
# TEXT → str | INTEGER → int | REAL → float | BLOB → bytes | NULL → None
# Dates are strings/ints unless you ask for conversion:
conn = sqlite3.connect(
    "app.db",
    detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
)
# PARSE_DECLTYPES: a column declared TIMESTAMP comes back as datetime.datetime
# PARSE_COLNAMES:   SELECT created_at "created_at [timestamp]" converts by column name

# --- The context manager gotcha --------------------------------------------
with conn:                                    # transaction context manager:
    conn.execute("UPDATE …")                  # commits on success …
    conn.execute("INSERT …")
# …but does NOT close the connection. conn stays open after the with block.
# It only means commit/rollback. Close it yourself (or wrap both).

# --- Housekeeping & utilities ----------------------------------------------
conn.executescript("""                         # multi-statement scripts (setup/seed)
  CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT);
  INSERT OR REPLACE INTO kv VALUES ('mode', 'fast');
""")
sql, params = sqlite3.complete_statement("SELECT 1"), None   # CLI-style completeness check
with open("dump.sql", "w") as f:
    for line in conn.iterdump():              # the whole database as SQL text
        f.write(line + "\n")
dest = sqlite3.connect("backup.db")
with dest:
    conn.backup(dest)                         # online backup, even while in use
```

**sqlite3 concurrency model:** one writer at a time across the whole file; WAL lets readers in alongside a writer; `busy_timeout` + short transactions + `executemany` (or one big transaction) is the recipe. Threads: `sqlite3.connect("app.db", check_same_thread=False)` disables the guard — then you own the locking (or give each thread its own connection, the better pattern).

## 26. PostgreSQL with psycopg 3

The modern PostgreSQL driver (`pip install "psycopg[binary]"` + `pip install psycopg_pool`). `psycopg2` is still everywhere in older codebases but is in maintenance mode — write new code on 3.

```python
import psycopg
from psycopg.rows import dict_row, class_row
from psycopg_pool import ConnectionPool

# --- Connect ---------------------------------------------------------------
conn = psycopg.connect(
    "postgresql://app_user:secret@localhost:5432/shop",   # conninfo string
    # or kwargs: host="localhost", port=5432, dbname="shop", user="app_user", password="secret"
    row_factory=dict_row,          # rows come back as dicts (also: class_row(MyClass), custom fns)
    autocommit=False,              # default: explicit transactions (like DB-API says)
)
cur = conn.execute("SELECT id, username FROM users WHERE id = %s", (1,))  # %s here, not ?
user = cur.fetchone()              # {'id': 1, 'username': 'ana'}
print(cur.description)             # column metadata like any DB-API cursor

# --- Params: %s positional, %(name)s named ----------------------------------
cur.execute("SELECT * FROM users WHERE age > %s AND plan = %s", (18, "pro"))
cur.execute("SELECT * FROM users WHERE email = %(email)s", {"email": "ana@example.com"})
# psycopg auto-prepares statements run repeatedly (prepare_threshold=5) — server-side
# prepared statements come for free on hot paths.

# --- Transactions: context manager = commit or rollback ---------------------
try:
    with conn.transaction():                    # nested calls become SAVEPOINTs — free nested txns
        cur.execute("UPDATE accounts SET balance_cents = balance_cents - %s WHERE id = %s", (500, 1))
        cur.execute("UPDATE accounts SET balance_cents = balance_cents + %s WHERE id = %s", (500, 2))
    # committed here
except psycopg.errors.CheckViolation:
    ...                                          # rolled back here
conn.rollback()                                  # manual form

# --- Errors: typed per SQLSTATE ---------------------------------------------
try:
    cur.execute("INSERT INTO users (email) VALUES (%s)", ("dupe@x.com",))
except psycopg.errors.UniqueViolation as e:       # psycopg.errors.* for every constraint
    print(e.sqlstate, e.diag.constraint_name)      # '23505', the constraint's name

# --- Bulk: executemany pipelines; COPY is orders of magnitude faster --------
cur.executemany("INSERT INTO posts (author_id, title) VALUES (%s, %s)",
                [(1, "a"), (1, "b")])              # pipelined in one round trip (psycopg 3)

with cur.copy("COPY posts (author_id, title) FROM STDIN") as copy:   # the fast path
    for row in [("1", "t1"), ("1", "t2")]:
        copy.write_row(row)                        # millions of rows in seconds, CSV too

# --- Server-side cursors: stream huge results without loading them ----------
with conn.cursor(name="stream") as scur:           # named cursor = server-side
    scur.itersize = 10_000
    for row in scur.iter("SELECT * FROM events"):  # fetches in chunks
        process(row)

# --- Identifiers can't be parameters — compose them safely -------------------
from psycopg import sql

cur.execute(
    sql.SQL("SELECT * FROM {} WHERE {} = %s").format(
        sql.Identifier("users"), sql.Identifier("username")
    ),
    ("ana",),
)                                                  # correctly quoted, injection-safe

# --- Pooling: the app shape --------------------------------------------------
pool = ConnectionPool(
    "postgresql://app_user:secret@localhost:5432/shop",
    min_size=2, max_size=10, open=True,
    kwargs={"row_factory": dict_row},
)
with pool.connection() as conn:                    # borrow, use, auto-return
    conn.execute("SELECT 1")

# --- Async: drop-in -----------------------------------------------------------
import asyncio
async def main():
    async with await psycopg.AsyncConnection.connect(
        "postgresql://app_user:secret@localhost:5432/shop", row_factory=dict_row
    ) as aconn:
        async with aconn.cursor() as acur:
            await acur.execute("SELECT now()")
            print(await acur.fetchone())
asyncio.run(main())
# psycopg_pool.AsyncConnectionPool for the async pool. FastAPI + async engine = the standard stack.
```

**Postgres typing note:** `NUMERIC` → `decimal.Decimal`, `TIMESTAMPTZ` → timezone-aware `datetime`, `BOOLEAN` → `bool`, arrays → Python lists, `JSONB` → `dict` — psycopg maps them natively. This is a big reason Postgres + psycopg feels effortless compared to hand-parsing SQLite strings.

## 27. Other engines (cheat table)

| Engine | Package | Connect | Params | Note |
|---|---|---|---|---|
| SQLite | stdlib `sqlite3` | `connect("f.db")` | `?` / `:name` | file = DB; FKs off by default |
| PostgreSQL | `psycopg[binary]` | `psycopg.connect(conninfo)` | `%s` / `%(name)s` | the Python/web default |
| MySQL | `mysql-connector-python` / `PyMySQL` / `mysqlclient` | `connect(host=…, user=…)` | `%s` | `utf8mb4` charset; 8.0/8.4 LTS |
| SQL Server | `pyodbc` | `connect(conn_str)` | `?` | Windows-heavy stacks |
| Oracle | `oracledb` | `connect(user=…, dsn=…)` | `:name` | thick/thin modes |
| DuckDB | `duckdb` | `duckdb.connect("f.duckdb")` | `?` | analytics in-process; queries DataFrames directly |
| Serverless Postgres (Neon et al.) | `psycopg` over pooled conn / HTTP drivers | provider-specific | `%s` | pooled endpoints; watch connection counts |

```python
# DuckDB in one breath — SQL straight over your Python objects:
import duckdb
duckdb.sql("SELECT plan, COUNT(*) FROM users_df GROUP BY plan").show()
duckdb.sql("SELECT * FROM read_parquet('logs/*.parquet') WHERE level = 'error'").df()
```

## 28. SQLAlchemy 2.0

The ORM + Core toolkit most Python projects standardize on (`pip install "sqlalchemy>=2"`). Two layers: **Core** (SQL expression language — you compose queries, it generates SQL) and **ORM** (maps rows to Python objects + a unit-of-work session). Version 2.0 style uses `select()` — not the legacy `session.query()`.

```python
from sqlalchemy import create_engine, String, ForeignKey, select, func, text, insert, update, delete
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

# --- Engine: one per process, owns the connection pool -----------------------
engine = create_engine("sqlite:///app.db", echo=True)        # echo logs every SQL statement
#   postgresql+psycopg://app_user:secret@localhost:5432/shop
#   mysql+pymysql://user:pass@localhost/db?charset=utf8mb4
#   sqlite:///:memory:

# --- Models: declarative, typed ------------------------------------------------
class Base(DeclarativeBase): ...

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    plan: Mapped[str] = mapped_column(default="free")
    posts: Mapped[list["Post"]] = relationship(back_populates="author")

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    author: Mapped["User"] = relationship(back_populates="posts")

Base.metadata.create_all(engine)          # creates missing tables (dev only — migrations for prod)

# --- Session: the unit of work --------------------------------------------------
with Session(engine) as session:          # commits on success; rollback + close on error
    u = User(username="ana")
    session.add(u)                        # stage
    session.flush()                       # push to DB now (get u.id without committing)
    session.commit()                      # persist
    # session.rollback() undoes everything since the last commit

    user = session.get(User, 1)           # by PK (formerly query.get)
    user.plan = "pro"                     # tracked attribute change = UPDATE at commit
    session.commit()                      # (flush happens automatically at commit)

# --- Queries: select() + method chaining ----------------------------------------
with Session(engine) as session:
    stmt = select(User).where(User.plan == "pro").order_by(User.username).limit(10)
    users = session.scalars(stmt).all()                 # scalars(): the objects, not Row tuples

    one = session.scalar(select(User).where(User.username == "ana"))     # one or None
    exactly_one = session.scalar_one(select(User).where(User.id == 1))   # error if not exactly 1

    # operators: ==, !=, >, <, >=, <=, in_, not_in, like/ilike, between, is None, is not None
    stmt = select(Post).where(
        Post.views > 100,
        Post.title.in_(["a", "b"]),
        Post.published.is_(True),
    )

    # joins + aggregates
    stmt = (
        select(User.username, func.count(Post.id).label("posts"))
        .join(User.posts)                                # follows the relationship
        .group_by(User.username)
        .having(func.count(Post.id) >= 5)
        .order_by(func.count(Post.id).desc())
    )
    for username, posts in session.execute(stmt):        # rows come back as named tuples
        print(username, posts)

    # eager loading: the N+1 fix (section 31)
    from sqlalchemy.orm import selectinload
    stmt = select(User).options(selectinload(User.posts))
    for u in session.scalars(stmt):
        print(u.username, len(u.posts))                  # no extra query per user

# --- Core statements: insert/update/delete without ORM objects -------------------
with engine.begin() as conn:                              # transaction; commits at end of block
    conn.execute(insert(User).values(username="bo"))
    conn.execute(
        insert(User),
        [{"username": "cy"}, {"username": "di"}],          # executemany form
    )
    conn.execute(update(User).where(User.plan == "trial").values(plan="free"))
    conn.execute(delete(Post).where(Post.views == 0))

# --- PostgreSQL upsert (dialect extension) ----------------------------------------
from sqlalchemy.dialects.postgresql import insert as pg_insert
stmt = pg_insert(User).values(username="ana", plan="pro")
stmt = stmt.on_conflict_do_update(index_elements=[User.username], set_=dict(plan=stmt.excluded.plan))
with engine.begin() as conn:
    conn.execute(stmt)

# --- Raw SQL when you want it: text() + bound params -------------------------------
with engine.connect() as conn:
    rows = conn.execute(
        text("SELECT username FROM users WHERE plan = :plan"), {"plan": "pro"}
    ).all()
```

Session rules that prevent most ORM bugs: one session per request/task (never a module-global), `expire_on_commit=False` if you use objects after commit in read-heavy flows, and **objects are identity-mapped** — the same row queried twice in a session returns the same Python object.

## 29. pandas / DuckDB / Polars

```python
# --- pandas: DataFrames <-> SQL --------------------------------------------------
import pandas as pd
from sqlalchemy import create_engine
engine = create_engine("postgresql+psycopg://app_user:secret@localhost/shop")

df = pd.read_sql("SELECT * FROM posts WHERE published", engine)      # raw SQL → DataFrame
df = pd.read_sql_query(text("SELECT * FROM posts WHERE id < :n"),
                       engine, params={"n": 100})                    # params form
users = pd.read_sql_table("users", engine)                           # whole table, no SQL

df.to_sql("posts_staging", engine, if_exists="replace",     # DataFrame → table
          index=False, chunksize=10_000)                     # 'fail'|'replace'|'append'
# ⚠️ NaN ≠ NULL: pandas NaN in an int column becomes NULL in the DB (usually fine),
#    but floats drift — for exact numbers convert to Decimal or integer columns first.

# --- DuckDB: SQL over DataFrames, Parquet, CSV — no server, in-process -----------
import duckdb
duckdb.sql("SELECT plan, COUNT(*) AS n FROM users_df GROUP BY plan").df()   # df in, df out
duckdb.sql("SELECT * FROM 'logs/*.parquet' WHERE level = 'error'")           # glob parquet
duckdb.sql("COPY (SELECT * FROM events) TO 'out.parquet' (COMPRESSION zstd)")
con = duckdb.connect("analytics.duckdb")     # persist; it's a real columnar DB
con.register("events_df", events_df)         # expose a DataFrame to this connection by name
con.execute("CREATE TABLE stats AS SELECT * FROM events_df")

# --- Polars: SQL on lazy frames ----------------------------------------------------
import polars as pl
result = pl.sql("SELECT plan, COUNT(*) FROM users GROUP BY plan")            # over registered frames
lf = pl.scan_parquet("logs/*.parquet").filter(pl.col("level") == "error")    # lazy, no load
# DuckDB/Polars are the modern analytics pair: SQL or expressions, columnar, fast.
```

**When to reach for which:** `sqlite3`/`psycopg` for app backends (row-at-a-time, transactions, integrity). SQLAlchemy when you want an ORM + portability + migrations. pandas/DuckDB for analysis and bulk ETL. Mixing all four in one project is normal — read paths through the ORM, analytics through pandas/DuckDB.

## 30. SQL injection & safe composition

```python
# ❌ NEVER: string-formatted SQL — the #1 vulnerability class in web apps
name = "x' OR '1'='1"          # → "SELECT * FROM users WHERE name = 'x' OR '1'='1'"
cur.execute(f"SELECT * FROM users WHERE name = '{name}'")     # returns EVERY user
name = "'; DROP TABLE users; --"                               # second-order damage

# ✅ Parameters: the value travels beside the SQL, never inside it — the parser
#    builds the query tree first, then binds values. A value can never become code.
cur.execute("SELECT * FROM users WHERE name = ?", (name,))          # sqlite3
cur.execute("SELECT * FROM users WHERE name = %s", (name,))         # psycopg

# What parameters CAN'T do, and the safe fix:
# 1) Identifiers (table/column names are not values):
from psycopg import sql
cur.execute(sql.SQL("SELECT * FROM {} ORDER BY {}").format(
    sql.Identifier(table_name), sql.Identifier(column)))            # validated + quoted
# 2) An IN list of unknown size:
cur.execute("SELECT * FROM users WHERE id = ANY(%s)", ([1, 2, 3],)) # PostgreSQL: array bind!
marks = ",".join("?" * len(ids))                                    # sqlite3: build placeholders
cur.execute(f"SELECT * FROM users WHERE id IN ({marks})", ids)      # safe: only ? chars
# 3) LIKE wildcards from user input — % and _ ARE wildcards:
pattern = "%" + name.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"

# ORM is NOT automatic safety: text() and raw strings bypass the binder
session.execute(text(f"SELECT * FROM users WHERE name = '{name}'"))   # ❌ still injectable
session.execute(text("SELECT * FROM users WHERE name = :n"), {"n": name})  # ✅ bound

# Same rule everywhere: values = parameters. Identifiers = whitelisted or composed
# with the driver's identifier API. Table names from users = never interpolated.
```

**Defense in depth:** parameterize everything, connect with a least-privilege role (section 18), validate identifiers against a whitelist, keep error details out of responses, and log the *parameterized* statement not its rendered form.

## 31. App patterns: pools, transactions, N+1

```python
# --- Connection lifecycle in a web app (FastAPI example) -----------------------
from contextlib import contextmanager
from psycopg_pool import ConnectionPool

pool = ConnectionPool("postgresql://app_user:secret@localhost:5432/shop",
                      min_size=2, max_size=10)          # created at app startup, once

@contextmanager
def get_conn():                                          # dependency/manager per request
    with pool.connection() as conn:                      # borrow from the pool …
        with conn.transaction():                          # one transaction per request
            yield conn
# rule: connections come from a pool (never created per request); transactions
# are scoped to the request; the pool takes care of reconnections.

# --- Repository pattern: SQL lives in one place, not smeared across handlers ----
class UserRepo:
    def __init__(self, conn): self.conn = conn
    def by_email(self, email):
        return self.conn.execute("SELECT * FROM users WHERE email = %s", (email,)).fetchone()
    def create(self, email, username):
        return self.conn.execute(
            "INSERT INTO users (email, username) VALUES (%s, %s) RETURNING *",
            (email, username)).fetchone()
# handlers depend on UserRepo; tests swap in a fake repo; SQL is greppable in one file.

# --- N+1: the ORM killer ----------------------------------------------------------
# BAD: 1 query for users + 1 query per user for posts = N+1 round trips
for u in session.scalars(select(User)):
    print(u.username, len(u.posts))
# FIX 1 (separate IN query — scales to any size):  selectinload
stmt = select(User).options(selectinload(User.posts))
# FIX 2 (single SQL join):                         joinedload
stmt = select(User).options(joinedload(User.posts))
# (SQLite mirrors this: loop of execute() per row vs one query with a join — same fix.)

# --- Keyset pagination in Python ---------------------------------------------------
def page_after(conn, created_at, id_, size=20):
    return conn.execute(
        """SELECT * FROM posts
            WHERE (created_at, id) < (%s, %s)                -- PostgreSQL row compare
            ORDER BY created_at DESC, id DESC LIMIT %s""",
        (created_at, id_, size)).fetchall()
# the API returns the last row's (created_at, id) as the next cursor

# --- Streaming big results ----------------------------------------------------------
with conn.cursor(name="stream") as cur:          # psycopg server-side cursor
    for row in cur.iter("SELECT * FROM events"): # constant memory, chunked fetch
        process(row)
# sqlite3: conn.execute(...) is already streaming — fetchmany(n) in a loop, never fetchall()
```

## 32. Migrations with Alembic

Migrations = version-controlled schema changes. Never hand-edit a production schema again.

```bash
pip install alembic
alembic init migrations                 # creates alembic.ini + a migrations folder
# set sqlalchemy.url in alembic.ini (or env var), then:
alembic revision --autogenerate -m "add posts table"   # diff models vs DB → a migration
alembic upgrade head                    # apply everything pending
alembic upgrade +1                      # apply one
alembic downgrade -1                    # undo one
alembic history / alembic current       # inspect
```

Rules that keep migrations sane: one concern per migration; every migration has a tested `downgrade()`; **never edit a migration that has shipped** — write a new one; migrations run in CI before deploy; big table changes are done in expand → migrate → contract phases (add nullable column, backfill in batches, then enforce). Column types: prefer explicit, widening-only changes (adding `NOT NULL` needs a `DEFAULT` in the same change).

## 33. Testing SQL from Python

```python
# --- pytest fixture: real schema, disposable database ------------------------------
import pytest, sqlite3

@pytest.fixture
def db(tmp_path):
    conn = sqlite3.connect(tmp_path / "test.db")   # fresh file per test
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(Path("schema.sql").read_text())   # same schema as production
    yield conn
    conn.close()

def test_unique_email(db):
    db.execute("INSERT INTO users (email, username) VALUES (?, ?)", ("a@x.com", "a"))
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO users (email, username) VALUES (?, ?)", ("a@x.com", "b"))

def test_cascade(db):
    db.execute("INSERT INTO users (email, username) VALUES (?, ?)", ("a@x.com", "a"))
    db.execute("INSERT INTO posts (author_id, title) VALUES (1, 't')")
    db.execute("DELETE FROM users WHERE id = 1")
    assert db.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 0
# in-memory variant: sqlite3.connect(":memory:") — fastest, but one shared connection
# per test (each connection sees its OWN empty memory db unless you use the shared-cache URI).

# For Postgres integration tests: testcontainers-python spins up a throwaway PG in Docker,
# or point Alembic at a template database and create-one-per-test — fast, fully isolated.
# Test the QUERY layer with a real engine; only mock the repository boundary, not the SQL.
```

## 34. Performance in the Python layer

```python
# 1. executemany / COPY, never execute-in-a-loop (100x–1000x on bulk inserts)
cur.executemany("INSERT INTO t VALUES (?, ?)", rows)          # sqlite3
with cur.copy("COPY t (a, b) FROM STDIN") as copy:            # psycopg — the real bulk path
    copy.write_rows(rows)

# 2. Stream results — never fetchall() a table you don't fit in RAM
for row in cur.fetchmany(10_000): process(row)                # bounded memory
# SQLAlchemy: session.scalars(stmt).yield_per(500) / ExecutionOptions(stream_results=True)

# 3. One transaction for the whole batch (autocommit per row = per-row fsync)
with conn:   # or conn.transaction() in psycopg
    conn.executemany(...)

# 4. Indexes before cleverness: EXPLAIN ANALYZE the slow query FIRST.
#    An index on the WHERE/ORDER BY columns usually beats every Python-side trick.

# 5. SQLite concurrency: WAL mode + busy_timeout + short write transactions.
#    Postgres concurrency: pool sized to (cores × 2-4), not to the number of users.

# 6. Measure from Python with the real driver, not in a SQL shell — network,
#    row-parsing and pooling are part of the cost.
import time
t0 = time.perf_counter(); rows = conn.execute(q, p).fetchall()
print(f"{(time.perf_counter()-t0)*1000:.1f} ms, {len(rows)} rows")
```

## 35. Python-side pitfalls

```python
# 1. The missing commit: DML succeeded but vanished. sqlite3/psycopg default to
#    explicit transactions — commit() or the with-block ends them.
# 2. The with-gotcha: `with conn:` in sqlite3 COMMITS/ROLLS BACK but does NOT CLOSE.
#    psycopg's `with pool.connection()` DOES return the connection; plain
#    `with psycopg.connect()` closes it. Read the driver's docs, don't guess.
# 3. Paramstyle mixups: ? for sqlite3, %s for psycopg — one wrong symbol = ProgrammingError.
# 4. Empty parameter sequences: execute(sql) with no params is fine for DDL/SELECT,
#    but always pass a tuple for DML with params: execute(sql, (value,)) not execute(sql, value).
# 5. f-string SQL: section 30. No exceptions in application code. Ever.
# 6. Naive vs aware datetimes: Postgres TIMESTAMPTZ returns AWARE datetimes; SQLite
#    returns strings/ints. Mixing aware + naive raises TypeError — normalize to UTC early.
# 7. Numbers that lie: NUMERIC → Decimal (exact), SQLite REAL → float (approx).
#    Money math in floats accumulates error; convert at the boundary.
# 8. Booleans in SQLite: stored/read as 0/1 ints — bool(row["is_admin"]) not row["is_admin"] == True.
# 9. None vs NULL vs NaN: Python None → SQL NULL; pandas NaN → NULL in to_sql but NaN
#    breaks Decimal math — clean the DataFrame first.
# 10. rowcount lies for SELECT in some drivers — fetch and count, or use SELECT COUNT(*).
# 11. Long-lived connections gone stale: pool_pre_ping=True (SQLAlchemy) / pool
#     reconnects; servers kill idle connections.
# 12. Forgot PRAGMA foreign_keys = ON: SQLite happily stores orphans. Per connection!
# 13. SELECT COUNT(*) per item in a loop: it's the N+1 again, hand-rolled. One query + GROUP BY.
# 14. Cache/session staleness: an ORM object from an earlier session is a snapshot —
#     re-query or refresh() to see other processes' writes.
# 15. Big fetch + len(): fetchall() loads everything to count it. COUNT(*) in SQL.
```

## 36. Version matrix: when features arrived

| Feature | PostgreSQL | SQLite | MySQL |
|---|---|---|---|
| Window functions | 9.0 (2010) | 3.25 (2019) | 8.0 (2018) |
| JSONB / modern JSON | 9.4 (2014) | JSON1 in 3.9+ | 5.7 |
| `INSERT … ON CONFLICT` (upsert) | 9.5 (2016) | 3.24 (2018) | `ON DUPLICATE KEY` (ancient) |
| `RETURNING` | 2006 (8.2) | 3.35 (2021) | — |
| Identity columns (`GENERATED AS IDENTITY`) | 10 (2017) | — | 8.0 |
| Generated columns | 12 (2019) | 3.31 (2020) | 5.7 |
| CTE inlining (`AS NOT MATERIALIZED`) | 12 (2019) | — | 8.0.14 |
| `STRICT` tables | — | 3.37 (2021) | — |
| `MERGE` statement | 15 (2022) | — | — |
| `MERGE … WHEN NOT MATCHED BY SOURCE` | 17 (2024) | — | — |
| `uuidv7()` | 18 (2025) | — | — |
| Python 3.12 `sqlite3` `autocommit=` param | — | stdlib 3.12+ | — |

Rule of thumb: anything in the **last two version columns of any engine** — check the docs before relying on it in shared/hosted environments (managed Postgres versions, bundled SQLite in Python builds).

## 37. Worked example: users & posts, end to end

A complete, runnable script using only the stdlib — schema, CRUD, joins, aggregates, window functions, upsert, transaction, error handling. Save as `mini_blog.py` and run it.

```python
"""mini_blog.py — SQL + sqlite3 in one file. Run: python3 mini_blog.py"""
import sqlite3

conn = sqlite3.connect(":memory:", autocommit=False)   # throwaway DB for the demo
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA foreign_keys = ON")

# --- 1. Schema (DDL) ----------------------------------------------------------------
conn.executescript("""
DROP TABLE IF EXISTS posts; DROP TABLE IF EXISTS users;
CREATE TABLE users (
    id         INTEGER PRIMARY KEY,
    email      TEXT    NOT NULL UNIQUE,
    username   TEXT    NOT NULL CHECK (length(username) >= 3),
    plan       TEXT    NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')),
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE posts (
    id         INTEGER PRIMARY KEY,
    author_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title      TEXT    NOT NULL,
    views      INTEGER NOT NULL DEFAULT 0 CHECK (views >= 0),
    published  INTEGER NOT NULL DEFAULT 0,                 -- SQLite boolean: 0/1
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX idx_posts_author ON posts(author_id);
CREATE INDEX idx_posts_pub    ON posts(published, created_at);
""")

# --- 2. Seed (DML) --------------------------------------------------------------------
with conn:                                             # one transaction for all the seeding
    conn.executemany(
        "INSERT INTO users (email, username, plan) VALUES (?, ?, ?)",
        [("ana@example.com", "ana", "pro"), ("bo@example.com", "bodhi", "free"),
         ("cy@example.com", "cyrus", "pro")],
    )
    conn.executemany(
        "INSERT INTO posts (author_id, title, views, published) VALUES (?, ?, ?, ?)",
        [(1, "Learning SQL", 500, 1), (1, "Python tips", 1200, 1), (1, "draft", 0, 0),
         (2, "Hello world", 10, 1), (3, "Window functions", 800, 1)],
    )

# --- 3. Read: join + aggregate (DQL) ----------------------------------------------------
print("== users with post counts (including zero) ==")
for r in conn.execute("""
    SELECT u.username, u.plan, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS views
    FROM users u LEFT JOIN posts p ON p.author_id = u.id
    GROUP BY u.id, u.username, u.plan
    ORDER BY views DESC"""):
    print(f"  {r['username']:4} {r['plan']:4} posts={r['posts']} views={r['views']}")

# --- 4. Window function: rank posts within each author ----------------------------------
print("== top post per author (ROW_NUMBER) ==")
for r in conn.execute("""
    SELECT username, title, views FROM (
        SELECT u.username, p.title, p.views,
               ROW_NUMBER() OVER (PARTITION BY u.id ORDER BY p.views DESC) AS rn
        FROM users u JOIN posts p ON p.author_id = u.id
    ) WHERE rn = 1"""):
    print(f"  {r['username']}: {r['title']} ({r['views']} views)")

# --- 5. Upsert + error handling -----------------------------------------------------------
conn.execute("""
    INSERT INTO users (email, username, plan) VALUES (?, ?, ?)
    ON CONFLICT (email) DO UPDATE SET plan = excluded.plan
""", ("ana@example.com", "ana", "pro"))                    # updates ana in place

try:
    conn.execute("INSERT INTO users (email, username) VALUES (?, ?)",
                 ("ana@example.com", "ana2"))              # UNIQUE violation
except sqlite3.IntegrityError as e:
    print(f"  caught as expected: {e}")

# --- 6. Transaction: all-or-nothing ---------------------------------------------------
def demo_transaction():                                      # demonstration of rollback
    print("== failed transaction rolls back as one unit ==")
    try:
        with conn:                                          # commit on success, rollback on error
            conn.execute("UPDATE posts SET views = views + 100 WHERE id = 1")
            conn.execute("UPDATE posts SET views = -5 WHERE id = 2")   # CHECK (views >= 0) fails
    except sqlite3.IntegrityError:
        pass                                                # the with block already rolled back
    views = conn.execute("SELECT views FROM posts WHERE id = 1").fetchone()[0]
    print(f"  post 1 views unchanged after failed txn: {views}")
demo_transaction()

# --- 7. Keyset pagination -------------------------------------------------------------------------
print("== pages of published posts (keyset, never OFFSET) ==")
cursor = None                                               # (created_at, id) of the last row
while True:
    if cursor is None:                                      # first page: just the front of the index
        rows = conn.execute("""
            SELECT id, title, created_at FROM posts
            WHERE published = 1
            ORDER BY created_at, id LIMIT 2""").fetchall()
    else:                                                   # later pages: strictly after the cursor
        rows = conn.execute("""
            SELECT id, title, created_at FROM posts
            WHERE published = 1
              AND (created_at > ? OR (created_at = ? AND id > ?))
            ORDER BY created_at, id LIMIT 2""", (cursor[0], cursor[0], cursor[1])).fetchall()
    if not rows:
        break
    print("  page:", [r["title"] for r in rows])
    cursor = (rows[-1]["created_at"], rows[-1]["id"])       # the next page's cursor

conn.close()
```

# Part C — Patterns & operations

## 38. SQL cookbook: practical query recipes

Every recipe here was **run against SQLite 3.45** (the portable ones) while writing this sheet — SQL is marked where a dialect simplifies it.

### Deduplicate: keep the earliest row, delete the rest

```sql
DELETE FROM posts WHERE id IN (
  SELECT id FROM (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY title ORDER BY id) AS rn FROM posts
  ) d
  WHERE rn > 1
);
-- PostgreSQL: same shape; for a table with no id, use the hidden row pointer ctid instead.
```

### Gaps & islands: scattered values → contiguous ranges

```sql
-- ids 1,2,3,7,8 become [1,3] and [7,8]. Trick: value minus its rank is constant inside an island.
WITH xs(x) AS (VALUES (1),(2),(3),(7),(8))
SELECT MIN(x) AS from_x, MAX(x) AS to_x
FROM (SELECT x, x - ROW_NUMBER() OVER (ORDER BY x) AS grp FROM xs) g
GROUP BY grp ORDER BY from_x;
-- Dates too: PostgreSQL `d - ROW_NUMBER() OVER (...)` (date minus int);
-- SQLite: CAST(julianday(d) AS INTEGER) - ROW_NUMBER() OVER (...)
```

### Streaks: consecutive posting days per user

```sql
WITH days AS (
  SELECT DISTINCT author_id, date(created_at) AS d FROM posts
),
grp AS (
  SELECT author_id, d,
         CAST(julianday(d) AS INTEGER)
           - ROW_NUMBER() OVER (PARTITION BY author_id ORDER BY d) AS streak  -- SQLite
         -- PostgreSQL: d - ROW_NUMBER() OVER (PARTITION BY author_id ORDER BY d)
  FROM days
)
SELECT author_id, COUNT(*) AS streak_len, MIN(d) AS started, MAX(d) AS ended
FROM grp GROUP BY author_id, streak ORDER BY author_id, started;
```

### Sessionization: a >30-min gap starts a new session

```sql
WITH marked AS (
  SELECT id, user_id, ts,
    CASE
      WHEN LAG(ts) OVER w IS NULL THEN 0                                -- first event
      WHEN strftime('%s', ts) - strftime('%s', LAG(ts) OVER w) > 1800 THEN 1
      ELSE 0
    END AS new_session
  FROM events
  WINDOW w AS (PARTITION BY user_id ORDER BY ts)      -- SQLite 3.28+/PG: named window, no repetition
),
numbered AS (
  SELECT *, SUM(new_session) OVER (PARTITION BY user_id ORDER BY ts) AS session_no FROM marked
)
SELECT user_id, session_no, MIN(ts) AS started, MAX(ts) AS ended, COUNT(*) AS hits
FROM numbered GROUP BY user_id, session_no ORDER BY user_id, started;
```

### Month-over-month change

```sql
WITH revenue(month, amount) AS (VALUES ('2026-10', 100), ('2026-11', 130), ('2026-12', 90))
SELECT month, amount,
       LAG(amount) OVER (ORDER BY month) AS prev,
       ROUND(100.0 * (amount - LAG(amount) OVER (ORDER BY month))
             / NULLIF(LAG(amount) OVER (ORDER BY month), 0), 1) AS pct
FROM revenue ORDER BY month;
-- NULLIF guards the divide-by-zero on the first row (LAG is NULL there → pct NULL, correct).
```

### Pivot: rows → columns (portable form)

```sql
SELECT author_id,
       SUM(CASE WHEN published = 1 THEN 1 ELSE 0 END) AS published_posts,
       SUM(CASE WHEN published = 0 THEN 1 ELSE 0 END) AS drafts
FROM posts GROUP BY author_id;
-- Unpivot (columns → rows), portable via a VALUES list:
-- SELECT u.post_id, u.kind, u.n FROM (
--   SELECT id AS post_id, published AS n, 'published' AS kind FROM posts
--   UNION ALL SELECT id, drafts_table.c, 'other' FROM ... ) u;   -- or json_each in SQLite
```

### Median (portable), percentiles (PostgreSQL)

```sql
-- Median for any engine with window functions: average the middle row(s).
SELECT AVG(views) AS median_views FROM (
  SELECT views, ROW_NUMBER() OVER (ORDER BY views) AS rn, COUNT(*) OVER () AS n FROM posts
) m WHERE rn IN ((n + 1) / 2, (n + 2) / 2);      -- odd n → both halves are the same middle row

-- PostgreSQL 9.4+, ordered-set aggregates — cleaner and faster:
SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY views) FROM posts;      -- median
SELECT percentile_cont(ARRAY[0.5, 0.95]) WITHIN GROUP (ORDER BY views) FROM posts;
```

### Histogram buckets

```sql
SELECT CASE WHEN views < 100 THEN '0-99'
            WHEN views < 1000 THEN '100-999'
            ELSE '1000+' END AS bucket,
       COUNT(*) AS n
FROM posts GROUP BY bucket ORDER BY MIN(views);   -- ORDER BY MIN keeps buckets in numeric order
-- PostgreSQL: width_bucket(views, 0, 10000, 10) for equal-width numeric buckets.
```

### Calendar zero-fill: days with no posts still count as 0

```sql
-- A LEFT JOIN against a generated calendar — the standard fix for "gaps in my chart".
WITH RECURSIVE cal(d) AS (
  SELECT date('2026-11-28')
  UNION ALL
  SELECT date(d, '+1 day') FROM cal WHERE d < date('2026-12-04')      -- SQLite
  -- PostgreSQL: SELECT d + 1 FROM cal WHERE d < DATE '2026-12-04'
)
SELECT cal.d, COUNT(p.id) AS posts
FROM cal LEFT JOIN posts p ON date(p.created_at) = cal.d
GROUP BY cal.d ORDER BY cal.d;
-- PostgreSQL alternative: generate_series('2026-11-28'::date, '2026-12-04'::date, '1 day')
```

### Running balance (bank ledger)

```sql
WITH ledger(id, amount) AS (VALUES (1, 500), (2, -200), (3, 100), (4, -50))
SELECT id, amount, SUM(amount) OVER (ORDER BY id) AS balance FROM ledger ORDER BY id;
```

### Overlapping ranges — the interval test

```sql
-- Two half-open intervals [start, end) overlap iff: a.start < b.end AND b.start < a.end
SELECT a.id AS booking_a, b.id AS booking_b
FROM bookings a JOIN bookings b
  ON a.id < b.id                       -- each pair once
 AND a.starts < b.ends AND b.starts < a.ends;
-- Exclusion constraints (PostgreSQL) can make overlaps impossible at the schema level:
-- EXCLUDE USING gist (room WITH =, tstzrange(starts, ends) WITH &&)
```

### "Latest row per group" — three spellings

```sql
-- 1. Window (portable, scales):
SELECT * FROM (
  SELECT p.*, ROW_NUMBER() OVER (PARTITION BY author_id ORDER BY created_at DESC) AS rn
  FROM posts p
) x WHERE rn = 1;
-- 2. DISTINCT ON (PostgreSQL only, terse):
SELECT DISTINCT ON (author_id) * FROM posts ORDER BY author_id, created_at DESC;
-- 3. Correlated (fine on small data, slow on big):
SELECT * FROM posts p
WHERE created_at = (SELECT MAX(created_at) FROM posts WHERE author_id = p.author_id);
```

## 39. REST-to-SQL: queries that serve list endpoints

A `GET /posts` endpoint is a SQL query with user-controlled knobs. The whole discipline is: **map knobs → SQL fragments through whitelists, values → parameters.**

| API knob | SQL piece | Rule |
|---|---|---|
| `?filter[plan]=pro` | `WHERE plan = %s` | only whitelisted filter fields; values are parameters |
| `?sort=-created_at` | `ORDER BY created_at DESC` | sort columns from a whitelist dict — **never** from the request |
| `?page[size]=20&page[after]=…` | keyset (§16) | opaque cursor, not raw OFFSET |
| `?fields[posts]=id,title` | projection | column whitelist |
| `?include=author` | join / eager load | the N+1 switch (§31) |

```python
SORTABLE = {"created_at": "created_at", "views": "views"}     # param → column (the whitelist)
FILTERABLE = {"plan": "plan", "author": "author_id"}

def list_posts(conn, *, sort="created_at", direction="desc", plan=None, author=None,
               after=None, size=20):
    where, params = ["1 = 1"], []
    if plan:
        where.append("plan = %s"); params.append(plan)
    if author:
        where.append("author_id = %s"); params.append(author)
    if after:                                     # keyset cursor
        where.append("(created_at, id) < (%s, %s)"); params.extend(after)
    column = SORTABLE.get(sort)                   # whitelist lookup, else 400 — never interpolate
    if column is None:
        raise ValueError("unsortable field")
    order = f"{column} {'ASC' if direction == 'asc' else 'DESC'}"   # column from whitelist only
    params.append(size + 1)                       # fetch one extra: "is there a next page?"
    return conn.execute(
        f"SELECT id, title, created_at, author_id FROM posts WHERE {' AND '.join(where)} "
        f"ORDER BY {order}, id LIMIT %s", params).fetchall()
    # NOTE what is interpolated: only whitelist-mapped column names and ASC/DESC.
    # Every user-supplied VALUE travels as a parameter. That line is the whole security model.
```

Pagination response shape: return `size + 1` rows, drop the last, and if you fetched the extra, hand the last row's `(created_at, id)` back as `next_cursor`. Count totals separately (`SELECT COUNT(*)`) only when the UI truly needs them — it's a second scan.

## 40. Auth: users, sessions, roles and row scoping

```sql
CREATE TABLE users (
  id            INTEGER PRIMARY KEY,
  email         TEXT NOT NULL UNIQUE,          -- lookup key for login
  password_hash TEXT NOT NULL,                 -- argon2id/bcrypt OUTPUT ONLY — never plaintext,
                                                -- never md5/sha1, never a home-made scheme
  is_active     INTEGER NOT NULL DEFAULT 1,    -- soft disable (SQLite bool; PG: BOOLEAN)
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE roles     (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);   -- admin, editor…
CREATE TABLE user_roles(
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role_id INTEGER NOT NULL REFERENCES roles(id)  ON DELETE CASCADE,
  PRIMARY KEY (user_id, role_id)
);
CREATE TABLE sessions (
  id         TEXT PRIMARY KEY,          -- the session token itself, or its hash
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_sessions_user ON sessions (user_id);
-- API keys, when you need them: store a HASH of the key + a short lookup prefix.
```

```python
# Login — the database never sees the plaintext password.
def login(conn, email, password):
    user = conn.execute(
        "SELECT id, password_hash, is_active FROM users WHERE email = ?", (email,)
    ).fetchone()
    if user is None:
        return None                       # same response as wrong-password (no user enumeration)
    if not check_password_hash(user["password_hash"], password):   # passlib/argon2/bcrypt pkg
        return None
    if not user["is_active"]:
        return None
    token = secrets.token_urlsafe(32)
    conn.execute("INSERT INTO sessions (id, user_id, expires_at) VALUES (?, ?, datetime('now', '+7 days'))",
                 (token, user["id"]))
    conn.commit()
    return token
# JWT variant: verify the signature app-side, then you still SCOPE every query by the
# token's user id — a valid token proves identity, not authorization to see all rows.
```

**The scoping rule that prevents the classic backend breach:** every query a user triggers starts from the authenticated user's id — `WHERE user_id = %s` (or a join through an owned resource). Authorization is a WHERE clause you cannot forget, so put it in the repository layer once (§31), not in each handler. Defense in depth for Postgres: RLS (§18) makes the scope hold even if a query forgets it. Roles live in `user_roles`; check `EXISTS (SELECT 1 FROM user_roles …)` app-side and cache per request — not per query.

## 41. Job queues and the outbox pattern

```sql
-- PostgreSQL work queue: each worker claims DIFFERENT rows in one atomic step.
UPDATE jobs
SET status = 'running', claimed_at = now(), worker = pg_backend_pid()
WHERE id = (
  SELECT id FROM jobs
  WHERE status = 'pending'
  ORDER BY created_at
  FOR UPDATE SKIP LOCKED        -- skip rows other workers already hold — no waiting, no double-claim
  LIMIT 1
)
RETURNING *;
-- FOR UPDATE SKIP LOCKED is the entire trick: N workers, one table, zero coordination.
-- Then: process, then UPDATE jobs SET status='done' | 'pending' (retry), keep attempts count.
```

```sql
-- SQLite queue (single writer): claim with BEGIN IMMEDIATE + a conditional UPDATE.
-- The UPDATE ... WHERE status = 'pending' makes the claim atomic; rowcount tells you if you won it.
UPDATE jobs SET status = 'running', worker = ?
WHERE id = (SELECT id FROM jobs WHERE status = 'pending' ORDER BY created_at LIMIT 1)
  AND status = 'pending';
```

**The outbox pattern** — you built one in markbook; here it is in one screen:

```sql
-- 1. In the SAME transaction as the state change, insert the event:
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 500 WHERE id = 1;
INSERT INTO outbox (topic, payload, status) VALUES ('payment.made', '{"amount":500}', 'pending');
COMMIT;
--   → the state change and the event are atomic. No "updated but never published" hole.

-- 2. A dispatcher polls the outbox with SKIP LOCKED, publishes, marks done:
UPDATE outbox SET status = 'sending', attempts = attempts + 1
WHERE id = (SELECT id FROM outbox WHERE status = 'pending' ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1)
RETURNING *;
-- publish to the broker/HTTP, then: UPDATE outbox SET status = 'sent' WHERE id = ?
-- Delivery is AT LEAST ONCE — consumers must be idempotent (dedupe on event id).

-- 3. Housekeeping: DELETE/ARCHIVE sent rows; alert on attempts > N (poison message).
```

Why not "publish after commit"? Because the process can die between commit and publish — the row is the durability. Why not "publish then commit"? Because you can publish events for changes that roll back. The outbox is the fix for both.

## 42. SQLite concurrency cookbook

SQLite's model: **many readers OR one writer, database-wide.** Everything below follows from that.

```python
import sqlite3, time
from functools import wraps

def open_db(path):
    conn = sqlite3.connect(path, isolation_level=None)   # manual transactions (autocommit mode)
    conn.execute("PRAGMA journal_mode = WAL")            # readers don't block the one writer
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")           # wait up to 5s instead of failing at once
    return conn

def write_txn(fn):                                       # retry wrapper: the shape that survives locks
    @wraps(fn)
    def wrapper(conn, *args, **kwargs):
        for attempt in range(5):
            try:
                conn.execute("BEGIN IMMEDIATE")          # take the write lock UP FRONT (see note)
                fn(conn, *args, **kwargs)
                conn.execute("COMMIT")
                return
            except sqlite3.OperationalError as e:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                if "locked" in str(e) and attempt < 4:
                    time.sleep(0.05 * (attempt + 1))     # backoff and retry
                    continue
                raise
    return wrapper
```

**Why `BEGIN IMMEDIATE`:** a plain `BEGIN` (deferred) reads first and only tries to *upgrade* to a write lock on the first write — if another writer committed meanwhile, you fail **instantly** with `SQLITE_BUSY` no matter how long `busy_timeout` is. `BEGIN IMMEDIATE` grabs the write lock at the start and waits politely instead. Rule: **read transactions = `BEGIN` (deferred), write transactions = `BEGIN IMMEDIATE`.**

App-shape rules: keep write transactions short (never hold one across a network call); one writer connection + N read-only connections beats N read-write connections; for background jobs, serialize writes through a single queue owner or `BEGIN IMMEDIATE` + retry; readers can use `mode=ro` URIs (`file:app.db?mode=ro`) so a bug can't write.

## 43. Multi-tenancy patterns

| Model | Shape | Pros | Cons |
|---|---|---|---|
| Shared table + `tenant_id` | one schema, every row tagged | cheapest, one migration | **every** query/index must carry tenant_id; leaks need RLS |
| Schema per tenant | `tenant_a.orders`, `tenant_b.orders` | strong isolation, per-tenant restore | migrations × N, connection `search_path` juggling |
| Database per tenant | separate files/DBs | hardest isolation, easy export | connection pools × N, cross-tenant queries painful |

The default choice for most products is **shared + `tenant_id`**, done like this:

```sql
CREATE TABLE orders (
  id        INTEGER PRIMARY KEY,
  tenant_id INTEGER NOT NULL REFERENCES tenants(id),
  total_cents INTEGER NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_orders_tenant_created ON orders (tenant_id, created_at DESC);
--                                    ^ tenant_id LEADS every index, or lookups scan all tenants

-- Belt and braces (PostgreSQL): RLS so a missing WHERE tenant_id = ? is still safe
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON orders
  USING (tenant_id = current_setting('app.tenant_id')::int);
-- The app sets the tenant once per request/transaction:
--   SET app.tenant_id = '42';   -- SET LOCAL inside a transaction is cleaner
```

SQLite has no RLS — the tenant scope lives entirely in your repository layer; a tenant-scoped base query method (like §39's builder) is the pattern.

## 44. Triggers, audit trails and stored procedures

```sql
-- PostgreSQL: keep updated_at honest on every UPDATE
CREATE OR REPLACE FUNCTION touch_updated_at() RETURNS trigger AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE TRIGGER posts_touch BEFORE UPDATE ON posts
FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

-- Audit trail: every change to posts lands in an append-only table
CREATE TABLE posts_audit (
  id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  post_id INTEGER, op TEXT NOT NULL,               -- 'INSERT' | 'UPDATE' | 'DELETE'
  snapshot JSONB NOT NULL,                         -- the full row at that moment
  changed_at TIMESTAMP NOT NULL DEFAULT now(),
  changed_by TEXT NOT NULL DEFAULT current_user
);
CREATE OR REPLACE FUNCTION audit_posts() RETURNS trigger AS $$
BEGIN
  INSERT INTO posts_audit (post_id, op, snapshot)
  VALUES (COALESCE(NEW.id, OLD.id), TG_OP, to_jsonb(COALESCE(NEW, OLD)));
  RETURN COALESCE(NEW, OLD);
END $$ LANGUAGE plpgsql;
CREATE TRIGGER posts_audit AFTER INSERT OR UPDATE OR DELETE ON posts
FOR EACH ROW EXECUTE FUNCTION audit_posts();
```

```sql
-- SQLite triggers (no procedures — the body is inline SQL):
CREATE TABLE posts_audit (id INTEGER PRIMARY KEY, post_id INTEGER, op TEXT, snapshot TEXT,
                          changed_at TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TRIGGER posts_audit_update AFTER UPDATE ON posts
BEGIN
  INSERT INTO posts_audit (post_id, op, snapshot) VALUES (NEW.id, 'UPDATE', json_object(
    'title', NEW.title, 'views', NEW.views, 'published', NEW.published));
END;
```

**Judgment:** triggers guarantee "this ALWAYS happens" (audit, updated_at) — that's their power and their danger: they run hidden inside every write, they're easy to forget in migrations, and cascades of triggers can turn a 1-row UPDATE into a surprise. Procedure (`plpgsql`, PG) for logic that must be transactional next to the data; plain SQL + app code when the logic deserves tests and reviews. MySQL has `CREATE TRIGGER` + `CREATE PROCEDURE` with similar shape.

## 45. Partitioning and advanced DDL

```sql
-- PostgreSQL declarative partitioning: split one huge table by a key.
CREATE TABLE events (
  id         BIGINT GENERATED ALWAYS AS IDENTITY,
  tenant_id  INTEGER NOT NULL,
  kind       TEXT NOT NULL,
  payload    JSONB,
  created_at TIMESTAMPTZ NOT NULL
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2026_11 PARTITION OF events
  FOR VALUES FROM ('2026-11-01') TO ('2026-12-01');
CREATE TABLE events_2026_12 PARTITION OF events
  FOR VALUES FROM ('2026-12-01') TO ('2027-01-01');
-- Queries with created_at in the WHERE clause touch only matching partitions (pruning);
-- dropping an old month is instant: DROP TABLE events_2026_11;  (vs a slow DELETE)
-- ⚠️ the partition key must be part of the PRIMARY KEY / unique constraints.
```

```sql
-- TEMP tables: session-private, gone when the session ends
CREATE TEMP TABLE staging (email TEXT, username TEXT) ON COMMIT DROP;  -- PostgreSQL
-- SQLite: CREATE TEMP TABLE staging (...);   (per-connection, no ON COMMIT DROP)

-- Unlogged (PostgreSQL): skip WAL → fast, but GONE after a crash. Staging/m_cache only.
CREATE UNLOGGED TABLE pageview_buffer (...);

-- SQLite: ATTACH lets one connection see several database files as one session
ATTACH DATABASE 'archive.db' AS archive;
SELECT * FROM posts UNION ALL SELECT * FROM archive.posts;
```

Rule of thumb: don't reach for partitioning under ~10M rows — a good index is simpler. Partition for **data lifecycle** (drop old data instantly) and for very hot large tables, not as a performance talisman.

## 46. Choosing keys: identity vs UUID

| PK choice | Size | Ordering | Index behavior | Exposes counts? | Verdict |
|---|---|---|---|---|---|
| `INTEGER`/`serial` (rowid) | 8B | monotonic | best locality | yes — `/users/4711` leaks volume | fine internally |
| `GENERATED AS IDENTITY` (PG 10+) | 8B | monotonic | best locality | yes | **default for server PKs** |
| `UUIDv4` random | 16B | none | inserts land anywhere → page splits, fat indexes | no | fine with `uuidv4` + patience; bad for huge tables |
| `UUIDv7` time-ordered (PG 18) | 16B | monotonic-ish | near-identity locality | sortable ≈ leaks timing | the modern distributed choice |
| Natural key (email, slug) | — | — | — | — | as a `UNIQUE` constraint, not the PK |

```sql
-- PostgreSQL
CREATE TABLE users (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, ...);
CREATE TABLE docs  (id UUID PRIMARY KEY DEFAULT uuidv7(), ...);      -- PG 18+
-- SQLite: INTEGER PRIMARY KEY (rowid alias) is already the ideal local key.
```

### Three schema anti-patterns worth naming

```sql
-- 1. EAV (entity-attribute-value): one wide row per attribute — kills types, indexes, sanity
CREATE TABLE attrs (entity_id INT, key TEXT, value TEXT);   -- ❌ for anything but truly open schemas
-- fix: real columns, or JSONB for genuinely schemaless bits (§19)

-- 2. Comma-joined list in a column: tags = 'sql,python'  ❌ unqueryable, unindexable
-- fix: post_tags join table (§22) — or JSONB array if you truly only ever read it whole

-- 3. Polymorphic association: comments.parent_id + parent_type ('post'|'photo')  ❌
--    no real FK is possible → orphans, no JOIN integrity, engine can't help you
-- fix: separate comments_post / comments_photo, or a supertype table both reference
```

### Soft delete — and the partial unique index that goes with it

```sql
ALTER TABLE users ADD COLUMN deleted_at TIMESTAMPTZ;    -- NULL = active
-- The trap: a plain UNIQUE(email) blocks re-registering a deleted user's email.
-- PostgreSQL/SQLite: partial unique index — uniqueness among the LIVING only:
CREATE UNIQUE INDEX idx_users_email_alive ON users (email) WHERE deleted_at IS NULL;
-- Every query must now remember deleted_at IS NULL → hide that in a VIEW (§15) or the
-- repository layer (§31). MySQL has no partial indexes: use a nullable 'deleted_email' trick.
```

## 47. Sargability: keeping indexes usable

**Sargable** = written so the engine can *seek* the index. Each of these throws the index away:

```sql
-- 1. Function wrapped around the indexed column
WHERE lower(email) = 'ana@x.com'          -- ❌ cannot seek idx on email
→ CREATE INDEX ... ON users (lower(email))          -- expression index, or…
→ WHERE email = 'ana@x.com'                          -- store normalized, compare normalized

-- 2. Leading wildcard
WHERE name LIKE '%son'                    -- ❌ seeks need the prefix
→ full-text (§21) or pg_trgm (PG) for suffix search; 'son%' is fine

-- 3. Implicit cast against the column's type
WHERE id = '7'                            -- ❌ (PG: casts the COLUMN to text in some shapes)
→ WHERE id = 7                            -- match types; in Python pass the native type

-- 4. OR across different columns
WHERE plan = 'pro' OR views > 100         -- often → seq scan
→ UNION ALL of two indexed lookups (then dedupe/dedupe-safe), if the planner won't

-- 5. Non-sargable date math on the column
WHERE date(created_at) = date('now')      -- ❌
→ WHERE created_at >= date('now') AND created_at < date('now', '+1 day')   -- ✅ range
-- (the pattern for ALL "this day/week/month" filters: half-open ranges, column untouched)

-- 6. The ORDER BY + LIMIT combo only seeks when the index matches the ORDER BY:
ORDER BY created_at DESC LIMIT 20         -- ✅ with idx on (created_at) → reads 20 rows, done
ORDER BY lower(title) LIMIT 20            -- ❌ without an expression index → full sort
```

## 48. Reading EXPLAIN output

```text
EXPLAIN ANALYZE SELECT u.username, COUNT(p.id)
FROM users u LEFT JOIN posts p ON p.author_id = u.id
WHERE u.plan = 'pro' GROUP BY u.id, u.username ORDER BY 2 DESC LIMIT 10;

Limit (cost=812.34..812.36 rows=10 width=..) (actual time=1.245..1.247 rows=10 loops=1)
  -> Sort (cost=812.34..813.10 rows=305 width=..) (actual time=1.243..1.244 rows=10 loops=1)
        Sort Key: (count(p.id)) DESC
        Sort Method: top-N heapsort  Memory: 26kB
      -> HashAggregate (cost=790.11..798.11 rows=305 width=..) (actual time=1.090..1.190 rows=305 loops=1)
            Group Key: u.id
            -> Hash Right Join (cost=10.50..730.20 rows=12000 width=..) (actual time=0.120..0.890 rows=12044 loops=1)
                  Hash Cond: (p.author_id = u.id)
                  -> Seq Scan on posts p (actual rows=12044 loops=1)
                  -> Hash (cost=7.20..7.20 rows=42 width=..) (actual rows=42 loops=1)
                        -> Index Scan using idx_users_plan on users u (actual rows=42 loops=1)
                              Index Cond: (plan = 'pro')
```

Read it top-down (output) but cost flows bottom-up; the numbers that matter:

- **`rows` estimate vs `actual rows`** — a big mismatch = stale statistics (`ANALYZE`) or a plan built on a lie; the planner picks joins based on this.
- **Seq Scan on a big table** under a `WHERE` that should be indexed → missing or unsargable index (§47).
- **`Index Scan` / `Index Only Scan`** — the seek you wanted; "Index Only" additionally skips the table heap (covering index, §16).
- **`Sort Method: external merge`** — the sort spilled to DISK; smaller `work_mem`, or an index that provides the order.
- **`loops=N`** — the node ran N times (nested loop); multiply the actual time by loops for its true cost.
- **`(never executed)`** — a branch the planner skipped entirely (e.g. one side of a nested loop join).
- Write-heavy debugging: `EXPLAIN (ANALYZE, BUFFERS)` shows shared hit/read — cache misses.

```sql
-- SQLite: coarser but useful; look for "SCAN" (full table) vs "SEARCH ... USING INDEX"
EXPLAIN QUERY PLAN SELECT * FROM posts WHERE author_id = 7;
```

## 49. Operations: backups, vacuum, slow queries, replicas

```bash
# PostgreSQL backups
pg_dump -Fc shop > shop.dump                # custom format (compressed, selective restore)
pg_restore -d shop_new shop.dump            # restore
pg_dump shop > shop.sql                     # plain SQL (readable, portable, greppable)
pg_dump -Fc -t posts shop > posts.dump      # one table;  --schema-only for structure alone
# Point-in-time recovery = base backup + WAL archiving (managed PG does this for you)
```

```bash
# SQLite backups
sqlite3 app.db ".backup app_backup.db"      # online, consistent snapshot
sqlite3 app.db ".dump > app.sql"            # SQL text (or conn.iterdump() in Python — §25)
```

```sql
-- Maintenance
VACUUM;                    -- PostgreSQL: reclaim dead-tuple space (usually: let autovacuum work)
VACUUM (ANALYZE) posts;    -- + refresh planner statistics
ANALYZE posts;             -- statistics only
VACUUM;                    -- SQLite: rebuilds the file, reclaims space (locks; run off-peak)
PRAGMA optimize;           -- SQLite: cheap recommended maintenance on close
PRAGMA integrity_check;    -- SQLite: verify file structure
PRAGMA wal_checkpoint(TRUNCATE);   -- fold the WAL back into the main file

-- Finding slow queries (PostgreSQL, after CREATE EXTENSION pg_stat_statements)
SELECT calls, mean_exec_time, total_exec_time, query
FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 10;
-- Then EXPLAIN ANALYZE the winners (§48). Fix the query or index it (§47), not the server.

-- Connections: every connection costs ~MBs of RAM. Hundreds of app connections to one
-- PG = the classic outage. Pool in the app (§26), PgBouncer in front when you outgrow that.
-- Read replicas: SELECTs can go to a replica, but replicas LAG — after a write, read from
-- the primary (read-your-writes) or the user "loses" their own post for a second.
```

## 50. Dialect master table

| Task | PostgreSQL | SQLite | MySQL |
|---|---|---|---|
| Auto PK | `GENERATED ALWAYS AS IDENTITY` | `INTEGER PRIMARY KEY` | `AUTO_INCREMENT` |
| Upsert | `ON CONFLICT … DO UPDATE` | same | `ON DUPLICATE KEY UPDATE` |
| Get generated ids | `RETURNING` | `RETURNING` (3.35+) | `LAST_INSERT_ID()` |
| Current timestamp | `now()`, `CURRENT_TIMESTAMP` | `datetime('now')` | `NOW()` |
| String concat | `\|\|` or `CONCAT` | `\|\|` | `CONCAT()` only |
| Case-insensitive LIKE | `ILIKE` | `LIKE` (ASCII) | `LIKE` (default ci collation) |
| Regex | `~` | — (use LIKE/GLOB) | `REGEXP` |
| LIMIT + OFFSET | `LIMIT n OFFSET m` | same | `LIMIT m, n` |
| Boolean | `true`/`false` | `0`/`1` | `1`/`0` (`TINYINT(1)`) |
| NULL-safe equality | `IS DISTINCT FROM` | `IS` | `<=>` |
| Random | `random()` | `random()` | `RAND()` |
| Group concat | `string_agg(x, ', ')` | `group_concat(x)` | `GROUP_CONCAT(x SEPARATOR ', ')` |
| Truncate to month | `date_trunc('month', d)` | `strftime('%Y-%m', d)` | `DATE_FORMAT(d, '%Y-%m')` |
| Epoch seconds | `EXTRACT(EPOCH FROM t)` | `strftime('%s', t)` | `UNIX_TIMESTAMP(t)` |
| If-null | `COALESCE` | `COALESCE` / `IFNULL` | `COALESCE` / `IFNULL` |
| Date add | `t + INTERVAL '7 days'` | `date(t, '+7 days')` | `DATE_ADD(t, INTERVAL 7 DAY)` |
| JSON type | `JSONB` (use this) | `TEXT` + JSON1 | `JSON` |
| Arrays | `TEXT[]` | — (JSON) | — (JSON) |
| FK enforcement | on | **off until `PRAGMA foreign_keys=ON`** | on |
| Materialized views | yes | no | no |
| Partial indexes | yes | yes | no |
| MERGE | 15+ | no | no |
| Full-text | tsvector | FTS5 | FULLTEXT index |

# Part D — Deeper Python, practice & reference

## 51. More driver patterns: LISTEN/NOTIFY, pipeline, adapters

```python
# --- PostgreSQL pub/sub without a broker: LISTEN / NOTIFY -----------------------
conn = psycopg.connect(dsn, autocommit=True)          # LISTEN lives outside transactions
conn.execute("LISTEN order_events")
for note in conn.notifies():                          # blocks; yields psycopg.Notify objects
    print(note.channel, note.payload, note.pid)       # payload ≤ 8000 bytes of text
# from another connection (or the app after commit):
#   conn2.execute("SELECT pg_notify('order_events', %s)", ('{"order_id": 42}',))
# Great for "refresh the dashboard" pings. NOT durable — a listener that's down misses it.
# Durability = the outbox (§41). NOTIFY is the doorbell, the table is the mail.

# --- Advisory locks: app-level mutexes stored nowhere ----------------------------
row = conn.execute("SELECT pg_try_advisory_lock(918273)").fetchone()
if row[0]:                                            # True = we hold it (session lifetime)
    try: do_the_nightly_job()
    finally: conn.execute("SELECT pg_advisory_unlock(918273)")
# transaction-scoped variant: pg_advisory_xact_lock(918273) — released at commit/rollback

# --- Pipeline mode: hide round-trip latency (psycopg 3) ---------------------------
with conn.pipeline():                                 # statements queue and stream together
    for row in rows:
        conn.execute("UPDATE stats SET hits = hits + %s WHERE day = %s", (row.hits, row.day))
    # all results collected at block exit — N updates in ~1 round trip

# --- COPY straight from a file object (psycopg 3) ---------------------------------
with open("events.csv") as f, conn.cursor() as cur:
    with cur.copy("COPY events_raw (kind, payload) FROM STDIN (FORMAT csv)") as copy:
        copy.read(f)                                  # streams the file, no Python row loop

# --- sqlite3 datetime adapters: do it yourself on Python 3.12+ ---------------------
# Python 3.12 DEPRECATED the built-in datetime adapters (you'll see DeprecationWarning).
# Register your own (or store ISO strings and parse explicitly):
import datetime
sqlite3.register_adapter(datetime.datetime, lambda d: d.isoformat(" "))
sqlite3.register_converter("timestamp", lambda s: datetime.datetime.fromisoformat(s.decode()))
conn = sqlite3.connect("app.db", detect_types=sqlite3.PARSE_DECLTYPES)

# --- asyncpg (the other Postgres driver): same engine, different paramstyle --------
import asyncpg
conn = await asyncpg.connect("postgresql://app_user:secret@localhost/shop")
rows = await conn.fetch("SELECT * FROM users WHERE plan = $1", "pro")   # $1, $2 — NOT %s
one  = await conn.fetchrow("SELECT * FROM users WHERE id = $1", 1)
await conn.execute("UPDATE users SET plan = $1 WHERE id = $2", "pro", 1)
# returns plain records/dicts, no DB-API cursors; FastAPI+asyncpg is a common high-perf pairing.
```

## 52. Configuration from the environment

```python
import os
# 12-factor: config lives in the environment, never in code, never in git.
DATABASE_URL = os.environ["DATABASE_URL"]     # postgresql://user:pass@host:5432/db?sslmode=require
# ⚠️ passwords with special chars (@ : / ?) must be URL-ENCODED inside the URL,
#    or the parser eats them. Two safe routes:

# 1) compose the URL from parts — no escaping needed:
from sqlalchemy.engine import URL
url = URL.create("postgresql+psycopg",
                 username="app_user", password=os.environ["PGPASSWORD"],
                 host="localhost", port=5432, database="shop")
engine = create_engine(url)

# 2) or encode manually:
from urllib.parse import quote_plus
dsn = f"postgresql://app_user:{quote_plus(password)}@localhost:5432/shop"

# .env files (python-dotenv) for local dev; real env vars in deployment:
#   from dotenv import load_dotenv; load_dotenv()
# SSL in production: ?sslmode=require (or verify-full) — check your provider's docs.
# And rotate the credential, don't paste it: the DSN is a secret; logs must not echo it.
```

## 53. Observability from Python

```python
# --- SQLAlchemy: time every statement without touching app code --------------------
import logging, time
from sqlalchemy import event

logger = logging.getLogger("sql.slow")
@event.listens_for(engine, "before_cursor_execute")
def start_timer(conn, cursor, stmt, params, context, executemany):
    context._t0 = time.perf_counter()

@event.listens_for(engine, "after_cursor_execute")
def log_slow(conn, cursor, stmt, params, context, executemany):
    ms = (time.perf_counter() - context._t0) * 1000
    if ms > 100:                                     # your slow-query bar
        logger.warning("SLOW %.0fms %s | params=%s", ms, stmt.strip()[:200], params)
        # ⚠️ log parameters only if they can't be secrets (§30, §52)

# --- sqlite3/psycopg: same idea, hand-rolled ---------------------------------------
def timed(cur, stmt, params=()):
    t0 = time.perf_counter()
    try:
        return cur.execute(stmt, params)
    finally:
        ms = (time.perf_counter() - t0) * 1000
        if ms > 100: print(f"SLOW {ms:.0f}ms: {stmt[:120]}")

# --- EXPLAIN a suspicious query from the app layer ----------------------------------
plan = conn.execute("EXPLAIN ANALYZE " + stmt, params).fetchall()   # read-only-ish: it RUNS it
# (on UPDATE/DELETE use BEGIN; EXPLAIN ANALYZE; ROLLBACK — or you mutate real data)

# Symptoms worth alarms: pool checkout latency (pool exhausted), "database is locked"
# (sqlite: long write txn), rising p95 query time (missing index after a data shift).
```

## 54. CSV import and export recipes

```python
import csv, sqlite3

# --- Import: validate per row, upsert for idempotency, all in one transaction -------
def import_users_csv(conn, path):
    bad = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        with conn:                                    # one transaction; a crash = clean retry
            for i, row in enumerate(reader, start=2): # start=2: line 1 is the header
                try:
                    if not row["email"] or "@" not in row["email"]:
                        raise ValueError("bad email")
                    conn.execute(
                        """INSERT INTO users (email, username) VALUES (:email, :username)
                           ON CONFLICT (email) DO UPDATE SET username = excluded.username""",
                        {"email": row["email"].strip().lower(),
                         "username": row["username"].strip()})
                except (ValueError, sqlite3.IntegrityError) as e:
                    bad.append((i, str(e), row))      # keep going; report at the end
    return bad                                        # line numbers → fix the CSV, re-run (idempotent!)

# --- Export: header from cursor.description, stream, never build strings by hand ----
def export_users_csv(conn, path):
    with open(path, "w", newline="") as f:
        cur = conn.execute("SELECT id, email, username, plan FROM users ORDER BY id")
        writer = csv.writer(f)
        writer.writerow([c[0] for c in cur.description])     # the header, from the cursor
        while rows := cur.fetchmany(1000):                   # bounded memory on big tables
            writer.writerows(rows)
```

```python
# --- PostgreSQL: the COPY routes are 10-100x faster (§26, §34) -----------------------
# import:  with cur.copy("COPY users_raw (email, username) FROM STDIN (FORMAT csv)") as cp:
#              cp.read(open("users.csv"))
# export:  with cur.copy("COPY (SELECT * FROM users) TO STDOUT (FORMAT csv, HEADER)") as cp:
#              data = cp.read()                       # whole result as CSV text, server-side
```

## 55. Exercises with hidden answers

Do these against the schema below (extend the §37 example with comments). Answers are hidden — write yours first, then peek. Every answer was run against this exact seed while writing this sheet.

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'pro')),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE posts (
  id INTEGER PRIMARY KEY,
  author_id INTEGER NOT NULL REFERENCES users(id),
  title TEXT NOT NULL,
  views INTEGER NOT NULL DEFAULT 0,
  published INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE comments (
  id INTEGER PRIMARY KEY,
  post_id INTEGER NOT NULL REFERENCES posts(id),
  user_id INTEGER NOT NULL REFERENCES users(id),
  body TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

```sql
INSERT INTO users (id, username, plan, created_at) VALUES
  (1, 'ana',   'pro',  '2026-01-10'),
  (2, 'bodhi', 'free', '2026-02-15'),
  (3, 'cyrus', 'pro',  '2026-03-20'),
  (4, 'dee',   'free', '2026-04-25');
INSERT INTO posts (id, author_id, title, views, published, created_at) VALUES
  (1, 1, 'Learning SQL',    500,  1, '2026-11-01 09:00:00'),
  (2, 1, 'Python tips',     1200, 1, '2026-11-02 10:00:00'),
  (3, 1, 'draft ideas',     0,    0, '2026-11-03 11:00:00'),
  (4, 2, 'Hello world',     10,   1, '2026-11-01 12:00:00'),
  (5, 2, 'Learning SQL',    30,   1, '2026-11-05 09:00:00'),
  (6, 3, 'Window functions',800,  1, '2026-11-04 14:00:00'),
  (7, 3, 'Python tips',     90,   0, '2026-11-06 15:00:00'),
  (8, 3, 'First post',      45,   1, '2026-11-07 16:00:00'),
  (9, 1, 'Learning SQL',    700,  1, '2026-11-08 17:00:00');
INSERT INTO comments (id, post_id, user_id, body, created_at) VALUES
  (1, 1, 4, 'great intro',     '2026-11-02 08:00:00'),
  (2, 1, 2, 'thanks',          '2026-11-02 09:00:00'),
  (3, 1, 3, 'helpful',         '2026-11-03 10:00:00'),
  (4, 2, 3, 'nice',            '2026-11-03 11:00:00'),
  (5, 4, 1, 'welcome',         '2026-11-02 12:00:00'),
  (6, 6, 2, 'learned a lot',   '2026-11-05 10:00:00');
```

### SQL exercises

**E1.** Usernames of users who never wrote a post.

<details><summary>Show answer</summary>

```sql
SELECT username FROM users u
WHERE NOT EXISTS (SELECT 1 FROM posts p WHERE p.author_id = u.id);
-- → dee. (A LEFT JOIN … IS NULL also works — §10.)
```
</details>

**E2.** Per author: post count and total views — only authors with ≥2 posts, highest views first.

<details><summary>Show answer</summary>

```sql
SELECT u.username, COUNT(p.id) AS posts, COALESCE(SUM(p.views), 0) AS total_views
FROM users u LEFT JOIN posts p ON p.author_id = u.id
GROUP BY u.id, u.username
HAVING COUNT(p.id) >= 2
ORDER BY total_views DESC;
-- → ana 2400, cyrus 935, bodhi 40 (dee has 0 posts; COUNT(p.id) not COUNT(*) — §10)
```
</details>

**E3.** The 2 most-viewed *published* posts per author.

<details><summary>Show answer</summary>

```sql
SELECT username, title, views FROM (
  SELECT u.username, p.title, p.views,
         ROW_NUMBER() OVER (PARTITION BY u.id ORDER BY p.views DESC) AS rn
  FROM users u JOIN posts p ON p.author_id = u.id
  WHERE p.published = 1
) WHERE rn <= 2;
-- → ana: Python tips 1200, Learning SQL 700 (the draft is filtered BEFORE the window — §7/§14)
```
</details>

**E4.** Each post with a running total of its author's views, oldest first.

<details><summary>Show answer</summary>

```sql
SELECT id, title, views,
       SUM(views) OVER (PARTITION BY author_id ORDER BY created_at, id) AS running_views
FROM posts;
-- running total per author, every row kept — the thing GROUP BY cannot do (§14)
```
</details>

**E5.** Titles that more than one post shares.

<details><summary>Show answer</summary>

```sql
SELECT title, COUNT(*) AS n FROM posts GROUP BY title HAVING COUNT(*) > 1;
-- → Learning SQL (3), Python tips (2)
```
</details>

**E6.** Posts with more than 2 comments, with the count.

<details><summary>Show answer</summary>

```sql
SELECT p.id, p.title, COUNT(c.id) AS comments
FROM posts p JOIN comments c ON c.post_id = p.id
GROUP BY p.id, p.title
HAVING COUNT(c.id) > 2;
-- → post 1 'Learning SQL' with 3. (JOIN not LEFT JOIN: posts with 0 comments can't pass >2 anyway)
```
</details>

**E7.** The most recent comment on each post, with the commenter's username.

<details><summary>Show answer</summary>

```sql
SELECT post_id, body, username, created_at FROM (
  SELECT c.post_id, c.body, u.username, c.created_at,
         ROW_NUMBER() OVER (PARTITION BY c.post_id ORDER BY c.created_at DESC) AS rn
  FROM comments c JOIN users u ON u.id = c.user_id
) WHERE rn = 1;
-- the "latest per group" pattern — three spellings in §38
```
</details>

**E8.** Upsert: make `dee` a pro — insert if missing, update plan if present (username is the key).

<details><summary>Show answer</summary>

```sql
INSERT INTO users (username, plan) VALUES ('dee', 'pro')
ON CONFLICT (username) DO UPDATE SET plan = excluded.plan;
-- ON CONFLICT (username) works because username is UNIQUE (§3, §5)
```
</details>

**E9.** The next page of published posts after cursor `('2026-11-04 14:00:00', 6)`, 2 per page.

<details><summary>Show answer</summary>

```sql
SELECT id, title, created_at FROM posts
WHERE published = 1
  AND (created_at > '2026-11-04 14:00:00'
       OR (created_at = '2026-11-04 14:00:00' AND id > 6))
ORDER BY created_at, id LIMIT 2;
-- → posts 5 and 8. The (created_at, id) pair is the cursor — §16, §37
```
</details>

**E10.** Each author's streaks of consecutive posting days (start, end, length).

<details><summary>Show answer</summary>

```sql
WITH days AS (
  SELECT DISTINCT author_id, date(created_at) AS d FROM posts
),
grp AS (
  SELECT author_id, d,
         CAST(julianday(d) AS INTEGER)
           - ROW_NUMBER() OVER (PARTITION BY author_id ORDER BY d) AS streak
  FROM days
)
SELECT author_id, MIN(d) AS started, MAX(d) AS ended, COUNT(*) AS days
FROM grp GROUP BY author_id, streak ORDER BY author_id, started;
-- → ana: Nov 1–3 (3 days) and Nov 8 (1); cyrus: Nov 4, Nov 6–7. Why it works: §38 gaps & islands
```
</details>

**E11.** Per author: published count vs draft count side by side (a pivot).

<details><summary>Show answer</summary>

```sql
SELECT author_id,
       SUM(CASE WHEN published = 1 THEN 1 ELSE 0 END) AS published_posts,
       SUM(CASE WHEN published = 0 THEN 1 ELSE 0 END) AS drafts
FROM posts GROUP BY author_id;
-- → ana 3/1, bodhi 2/0, cyrus 2/1 (dee never appears — GROUP BY runs over posts, so an
--   author with 0 posts has no row; LEFT JOIN from users if you need a 0/0 line) (§38 pivot)
```
</details>

**E12.** Write (and then run) the DELETE that removes duplicate-titled posts, keeping the earliest.

<details><summary>Show answer</summary>

```sql
DELETE FROM posts WHERE id IN (
  SELECT id FROM (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY title ORDER BY id) AS rn FROM posts
  ) WHERE rn > 1
);
-- → removes posts 5, 7, 9. Verify with the E5 query afterwards (it returns nothing now).
-- ⚠️ check FK children first (comments) — cascade or delete them too (§3, §23)
```
</details>

### Python exercises

**P1.** `get_user(conn, username)` — returns the user as a dict, or `None` (row factory, §25).

<details><summary>Show answer</summary>

```python
def get_user(conn, username):
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM users WHERE username = :u", {"u": username}).fetchone()
    return dict(row) if row else None
```
</details>

**P2.** `search_posts(conn, term)` — posts whose title contains the user's text, safely (§30).

<details><summary>Show answer</summary>

```python
def search_posts(conn, term):
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return conn.execute(
        "SELECT id, title FROM posts WHERE title LIKE ? ESCAPE '\\'", (f"%{escaped}%",)
    ).fetchall()
    # the f-string builds ONLY the %...% value — which travels as a parameter, never inside the SQL
```
</details>

**P3.** `bulk_add_comments(conn, rows)` — many comments in one transaction, committing once (§25, §34).

<details><summary>Show answer</summary>

```python
def bulk_add_comments(conn, rows):        # rows: [(post_id, user_id, body), ...]
    with conn:                            # one transaction: all or nothing
        conn.executemany(
            "INSERT INTO comments (post_id, user_id, body) VALUES (?, ?, ?)", rows)
    # executemany = one statement, N param sets; the with block commits once (§25 gotcha)
```
</details>

**P4.** `pages(conn, size)` — a generator that yields keyset pages of published posts until it runs out (§16, §31).

<details><summary>Show answer</summary>

```python
def pages(conn, size=2):
    cursor = None
    while True:
        if cursor is None:
            rows = conn.execute(
                "SELECT id, title, created_at FROM posts WHERE published = 1 "
                "ORDER BY created_at, id LIMIT ?", (size,)).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, title, created_at FROM posts WHERE published = 1 "
                "AND (created_at > ? OR (created_at = ? AND id > ?)) "
                "ORDER BY created_at, id LIMIT ?", (cursor[0], cursor[0], cursor[1], size)).fetchall()
        if not rows:
            return
        yield rows
        cursor = (rows[-1]["created_at"], rows[-1]["id"])
```
</details>

## 56. Glossary

| Term | One line |
|---|---|
| **ACID** | Atomic, Consistent, Isolated, Durable — the transaction guarantees (§17) |
| **B-tree** | The standard index structure: sorted, seekable, good for ranges (§16) |
| **Cardinality** | How many distinct values a column has; drives join/optimizer choices |
| **Collation** | The comparison/sort rules for text (case, accents, locale) (§1) |
| **Connection pool** | Reused connections instead of connect-per-request (§26, §31) |
| **Covering index** | An index holding every column a query needs — no table lookup (§16) |
| **Cursor** | A handle that runs statements and fetches results row by row (§24) |
| **Deadlock** | Two transactions each waiting on the other's lock; one gets killed (§17) |
| **GIN** | PostgreSQL's inverted index — for JSONB, arrays, full-text, trigrams (§16) |
| **Idempotent** | Safe to run twice with the same effect (upserts, event consumers, §41) |
| **Keyset pagination** | "After this cursor" paging — constant cost at any depth (§16) |
| **MVCC** | Multi-Version Concurrency: readers see snapshots, writers don't block readers (§17) |
| **N+1** | One query for the list + one per row for details — the ORM killer (§31) |
| **Normalization** | One fact, one place: 1NF→2NF→3NF (§22) |
| **OLTP / OLAP** | Row-at-a-time app workload vs analytical scans (DuckDB, §27) |
| **PITR** | Point-in-time recovery from a base backup + archived WAL (§49) |
| **Sargable** | Written so an index can be seeked (§47) |
| **Selectivity** | Fraction of rows a predicate keeps; high selectivity loves indexes |
| **TOAST** | PostgreSQL's overflow storage for big values (why SELECT * costs) |
| **WAL** | Write-ahead log: changes hit the log first — crash safety + SQLite read/write concurrency (§42) |

## 57. Go deeper

Free, and each one a step up from this sheet:

- **SQLBolt** — https://sqlbolt.com — interactive lessons, best first hour of SQL
- **SQL Murder Mystery** — https://mystery.knightlab.com — a who-dun-it solved with joins
- **Select Star SQL** — https://selectstarsql.com — learn by interrogating a real dataset
- **PG Exercises** — https://pgexercises.com — 80+ query puzzles against a real club-data DB (windows and CTEs live here)
- **Use The Index, Luke** — https://use-the-index-luke.com — the index/EXPLAIN book (§16, §47–48)
- **Modern SQL** — https://modern-sql.com — what the standard added since 1999 and why it matters (window functions, CTEs, WITH)
- **SQLite docs: quirks, caveats and misconceptions** — https://www.sqlite.org/quirks.html — read this once; it explains §42 entirely
- **PostgreSQL Tutorial** — https://www.postgresql.org/docs/current/tutorial.html — the official one, short and honest
- **CS50 SQL** (in your study guide) — the full course if you want the lecture path
- **Depesz / explain.depesz.com** — https://explain.depesz.com — paste a PG plan, see the expensive lines highlighted (pairs with §48)

## 58. "I need to do X" quick nav

| I need to… | SQL | Python |
|---|---|---|
| define/rename/drop a table | §3–4 | migrations §32 |
| add rows fast | multi-row INSERT / COPY §5 | `executemany` / `copy` §25–26, §34 |
| get the generated id | `RETURNING id` §5 | `cur.lastrowid` §25 |
| count per group, including zeros | LEFT JOIN + COUNT(col) §10 | — |
| top N per group | window + subquery §14 | — |
| rows in A with no B | NOT EXISTS §7/§10 | — |
| paginate deep results | keyset §16, §31, §39 | `pages()` §55 |
| serve a `GET /things?filter&sort&page` | §39 | — |
| scope every query to the logged-in user | RLS §18, §43 | repository rule §40 |
| store passwords / sessions | §40 | passlib/bcrypt §40 |
| run background work from a web request | queue + SKIP LOCKED §41 | dispatcher §41 |
| publish events reliably with a state change | outbox §41 | — |
| survive SQLite "database is locked" | `BEGIN IMMEDIATE` §42 | retry wrapper §42 |
| multiple tenants, one database | tenant_id + RLS §43 | scoped base query §43 |
| keep `updated_at` honest / an audit trail | triggers §44 | — |
| drop old data instantly | partitions §45 | — |
| pick a primary key type | §46 | — |
| my index is being ignored | §47, §48 | — |
| read a query plan | EXPLAIN §48 | from Python §53 |
| back up / restore | §49 | `conn.backup()` §25 |
| find the slowest queries in prod | pg_stat_statements §49 | events §53 |
| import a CSV without duplicating rows | upsert §54 | recipe §54 |
| upsert | `ON CONFLICT` §5 / `MERGE` | pg_insert §28 |
| all-or-nothing writes | BEGIN/COMMIT §17 | `with conn:` §25, `conn.transaction()` §26 |
| stream a huge result | server-side cursor §26 | `fetchmany` / `yield_per` §34 |
| search text | tsvector / FTS5 §21 | — |
| store flexible data | JSONB §19 | `dict` mapping §26 |
| avoid injection | — | parameters, always §30 |
| share connections safely | — | pool §26, §31 |
| version the schema | — | Alembic §32 |
| analyze a CSV/Parquet | DuckDB §27, §29 | one-liner §29 |

---

*Part of the [Python Study](../README.md) resources. Pairs with [python_cheatsheet.md](python_cheatsheet.md) (Python language) and the backend study guide in `gaps_i_need_to_cover/` (SQL → APIs → REST-to-SQL → auth → streaming).*

---

*Part of the [Python Study](../README.md) resources. Pairs with [python_cheatsheet.md](python_cheatsheet.md) (Python language) and the backend study guide in `gaps_i_need_to_cover/` (SQL → APIs → REST-to-SQL → auth → streaming).*






