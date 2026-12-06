# API Solution 08: Auth & Tokens
# The reference implementation of exercises.py. Run: python3 solution.py

import base64
import hashlib
import hmac
import json
import os
import time

SECRET = os.urandom(32)                          # server-side only


def sign(payload: dict) -> str:
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=")
    sig = hmac.new(SECRET, body, hashlib.sha256).hexdigest()
    return f"{body.decode()}.{sig}"


def verify(token: str) -> dict | None:
    try:
        body, sig = token.rsplit(".", 1)
    except ValueError:
        return None
    expected = hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):   # timing-safe (Part 1's rule)
        return None                              # forged or tampered
    payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    exp = payload.get("exp")                     # Exercise 4: the expiry check
    if exp is not None and exp < time.time():
        return None                              # expired
    return payload


def jwt_payload(token: str) -> dict:
    """Decode WITHOUT verifying -- reading, not trusting.
    (Our Part-2 token is payload.signature; a REAL JWT is header.payload.signature --
    the payload is the middle part there, the FIRST part in ours.)"""
    first = token.split(".")[0]
    return json.loads(base64.urlsafe_b64decode(first + "=" * (-len(first) % 4)))


def check_key(presented: str, stored: str) -> bool:
    return hmac.compare_digest(presented, stored)


def check_key_naive(presented: str, stored: str) -> bool:
    return presented == stored


def exercise_5_timing():
    """The leak, measured honestly: a 400-char key, three match-length buckets,
    INTERLEAVED rounds (cancels drift). Naive == gets slower as more characters
    match (early exit at the first difference = the leak); compare_digest is flat."""
    import hmac as _hmac
    stored = "a" * 400
    keys = [(n, stored[:n] + "b" + "x" * (len(stored) - n - 1)) for n in (0, 199, 399)]
    fns = {"naive==": lambda a, b: a == b, "compare_digest": _hmac.compare_digest}
    buckets = {name: {n: 0.0 for n, _ in keys} for name in fns}
    for _ in range(60):                      # interleaved rounds
        for name, fn in fns.items():
            for n, k in keys:
                t0 = time.perf_counter()
                for _ in range(20000):
                    fn(k, stored)
                buckets[name][n] += time.perf_counter() - t0
    return {name: {n: round(v / 60, 4) for n, v in sorted(b.items())}
            for name, b in buckets.items()}
    # typical result: naive== 0.0048 -> 0.0053 -> 0.0055 (GROWS with match = the leak)
    #                compare_digest 0.0166 -> 0.0160 -> 0.0168 (flat = no leak)


if __name__ == "__main__":
    token = sign({"user": "ana", "plan": "pro"})
    print("roundtrip ->", verify(token))                      # {'user': 'ana', 'plan': 'pro'}

    real = sign({"user": "ana", "scope": "notes:read"})
    body, sig = real.rsplit(".", 1)
    # the REAL attack shape: decode, edit, re-encode, keep the old signature:
    forged = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    forged["scope"] = "notes:write"
    forged_body = base64.urlsafe_b64encode(json.dumps(forged).encode()).rstrip(b"=")
    tampered = [
        forged_body.decode() + "." + sig,                     # payload edited, old signature
        body + "." + ("0" * len(sig)),                        # signature edited
        body,                                                 # structure broken
    ]
    print("tamper results ->", [verify(t) is None for t in tampered])   # [True, True, True]

    print("decoded payload ->", jwt_payload(token))           # readable WITHOUT the secret
    # attacker CAN read the payload; CANNOT change it (signature dies at compare_digest)

    expired = sign({"user": "ana", "exp": time.time() - 10})
    fresh = sign({"user": "ana", "exp": time.time() + 600})
    print("expired refused ->", verify(expired) is None)      # True
    print("fresh accepted ->", verify(fresh) is not None)     # True

    print("timing ->", exercise_5_timing())
