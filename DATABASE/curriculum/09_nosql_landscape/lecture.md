# DATABASE 09: The NoSQL Landscape — Document, Key-Value, and the Choice

**Prerequisite:** lesson 01 (the four families), lessons 02–06 (what relational does for you).
**By the end you will be able to:** name what each NoSQL family stores and what trade it makes, build a working document store and a key-value store with the *standard library alone*, and answer "when do I need this instead of SQL?" with reasons instead of fashion.

> **How to read this lesson.** Every code block is runnable — this lesson's demos are stdlib-only stand-ins that model how the real engines work. Lessons 10–11 replace them with MongoDB and Redis.

---

## Part 0 — The One Problem This Lesson Solves

Lessons 01–06 made a strong case: relational, until you can name the reason for something else. But two real shapes fight the relational model:

1. **The shape keeps changing.** A product catalog where every product has different attributes (a shirt has sizes, a phone has storage) — one wide table means a column per attribute that most rows leave NULL. The schema pays for flexibility it doesn't use.
2. **The access pattern is a dictionary.** "Give me the session for token X" — 100,000 times a second, always by key. Tables, joins, and schemas are machinery this question never asked for.

> **The core insight:** NoSQL families exist because **the query shapes differ.** Relational is built for *arbitrary questions over connected data*; document stores for *whole objects by name*; key-value stores for *exact-key lookups at absurd speed*. Choosing is not religion — it's matching the access pattern.

---

## Part 1 — The Document Model: JSON as the Unit of Storage

A document store (MongoDB is lesson 10) keeps **whole self-contained objects** — JSON-shaped documents — instead of splitting them into rows. Every document declares its own shape; two documents in the same collection can differ.

Build one with the standard library, and you'll see the model's whole character — both its strength and its crack:

```python
import json, os, tempfile

# a stdlib "document store": one JSON file, whole documents, by id
class DocStore:
    def __init__(self, path):
        self.path = path
        self.docs = {}
        if os.path.exists(path):
            self.docs = json.load(open(path))

    def put(self, doc_id, doc):                  # insert OR update — shape is per-document
        self.docs[doc_id] = doc
        return doc_id

    def get(self, doc_id):
        return self.docs.get(doc_id)

    def find(self, attr, value):                 # a hand-rolled scan — note this line
        return [d for d in self.docs.values() if d.get(attr) == value]

    def save(self):
        json.dump(self.docs, open(self.path, "w"))

with tempfile.TemporaryDirectory() as tmp:
    store = DocStore(os.path.join(tmp, "catalog.json"))
    # two documents in ONE collection, different shapes — no schema, no NULLs:
    store.put("p1", {"kind": "shirt",  "sizes": ["S", "M"], "color": "red", "price": 25})
    store.put("p2", {"kind": "phone",  "storage": 128, "price": 699, "color": "black"})
    store.save()

    reopened = DocStore(os.path.join(tmp, "catalog.json"))     # data outlives the object
    print(reopened.get("p2"))
    print([d["price"] for d in reopened.find("color", "red")])
```

```text
{'kind': 'phone', 'storage': 128, 'price': 699, 'color': 'black'}
[25]
```

The strength: the shirt and the phone coexist with **no schema negotiation** — lesson 04's five constraints don't apply, and neither do its normalization rules. A document is read as one unit (one disk access, no join).

And `find` is the crack, staring at you from that one line: **every query is a scan of every document.** The real engines (MongoDB) fix this with indexes — but the model's cost is visible here: no relational structure means every question is either by-key (`get`) or a scan (`find`). There is no JOIN in MongoDB. Documents that reference each other do it by id, and "assemble the pieces" is your application's job — the exact work lesson 05's JOIN did for free.

| Document model | Relational answer |
|---|---|
| flexible per-document shape | schema per table (lesson 04) |
| whole object, one read | JOIN to reassemble (lesson 05) |
| query by scan + index | query by any column + index (lesson 05) |
| no enforced shape | constraints enforced by the engine |
| related docs by id, assembled in code | JOIN in the engine |

---

## Part 2 — The Key-Value Model: A Dictionary That Outlives Your Process

The simplest database there is: key → value, nothing else. Redis (lesson 11) is the real engine; the standard library ships one too:

```python
import dbm, os, tempfile

with tempfile.TemporaryDirectory() as tmp:
    with dbm.open(os.path.join(tmp, "kv"), "c") as db:
        db[b"session:abc"] = b"user:1"           # bytes in, bytes out — that's the whole model
        db[b"session:def"] = b"user:2"

    with dbm.open(os.path.join(tmp, "kv"), "r") as db:
        print(db[b"session:abc"])                # b'user:1'
        print(b"session:xyz" in db)              # False
```

