# DATABASE Exercise 08: SQLAlchemy — SQL Toolkit & ORM
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: if sqlalchemy is not installed, this prints the install
# line and exits cleanly. If it IS installed, everything below runs on
# SQLite (in-memory) -- no server needed.

import sys


def sqlalchemy_available():
    try:
        import sqlalchemy  # noqa: F401
        return True
    except ImportError:
        return False


if not sqlalchemy_available():
    print("sqlalchemy is not installed.")
    print('  pip install "sqlalchemy>=2.0"')
    print("Then run this script again. (lecture.md Part 1)")
    sys.exit(0)

from sqlalchemy import ForeignKey, String, create_engine, select          # noqa: E402
from sqlalchemy.orm import (DeclarativeBase, Mapped, mapped_column,       # noqa: E402
                            Session, relationship, selectinload)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    posts: Mapped[list["Post"]] = relationship(back_populates="author")


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(200))
    views: Mapped[int] = mapped_column(default=0)
    author: Mapped["User"] = relationship(back_populates="posts")


# TODO: Exercise 1  [lecture Part 1]
# Create an in-memory engine and run SELECT 1 through it.
# Print the result with .scalar().
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 3]
# The Session flow: create ana (add -> flush -> print ana.id -> commit).
# The id must print BEFORE the commit -- that's flush() delivering it.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3]
# Self-tracking update: fetch ana, set ana.email = "new@x.com",
# commit -- then verify with a FRESH session that the email changed.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 4]
# Query both spellings: posts with views > 100 ordered by views DESC,
# once with select()/scalars() and once with session.query().filter().
# Print the titles from each.
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 4]
# The N+1: fetch all users and len(u.posts) for each -- first WITHOUT
# selectinload (lazy), then WITH. Print the post count both ways
# (the count is the same; the query count is the lesson).
#
# YOUR CODE:


if __name__ == "__main__":
    engine = create_engine("sqlite://")          # in-memory SQLite
    Base.metadata.create_all(engine)

    # seed: ana 2 posts, bodhi 1, cyrus 1, dee 0
    with Session(engine) as s:
        ana, bodhi = User(username="ana", email="a@x.com"), User(username="bodhi", email="b@x.com")
        cyrus, dee = User(username="cyrus", email="c@x.com"), User(username="dee", email="d@x.com")
        s.add_all([ana, bodhi, cyrus, dee])
        s.flush()
        s.add_all([Post(title="Learning SQL", views=500, author=ana),
                   Post(title="Python tips", views=1200, author=ana),
                   Post(title="Hello world", views=10, author=bodhi),
                   Post(title="Window functions", views=800, author=cyrus)])
        s.commit()

    # --- Exercise 1 checks [Part 1] ---
    with engine.connect() as conn:
        print("SELECT 1 ->", conn.execute(select(1)).scalar())   # expect: 1

    # --- Exercise 2 checks [Part 3] ---
    with Session(engine) as session:
        eve = User(username="eve", email="e@x.com")
        session.add(eve)
        session.flush()
        print("flush -> id:", eve.id)                # expect: 5 (before commit!)
        session.commit()

    # --- Exercise 3 checks [Part 3] ---
    with Session(engine) as session:
        eve = session.scalars(select(User).where(User.username == "eve")).one()
        eve.email = "new@x.com"
        session.commit()
    with Session(engine) as session:                 # fresh session: is it really saved?
        eve = session.scalars(select(User).where(User.username == "eve")).one()
        print("eve email after update ->", eve.email)   # expect: new@x.com

    # --- Exercise 5 checks [Part 4] ---
    with Session(engine) as session:
        users = session.scalars(select(User).options(selectinload(User.posts))).all()
        print("post counts (eager) ->", [(u.username, len(u.posts)) for u in users])
        # expect: [('ana', 2), ('bodhi', 1), ('cyrus', 1), ('dee', 0), ('eve', 0)]
    engine.dispose()
