# DATABASE Exercise 11: Redis with Python
# Run this script with: python3 exercises.py
#
# SETUP-AWARE: checks whether redis is installed and a server is
# reachable; prints the setup steps (lecture.md Part 1) when absent.
# Nothing here hard-fails.

import os
import sys

REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))


def redis_available():
    try:
        import redis  # noqa: F401
        return True
    except ImportError:
        return False


def server_reachable():
    try:
        import redis
        r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, socket_connect_timeout=2)
        r.ping()
        r.close()
        return True
    except Exception:
        return False


def print_setup_guide():
    print("Redis is not reachable yet. The setup steps (lecture.md Part 1):\n")
    print("  sudo apt install redis-server && sudo systemctl start redis-server")
    print("  # or Docker: docker run --name redis -p 6379:6379 -d redis:7")
    print("  pip install redis")
    print("  redis-cli ping   # expect: PONG\n")
    print("  Then run this script again.\n")


def main():
    if not redis_available():
        print("redis (the Python package) is not installed.")
        print("  pip install redis")
        print_setup_guide()
        return 1
    if not server_reachable():
        print("redis-py is installed, but the server is not reachable at:")
        print(f"  {REDIS_HOST}:{REDIS_PORT}")
        print_setup_guide()
        return 1

    import redis

    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    r.flushdb()                              # throwaway db for this exercise

    # --- Exercise 2: strings + TTL [Part 2] ---
    r.set("session:abc", "user:1", ex=30)
    print("set + ttl ->", r.get("session:abc"), r.ttl("session:abc"))   # user:1, ~30
    r.set("vanishing", "x", ex=1)
    print("short ttl set ->", r.get("vanishing"))                        # x
    r.delete("vanishing")
    print("after delete, ttl ->", r.ttl("vanishing"))                    # -2 (gone)

    # --- Exercise 3: the four types [Part 3] ---
    r.hset("user:1", mapping={"name": "ana", "plan": "pro"})
    print("hash ->", r.hgetall("user:1"))                                # {'name': 'ana', 'plan': 'pro'}
    r.rpush("queue:emails", "mail-1", "mail-2")
    print("list pop ->", r.lpop("queue:emails"), "left:", r.llen("queue:emails"))  # mail-1, 1
    r.sadd("post:1:likers", "ana", "bodhi", "ana")
    print("set card ->", r.scard("post:1:likers"))                       # 2 (unique members)
    r.zadd("leaderboard", {"ana": 1200, "bodhi": 300})
    print("leaderboard ->", r.zrange("leaderboard", 0, -1, desc=True))   # ['ana', 'bodhi']

    # --- Exercise 5: rate limiting [Part 5] ---
    def allow_request(r, client_ip, limit=5, window=60):
        key = f"ratelimit:{client_ip}:{window}"
        n = r.incr(key)
        if n == 1:
            r.expire(key, window)
        return n <= limit

    results = [allow_request(r, "10.0.0.1", limit=5) for _ in range(8)]
    print("rate limit hits ->", results)   # expect: five True then three False
    r.flushdb()
    r.close()
    print("\nDone — the key-value model, live.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
