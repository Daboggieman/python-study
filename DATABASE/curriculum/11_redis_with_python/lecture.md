# DATABASE 11: Redis with Python — `redis-py`

**Prerequisite:** lesson 09 (the key-value model and its limits), lessons 02–06 (the habits to carry over).
**By the end you will have:** Redis installed and running, `redis-py` connected, and the working set: strings with TTL, hashes, lists, sets, sorted sets — plus the two production patterns (cache-aside and rate-limiting) that explain why Redis is in nearly every serious stack.

> **This is a setup lesson.** Install steps are tested commands; Python blocks state what success prints. Runs once Redis is up.

---

## Part 0 — What Redis Is For, Recalled in One Screen

Lesson 09 said it: a key-value store answers **one question** — "what is the value of key X?" — and answers it absurdly fast, because **everything is in memory**. Redis is the production KV store: sub-millisecond lookups, values that can be *structured* (Part 3), values that can **expire** (Part 2), and enough structure to solve the two problems that show up in every app: caching (Part 4) and rate limiting (Part 5).

What it is not: a primary database. There are no tables, no joins, no ad-hoc queries — if you find yourself scanning keys (lesson 09's crack), you wanted SQL. Redis rides *next to* your database, not instead of it.

---

## Part 1 — Install

```bash
sudo apt install redis-server          # Ubuntu/Debian
sudo systemctl status redis-server     # expect: active (running)

docker run --name redis -p 6379:6379 -d redis:7     # or Docker

pip install redis                      # the driver
redis-cli ping                         # expect: PONG — port 6379
```

`redis-cli` is its shell. The `PING`/`PONG` round trip is the canonical "is it alive?" check.

---

## Part 2 — Connect: Strings and the TTL

```python
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)   # bytes -> str

r.set("session:abc", "user:1")                  # SET key value — that's the whole model
print(r.get("session:abc"))                     # 'user:1'
print(r.get("session:missing"))                 # None — lesson 09's absence rule

r.set("session:abc", "user:1", ex=300)          # ex = expiry in SECONDS — the TTL
print(r.ttl("session:abc"))                     # 300 (counting down)
```

Three facts worth fixing:

1. **`decode_responses=True`** — without it, every value comes back as `bytes` (Redis stores bytes; this flag decodes to `str` on the way out). Set it once, always — otherwise every `get` in your program needs `.decode()`.
2. **Absence is `None`, never an error** — lesson 09's rule, unchanged.
3. **The TTL is Redis's killer feature**: a value that *removes itself* after N seconds. Sessions, cache entries, one-time tokens, rate-limit windows — every "delete this later" problem becomes `ex=N`. `TTL key` returns the seconds left (`-2` when the key is gone, `-1` when it never expires).

---

## Part 3 — The Four Structured Types

Strings are the floor. Redis values can be four structured types, each solving a shape of problem:

```python
# HASH — an object's fields: HSET/HGET/HGETALL
r.hset("user:1", mapping={"name": "ana", "plan": "pro"})
print(r.hget("user:1", "plan"))          # 'pro'
print(r.hgetall("user:1"))               # {'name': 'ana', 'plan': 'pro'}

# LIST — an ordered sequence: RPUSH/LRANGE/LLEN (queues live here)
r.rpush("queue:emails", "mail-1", "mail-2")
print(r.lrange("queue:emails", 0, -1))   # ['mail-1', 'mail-2']
print(r.lpop("queue:emails"))            # 'mail-1'  <- take from the front: a queue

# SET — unordered, unique members: SADD/SISMEMBER
r.sadd("post:1:likers", "ana", "bodhi", "ana")     # 'ana' twice — set: added once
print(r.scard("post:1:likers"))          # 2
print(r.sismember("post:1:likers", "ana"))  # True

# SORTED SET — unique members with a score: ZADD/ZRANGE (leaderboards live here)
r.zadd("leaderboard", {"ana": 1200, "bodhi": 300})
print(r.zrange("leaderboard", 0, -1, desc=True))   # ['ana', 'bodhi']  <- by score, desc
```

| Type | Stores | The problem it names |
|---|---|---|
| **String** | one value + TTL | cache entries, sessions, counters |
| **Hash** | field → value per key | objects — without serializing to JSON |
| **List** | ordered values, push/pop at ends | queues, recent-items feeds |
| **Set** | unique members | likes, tags, memberships |
| **Sorted set** | unique members + score | leaderboards, rate-limit windows, rankings |

The habit from lesson 09 transfers: each type answers **its** questions fast and nothing else — a LIST cannot answer "is 'mail-1' in the queue?" quickly (that's what sets are for), and a SET cannot preserve order (that's lists). Pick the type by the question you'll ask.

---

## Part 4 — The Cache-Aside Pattern (Lesson 09's, Now Real)

```python
import json

def get_user_cached(r, db, user_id, ttl=60):
    key = f"user:{user_id}"
    cached = r.get(key)                       # 1. cache first
    if cached is not None:
        return json.loads(cached)             # hit: sub-millisecond, done
    user = db.execute(                        # 2. miss: read the database
        "SELECT id, username, plan FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    if user is None:
        return None
    r.set(key, json.dumps(dict(user)), ex=ttl)  # 3. write back with a TTL
    return dict(user)
```

Read it as lesson 09's five-line pseudocode, production-shaped. Three details make it *correct*, not just fast:

1. **The TTL bounds staleness.** A cached user may be up to `ttl` seconds out of date — that's the deal. 60s is fine for profiles; **never cache money or authorization decisions** ("eventually consistent" — lesson 09's rule).
2. **The key names the shape**: `user:{id}` — keys are your schema (the namespace is discipline, not structure).
3. **A missing user is not cached** (the `return None` branch) — otherwise "absent" answers would be cached and a later-registered user would be invisible for `ttl` seconds. (Caching absence correctly needs a sentinel — an advanced corner, named here so you know it exists.)

