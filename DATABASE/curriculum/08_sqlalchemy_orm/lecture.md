# DATABASE 08: SQLAlchemy — SQL Toolkit & ORM

**Prerequisite:** lessons 02–05 (SQL); lesson 07 (servers & DSNs) helps but isn't required — SQLAlchemy runs on SQLite too.
**By the end you will be able to:** connect through SQLAlchemy's `Engine`, declare ORM models that generate your schema, use the `Session` unit of work, and query with Python expressions — plus know the two levels SQLAlchemy gives you (Core vs ORM) and when each is the right tool.

> **This is a setup lesson** for the driver part (`pip install sqlalchemy`) — but the engine underneath can be SQLite, so **every code block in this lesson runs on your machine right now** (after the install) with zero server. The ORM parts are marked where behavior differs on PostgreSQL.

---

## Part 0 — The Problem SQLAlchemy Exists To Solve

After lessons 02–06 you can write SQL from Python by hand. So why does the Python world's biggest projects (Flask, FastAPI, Django's sibling stack) reach for SQLAlchemy instead? Two reasons, and one honest cost:

1. **The DSN/parameter/dialect puzzle multiplies.** `?` with sqlite3, `%s` with psycopg, `$1` with asyncpg; `"INSERT ... RETURNING"` everywhere-but-MySQL; boolean handling per engine. SQLAlchemy puts one vocabulary over every engine.
2. **Hand-built repositories repeat themselves.** Every table needs insert/read/update/delete boilerplate; every relationship needs the join written by hand. The ORM generates that layer from *class definitions* — your tables become Python classes, your rows become objects.

The cost, stated honestly: the ORM hides SQL, and hidden SQL is how N+1 queries (one query per row of a list — `RESOURCES/sql_cheatsheet.md` §31/§53 shows the detector) sneak into production. The professional posture: **learn SQL first (you did), then use the ORM — and keep `EXPLAIN`/raw SQL in your toolkit for when the generated query is wrong.**

---

## Part 1 — Install and Connect: The Engine

```bash
pip install "sqlalchemy>=2.0"
```

```python
from sqlalchemy import create_engine, text

# the SAME vocabulary for every engine — only the URL changes:
engine = create_engine("sqlite:///blog.db")          # SQLite: a file
# engine = create_engine("sqlite://")                # SQLite: in-memory
# engine = create_engine("postgresql+psycopg://app_user:pw@localhost:5432/shop")   # PG, lesson 07
# engine = create_engine("mysql+pymysql://user:pw@localhost/shop")                 # MySQL

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print(result.scalar())            # 1
```

The **Engine** is SQLAlchemy's connection pool wrapped in one object — create it **once per process**, at startup, and share it. (Lesson 06's connection costs apply here: the pool holds connections open so requests don't pay for a new one each time.) Raw SQL goes through `text()` — that's the **Core** level. The URL scheme names the engine + driver: `sqlite:///`, `postgresql+psycopg://`, `mysql+pymysql://` — one vocabulary, lesson 07's DSN anatomy, `CREATE USER` still server-side.

---

## Part 2 — ORM Models: Tables as Classes

```python
from datetime import datetime
from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)          # auto-increment by default
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    posts: Mapped[list["Post"]] = relationship(back_populates="author")


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))   # lesson 04's FK
    title: Mapped[str] = mapped_column(String(200))
    views: Mapped[int] = mapped_column(default=0)

    author: Mapped["User"] = relationship(back_populates="posts")
```

Read `class User(Base)` as lesson 04's `CREATE TABLE users (...)`, translated: **`Mapped[int]` is a column with a type, `primary_key=True` is the PK, `unique=True` is the UNIQUE constraint, `default=` is DEFAULT, and `ForeignKey("users.id")` is the foreign key seam — the same constraint lesson 04 declared in SQL, now in Python.** The `Mapped[]` annotations are SQLAlchemy 2.0's typed style — they do double duty as type hints your editor understands.

Then the schema materializes from the classes — the DDL is generated for you, per dialect:

```python
engine = create_engine("sqlite:///blog.db")
Base.metadata.create_all(engine)          # runs CREATE TABLE IF NOT EXISTS for every model
```

**Lesson 04's constraints all map:** `unique=True` → UNIQUE, `nullable=False` (the `Mapped[str]` default) → NOT NULL, `default=` → DEFAULT, `CheckConstraint("plan IN ('free', 'pro')")` → CHECK, `ForeignKey("users.id", ondelete="CASCADE")` → FK with cascade. What the ORM adds on top: **`relationship()` makes the seam navigable in Python** — `user.posts` and `post.author` are attribute reads that issue the join for you.

