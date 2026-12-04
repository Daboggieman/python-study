# DATABASE 10: MongoDB with Python — `pymongo`

**Prerequisite:** lesson 09 (the document model and when it wins), lessons 02–06 (the relational habits it will tempt you to forget).
**By the end you will have:** MongoDB installed and running, `pymongo` connected, and fluent CRUD — inserts, filters, updates with operators, and the aggregation pipeline, which is lesson 05's GROUP BY translated into document-speak.

> **This is a setup lesson.** The install steps are tested commands; the Python blocks state what success prints so you always know whether you're on track. Nothing here is pre-verifiable for your machine — it runs once MongoDB is up.

---

## Part 0 — What MongoDB Is For, Recalled in One Screen

Lesson 09's table said it; here is the working version: MongoDB stores **JSON-shaped documents** in **collections**. Documents in one collection may have different shapes (that's the flexible-schema win), related data is either embedded in the document or referenced by id (there is **no JOIN** — assembly is your code's job), and queries are either by-key, by-indexed-field, or scans.

The situations where it earns its keep: catalogs and content (varying shape per item), event/app logs, fast-iterating prototypes where the shape is still being discovered. The situations where it doesn't: anything whose questions are joins-shaped, anything requiring multi-row ACID (until multi-document transactions, which exist but are the wrong default tool — if you need them everywhere, you wanted PostgreSQL).

---

## Part 1 — Install

**Docker (fastest clean install):**

```bash
docker run --name mongo -p 27017:27017 -d mongo:7
docker exec -it mongo mongosh --eval "db.version()"     # expect: 7.0.x
```

**Ubuntu (official repo — apt's `mongodb` package is NOT this):**

```bash
curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | \
  sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor
echo "deb [signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | \
  sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update && sudo apt install -y mongodb-org
sudo systemctl enable --now mongod
```

```bash
pip install pymongo          # the driver — the only Python-side install
```

The server listens on **port 27017**. `mongosh` is its shell — the database's own REPL, like `psql` was for PostgreSQL (lesson 07).

---

## Part 2 — Connect: Databases and Collections Spring Into Existence

```python
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")    # the server handle
db = client["shop"]                                   # a database — created on first write
products = db["products"]                             # a collection — created on first write

result = products.insert_one({
    "sku": "shirt-red-m",
    "kind": "shirt",
    "sizes": ["S", "M"],
    "color": "red",
    "price": 25,
})
print(result.inserted_id)        # ObjectId('6789abcdef...') — assigned if you didn't supply _id
```

Three MongoDB facts in five lines:

1. **Nothing exists until written.** `client["shop"]` and `db["products"]` create no objects — the database and collection appear when the first document lands. (There is no `CREATE TABLE` — the document *is* the schema.)
2. **`_id` is every document's primary key** — lesson 04's PK idea, universal: if you don't supply one, MongoDB generates an `ObjectId` (12 bytes, time-sortable-ish, globally unique across machines).
3. **The document is a plain Python dict.** Whatever you pass in comes back as that shape — lists, nested dicts, mixed types; no adapter layer.

The relational echo is deliberate: collections ≈ tables, documents ≈ rows, `_id` ≈ primary key. What has no echo: columns (shape is per-document), joins (lesson 09's crack), and constraints (lesson 04's bouncer went home — uniqueness of *other* fields exists only via indexes, Part 6).

---

## Part 3 — Read: `find` and the Filter Language

```python
# by exact value:
products.find({"color": "red"})

# one document:
products.find_one({"sku": "shirt-red-m"})

# the operator language — comparisons go in $-dictionaries:
products.find({"price": {"$lt": 50}})             # price < 50
products.find({"price": {"$in": (25, 49)}})       # price is 25 or 49
products.find({"$and": [{"color": "red"}, {"price": {"$lt": 50}}]})

# projection (which fields), sort, limit — the lesson 05 clauses, method-chained:
for doc in products.find({"color": "red"}, {"_id": 0, "kind": 1, "price": 1}
                         ).sort("price", -1).limit(3):
    print(doc)
```

Read the filter grammar as lesson 05's WHERE: `{"color": "red"}` is `WHERE color = 'red'`; `{"price": {"$lt": 50}}` is `WHERE price < 50`; `{"$and": [...]}` is `AND`. Every operator you know has a `$` word (`$gt`, `$lte`, `$ne`, `$in`, `$or`...) — it's the same questions, a different syntax. Two habits from the SQL lessons that transfer, and one that doesn't:

- **`find` returns a cursor — iterate it lazily** (lesson 02's cursor, same idea), and `.limit()` it in the query, not in a Python slice of an unbounded result.
- **Sort with an index in mind** (lesson 05's lesson): `sort("price", -1)` on an unindexed field over a big collection is a full collection scan, capped only by your memory. Part 6.
- **There is no COUNT(*)-per-group here** — that's the aggregation pipeline (Part 5).

---

## Part 4 — Write: Updates Use Operators

```python
# $set changes fields — this is UPDATE ... SET:
products.update_one({"sku": "shirt-red-m"}, {"$set": {"price": 27}})
#                                                          ^ rowcount equivalent:
res = products.update_one({"sku": "nope"}, {"$set": {"price": 1}})
print(res.matched_count, res.modified_count)         # 0 0 — the receipt, lesson 03's rowcount

# computed updates, operator style:
products.update_one({"sku": "shirt-red-m"}, {"$inc": {"views": 1}})   # views = views + 1

# upsert — lesson 03's ON CONFLICT, via a flag:
products.update_one(
    {"sku": "shirt-red-m"},
    {"$set": {"price": 27}},
    upsert=True,                    # update if it matches, INSERT if it doesn't
)

products.delete_one({"sku": "cap"})                 # lesson 04's delete: ONE row
# and the missing-WHERE disaster has a spelling here too: delete_many({}) matches ALL
```

`update_one` vs `update_many` is the safety belt: the single-document version refuses to touch more than one row no matter how broad your filter — lesson 03's missing-WHERE disaster, defused at the API level. `$inc` is lesson 03's "compute in the statement" rule (`views = views + 1` without a read-modify-write race), and the `matched_count`/`modified_count` receipt is `rowcount`, renamed.

---

## Part 5 — Aggregation: GROUP BY, Translated

Lesson 05's reporting questions need the **aggregation pipeline** — a sequence of stages, each transforming the stream:

```python
pipeline = [
    {"$match": {"kind": "shirt"}},                          # WHERE
    {"$group": {                                            # GROUP BY color
        "_id": "$color",
        "n": {"$sum": 1},                                   # COUNT(*)
        "avg_price": {"$avg": "$price"},                    # AVG(price)
    }},
    {"$sort": {"avg_price": -1}},                           # ORDER BY
]
for row in products.aggregate(pipeline):
    print(row)      # {'_id': 'red', 'n': 12, 'avg_price': 31.5} ...
```

Read the translation table once and the pipeline stops looking exotic:

| SQL (lesson 05) | Pipeline stage |
|---|---|
| `WHERE kind = 'shirt'` | `{"$match": {...}}` |
| `GROUP BY color` | `{"$group": {"_id": "$color", ...}}` |
| `COUNT(*)` / `SUM(x)` / `AVG(x)` | `{"$sum": 1}` / `{"$sum": "$x"}` / `{"$avg": "$x"}` |
| `ORDER BY x DESC` | `{"$sort": {"x": -1}}` |
| `LIMIT n` | `{"$limit": n}` |

The `_id` of the `$group` stage is the group key — `"$color"` with the dollar means "the value of the color field". The stage order is lesson 05's clause order (match → group → sort), and for the same reason: each stage only sees what the previous one produced.

---

## Part 6 — Indexes: The Same Lesson as 05, Again

```python
products.create_index("sku", unique=True)      # the natural key — lesson 04's UNIQUE
products.create_index([("color", 1), ("price", -1)])   # compound index for the Part 3 query
```

Without the first index, nothing stops two documents with the same `sku` — **uniqueness in MongoDB is an index property, not a schema constraint**. Lesson 05's rule transfers verbatim: a query without a matching index is a collection scan. `products.find({"color": "red"}).explain()` shows `COLLSCAN` (bad, big collections) vs `IXSCAN` (good) — the same read as lesson 05's EXPLAIN.

---

## Part 7 — Predict, Then Run (with MongoDB running)

1. ```python
   products.insert_one({"sku": "x1", "price": 10})
   products.insert_one({"sku": "x2", "kind": "shirt"})      # different shape — allowed?
   print(products.count_documents({}))
   ```
   *(Two different shapes in one collection — the whole point. What counts?)*

2. ```python
   print(products.find_one({"sku": "missing"}))
   ```

3. ```python
   res = products.update_many({"price": {"$lt": 20}}, {"$set": {"sale": True}})
   print(res.matched_count, res.modified_count)
   ```
   *(Two numbers — what is the difference between them?)*

4. ```python
   list(products.aggregate([
       {"$group": {"_id": None, "avg_price": {"$avg": "$price"}}}
   ]))
   ```
   *(GROUP BY with `_id: None` — what is the group?)*

<details>
<summary>Answers (verify on your machine once MongoDB is up)</summary>

1. `2`. Shape is per-document — the whole model (lesson 09). `count_documents({})` counts everything; filter inside the call for the conditional count.
2. `None` — same rule as `fetchone()` on an empty result (lesson 02) and `dbm.get` on a missing key (lesson 09): absence, not an error.
3. `matched` = how many documents the filter SELECTED, `modified` = how many actually changed. They differ when a matched document already had `sale: True` — matched but not modified. (The same distinction lives in lesson 06's receipts: "selected" vs "changed".)
4. The group is **everything** — `_id: None` is "one group of all documents", the plain `SELECT AVG(price) FROM products`. Seeing `{"$group": {"_id": None}}` in production code always means "aggregate over the whole set".

</details>

---

## Part 8 — Cheat Sheet Summary

```python
from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017/")
db, products = client["shop"], client["shop"]["products"]    # created on first write

products.insert_one({...})                                   # _id auto-assigned
products.insert_many([{...}, {...}])
products.find_one({"sku": "x"})                              # None if absent
products.find({"price": {"$lt": 50}}, {"_id": 0}).sort("price", -1).limit(3)
products.update_one({"sku": "x"}, {"$set": {...}, "$inc": {"views": 1}}, upsert=True)
products.delete_one({"sku": "x"})
products.create_index("sku", unique=True)                    # uniqueness = an index
products.aggregate([{"$match": ...}, {"$group": {"_id": "$f", "n": {"$sum": 1}}}])
```

| Idea | One-line version |
|---|---|
| Collection ≈ table, document ≈ row | but shape is per-document; `_id` is the PK |
| **Nothing exists until written** | no CREATE TABLE — the document is the schema |
| Filter grammar | `{"f": v}` is `=`; `{"f": {"$op": v}}` is the operator; `$and`/`$or` combine |
| `update_one` vs `update_many` | the API-level seatbelt for lesson 03's missing-WHERE |
| `$inc` / `$set` | compute-in-the-statement (lesson 03) / field assignment |
| `upsert=True` | lesson 03's ON CONFLICT DO UPDATE |
| **Aggregation pipeline** | stages in lesson 05's clause order: match → group → sort |
| Uniqueness | an index property, not a schema constraint |
| No JOIN | related documents by id; assembly is your code (lesson 09's crack) |

---

## Self-Check

- [ ] When does a database or collection come into existence in MongoDB?
- [ ] Translate `WHERE price < 50 AND color = 'red'` into the filter grammar.
- [ ] `update_one` vs `update_many` — which lesson-03 disaster does the API make harder, and how?
- [ ] What do `matched_count` and `modified_count` measure — and when do they differ?
- [ ] Write the pipeline stages for "average price per color, highest first".
- [ ] How is uniqueness enforced, if there are no schema constraints?

---

## 📚 Resources

- **Docs:** [PyMongo — tutorial](https://pymongo.readthedocs.io/en/stable/tutorial.html) — the official source for Parts 2–4
- **Docs:** [MongoDB — CRUD operations](https://www.mongodb.com/docs/manual/crud/) — the operator language
- **Docs:** [MongoDB — Aggregation Pipeline](https://www.mongodb.com/docs/manual/aggregation/) — Part 5 in full
- **YouTube:** [MongoDB University — Introduction to MongoDB](https://www.youtube.com/@MongoDBUniversity) — the official course channel

---

## 🧠 Try It Yourself

Open `exercises.py` — setup-aware like lesson 07's (it checks for a reachable server and prints the setup steps when absent):

1. Install MongoDB (Docker route is fastest) + `pip install pymongo`.
2. Build the `products` collection with three different-shaped documents (Part 2).
3. Run each filter from Part 3; confirm the projection drops `_id`.
4. The update lab: `$set`, `$inc`, upsert, and the `matched/modified` distinction (Part 4).
5. Translate lesson 05's three reporting queries into pipelines (Part 5).
6. Create the `sku` unique index, then attempt a duplicate — read the `DuplicateKeyError`.