That's it — and that *that's it* is the point. No tables, no columns, no query language: O(1) exact-key lookups and nothing else. You cannot ask dbm or Redis "which sessions belong to user 1?" without scanning every key — the model doesn't structure values, so it can't answer questions about them.

What Redis adds over dbm, and why it dominates caching: values can be **structured** (lists, hashes, sets, sorted sets — lesson 11), everything is **in memory** (sub-millisecond, orders of magnitude faster than any disk engine), and values can **expire** (`TTL` — "delete this key after 300 seconds", the session/cache killer feature). The canonical use: **cache-aside** — read the value from Redis first; on a miss, read the database, write it back with a TTL. Lesson 11 builds it; lesson 12's capstone makes it real.

### 2.1 When the KV model bites

The model's strength is its limit: **the only question it answers fast is "what is the value of key X?"** The moment your question is "keys *matching* X*", you have left the model — Redis patterns (`KEYS`, `SCAN`) are debugging tools, not query features, and a production `KEYS *` freezes the server. If you're writing loops over keys, you've outgrown key-value.

---

## Part 3 — Wide-Column and Graph: The Other Two Families

One screen each — you should know they exist and what problem names them:

- **Wide-column** (Cassandra, Bigtable): rows with a *huge, sparse* set of columns, sharded across machines by design. The bet: writes scale horizontally forever, queries must be declared up front (you design your partitions around your questions). Time-series, sensor data, message histories at planetary scale. The cost: almost no ad-hoc querying — design wrong and every question is a scan.
- **Graph** (Neo4j): data as **nodes and edges**, stored as a first-class structure. The bet: questions that are *walks* — "friends of friends who like SQL" — are O(walk) instead of a chain of JOINs whose cost explodes with depth. Social graphs, fraud rings, recommendations. The cost: everything else (aggregations, bulk reports) is a relational database's job done worse.

Both are specialist tools — you'll know when you need them because a relational query will be measurably, painfully failing.

---

## Part 4 — The Choice, Made Honestly

| Your situation | Choose | Because |
|---|---|---|
| users, orders, posts, money | **Relational** (PG/SQLite) | constraints, transactions (lesson 06), joins (lesson 05) |
| catalog/content with varying shape | Relational + JSONB, or **Document** | JSONB gives flexibility *inside* the relational engine |
| cache, sessions, rate-limits, queues | **Key-value** (Redis) | in-memory speed + TTL |
| analytics over big files | (DuckDB) | columnar — a different lesson |
| everything is "connected to everything" | **Graph** — reluctantly, after profiling | joins get deep; walks stay cheap |
| "the shape changes weekly" | Document — after questioning why | schema churn is often a design smell |

The industry answer, worth saying plainly: **the default is relational; document and key-value are the two NoSQL families you will actually deploy** (MongoDB for catalogs/content, Redis for caching/sessions); wide-column and graph are named here so you can recognize, and question, the times they're proposed.

### 4.1 The consistency trade — ACID vs BASE, one screen

Lesson 06's ACID is what relational engines promise for transactions. NoSQL engines often trade parts of it for speed and scale — the industry word for the trade is **BASE** (Basically Available, Soft state, Eventually consistent):

- **Eventually consistent**: two readers can see different answers for a moment after a write; the answers *converge*. Fine for likes, views, caches; **catastrophic for money** — "eventually" is not a promise your bank can make.
- The design question is a question to you: **which of your data can be wrong for a second?** Views and likes — yes. Order totals — no. That question, not fashion, chooses the engine per piece of data; many real systems use PG for money and Redis for views *at the same time*.

---

## Part 5 — Predict, Then Run

