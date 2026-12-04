# Backend Skills Checklist and Assessments

**For:** Raph'el Ogah | **Companion to:** Backend Gap-Closing Study Guide (Parts 1 to 3) | **Goal:** get a backend job and pass interviews

Every topic from the study guide is here, in the same order you should learn it. Each topic has three parts: a **checklist** of what you can do, an **assessment** of questions you answer out loud with no notes, and a **pass test**, a small build that proves it.

## How to use this

1. Work through a topic in the study guide.
2. Tick the checklist items you can actually do, not ones you've only read about.
3. Answer the assessment questions out loud or in writing, without looking anything up.
4. Do the pass test.
5. Send me your answers in chat and I'll grade them and point out what's missing.

**Rating scale (write one next to each topic):**

| Level | Meaning |
| --- | --- |
| 0 | Not started |
| 1 | I've watched or read it |
| 2 | I can explain it without notes |
| 3 | I built something that works |
| 4 | Interview-ready: I can explain it, build it, and say what goes wrong |

A topic is **done** at level 3. Reach level 4 on the ones interviewers love most: SQL joins, indexing, transactions, auth, and REST design.

---

# Stage 0: Foundations

### 0.1 Virtual environments and dependencies

**Checklist**

- ☐ I can create and activate a venv
- ☐ I can install packages and save them with `pip freeze > requirements.txt`
- ☐ My `.gitignore` excludes `.venv`

**Assessment**

1. Why use a venv instead of installing packages globally?
2. What does `requirements.txt` let someone else do?

**Pass test:** delete your venv, rebuild it from `requirements.txt`, and run the project.

### 0.2 HTTP basics

**Checklist**

- ☐ I know GET, POST, PUT, PATCH, DELETE and what each is for
- ☐ I know 200, 201, 400, 401, 403, 404, and 500
- ☐ I can read request and response headers and cookies in the browser's network tab
- ☐ I know what CORS is

**Assessment**

1. What is the difference between 401 and 403?
2. What problem does CORS solve, and what actually enforces it?
3. When would you use PATCH instead of PUT?

**Pass test:** pick any website, open the network tab, and explain every part of one request and its response.

### 0.3 curl and the /docs page

**Checklist**

- ☐ I can send a GET and a JSON POST with curl
- ☐ I can send an Authorization header with curl
- ☐ I can test every endpoint from FastAPI's `/docs` page

**Assessment**

1. Write a curl command that POSTs JSON with a bearer token.
2. Where does FastAPI serve its interactive docs by default?

**Pass test:** test every endpoint of your API using both curl and `/docs`.

---

# Stage 1: Databases

### 1.1 SQL core

**Checklist**

- ☐ SELECT with WHERE, ORDER BY, LIMIT
- ☐ INSERT, UPDATE, DELETE
- ☐ INNER JOIN and LEFT JOIN
- ☐ GROUP BY and HAVING
- ☐ Parameterized queries in Python

**Assessment**

1. What is the difference between WHERE and HAVING?
2. What is the difference between INNER and LEFT JOIN? Give an example where the results differ.
3. Why use parameterized queries?
4. What happens if you run UPDATE with no WHERE?

**Pass test:** with `users` and `posts` tables, write one query listing every user with their post count, including users with zero posts.

### 1.2 Database design

**Checklist**

- ☐ I can name the primary key and foreign key in a schema
- ☐ I can model one-to-many and many-to-many (with a junction table)
- ☐ I know NOT NULL, UNIQUE, and CHECK constraints
- ☐ I can explain normalization up to third normal form in simple terms

**Assessment**

1. What does a foreign key enforce?
2. How would you model users liking posts?
3. What problem does normalization prevent?

**Pass test:** on paper, design a 4-table blog schema (users, posts, comments, likes) with all keys marked.

### 1.3 Indexing and query performance

**Checklist**

- ☐ I can run EXPLAIN and read the result
- ☐ I can create an index
- ☐ I know why column order matters in a multi-column index
- ☐ I know the costs of an index