---

## Part 5 — The Rate-Limiting Counter

The second production pattern — "no more than N requests per minute" — is a counter with an expiry:

```python
def allow_request(r, client_ip, limit=100, window=60):
    key = f"ratelimit:{client_ip}:{window}"
    n = r.incr(key)                    # atomic +1 — lesson 03's computed UPDATE, KV edition
    if n == 1:
        r.expire(key, window)          # first hit starts the window
    return n <= limit                  # False when over the limit
```

`INCR` is **atomic** — two request handlers incrementing at the same moment cannot lose a count (lesson 03's race, solved by the store). The `expire` on the first hit makes the window self-cleaning — no cron job, no cleanup sweep. Two lines of state, one guarantee: at most `limit` requests per `window` seconds.

**Pub/sub teaser** — Redis also does fire-and-forget messaging (`PUBLISH`/`SUBSCRIBE`), the same job PostgreSQL's `LISTEN/NOTIFY` does (`RESOURCES/sql_cheatsheet.md` §51). Not durable — a listener that's down misses it; the durable version is the outbox (cheatsheet §41). Named here so you recognize the shape.

---

## Part 6 — Predict, Then Run (with Redis running)

1. ```python
   r.set("k", "v", ex=2)
   print(r.ttl("k"))
   # ... wait 3 seconds ...
   print(r.get("k"))
   ```
   *(What does TTL return before the wait — and `get` after?)*

2. ```python
   r.sadd("s", "a", "a", "b")
   print(r.scard("s"))
   ```
   *(Three adds — how many members?)*

3. ```python
   n1 = r.incr("counter")
   n2 = r.incr("counter")
   print(n1, n2)
   ```

4. ```python
   r.rpush("q", "a", "b", "c")
   print(r.lpop("q"), r.llen("q"))
   ```
   *(Which element leaves, and what's the length after?)*

<details>
<summary>Answers (verify on your machine once Redis is up)</summary>

1. `2`, then `None`. The TTL counts down; when it hits 0 the key **removes itself**. `ttl()` on the gone key returns `-2`. This is the "delete this later" problem, solved by the store.
2. `2`. Sets are unique members — the second `'a'` was a no-op. (Same rule as lesson 09's document-store dedup, enforced by the type.)
3. `1 2`. `INCR` returns the NEW value, atomically — two handlers cannot both see `1`. Lesson 03's race, structurally solved.
4. `'a'`, then `2`. `LP`op takes from the **front** (oldest first — a FIFO queue), and the length drops to 2. This push-back/pop-front pair is the entire job-queue story (cheatsheet §41's SQLite/PG queues, KV edition).

</details>

---

## Part 7 — Cheat Sheet Summary

```python
import redis
r = redis.Redis(decode_responses=True)     # str values, not bytes — set it once

r.set("k", "v", ex=300)                    # string + TTL
r.get("k")                                 # None if absent
r.ttl("k")                                 # seconds left (-2 = gone, -1 = forever)

r.hset("user:1", mapping={"plan": "pro"}); r.hgetall("user:1")     # hash: fields
r.rpush("q", "x"); r.lpop("q")                                     # list: a queue
r.sadd("s", "x"); r.sismember("s", "x")                            # set: unique members
r.zadd("lb", {"ana": 1200}); r.zrange("lb", 0, -1, desc=True)      # sorted set: scores
r.incr("n")                                 # atomic counter — rate limits
r.expire("n", 60)                           # self-cleaning windows
```

| Idea | One-line version |
|---|---|
| **Redis** | in-memory KV: sub-ms lookups, rides next to your DB |
| `decode_responses=True` | str values instead of bytes — set it once, always |
| **TTL** (`ex=`) | values that remove themselves — sessions, caches, windows |
| Absence | `None`, never an error (lesson 09's rule) |
| Hash / List / Set / Sorted set | fields / queue / unique members / scored members |
| **Cache-aside** | cache → miss → db → write back with TTL; never cache money |
| **Rate limit** | `INCR` + `EXPIRE` on first hit — atomic, self-cleaning |
| `INCR` is atomic | two handlers can't lose a count (lesson 03's race, solved) |

---

## Self-Check

- [ ] What does `decode_responses=True` change, and why set it once?
- [ ] What does TTL do when it reaches zero — and what does `ttl()` return for a gone key?
- [ ] The four structured types, and the problem each names.
- [ ] Recite cache-aside with the three correctness details (staleness bound, absent-user, key naming).
- [ ] Why is `INCR` safe under concurrency, and what lesson-03 problem does that solve?
- [ ] Why is Redis "next to" your database, not instead of it?

---

## 📚 Resources

- **Docs:** [redis-py — the README](https://redis-py.readthedocs.io/en/stable/) — Parts 2–3 from the driver's source
- **Docs:** [Redis — data types](https://redis.io/docs/latest/develop/data-types/) — the full tour of Part 3
- **Article:** [Redis — caching pattern](https://redis.io/docs/latest/develop/use-client-side-caching/) — cache-aside and beyond
- **YouTube:** [Redis — official channel tutorials](https://www.youtube.com/@Redisinc)

---

## 🧠 Try It Yourself

Open `exercises.py` — setup-aware (checks for a reachable server, prints the steps when absent):

1. Install Redis + `pip install redis`; `redis-cli ping` → `PONG`.
2. Strings with TTL: set with `ex=2`, watch `ttl` count down, watch the key vanish (Part 2).
3. The four types: build a user hash, an email queue, a likes set, and a leaderboard (Part 3).
4. Cache-aside: wire `get_user_cached` to a real sqlite3 db — miss, hit, staleness (Part 4).
5. Rate limiting: `allow_request` in a loop until it refuses (Part 5).
