# Backend Gap-Closing Study Guide

**For:** Raph'el Ogah | **Strength:** Python | **Goal:** SQL, databases, APIs, REST-to-SQL, auth, and data streaming

A note on the links: every link below came up in a live search today and points to a real page. I haven't watched every minute, so "proven" here means widely used, well-reviewed, and from established teachers (freeCodeCamp, Harvard CS50, TechWorld with Nana, and the official FastAPI docs). If one doesn't click with you, swap it for another in the same section.

## How to use this guide

Each section follows the same loop:

1. **Check first.** A quick self-check of what you already have working, so you don't redo anything.
2. **Learn.** One video plus one reading.
3. **Build.** A small exercise that proves you got it.

Do them in order: SQL, then APIs, then REST-to-SQL, then auth, then streaming. Each one builds on the last.

---

## 1. SQL and databases

**Check first**

- Can you run `python -c "import sqlite3; print(sqlite3.sqlite_version)"` without error? If yes, you already have a database engine, no install needed.
- Have you ever written a `JOIN` or a `GROUP BY`? If not, start at the top of the video list.

**Watch**

- SQL Tutorial, Full Database Course for Beginners (Mike Dane, about 4 hours, MySQL): https://www.freecodecamp.org/news/sql-and-databases-full-course/
- Harvard CS50's Introduction to Databases with SQL (about 11 hours, starts with SQLite, ends with PostgreSQL and MySQL): https://youtu.be/WXk7yDqsKxs
- PostgreSQL Course for Beginners (about 3 hours): https://youtu.be/SpfIwlAYaKk

**Read**

- A Beginner's Guide to SQL (uses SQLite, which suits you as a Python dev): https://www.freecodecamp.org/news/a-beginners-guide-to-sql/
- Learn Relational Database Design (keys, normalization, indexes, about 6 hours of video): https://www.freecodecamp.org/news/learn-relational-database-design/

**Build**

- In `sqlite3`, create `users` and `posts` tables (posts has a foreign key to users). Insert some rows, then write a query that lists each user with their post count.
- Always use parameterized queries, never string formatting:

```python
import sqlite3
conn = sqlite3.connect("app.db")
cur = conn.cursor()
cur.execute("SELECT * FROM users WHERE email = ?", (email,))
```

**Concepts you must be able to explain when done:** primary key, foreign key, JOIN types, indexes, transactions, normalization.

---

## 2. APIs (the foundations)

**Check first**

- Can you explain the difference between GET, POST, PUT/PATCH, and DELETE?
- Do you know what 200, 201, 400, 401, 403, 404, and 500 mean? If any are fuzzy, note which ones before you start.

**Watch**

- Python API Development, Comprehensive Course (Sanjeev Thiyagarajan, 19 hours, FastAPI): https://www.freecodecamp.org/news/creating-apis-with-python-free-19-hour-course
  - It's long. For this section, do the intro, the CRUD routes, and the Pydantic models chapters first.

**Read**

- The official FastAPI tutorial is the best reference once you've seen the video: https://fastapi.tiangolo.com/tutorial/

**Build**

- A tiny FastAPI app with in-memory `GET /items`, `POST /items`, `GET /items/{id}`, `DELETE /items/{id}`, using Pydantic models for request and response bodies.

---

## 3. REST API to SQL (wiring them together)

This is where the two gaps meet, and where most real backend work lives.

**Check first**

- Does your section 2 app work with a Python list? Good. You're about to swap the list for a real database.
- Does your section 1 schema exist and run? You'll reuse it.

**Watch**

- The same 19-hour course covers this directly: SQLAlchemy models, Pydantic vs ORM models, relationships, joins, and Alembic migrations. Link: https://www.freecodecamp.org/news/creating-apis-with-python-free-19-hour-course

**The pattern to internalize**

| Layer | Job |
| --- | --- |
| Route (FastAPI) | Receive request, validate, return response |
| Schema (Pydantic) | Shape of data going in and out |
| Model (SQLAlchemy) | Shape of the table |
| Session (dependency) | One database connection per request |

Routes should never build SQL strings by hand. They call the session and the model.

**Build**

- Replace the in-memory list with SQLite via SQLAlchemy. Add a `users` to `posts` one-to-many relationship. Add `GET /users/{id}/posts`.
- Stretch: add Alembic and make a migration that adds a column.