1. ```python
   import json
   docs = {}
   docs["a"] = {"tags": ["x", "y"]}
   docs["b"] = {"score": 3}
   print(sorted(d.get("tags", []) for d in docs.values()))
   ```
   *(Two documents, different shapes — what does the query return, and what would lesson 04's schema have done?)*

2. ```python
   import dbm, tempfile, os
   with tempfile.TemporaryDirectory() as tmp:
       with dbm.open(os.path.join(tmp, "kv"), "c") as db:
           db[b"k1"] = b"v1"
       with dbm.open(os.path.join(tmp, "kv"), "r") as db:
           print(db.get(b"k1"), db.get(b"missing"))
   ```
   *(What does `get` return for the missing key in a KV store?)*

3. ```python
   # the DocStore from Part 1 with 3 documents:
   print([d["id"] for d in store.find("color", "red")])
   ```
   *(What does `find` NOT use — and what engine feature does the real MongoDB add to fix that?)*

4. ```python
   # cache-aside, in pseudocode over the KV model:
   def get_with_cache(key, ttl):
       v = kv.get(key)                 # miss?
       if v is None:
           v = expensive_lookup(key)   # the slow path
           kv.put(key, v, ttl=ttl)     # remember it
       return v
   ```
   *(What does the second call with the same key skip — and what does TTL guarantee about it?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `[[], ['x', 'y']]` — the document model answers queries with defaults (`get("tags", [])`), not errors: two shapes coexist by design. Lesson 04's schema would have **refused** document `b` — no `tags` column — which is exactly the trade: flexibility vs guarantees.
2. `None`. KV stores answer "missing key" with absence, not an error — same rule as lesson 02's `fetchone()` on an empty result. Check-then-act on absence is the KV programmer's daily bread.
3. `find` does not use an **index** — it scans every document (`for d in self.docs.values()`). MongoDB adds **indexes** on document fields, which is what makes its queries fast; without one, every MongoDB query is this scan. Same lesson as lesson 05's indexes, different engine.
4. The second call skips `expensive_lookup` entirely — the cache hit path. The TTL guarantees the remembered value is *forgotten* after `ttl` seconds, bounding how long a cached answer may go stale. Cache-aside + TTL = the whole caching story, and it's 5 lines in any language.

</details>

---

## Part 6 — Cheat Sheet Summary

| Family | Unit of data | Query model | Real engine | Killer feature |
|---|---|---|---|---|
| Relational | row | SQL over any column | PostgreSQL | constraints + transactions + joins |
| **Document** | JSON-shaped document | by id / by indexed field (scan otherwise) | MongoDB | flexible shape, whole-object reads |
| **Key-value** | opaque value | exact key, O(1) | Redis | in-memory speed, TTL |
| Wide-column | sparse wide row | declared up-front, by partition | Cassandra | horizontal write scale |
| Graph | nodes + edges | walks | Neo4j | deep relationships stay cheap |

| Idea | One-line version |
|---|---|
| Document model | whole self-contained objects; shape is per-document |
| The document crack | no JOIN — related data is assembled in your code; queries without indexes are scans |
| **KV model** | O(1) by exact key; no questions about values |
| The KV crack | "keys matching X" has left the model |
| Cache-aside | read cache → miss → read db → write back with TTL |
| **ACID vs BASE** | guarantees vs speed/scale; "which data may be wrong for a second?" |
| The honest default | relational; document + KV are the two you'll deploy |

---

## Self-Check

- [ ] What does each of the four NoSQL families store, and what query shape is each built for?
- [ ] Why does the stdlib DocStore's `find` scale terribly, and what does MongoDB add to fix it?
- [ ] What can't you ask a KV store, no matter how hard you try?
- [ ] Recite the cache-aside pattern in five lines of pseudocode.
- [ ] What does "eventually consistent" mean — and for which data is it unacceptable?
- [ ] Which two NoSQL families will you actually deploy, and for what?

---

## 📚 Resources

- **YouTube:** [Fireship — 7 Database Paradigms](https://www.youtube.com/watch?v=W2Z7GCL2f64) — Part 3–4 on video, again
- **Docs:** [Python `dbm` module](https://docs.python.org/3/library/dbm.html) — the stdlib KV store of Part 2
- **Docs:** [MongoDB — introduction](https://www.mongodb.com/docs/manual/introduction/) — the real document engine (lesson 10)
- **Docs:** [Redis — data types tutorial](https://redis.io/docs/latest/develop/data-types/) — the real KV engine (lesson 11)
- **Article:** [ACID vs BASE](https://www.mongodb.com/basics/acid-transactions) — Part 4.1's trade, from both sides

---

## 🧠 Try It Yourself

Open `exercises.py` in this folder. It follows the parts above in order:

1. Extend the DocStore with a `find_where(dict)` method — several attributes must all match (Part 1).
2. Feel the KV model's limit: count keys in a dbm store, then try "keys starting with 'session:'" by scanning (Part 2.1).
3. Build cache-aside over dbm with a fake TTL — hit path skips the expensive lookup (Part 5.4).
4. Classify six products into the Part 6 table (no code).
5. Answer "which data may be wrong for a second?" for a made-up app of yours, in one sentence per data kind (Part 4.1).
