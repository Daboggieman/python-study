# API Exercise 08: Auth & Tokens
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import base64
import hashlib
import hmac
import json
import os
import time


# ---- given: the SECRET lives here (server-side only) -----------------------
SECRET = os.urandom(32)


# TODO: Exercise 1  [lecture Part 2]
# Build sign(payload) -> "body.signature" and verify(token) -> dict | None:
#   body = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=")
#   sig  = hmac.new(SECRET, body, hashlib.sha256).hexdigest()
# verify re-signs the received body and compares with hmac.compare_digest.
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 2.1]
# The tamper demo: sign {"user": "ana", "plan": "pro"}; produce three
# tampered tokens (payload edited, signature edited, structure broken);
# verify all three -- all must print None.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3]
# Decode WITHOUT verify: jwt_payload(token) -- split, base64url-decode
# the middle part. Print the payload of a signed token. Then (comment):
# what could an attacker do with this ability, and what could they NOT do?
#
# YOUR CODE:
# ATTACKER CAN / CANNOT (comment):


# TODO: Exercise 4  [lecture Part 3's table]
# Add expiry: your verify(token) must refuse (return None) when the
# payload's "exp" is in the past. Sign a token with exp = time.time()
# - 10 and prove it refuses; sign one with exp = time.time() + 600
# and prove it accepts.
#
# YOUR CODE:


# TODO: Exercise 5  [lecture Part 1]
# The timing-safe key check: check_key(presented) using
# hmac.compare_digest against a stored key. Then the naive version
# (==) -- and time both against 100_000 WRONG keys of increasing
# prefix length. Print the timing spread of each (compare_digest's
# spread should be flat; =='s grows with the match length).
#
# YOUR CODE:


if __name__ == "__main__":
    if "sign" not in globals() or "verify" not in globals():
        print("(TODOs not implemented yet -- the checks below need sign/verify from Exercise 1)")
    try:
        # --- Exercise 1 checks [Part 2] ---
        token = sign({"user": "ana", "plan": "pro"})
        print("roundtrip ->", verify(token))                      # expect: {'user': 'ana', 'plan': 'pro'}

        # --- Exercise 2 checks [Part 2.1] ---
        real = sign({"user": "ana", "scope": "notes:read"})
        body, sig = real.rsplit(".", 1)
        # the REAL attack shape: decode the payload, edit it, re-encode, keep the old signature:
        forged = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        forged["scope"] = "notes:write"
        forged_body = base64.urlsafe_b64encode(json.dumps(forged).encode()).rstrip(b"=")
        tampered = [
            ("payload edited, old sig", forged_body.decode() + "." + sig),
            ("signature edited", body + "." + ("0" * len(sig))),
            ("structure broken", body),
        ]
        print("tamper results ->", [verify(t) is None for _, t in tampered])   # [True, True, True]

        # --- Exercise 4 checks [Part 3's table] ---
        expired = sign({"user": "ana", "exp": time.time() - 10})
        fresh = sign({"user": "ana", "exp": time.time() + 600})
        print("expired refused ->", verify(expired) is None)      # expect: True
        print("fresh accepted ->", verify(fresh) is not None)     # expect: True
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")