---

## Part 3 — The Session: The Unit of Work

```python
from sqlalchemy.orm import Session

engine = create_engine("sqlite:///blog.db")
Base.metadata.create_all(engine)

with Session(engine) as session:
    ana = User(username="ana", email="ana@x.com")
    session.add(ana)                       # stage it — nothing has hit the DB yet
    session.flush()                        # issue the INSERT, get the id
    print(ana.id)                          # 1 — the PK is backfilled onto the object

    session.add(Post(title="Learning SQL", author=ana))     # FK filled from the object
    session.commit()                       # the unit of work lands — lesson 06's transaction
```

The **Session** is lesson 06's transaction wearing Python clothes: everything you `add()` in the block is one unit of work — committed together by `session.commit()`, rolled back together by an exception (or `session.rollback()`). The `flush()` step is worth naming: it issues the INSERT *early* so `ana.id` is real before you use it — `commit()` would also flush, but only at the end of the block.

The update shape is the ORM's quiet trick — **objects track themselves**:

```python
with Session(engine) as session:
    ana = session.query(User).filter_by(username="ana").one()
    ana.email = "new@x.com"                # just... set the attribute
    session.commit()                       # the UPDATE is generated and sent
```

No UPDATE statement written by hand; the session noticed the attribute changed (it keeps a snapshot) and generated the UPDATE at commit. Deletes are `session.delete(obj)` + commit — with `cascade="all, delete"` on the relationship giving lesson 04's ON DELETE CASCADE.

---

## Part 4 — Querying: The Two Spellings

SQLAlchemy 2.0 has two query styles, and you should read both in the wild:

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

with Session(engine) as session:
    # 2.0 style — a select() expression, composable:
    stmt = select(Post).where(Post.views > 100).order_by(Post.views.desc()).limit(3)
    posts = session.scalars(stmt).all()

    # the legacy style — still everywhere:
    posts = session.query(Post).filter(Post.views > 100).order_by(Post.views.desc()).limit(3).all()
```

Both generate the same SQL. The 2.0 `select()` style is the one to learn — it composes (build the statement, pass it around, execute it) and matches the type-annotated models. The joins from lesson 05 become relationships:

```python
    # user + their posts — the join is IN the relationship:
    ana = session.scalars(select(User).where(User.username == "ana")).one()
    for post in ana.posts:                  # a lazy load: one extra query per access
        print(post.title)

    # the eager version — ONE query with a join:
    from sqlalchemy.orm import selectinload
    users = session.scalars(select(User).options(selectinload(User.posts))).all()
    for u in users:
        print(u.username, [p.title for p in u.posts])
```

The `ana.posts` loop is the **N+1 query** in its natural habitat: one query for the users, then one query *per user* for their posts — 101 queries for 100 users. `selectinload` (or `joinedload`) is the fix — one or two queries total. This is the ORM's real cost: the SQL is hidden, so the N+1 is hidden, so you need to *know* it exists (detector in `RESOURCES/sql_cheatsheet.md` §31/§53).

---

## Part 5 — Migrations: When the Schema Must Change

Lesson 04's `ALTER TABLE` by hand is fine for a file db. Real apps change schemas **under live data**, in ordered, reversible steps — that's a **migration tool**, and Alembic is SQLAlchemy's:

```bash
pip install alembic
alembic init migrations                    # one-time scaffold
alembic revision --autogenerate -m "add posts table"   # diff models vs DB -> migration file
alembic upgrade head                       # apply pending migrations
alembic downgrade -1                       # undo the last one
```

The workflow: change your models → autogenerate a migration (Alembic diffs the metadata against the database) → **read the generated file** (autogenerate misses renames and type changes) → upgrade. Each migration is numbered and ordered, so every database — yours, your teammate's, production's — reaches the same shape by the same steps. This replaces "delete the file and start over", which is the SQLite-file-shaped habit you must unlearn the moment real users have data.

---

## Part 6 — Predict, Then Run

1. ```python
   from sqlalchemy import create_engine, text
   engine = create_engine("sqlite://")
   with engine.connect() as conn:
       print(conn.execute(text("SELECT 1 + 1")).scalar())
   ```
   *(What does `.scalar()` return for this query?)*

2. ```python
   # with the User/Post models from Part 2 mapped onto a fresh in-memory db:
   with Session(engine) as session:
       ana = User(username="ana", email="a@x.com")
       session.add(ana)
       print(ana.id)                        # before flush/commit
   ```
   *(What is `ana.id` before the INSERT is issued?)*

3. ```python
   # same setup, after commit():
   with Session(engine) as session:
       ana = User(username="ana", email="a@x.com")
       session.add(ana)
       session.commit()
       print(ana.id)
   ```
   *(Now what — and which lesson-03 concept is `ana.id` backfilled from?)*

4. ```python
   # users ana, bodhi, cyrus, dee with 3, 1, 1, 0 posts:
   stmt = select(User).options(selectinload(User.posts))
   users = session.scalars(stmt).all()
   total = sum(len(u.posts) for u in users)
   print(total, len(users))
   ```
   *(How many post-objects total, how many users — and how many queries did this cost vs the lazy version?)*

<details>
<summary>Answers (run them after `pip install sqlalchemy`)</summary>

1. `2` — `.scalar()` returns the first column of the first row (or `None` for no rows). For single-value queries it replaces lesson 02's `fetchone()[0]`.
2. `None`. `session.add()` only *stages* — the INSERT hasn't been issued, so there's no PK yet. This is why `flush()` exists (Part 3): issue the INSERT early, get the id now.
3. `1`. `commit()` flushed the INSERT and the engine assigned the PK — lesson 03's `lastrowid`, delivered onto your object automatically.
4. `5, 4` — five post-objects across four users. `selectinload` fetched them in **two** queries (one for users, one for all posts); the lazy version of the same loop is **five** queries — one per user. That difference, at 100 users, is the N+1 (Part 4).

</details>

---

## Part 7 — Cheat Sheet Summary

```python
from sqlalchemy import create_engine, select, String, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