**Assessment**

1. What does an index do, and why does it speed up reads?
2. Why can an index slow down writes?
3. When would you NOT add an index?

**Pass test:** create a table with 100,000 rows, time a query, add an index, and time it again.

### 1.4 Transactions and locking

**Checklist**

- ☐ I can name the four parts of ACID
- ☐ I can use BEGIN, COMMIT, and ROLLBACK
- ☐ I know what isolation levels are for
- ☐ I know what a deadlock is

**Assessment**

1. What does each letter of ACID mean?
2. A transfer debits account A, then the server crashes before crediting B. What should happen, and why?
3. What is a dirty read?

**Pass test:** write a transfer function that rolls back if the second step fails, and prove it with a test.

### 1.5 Postgres specifics

**Checklist**

- ☐ I can run Postgres (Neon or Docker)
- ☐ I can connect to it from Python
- ☐ I know at least three differences from SQLite

**Assessment**

1. Name two differences between SQLite and Postgres.
2. Why do servers use connection pooling?

**Pass test:** move your SQLite project to Postgres by changing only the connection string and rerunning migrations.

### 1.6 ORMs and migrations

**Checklist**

- ☐ I can define SQLAlchemy models with relationships
- ☐ I open one session per request and close it
- ☐ I can create and run an Alembic migration, and roll it back

**Assessment**

1. What is the difference between an ORM model and a Pydantic schema?
2. Why use migrations instead of editing tables by hand?
3. What is the N+1 query problem?

**Pass test:** add a column through an Alembic migration, then roll it back.

### 1.7 NoSQL (MongoDB)

**Checklist**

- ☐ I can name the four main NoSQL families and an example of each
- ☐ I can do CRUD in MongoDB from Python
- ☐ I know embedding versus referencing

**Assessment**

1. When would you pick MongoDB over Postgres, and when the reverse?
2. What is the cost of duplicating data across documents?
3. What kind of database is Redis?

**Pass test:** model the same posts data in MongoDB and in Postgres, then write one paragraph comparing them.

---

# Stage 2: APIs

### 2.1 FastAPI fundamentals

**Checklist**

- ☐ Routes with path and query parameters
- ☐ Pydantic models for request and response bodies
- ☐ Correct status codes returned
- ☐ Dependencies with `Depends`

**Assessment**

1. What happens when a request body fails Pydantic validation, and what status comes back?
2. Why define a response model?

**Pass test:** a CRUD API for items, in memory, with proper status codes.

### 2.2 REST conventions

**Checklist**

- ☐ Plural nouns for resources, no verbs in URLs
- ☐ Pagination on list endpoints
- ☐ Versioning, such as `/v1`
- ☐ One consistent error shape

**Assessment**

1. What is the difference between offset and cursor pagination?
2. Which HTTP methods are idempotent, and why does that matter?
3. Why version an API?

**Pass test:** add `limit` and `cursor` to a list endpoint, put the API under `/v1`, and make every error use the same shape.

### 2.3 OpenAPI and Swagger

**Checklist**

- ☐ I can find `/docs` and `/openapi.json`
- ☐ Endpoints have descriptions and examples

**Assessment**

1. What is OpenAPI used for besides showing docs?

**Pass test:** someone who has never seen your code can use your API from `/docs` alone.

### 2.4 REST API to SQL

**Checklist**

- ☐ I can separate route, schema, model, and session
- ☐ No SQL strings are built by hand in routes
- ☐ I return response schemas, not raw ORM objects
- ☐ I have a one-to-many endpoint, such as `GET /users/{id}/posts`

**Assessment**

1. Why return a schema instead of the ORM object?
2. Where do you open and close the session, and what goes wrong if you forget to close it?
3. What does each layer (route, schema, model, session) do?

**Pass test:** a full CRUD API backed by a database with a users-to-posts relationship.

### 2.5 Testing with pytest

**Checklist**

- ☐ I can write and run a test
- ☐ I use fixtures
- ☐ Each test gets a clean test database
- ☐ I can test a protected endpoint

