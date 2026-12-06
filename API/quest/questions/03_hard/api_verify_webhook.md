# API Verify Webhook

Source: api_verify_webhook

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `verify_webhook(secret: bytes, payload: bytes, timestamp: str, presented_sig: str, now: float, tolerance: int = 300) -> bool` — the receiver's check, in order: (1) freshness — `|now - int(timestamp)| > tolerance` → False BEFORE any signature work (replay protection); (2) recompute the signature; (3) `hmac.compare_digest` — never `==`.

Expected function
```python
def verify_webhook(secret, payload, timestamp, presented_sig, now, tolerance=300):
    pass
```

Here is a possible program to test your function :
```python
import hashlib, hmac
secret = b"whsec_test"
payload = b'{"order": 1}'
ts = "1765000000"
sig = hmac.new(secret, ts.encode() + b"." + payload, hashlib.sha256).hexdigest()
print(verify_webhook(secret, payload, ts, sig, now=1765000100))
print(verify_webhook(secret, payload, ts, sig, now=1765000400))          # stale: > 300s
print(verify_webhook(secret, payload + b" ", ts, sig, now=1765000100))   # tampered
```

And its output :
```text
True
False
False
```
