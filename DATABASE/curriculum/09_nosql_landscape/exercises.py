# DATABASE Exercise 09: The NoSQL Landscape
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import dbm
import json
import os
import tempfile


# ---- the stdlib DocStore from lecture Part 1, extended in Exercise 1 -------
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

    # TODO: Exercise 1  [lecture Part 1]
    # Add find_where(conds): a document matches when EVERY attr:value pair
    # in the conds dict matches (d.get(k) == v for all k in conds).
    # (MongoDB's find({"color": "red", "price": {"$lt": 50}}) is the real
    # engine's version of this idea.)
    def find_where(self, conds):
        pass  # YOUR CODE:

    def save(self):
        json.dump(self.docs, open(self.path, "w"))


# TODO: Exercise 2  [lecture Part 2.1]
# The KV model's limit: open a dbm store with keys "session:1",
# "session:2", "user:1". Then "find keys starting with session:" the
# only way the model allows: scan every key with db.keys(). Print the
# matches. (In real Redis this scan shape is SCAN -- a debug tool, not
# a query feature. If you're scanning, you've outgrown key-value.)
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 5.4]
# Cache-aside over dbm, with a fake TTL:
#   cache_get(db, key, compute_fn, ttl_ok) -- check the cache; on a miss
#   compute, store, return. Use ttl_ok(stored_value) -> bool to simulate
#   expiry (here: stored value is a (value, expiry_tick) tuple and the
#   caller advances ticks). Prove: the first call runs compute_fn, the
#   second (same tick) does not, and after expiry it does again.
#
# YOUR CODE:


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        # --- Exercise 1 checks [Part 1] ---
        store = DocStore(os.path.join(tmp, "catalog.json"))
        store.put("p1", {"kind": "shirt", "color": "red", "price": 25, "sizes": ["S", "M"]})
        store.put("p2", {"kind": "phone", "color": "black", "price": 699, "storage": 128})
        store.put("p3", {"kind": "cap", "color": "red", "price": 49})
        reds = [d["kind"] for d in store.find("color", "red")]
        print("find color=red ->", reds)                       # expect: ['shirt', 'cap']
        try:
            cheap_red = [d["kind"] for d in store.find_where({"color": "red", "price": 25})]
            print("find_where ->", cheap_red)                  # expect: ['shirt']
        except TypeError:
            print("find_where -> not implemented yet (Exercise 1 TODO)")

        # --- Exercise 2 checks [Part 2.1] ---
        db_path = os.path.join(tmp, "kv")
        with dbm.open(db_path, "c") as db:
            db[b"session:1"] = b"user:1"
            db[b"session:2"] = b"user:2"
            db[b"user:1"] = b"sess:1"
        with dbm.open(db_path, "r") as db:
            matches = [k for k in db.keys() if k.startswith(b"session:")]
            print("scan for session:* ->", sorted(matches))    # expect: [b'session:1', b'session:2']

        # --- Exercise 3 checks [Part 5.4] ---
        calls = {"n": 0}
        def expensive_lookup(key):
            calls["n"] += 1
            return f"computed-for-{key.decode()}"

        tick = {"now": 0}
        def ttl_ok(entry, ttl):
            return tick["now"] - entry[1] < ttl

        def cache_get(db, key, compute_fn, ttl):
            raw = db.get(key)                                  # cache hit path
            if raw is not None:
                entry = json.loads(raw)
                if ttl_ok(entry, ttl):
                    return entry[0]
            value = compute_fn(key)                            # the slow path
            db[key] = json.dumps([value, tick["now"]])
            return value

        with dbm.open(db_path, "c") as db:
            print("call 1 ->", cache_get(db, b"page:home", expensive_lookup, ttl=5))
            print("call 2 ->", cache_get(db, b"page:home", expensive_lookup, ttl=5))
            tick["now"] = 6                                    # TTL expired
            print("call 3 ->", cache_get(db, b"page:home", expensive_lookup, ttl=5))
            print("compute_fn ran", calls["n"], "times")       # expect: 2 (call 2 was a cache hit)