**Assessment**

1. What is the difference between a unit test and an integration test?
2. Why use a separate test database?
3. What is a fixture?

**Pass test:** tests for create-user and login that run with one command.

---

# Stage 3: Auth and security

### 3.1 Authentication and authorization

**Checklist**

- ☐ Passwords hashed before storing
- ☐ Register and login endpoints
- ☐ Login returns a JWT with an expiry
- ☐ A protected route reads the current user
- ☐ Ownership check on edit and delete

**Assessment**

1. What is the difference between authentication and authorization?
2. What are the three parts of a JWT? Is it encrypted?
3. Why hash passwords instead of encrypting them?
4. Why give tokens an expiry?

**Pass test:** a user can delete only their own posts, proven by a test.

### 3.2 Web security basics

**Checklist**

- ☐ I can spot SQL injection in code
- ☐ Login is rate limited
- ☐ CORS is configured on purpose
- ☐ I can describe broken object-level authorization

**Assessment**

1. How do parameterized queries stop SQL injection?
2. Give an example of broken object-level authorization.
3. Why is allowing every origin risky when cookies or credentials are involved?

**Pass test:** rate limit your login endpoint, and write a test showing user A cannot read user B's data.

### 3.3 Social login (OAuth2)

**Checklist**

- ☐ I can describe the redirect and callback flow
- ☐ First login creates a user in my database
- ☐ The client secret is in an environment variable

**Assessment**

1. Walk through the authorization code flow in four steps.
2. What is the `state` parameter for?
3. Why must the client secret stay on the server?

**Pass test:** a working "Login with Google" route.

### 3.4 Email verification and password reset

**Checklist**

- ☐ Tokens are short-lived and single-use
- ☐ Users have an `is_verified` flag
- ☐ The reset endpoint never reveals whether an email exists
- ☐ Email sends happen in the background

**Assessment**

1. Why must reset tokens be single-use?
2. Why not tell the caller whether an email exists?
3. Where should the token live, and for how long?

**Pass test:** working `POST /password-reset/request` and `POST /password-reset/confirm`.

### 3.5 Secrets and config

**Checklist**

- ☐ Secrets come from environment variables
- ☐ `.env` is in `.gitignore`
- ☐ A `.env.example` with fake values is committed
- ☐ I know how to rotate a leaked secret

**Assessment**

1. You committed a secret and then deleted the file. Is it safe? Why or why not?
2. What belongs in `.env.example`?

**Pass test:** search your repo and its history for secrets and find none.

### 3.6 Logging

**Checklist**

- ☐ I use `logging`, not `print`
- ☐ I use `getLogger(__name__)`
- ☐ Requests are logged with method, path, and status
- ☐ No passwords or tokens in logs

**Assessment**

1. List the log levels in order.
2. Why prefer logging to print in a server?

**Pass test:** every request and every error is logged, with nothing sensitive in the output.

---

# Stage 4: Streaming, async, and background work

### 4.1 async and await

**Checklist**

- ☐ I can write and run a coroutine
- ☐ I can use `asyncio.gather`
- ☐ I know when to use `async def` in FastAPI

**Assessment**

1. What does `await` do?
2. What happens if you call a blocking function like `time.sleep` inside an `async def` endpoint?
3. What is the difference between concurrency and parallelism?

**Pass test:** fetch three URLs concurrently and compare the time to fetching them one by one.

### 4.2 Server-Sent Events

**Checklist**

- ☐ An endpoint streams events
- ☐ A browser `EventSource` page receives them
- ☐ I know when SSE fits

**Assessment**

1. Which direction does SSE send data?
2. What does the browser do automatically if the connection drops?

**Pass test:** stream a counter, one event per second, to a small web page.

### 4.3 WebSockets

**Checklist**

- ☐ I can accept, receive, and send
- ☐ I can broadcast to several clients
- ☐ I handle disconnects

**Assessment**

1. How does a WebSocket connection start?
2. When would you choose WebSockets over SSE?

