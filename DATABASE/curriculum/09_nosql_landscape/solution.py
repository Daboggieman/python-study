# DATABASE Solution 09: The NoSQL Landscape
# The reference implementation of exercises.py. Run: python3 solution.py

import dbm
import json
import os
import tempfile


class DocStore:
    def __init__(self, path):
        self.path = path
        self.docs = {}
        if os.path.exists(path):
            self.docs = json.load(open(path))

    def put(self, doc_id, doc):
        self.docs[doc_id] = doc
        return doc_id

    def get(self, doc_id):
        return self.docs.get(doc_id)

    def find(self, attr, value):
        return [d for d in self.docs.values() if d.get(attr) == value]

    def find_where(self, conds):
        """Matches when EVERY attr:value pair in conds matches."""
        return [d for d in self.docs.values()
                if all(d.get(k) == v for k, v in conds.items())]

    def save(self):
        json.dump(self.docs, open(self.path, "w"))


def exercise_2_kv_scan(db_path):
    with dbm.open(db_path, "c") as db:
        db[b"session:1"] = b"user:1"
        db[b"session:2"] = b"user:2"
        db[b"user:1"] = b"sess:1"
    with dbm.open(db_path, "r") as db:
        return sorted(k for k in db.keys() if k.startswith(b"session:"))


def exercise_3_cache_aside():
    calls = {"n": 0}

    def expensive_lookup(key):
        calls["n"] += 1
        return f"computed-for-{key.decode()}"

    tick = {"now": 0}

    def ttl_ok(entry, ttl):
        return tick["now"] - entry[1] < ttl

    def cache_get(db, key, compute_fn, ttl):
        raw = db.get(key)                                  # the cache hit path
        if raw is not None:
            entry = json.loads(raw)
            if ttl_ok(entry, ttl):
                return entry[0]
        value = compute_fn(key)                            # the slow path
        db[key] = json.dumps([value, tick["now"]])
        return value

    with tempfile.TemporaryDirectory() as tmp:
        with dbm.open(os.path.join(tmp, "kv"), "c") as db:
            r1 = cache_get(db, b"page:home", expensive_lookup, ttl=5)
            r2 = cache_get(db, b"page:home", expensive_lookup, ttl=5)
            tick["now"] = 6
            r3 = cache_get(db, b"page:home", expensive_lookup, ttl=5)
    return r1, r2, r3, calls["n"]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        store = DocStore(os.path.join(tmp, "catalog.json"))
        store.put("p1", {"kind": "shirt", "color": "red", "price": 25, "sizes": ["S", "M"]})
        store.put("p2", {"kind": "phone", "color": "black", "price": 699, "storage": 128})
        store.put("p3", {"kind": "cap", "color": "red", "price": 49})
        print("find color=red ->", [d["kind"] for d in store.find("color", "red")])
        print("find_where ->", [d["kind"] for d in store.find_where({"color": "red", "price": 25})])
        # expect: ['shirt', 'cap'] / ['shirt']

        print("ex2:", exercise_2_kv_scan(os.path.join(tmp, "kv")))
        # expect: [b'session:1', b'session:2']  -- by SCANNING; KV answers nothing else
        print("ex3:", exercise_3_cache_aside())
        # expect: ('computed-for-page:home', 'computed-for-page:home',
        #          'computed-for-page:home', 2)  -- 2 computes; call 2 was a cache hit
