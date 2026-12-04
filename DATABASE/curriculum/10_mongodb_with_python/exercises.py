# DATABASE Exercise 10: MongoDB with Python
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: checks whether pymongo is installed and a server is
# reachable; prints the setup steps (lecture.md Part 1) when absent.
# Nothing here hard-fails.

import os
import sys

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")


def pymongo_available():
    try:
        import pymongo  # noqa: F401
        return True
    except ImportError:
        return False


def server_reachable():
    try:
        from pymongo import MongoClient
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False


def print_setup_guide():
    print("MongoDB is not reachable yet. The setup steps (lecture.md Part 1):\n")
    print("  # Docker (fastest):")
    print("  docker run --name mongo -p 27017:27017 -d mongo:7")
    print("  # Ubuntu (official repo): see lecture.md Part 1\n")
    print("  pip install pymongo")
    print("  Then run this script again.\n")


def main():
    if not pymongo_available():
        print("pymongo is not installed.")
        print("  pip install pymongo")
        print_setup_guide()
        return 1
    if not server_reachable():
        print("pymongo is installed, but the server is not reachable at:")
        print(f"  {MONGO_URI}")
        print_setup_guide()
        return 1

    from pymongo import MongoClient

    client = MongoClient(MONGO_URI)
    db = client["shop_demo"]                 # a throwaway database for this exercise
    products = db["products"]
    products.delete_many({})                 # clean slate for repeatability

    # --- Exercise 2: three different-shaped documents [Part 2] ---
    products.insert_one({"sku": "shirt-red", "kind": "shirt", "sizes": ["S", "M"], "color": "red", "price": 25})
    products.insert_one({"sku": "phone-128", "kind": "phone", "storage": 128, "price": 699, "color": "black"})
    products.insert_one({"sku": "cap-blue", "kind": "cap", "color": "blue", "price": 12})
    print("docs:", products.count_documents({}))          # expect: 3

    # --- Exercise 3: the filter language [Part 3] ---
    reds = list(products.find({"color": "red"}))
    cheap = list(products.find({"price": {"$lt": 50}}))
    projected = products.find_one({"sku": "phone-128"}, {"_id": 0, "kind": 1, "price": 1})
    print("red docs:", [d["sku"] for d in reds])          # expect: ['shirt-red']
    print("cheap docs:", sorted(d["sku"] for d in cheap)) # expect: ['cap-blue', 'shirt-red']
    print("projection:", projected)                       # expect: {'kind': 'phone', 'price': 699}

    # --- Exercise 4: updates [Part 4] ---
    products.update_one({"sku": "shirt-red"}, {"$inc": {"views": 1}})
    products.update_one({"sku": "new-cap"}, {"$set": {"price": 9}}, upsert=True)
    res = products.update_many({"price": {"$lt": 20}}, {"$set": {"sale": True}})
    print("$inc + upsert + many:", products.count_documents({}), res.matched_count, res.modified_count)
    # expect: 4 docs; matched/modified depends on prior state (re-run safe due to $set)

    # --- Exercise 5: pipeline translation [Part 5] ---
    pipeline = [
        {"$match": {}},
        {"$group": {"_id": "$kind", "n": {"$sum": 1}, "avg_price": {"$avg": "$price"}}},
        {"$sort": {"avg_price": -1}},
    ]
    for row in products.aggregate(pipeline):
        print("  group:", row)

    # --- Exercise 6: the unique index [Part 6] ---
    products.create_index("sku", unique=True)
    try:
        products.insert_one({"sku": "shirt-red", "kind": "dupe"})
    except Exception as e:
        print("duplicate refused ->", type(e).__name__)   # expect: DuplicateKeyError

    products.delete_many({})
    client.drop_database("shop_demo")
    client.close()
    print("\nDone — the document model, live.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
