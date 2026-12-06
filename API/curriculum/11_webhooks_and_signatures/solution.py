# API Solution 11: Webhooks & Signatures
# The reference implementation of exercises.py. Run: python3 solution.py

import hashlib
import hmac
import json
import queue
import threading
import time

WEBHOOK_SECRET = b"whsec_the-provider-gave-you"


# --- Exercise 1: the provider's side [Part 1] ---
def sign_payload(payload: bytes, timestamp: str) -> str:
    signed = timestamp.encode() + b"." + payload            # BOTH bound into the HMAC
    return hmac.new(WEBHOOK_SECRET, signed, hashlib.sha256).hexdigest()


# --- Exercise 2: the receiver's check [Parts 1-2] ---
def verify_webhook(payload: bytes, timestamp: str, presented_sig: str,
                   tolerance: int = 300) -> bool:
    if abs(time.time() - int(timestamp)) > tolerance:       # freshness FIRST (replay death)
        return False
    expected = sign_payload(payload, timestamp)
    return hmac.compare_digest(expected, presented_sig)     # timing-safe (lesson 08)


# --- Exercise 3 + 4: the receiver [Part 3] ---
def build_receiver():
    events: "queue.Queue" = queue.Queue()
    processed: set[str] = set()

    def receive_event(raw_body: bytes, headers: dict) -> int:
        parts = dict(p.split("=", 1) for p in headers.get("X-Signature", "").split(","))
        if not verify_webhook(raw_body, parts.get("t", ""), parts.get("v1", "")):
            return 400                                       # forged/stale: refuse
        events.put(raw_body)                                 # 2xx FAST; process later
        return 200

    def worker():
        while True:
            try:
                raw = events.get(timeout=0.2)
            except queue.Empty:
                return
            event = json.loads(raw)
            event_id = event["event_id"]
            if event_id in processed:                        # at-least-once -> dedupe
                events.task_done()
                continue
            processed.add(event_id)
            time.sleep(0.1)                                  # the "slow processing"
            events.task_done()

    threading.Thread(target=worker, daemon=True).start()
    return receive_event, events, processed


if __name__ == "__main__":
    # --- Exercises 1-2: the four forgeries, all dead ---
    payload = b'{"event": "payment.succeeded", "order": 42}'
    now = str(int(time.time()))
    sig = sign_payload(payload, now)
    print("happy path ->", verify_webhook(payload, now, sig))                 # True
    print("one byte changed ->", verify_webhook(payload + b" ", now, sig))    # False
    old = str(int(time.time()) - 3600)
    print("stale but signed ->", verify_webhook(payload, old, sign_payload(payload, old)))  # False
    # timestamp swap: present a DIFFERENT (fresh) timestamp than the one signed:
    swapped_ts = str(int(now) + 60)
    print("timestamp swap ->", verify_webhook(payload, swapped_ts, sig))      # False

    # --- Exercise 3 + 4: the fast ack + at-least-once dedupe ---
    receive_event, events, processed = build_receiver()
    headers = {"X-Signature": f"t={int(time.time())},v1={sign_payload(payload, str(int(time.time())))}"}
    # re-sign fresh for the real delivery:
    fresh_ts = str(int(time.time()))
    headers = {"X-Signature": f"t={fresh_ts},v1={sign_payload(payload, fresh_ts)}"}
    event = json.loads(payload)
    event["event_id"] = "evt_001"
    raw = json.dumps(event).encode()
    # re-sign the payload WITH the event_id (signatures cover exact bytes):
    fresh_ts = str(int(time.time()))
    headers = {"X-Signature": f"t={fresh_ts},v1={sign_payload(raw, fresh_ts)}"}

    t0 = time.perf_counter()
    ack = receive_event(raw, headers)
    ack_time = (time.perf_counter() - t0) * 1000
    receive_event(raw, headers)                  # the SAME event, delivered again
    events.join()                                # wait for the worker to drain
    print(f"ack -> {ack} in {ack_time:.2f}ms (fast) | processed ids -> {processed}")
    # expect: 200, sub-10ms, {'evt_001'} -- processed ONCE despite two deliveries
