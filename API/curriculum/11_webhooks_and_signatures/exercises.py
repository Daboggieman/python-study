# API Exercise 11: Webhooks & Signatures
# Run this script with: python3 exercises.py
#
# Work top to bottom. Each exercise maps to a Part of lecture.md, noted in
# brackets. The __main__ block runs the checks -- unfinished TODOs just
# print nothing, so run it often.

import hashlib
import hmac
import json
import queue
import time


WEBHOOK_SECRET = b"whsec_the-provider-gave-you"


# TODO: Exercise 1  [lecture Part 1]
# sign_payload(payload: bytes, timestamp: str) -> hexdigest:
#   HMAC-SHA256 over timestamp + b"." + payload, keyed by WEBHOOK_SECRET.
#
# YOUR CODE:


# TODO: Exercise 2  [lecture Part 1-2]
# verify_webhook(payload, timestamp, presented_sig, tolerance=300) -> bool:
#   1. freshness: |now - timestamp| > tolerance -> False (BEFORE sig check)
#   2. recompute the expected sig; hmac.compare_digest with presented.
#
# YOUR CODE:


# TODO: Exercise 3  [lecture Part 3]
# The fast-ack receiver: receive_event(raw_body, headers) that
#   - verifies (refuse -> return 400)
#   - returns 200 IMMEDIATELY and puts the event on a queue.Queue
#   - a worker thread drains the queue (time.sleep(0.1) to simulate work)
# Deliver an event, measure the ack time (< 10ms), then join the worker.
#
# YOUR CODE:


# TODO: Exercise 4  [lecture Part 3]
# At-least-once: deliver the SAME event id twice; the worker must
# process it ONCE (a processed: set, checked + added atomically enough
# for a single worker).
#
# YOUR CODE:


if __name__ == "__main__":
    try:
        # --- Exercise 1 + 2 checks [Parts 1-2] ---
        payload = b'{"event": "payment.succeeded", "order": 42}'
        now = str(int(time.time()))
        sig = sign_payload(payload, now)
        print("happy path ->", verify_webhook(payload, now, sig))            # expect: True
        print("one byte changed ->", verify_webhook(payload + b" ", now, sig))   # expect: False
        old = str(int(time.time()) - 3600)
        print("stale but signed ->", verify_webhook(payload, old, sign_payload(payload, old)))  # False
        fresh_ts = str(int(time.time()))
        print("timestamp swap ->", verify_webhook(payload, fresh_ts, sig))   # expect: False
    except NameError as e:
        print(f"  (waiting on a TODO: {e})")