engine = create_engine("sqlite:///blog.db")     # once per process; URL names engine+driver

class Base(DeclarativeBase): pass
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    posts: Mapped[list["Post"]] = relationship(back_populates="author", cascade="all, delete")

Base.metadata.create_all(engine)                 # DDL from the models

with Session(engine) as session:                 # the unit of work (lesson 06's txn)
    ana = User(email="a@x.com")
    session.add(ana); session.flush()            # INSERT now, id backfilled
    ana.email = "new@x.com"                      # tracked -> UPDATE at commit
    session.commit()

stmt = select(Post).where(Post.views > 100).order_by(Post.views.desc())
posts = session.scalars(stmt).all()              # 2.0 query style
users = session.scalars(select(User).options(selectinload(User.posts))).all()
# selectinload: kill the N+1 — one extra query, not one per row
```

| Idea | One-line version |
|---|---|
| **Engine** | the pooled connection — create once, share everywhere |
| **Core vs ORM** | raw SQL through `text()` vs tables-as-classes |
| `Mapped[]` / `mapped_column` | columns as typed class attributes |
| **Session** | the unit of work — add/flush/commit; rollback on error |
| Self-tracking objects | attribute change → generated UPDATE at commit |
| `select()` / `scalars()` | the 2.0 query style — composable statements |
| **N+1** | lazy `user.posts` per row; `selectinload` fixes it |
| Alembic | ordered, reversible schema changes under live data |

---

## Self-Check

- [ ] Core vs ORM — what does each level give you, and when do you reach past the ORM?
- [ ] What is the Session's unit of work, and what do `flush()` and `commit()` each do?
- [ ] How does the ORM generate an UPDATE without you writing one?
- [ ] What is the N+1 query problem, and which option fixes it?
- [ ] What does Alembic replace, and why must you read its autogenerated files?
- [ ] `with Session(engine)` — which lesson-06 concept is this?

---

## 📚 Resources

- **Docs:** [SQLAlchemy 2.0 — ORM Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/) — the official source for Parts 2–4
- **Docs:** [Alembic — tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html) — Part 5
- **Real Python:** [ORM with SQLAlchemy](https://realpython.com/python-sqlite-sqlalchemy/)
- **YouTube:** [Pretty Printed — SQLAlchemy tutorials](https://www.youtube.com/@PrettyPrintedTutorials) — the ORM series, in order

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder — it checks for the package, installs nothing, and prints the setup line when SQLAlchemy is missing:

1. Install, then run the Part 1 engine check against an in-memory SQLite.
2. Declare the User/Post models (with the real `ForeignKey`) and `create_all` (Part 2).
3. The Session flow: add → flush → read the id → commit (Part 3).
4. Update by attribute; delete with cascade (Part 3).
5. Query both spellings, then count queries in the N+1 vs `selectinload` versions (Part 4).