**Watch out for:** returning ORM objects directly without a response schema (leaks fields), and forgetting to close sessions.

---

## 4. Authentication and authorization

**Check first**

- Do you have a working `users` table with a place for a password hash? If it stores plaintext, fix that first.
- Can you state the difference between authentication (who are you) and authorization (what may you do)?

**Watch**

- The auth chapters of the same FastAPI course cover: password hashing, user registration, JWT basics, login, token creation, OAuth2 password flow, and protecting routes. Link: https://www.freecodecamp.org/news/creating-apis-with-python-free-19-hour-course

**Read**

- FastAPI official guide, OAuth2 with Password, hashing, and Bearer with JWT: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
- jwt.io lets you paste a token and see its three parts decoded: https://jwt.io

**Build**

- `POST /register` (hash the password, never store it plain), `POST /login` (returns a JWT), and a protected `GET /me` that returns the current user.
- Then add an ownership check: a user can only delete their own posts. That's authorization, and it's the part people forget.

**Rules to keep:**

- Never log or return password hashes.
- Keep the signing secret in an environment variable, not in code.
- Give tokens an expiry.
- A JWT is signed, not encrypted, so don't put secrets inside it.

---

## 5. Data streaming

"Streaming" means two different things in backend work. Learn the first, then the second.

### 5a. Streaming from your API to a client (SSE and WebSockets)

**Check first**

- Is your FastAPI version recent enough? Native SSE support was added in FastAPI 0.135.0. Run `pip show fastapi` and compare.

**Read**

- FastAPI Server-Sent Events tutorial (yield items from a path operation and the client receives them live): https://fastapi.tiangolo.com/tutorial/server-sent-events/
- Reference for `EventSourceResponse` and `ServerSentEvent` (event names, ids, retry, keep-alive comments): https://fastapi.tiangolo.com/reference/sse/

**Build**

- An endpoint that streams a counter or a fake progress bar one event per second, consumed by a small browser `EventSource` page.
- Rule of thumb: SSE for server-to-client updates (feeds, progress, notifications); WebSockets when the client also needs to send messages continuously (chat, games).

### 5b. Event streaming between services (Kafka)

**Check first**

- Do you have Docker and Docker Compose installed? The course below depends on them.

**Watch**

- Apache Kafka Complete Course for Beginners (TechWorld with Nana): theory first, then a hands-on Python and Docker Compose project with a producer, a consumer, and the Kafka CLI. Details and resource links on this page, with the video linked from it: https://dev.to/scale\_youtube/techworld-with-nana-apache-kafka-complete-course-for-beginners-40fl
- Paid option if you want more depth later: Stephane Maarek's Apache Kafka for Beginners on Udemy: https://www.udemy.com/apache-kafka

**Build**

- One producer script that publishes events (for example "post created" from your API), and one consumer script that prints them.

**Concepts to be able to explain:** topic, partition, offset, producer, consumer, consumer group.

---

## 6. Suggested 4-week plan

| Week | Focus | Done when |
| --- | --- | --- |
| 1 | SQL and database design | You can write joins and design a 3-table schema from scratch |
| 2 | FastAPI basics, then REST to SQL | CRUD API backed by SQLite with relationships |
| 3 | Auth | Register, login, protected routes, ownership checks |
| 4 | Streaming | An SSE endpoint working, then a Kafka producer and consumer |

## 7. One project that ties everything together

Build a small **posts API**: users register and log in, create and read posts stored in SQL, only owners can edit or delete, and a live `/stream` endpoint pushes new posts to connected clients as they're created. It touches every gap on this list, and it's small enough to finish.

---

*Come back to the chat after each section and tell me what you built. I'll review your code and point out anything off.*

---

# Part 2: Prerequisites and Deeper Gaps

These are the extra gaps you confirmed. Some belong **before** Part 1 (they make everything else easier), some **alongside**, and some **after**. Same loop as before: check first, learn, build.

## Recommended order

