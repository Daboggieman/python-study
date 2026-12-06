# API 11: Webhooks & Signatures — When the API Calls You

**Prerequisite:** lessons 01–02 (the wire), lesson 08 (HMAC signatures — this lesson applies them in the direction everyone forgets).
**By the end you will be able to:** explain the webhook model (the API's request comes to *you*), verify an incoming webhook's signature with timestamp + replay protection, and respond the way receivers must: **2xx fast, process later** — the complete trust story for the reverse direction.

> **How to read this lesson.** Every code block is runnable — stdlib (`hmac`, `hashlib`, `json`, `time`). This is a *defensive* lesson: you build the forgery attempt to learn exactly where it dies.

---

## Part 0 — The Reverse Direction

Everything so far had you calling out. Webhooks flip the arrow: you **register a URL** with a payment provider ("call `https://me.dev/hooks/payment` when a payment lands"), and later, when the event happens, **their servers POST to yours**. No polling, no missed events — the news arrives.

```text
you:    "call me at /hooks/payment when a payment completes"
them:   (hours later)  POST /hooks/payment   {"event": "payment.succeeded", "amount": 500}
you:    200  (fast!)  ... then process: mark the order paid, email the user
```

And here is the trust problem, sharper than anything in lesson 08: **that POST claims to be from your payment provider — but it's just an unauthenticated POST from the internet.** Anyone who finds your URL can send you `{"event": "payment.succeeded", ...}` and you'll ship a free product. The defense is the same machinery as lesson 08 — HMAC — used in the direction the *receiver* checks.

---

## Part 1 — The Signature: Their Secret, Your Check

The provider gives you a **signing secret** when you register the webhook. Every webhook they send carries headers like:

```text
X-Signature: t=1765000000,v1=5257a86...      (Stripe's spelling: timestamp, then the HMAC)
```

The verification — compute what the signature SHOULD be, compare in constant time (lesson 08's rule):

```python
import hashlib, hmac, time

WEBHOOK_SECRET = b"whsec_the-provider-gave-you"

def sign_payload(payload: bytes, timestamp: str) -> str:
    """The provider's side: HMAC over timestamp + payload (both bound in)."""
    signed = timestamp.encode() + b"." + payload
    return hmac.new(WEBHOOK_SECRET, signed, hashlib.sha256).hexdigest()

def verify_webhook(payload: bytes, timestamp: str, presented_sig: str,
                   tolerance: int = 300) -> bool:
    # 1. freshness FIRST: a timestamp older than the tolerance is rejected
    #    before its signature even matters (Part 2)
    if abs(time.time() - int(timestamp)) > tolerance:
        return False
    expected = sign_payload(payload, timestamp)
    return hmac.compare_digest(expected, presented_sig)
```

Note **what is signed**: the timestamp *and* the payload, together. Signing only the payload would leave the timestamp free to be replayed forever (Part 2); the timestamp binds the signature to a moment.

---

## Part 2 — Replay Protection: The Timestamp Window

The attack the signature alone doesn't stop: **replay** — an attacker who *legitimately observed* one webhook (you logged it, or they sniffed it on an unencrypted hop) can resend it verbatim: valid signature, valid payload, *"payment.succeeded"* again → ship the product twice. The defense: the timestamp, checked for **freshness**:

```python
payload = b'{"event": "payment.succeeded", "order": 42}'
now = str(int(time.time()))
sig = sign_payload(payload, now)
print(verify_webhook(payload, now, sig))                 # True

old = str(int(time.time()) - 3600)                       # one hour ago
old_sig = sign_payload(payload, old)                     # a perfectly SIGNED old webhook
print(verify_webhook(payload, old, old_sig))             # False -- too old, rejected
```

```text
True
False
```

The second webhook is **cryptographically valid** — right signature, right payload — and rejected anyway, because it's stale. The rule: **signatures prove authenticity ("from the provider"); freshness windows prove liveness ("from the provider, *now*").** Five minutes (`tolerance=300`) is the common window — generous enough for clock skew between datacenters, tight enough that replays die. Combined with deduplicating on the event's id (the DATABASE module's idempotency — lesson 09 here — twin), replays are dead twice over.

---

## Part 3 — The Receiver's Discipline: 2xx Fast, Process Later

The webhook contract cuts both ways. The provider **expects a quick 2xx** and **retries on failure** (with backoff — lesson 10, now pointed at you). That creates the receiver's law:

```python
# the receiver's handler, in pseudocode over lesson 05's bare server:
def do_POST(self):
    # header format is per-provider -- Stripe's is "t=<ts>,v1=<sig>":
    parts = dict(p.split("=", 1) for p in self.headers.get("X-Signature", "").split(","))
    if not verify_webhook(raw_body, parts.get("t", ""), parts.get("v1", "")):
        self._send(400, {"error": "bad signature"})     # unsigned/forged: refuse
        return
    self._send(200, {"received": True})                 # 2xx FAST -- seconds matter
    queue.put(raw_body)                                 # process LATER, off the request path
```

Why the two halves:

- **2xx fast** — slow handlers (email, third-party calls) make the provider time out and *retry* — now you have three concurrent copies of the same event.
- **Process later** — put the payload on a queue (or a database table — the outbox of the DATABASE module's lesson, the same shape) and handle it in your own time, with retries you control.
- **Dedupe by event id** — the provider's retries (and your own replays) mean **at-least-once delivery**: the same `event.id` may arrive several times. Make processing idempotent — "mark order 42 paid" twice is harmless; "increment order 42's balance" twice is not.

---

## Part 4 — Predict, Then Run

1. ```python
   payload = b'{"order": 1}'
   now = str(int(time.time()))
   sig = sign_payload(payload, now)
   print(verify_webhook(payload, now, sig))                # the happy path
   ```
2. ```python
   print(verify_webhook(payload + b" ", now, sig))         # ONE changed byte
   ```
3. ```python
   old = str(int(time.time()) - 3600)
   print(verify_webhook(payload, old, sign_payload(payload, old)))
   ```
   *(Perfectly signed, perfectly formed — rejected. Why?)*
4. ```python
   new_now = str(int(now) + 60)          # a DIFFERENT timestamp -- same-second would be a false pass
   print(verify_webhook(payload, new_now, sig))            # old signature, FRESH timestamp
   ```
   *(The timestamp+payload pair is signed — can an attacker swap in a fresh timestamp and keep the old signature?)*

<details>
<summary>Answers (open only after committing to a prediction)</summary>

1. `True` — right secret, right payload, fresh timestamp.
2. `False` — the signature covers the payload's exact bytes; one byte changed, verification dies at `compare_digest`. (Lesson 08's tamper demo, receiver edition.)
3. `False` — it's *cryptographically valid* but **stale**: the freshness window (300s) rejects it before the signature even matters. Authenticity ≠ liveness (Part 2).
4. `False` — the timestamp is *inside* the signed material (`timestamp.payload`): swapping it changes the signed bytes, and the attacker has no secret to re-sign with. This is why Part 1 binds both into the HMAC. (Test-engineering note: swap to a timestamp a full minute away — if your test's two timestamps land in the same *second*, the "swap" is identical and falsely passes.)

</details>

---

## Part 5 — Cheat Sheet Summary

| Idea | One-line version |
|---|---|
| **Webhook** | the reverse request: *their* servers POST *your* URL when an event happens |
| The trust problem | an unauthenticated POST claiming to be your provider |
| **The signature** | `HMAC(secret, timestamp + payload)` in a header — lesson 08's machinery, receiver-checked |
| Verify = recompute + `compare_digest` | never trust the presented signature; recompute it |
| **Replay protection** | reject timestamps older than the window (300s) — valid-but-stale dies |
| Timestamp INSIDE the HMAC | swapping it breaks the signature |
| **2xx fast, process later** | quick ack, queue the work — or their retries multiply your events |
| At-least-once delivery | dedupe on event id; make processing idempotent |

---

## Self-Check

- [ ] What is a webhook, and what trust problem does it create that lesson 08's client-side auth doesn't?
- [ ] Why is the timestamp signed *together with* the payload?
- [ ] A webhook with a perfect signature and a one-hour-old timestamp — accepted or refused, and why?
- [ ] Why must the receiver answer 2xx fast — and what happens if it doesn't?
- [ ] What does "at-least-once delivery" demand of your processing code?

---

## 📚 Resources

- **Docs:** [Stripe — webhook signatures](https://docs.stripe.com/webhooks#verify-manually) — the exact scheme Part 1 mirrors
- **Docs:** [GitHub — validating webhook deliveries](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) — the same pattern, another provider
- **Docs:** [`hmac` module](https://docs.python.org/3/library/hmac.html) — `compare_digest`, from lesson 08
- **Article:** [MDN — Securing webhooks](https://developer.mozilla.org/en-US/docs/Web/Security) — the receiver's checklist

---

## 🧠 Try It Yourself

Open `exercises.py`. It follows the parts above in order:

1. Build `sign_payload`/`verify_webhook` and pass the happy path (Part 1).
2. Cause every forgery: changed byte, stale timestamp, timestamp swap — all must refuse (Part 4).
3. Build the receiver's fast-ack: verify → 2xx → queue; measure that the ack isn't blocked by processing (Part 3).
4. Dedupe on event id: deliver the same event twice, process once (Part 3).
5. Point a *real* provider's docs at your verify function and find the differences in their header format.