**Pass test:** a chat endpoint where two browser tabs message each other.

### 4.4 Kafka

**Checklist**

- ☐ I can define topic, partition, offset, producer, consumer, and consumer group
- ☐ I ran Kafka with Docker Compose
- ☐ I wrote a producer and a consumer

**Assessment**

1. Where is ordering guaranteed in Kafka?
2. What does a consumer group do?
3. How is Kafka different from a simple task queue?

**Pass test:** a producer that publishes "post created" events and a consumer that prints them.

### 4.5 Redis and caching

**Checklist**

- ☐ I can run Redis
- ☐ I can GET and SET with a TTL
- ☐ I can describe cache-aside

**Assessment**

1. Describe the cache-aside pattern step by step.
2. What is a TTL?
3. What is the main risk of caching?

**Pass test:** cache one slow endpoint's response for 60 seconds.

### 4.6 Background jobs (Celery)

**Checklist**

- ☐ I know FastAPI BackgroundTasks versus Celery
- ☐ I know what a broker and a worker are

**Assessment**

1. When is Celery a better choice than BackgroundTasks?
2. What do the broker and the worker each do?

**Pass test:** an endpoint returns immediately and a background job sends a fake email.

---

# Stage 5: Shipping

### 5.1 Docker and Docker Compose

**Checklist**

- ☐ I know the difference between an image and a container
- ☐ I wrote a Dockerfile for my API
- ☐ I ran a multi-service app with Compose
- ☐ I use a volume for database data

**Assessment**

1. What is the difference between an image and a container?
2. Why does a database container need a volume?
3. What does port mapping do?

**Pass test:** a `docker-compose.yml` that runs your API and Postgres together.

### 5.2 Deployment and CI/CD

**Checklist**

- ☐ My project runs from a clean clone using the README alone
- ☐ I deployed it to a server
- ☐ It's served over HTTPS
- ☐ A GitHub Actions workflow runs pytest on every push

**Assessment**

1. What does a reverse proxy like NGINX do?
2. What does CI do for you?
3. Why use HTTPS?

**Pass test:** a push to GitHub runs your tests automatically, and your API is live.

---

# Stage 6: Interview readiness

### 6.1 SQL interview problems

Solve each on paper without help:

- ☐ Second highest salary
- ☐ Posts per user, including users with none
- ☐ Duplicate emails
- ☐ Top 3 items per category
- ☐ WHERE versus HAVING, with an example
- ☐ INNER, LEFT, and FULL joins, with an example each

### 6.2 Core questions out loud

Answer each in under a minute:

- ☐ What is an index, and when would you not add one?
- ☐ What is a transaction, and what is ACID?
- ☐ SQL or NoSQL for a given app, and why?
- ☐ Authentication versus authorization
- ☐ What is a JWT, and what shouldn't go in one?
- ☐ Which status code for missing, invalid, and forbidden?
- ☐ What is SQL injection, and how do you prevent it?
- ☐ SSE versus WebSockets versus Kafka

### 6.3 Design exercises

Sketch tables, endpoints, auth rules, indexes, and caching in 20 to 30 minutes each, with no code:

- ☐ URL shortener
- ☐ Blog with users, posts, comments, and likes
- ☐ Chat app with live messages
- ☐ To-do app with shared lists

### 6.4 Portfolio proof

- ☐ README explains how to run it from a clean clone
- ☐ Tests run with one command
- ☐ Passwords hashed, secrets in env vars, no SQL built from strings
- ☐ Migrations instead of hand-edited tables
- ☐ README explains why I chose my database

---

## Final scorecard

When you reach the end, count your levels:

| Result | What it means |
| --- | --- |
| Level 3 or higher on every topic in Stages 0 to 3 | Ready to apply for junior backend roles |
| Level 3 on Stage 4 and 5 as well | Strong candidate |
| Level 4 on 1.1, 1.3, 1.4, 2.2, and 3.1 | Ready for the harder interview rounds |

*Send me your answers to any assessment and I'll grade them. Ask for an answer key if you get stuck.*