| Stage | Topics | Why here |
| --- | --- | --- |
| Before | Virtual envs, HTTP basics, curl and the /docs page | Everything else depends on these |
| Alongside Part 1 | Indexing, transactions, Postgres specifics | Deepens the SQL you're learning |
| Alongside Parts 2 and 3 | REST conventions, OpenAPI, ORMs and migrations, pytest | Makes your API real |
| After Part 4 | Social login, email flows, web security, logging, secrets | Hardens what you built |
| After Part 5 | async, WebSockets, Redis, Celery, Docker, deployment, MongoDB | Production and scale |

## A. Before you start

### A1. Virtual environments and dependencies

**Check first:** run `python -m venv --help`. If it prints usage, venv is ready. Do you currently install packages globally? If yes, stop and fix that first.

**Read:** Python's official tutorial chapter on venv and pip (creating, activating, `pip freeze > requirements.txt`): https://docs.python.org/3/tutorial/venv.html

**Build:** one venv per project, a `.gitignore` that excludes `.venv`, and a `requirements.txt` you can rebuild the project from.

### A2. HTTP basics (methods, headers, status codes, cookies, CORS)

**Check first:** open your browser's network tab on any site and find a request's method, status code, and response headers. Can you explain each? If not, start here.

**Watch and read:**

- freeCodeCamp HTTP full course (video and text versions, Boot.dev; examples are in JavaScript but the concepts apply to any language): https://www.freecodecamp.org/news/http-full-course
- Flavio Copes free HTTP course, 7 modules, including a lesson on sending a request with curl, and lessons on cookies, sessions, bearer tokens, and CORS: https://flaviocopes.com/courses/http/

**Build:** with curl, send GET and POST requests to any public API and read the status code and headers of each response.

### A3. Testing APIs by hand (curl and the /docs page)

**Check first:** once your FastAPI app runs, open `/docs` in the browser. FastAPI generates that Swagger page automatically, and you can call every endpoint from it with no extra tool.

**Build:** exercise each endpoint from `/docs` and from curl. Postman works the same way if you prefer a desktop tool. I didn't pull a vetted Postman tutorial, so ask me and I'll find one.

## B. Database depth

### B1. ORMs and migrations (SQLAlchemy, Alembic)

**Check first:** do you have a working schema and a working API with it? You need both first.

**Watch:** the 19-hour FastAPI course already covers SQLAlchemy models, relationships, and Alembic migrations: https://www.freecodecamp.org/news/creating-apis-with-python-free-19-hour-course

**Build:** add a column to an existing table using an Alembic migration, then roll it back.

### B2. Indexing and query performance

**Check first:** can you run `EXPLAIN` on a query in SQLite or Postgres and read the output? If not, that's the skill to build.

**Read:** Use The Index, Luke, a free web book on SQL indexing aimed at developers, with PostgreSQL and SQLite sections: https://use-the-index-luke.com/

**Build:** create a table with 100,000 rows, time a query, add an index, and time it again.

### B3. Transactions and locking

**Check first:** can you name the four letters of ACID and say what happens to a half-finished transfer if the server crashes?

**Read:** PostgreSQL's official page on transaction isolation levels: https://www.postgresql.org/docs/current/transaction-iso.html

**Build:** write a money-transfer function that debits one account and credits another inside a single transaction, and make it roll back if the second step fails.

### B4. Postgres specifics (versus SQLite)

**Check first:** is Postgres installed, or can you run it in Docker? (Docker is in section D4.)

**Watch:** PostgreSQL Course for Beginners, freeCodeCamp: https://www.freecodecamp.org/news/posgresql-course-for-beginners/

**Build:** move your SQLite project to Postgres by changing the connection string and rerunning your migrations.

### B5. NoSQL (MongoDB)

**Check first:** can you explain when a document store is a better fit than tables, and when it isn't?

**Watch:**

- MongoDB with Python Crash Course, freeCodeCamp (data modeling, queries, updates, using mongoengine): https://classcentral.com/course/freecodecamp-mongodb-with-python-crash-course-tutorial-for-beginners-105057
- FARM stack course (FastAPI, React, MongoDB, about 1 hour), if you want MongoDB behind a FastAPI app: https://www.freecodecamp.org/news/learn-the-farm-stack-fastapi-reactjs-mongodb/

**Build:** store the same posts data in MongoDB and compare how you modeled it against the SQL version.

## C. API design

### C1. REST conventions (pagination, versioning, error formats)

**Check first:** open your own endpoints. Does every list endpoint have a page limit? Do all errors share one shape?

**Read:**

- Microsoft's Best practices for RESTful web API design (resource naming, status codes, pagination, versioning): https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design
- REST API Best Practices: A Practical Guide, with a standard error format and cursor versus offset pagination: https://dev.to/raisul\_islam\_100/rest-api-best-practices-a-practical-guide-2gin

**Build:** add `limit` and `cursor` to your posts list endpoint, put the API under `/v1`, and return one consistent error shape.

### C2. OpenAPI and Swagger docs

**Check first:** open `/docs` and `/openapi.json` on your running app.

**Build:** add descriptions, examples, and response models to your endpoints so the generated docs are usable by someone who has never seen your code.

### C3. WebSockets

**Check first:** have you finished the SSE exercise in section 5a? WebSockets are the two-way version.

**Read:** How to Use WebSockets: From Python to FastAPI (freeCodeCamp, plain Python server and client first, then FastAPI): https://www.freecodecamp.org/news/how-to-use-websockets-from-python-to-fastapi/

**Build:** a tiny chat endpoint where two browser tabs can message each other.

### C4. Background jobs (Celery and FastAPI background tasks)

**Check first:** do you have Redis running? Celery needs a broker (Redis section is E2).

**Read and watch:**

- Background Tasks with FastAPI Background Tasks and Celery + Redis (part of the FastAPI Beyond CRUD series; starts with the built-in tasks, then moves to Celery and the Flower dashboard): https://dev.to/jod35/background-tasks-with-fastapi-background-tasks-and-celery-redis-fastapi-beyond-crud-part-20-1ilh
- The Definitive Guide to Celery and FastAPI (TestDriven.io; a full course site, so check whether it's free or paid before committing): https://testdriven.io/courses/fastapi-celery

**Build:** an endpoint that returns immediately and sends a fake email in the background.

## D. Python backend skills

### D1. async and await

**Check first:** explain what `await` does without running anything. Then run `asyncio.run()` on a small coroutine and see if your answer matched.

**Watch and read:**

- Python Asynchronous Programming: AsyncIO and Async-Await (Tech With Tim): https://classcentral.com/course/youtube-python-asynchronous-programming-asyncio-async-await-117084
- Async Programming in Python: From Generators to asyncio (Real Python): https://realpython.com/python-async-features/

**Build:** fetch three URLs concurrently with `asyncio.gather` and time it against fetching them one by one.

**Common mistake:** forgetting `await` on a coroutine call.

### D2. Testing with pytest

**Check first:** do you have any tests today? If not, start with one.

**Watch:** the testing chapters of the 19-hour FastAPI course (pytest flags, test database, fixtures, integration tests, voting tests): https://www.freecodecamp.org/news/creating-apis-with-python-free-19-hour-course

**Build:** a test database that is created and destroyed for each test, with tests for create-user and login.

### D3. Logging

**Check first:** do you use `print()` for debugging in your API? Replace those first.

**Read:** Python's official Logging HOWTO (levels, `getLogger(__name__)`, logging to a file, formatting): https://docs.python.org/3/howto/logging.html

**Build:** log every request's method, path, and status code, and log errors at ERROR level, with no passwords or tokens in the output.

### D4. Docker and Docker Compose

**Check first:** run `docker --version` and `docker compose version`.

**Watch:**

- Docker course, about 2 hours, with a hands-on environment in the browser: https://www.freecodecamp.org/news/docker-devops-course/
- Docker and Kubernetes, 4 hours (Amigoscode and TechWorld with Nana): https://www.freecodecamp.org/news/course-on-docker-and-kubernetes/

**Build:** a `docker-compose.yml` that runs your API and a Postgres container together.

## E. Production side

### E1. Web security basics

**Check first:** search your code for any place where a query is built with an f-string or `+`. Each one is a possible SQL injection.

**Read:**

- OWASP's SQL Injection Prevention (the fix is parameterized queries): https://wiki.owasp.org/index.php?oldid=120540&title=Abridged\_SQL\_Injection\_Prevention\_Cheat\_Sheet
- OWASP API Security Top 10 cheat sheet (broken object-level authorization, broken authentication, rate limiting, injection): https://zuplo.com/learning-center/2025/05/07/OWASP-Cheat-Sheet-Guide
- A shorter overview from Twilio: https://twilio.com/blog/owasp-api-security-top-10-overview

**Build:** add rate limiting to your login endpoint, and write a test proving one user can't read or delete another user's data.

### E2. Caching and Redis

**Check first:** can you run a Redis server locally or in Docker? (Docker is D4.)

**Watch and read:**

- Redis Crash Course (Web Dev Simplified, 28 minutes): https://classcentral.com/course/youtube-redis-crash-course-120996
- Redis Course, In-Memory Database Tutorial (freeCodeCamp): https://classcentral.com/classroom/freecodecamp-redis-course-in-memory-database-tutorial-57808
- How In-Memory Caching Works in Redis: https://www.freecodecamp.org/news/how-in-memory-caching-works-in-redis/
- Redis University, Redis for Python Developers (free, self-paced): https://university.redislabs.com/courses/ru102py

**Build:** cache one slow endpoint's response in Redis for 60 seconds.

### E3. Social login (OAuth2 with Google or GitHub)

**Check first:** does your email and password login (section 4) fully work? Add social login on top of it, not instead of it.

**Read:**

- Quick Tutorial: Implementing Google OAuth2 in FastAPI (shows the redirect and callback flow step by step): https://dev.to/ayoub3bidi/quick-tutorial-implementing-google-oauth2-in-fastapi-callback-method-ba4
- OAuth2 Google with FastAPI using the Authlib library: https://sathias.gitlab.io/posts/2021/07/29/oauth2-google-with-fast-api.html

**Build:** a "Login with Google" route that creates a user in your database on first login.

**Remember:** the client secret goes in an environment variable, never in the repo.

### E4. Email verification and password reset

**Check first:** do users in your database have an `is_verified` flag? If not, add one.

**The standard pattern:** generate a short-lived, single-use token, email a link containing it, and verify the token when the link is clicked. This reuses what you learn about JWTs in section 4, plus the background jobs in C4 to send the email without slowing the request. I didn't find a single vetted video that covers this end to end, so tell me if you want me to look for one.

**Build:** `POST /password-reset/request` and `POST /password-reset/confirm`. Never reveal in the response whether an email exists in your system.

### E5. Secrets and config management

**Check first:** search your repo and git history for passwords, API keys, or a JWT secret. Anything found there should be rotated.

**Do:** keep secrets in environment variables or a `.env` file that is in `.gitignore`, and commit a `.env.example` with fake values. The 19-hour course covers environment variables, GitHub Secrets, and production setup.

### E6. Deploying an API (hosting, HTTPS, CI/CD)

**Check first:** does your project run from a clean clone using only the README? If not, fix that before deploying.

**Watch:** the final sections of the 19-hour course cover deploying to Ubuntu, domain names, SSL/HTTPS, NGINX, firewall, and a GitHub Actions CI/CD pipeline that runs your tests: https://www.freecodecamp.org/news/creating-apis-with-python-free-19-hour-course

**Build:** a GitHub Actions workflow that runs pytest on every push, then deploy the same app to a server you control.

---

## Updated 4-week plan

If four weeks is too tight with all of this (it probably is), stretch it to 8:

| Weeks | Focus |
| --- | --- |
| 1 | A1 to A3, Part 1 (SQL), B2 (indexing) |
| 2 | Part 2 (APIs), C1, C2, Part 3 (REST to SQL), B1 (ORMs and migrations), D2 (pytest) |
| 3 | Part 4 (auth), E1 (security), E5 (secrets), D3 (logging) |
| 4 | Part 5a (SSE), C3 (WebSockets), D1 (async) |
| 5 | B3, B4 (transactions and Postgres), D4 (Docker) |
| 6 | E2 (Redis), C4 (Celery), Part 5b (Kafka) |
| 7 | E3, E4 (social login, email flows) |
| 8 | E6 (deploy with CI/CD), B5 (MongoDB, optional) |

*Tell me which one you're starting on, and I'll go through the check-first step with you.*

---

# Part 3: Fundamentals and Interview Prep

Goal: get a backend job or pass interviews. Interviews test whether you can explain and design, not whether you've touched a tool. Everything here is video-first, since that's how you learn best.

## 1. Fundamentals you said you don't know yet

Learn these before anything else in Part 1. You should be able to say each one out loud in your own words.

| Concept | Plain-language answer |
| --- | --- |
| Primary key | The unique ID of a row, like `users.id`. No two rows share one. |
| Foreign key | A column in one table that points at another table's primary key, like `posts.user_id` pointing at `users.id`. The database rejects a post whose user doesn't exist. |
| Index | Like a book's index: the database jumps straight to matching rows instead of scanning the whole table. Reads get faster, writes get slower, and it takes extra storage. |
| Relational vs MongoDB | Tables suit connected data that needs joins and strong transactions. Documents suit self-contained records whose shape varies. Neither is "better". |
| Transaction | A group of steps that all succeed or all fail, such as debiting one account and crediting another. |

**Check first:** can you point at a primary key and a foreign key in a project you vibe coded earlier? Open the schema, or the Neon dashboard, and find them. If you can't, that's the first exercise.

**Watch (in this order):**

1. Start of Harvard CS50's Introduction to Databases with SQL, which begins with SQLite: https://youtu.be/WXk7yDqsKxs
2. SQL Tutorial, Full Database Course for Beginners (Mike Dane): https://www.freecodecamp.org/news/sql-and-databases-full-course/
3. Learn Relational Database Design (keys, normalization, indexes): https://www.freecodecamp.org/news/learn-relational-database-design/

**Build:** take one of your earlier MongoDB or Neon projects and draw its tables (or collections) on paper, marking every primary key and foreign key. Then answer in one paragraph: would you pick Postgres or MongoDB for it now, and why?

## 2. Using what you already have

Neon is hosted Postgres, so you already have a real Postgres database to practice on. Connect to it with `psql` or from Python, and run the exercises from Part 1 there instead of installing anything.

**Check first:** can you open your Neon project and run a `SELECT` against a table by hand, not through generated code?

## 3. SQL interview practice

**Watch:** SQL Tutorial for Beginners (and Technical Interview Questions Solved), freeCodeCamp: https://classcentral.com/classroom/freecodecamp-sql-tutorial-for-beginners-and-technical-interview-questions-solved-182620

**Practice problems you should be able to solve on a whiteboard:**

- Find the second highest salary in a table.
- Count posts per user, including users with zero posts (this needs a LEFT JOIN).
- Find duplicate emails in a users table.
- Return the top 3 items per category.
- Explain the difference between WHERE and HAVING.
- Explain INNER, LEFT, and FULL joins with a small example each.

## 4. Questions to answer out loud

Record yourself or explain to a friend. If you can't explain it simply, rewatch the section. Each question points to the part of this guide that teaches it.

| Question | Where to learn it |
| --- | --- |
| What is an index, and when would you NOT add one? | Section B2 in Part 2: https://use-the-index-luke.com/ |
| What is a transaction, and what is ACID? | Section B3 in Part 2: https://www.postgresql.org/docs/current/transaction-iso.html |
| SQL or NoSQL for this app, and why? | Section B5 in Part 2 and the fundamentals table above |
| What is the difference between authentication and authorization? | Part 1, section 4 |
| What is a JWT, and what shouldn't you put in one? | Part 1, section 4 |
| What status code do you return for a missing resource? For bad input? For no permission? | Part 2, section A2 |
| What is SQL injection, and how do you prevent it? | Part 2, section E1 |
| SSE vs WebSockets vs Kafka: when do you use each? | Part 1, section 5 and Part 2, section C3 |

## 5. Design exercises to practice

Sketch the tables, the endpoints, and the auth rules for each. Aim for 20 to 30 minutes per exercise, with no code.

1. A URL shortener.
2. A blog with users, posts, comments, and likes.
3. A chat app with live messages.
4. A to-do app where users can share lists with others.

For each one, be ready to say: which tables and keys, which indexes, which endpoints, how users log in, and where you'd add caching.

## 6. Portfolio proof

The posts API from the end of Part 1 is your best interview asset. Before you show it to anyone, make sure it has:

- A README that explains how to run it from a clean clone.
- Tests that run with one command.
- Passwords hashed, secrets in environment variables, and no SQL built from strings.
- Migrations, not hand-edited tables.
- One section in the README explaining why you chose your database.

*Next step: start with the fundamentals table, then tell me what you found in your old schema.*
