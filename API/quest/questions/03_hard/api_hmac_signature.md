# API HMAC Signature

Source: api_hmac_signature

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `sign_payload(secret: bytes, payload: bytes, timestamp: str) -> str` — the webhook signature: HMAC-SHA256 over `timestamp + b"." + payload`, keyed by the secret, returned as hex. The timestamp is signed TOGETHER with the payload (a timestamp swap must break the signature).

Expected function
```python
def sign_payload(secret, payload, timestamp):
    pass
```

Here is a possible program to test your function :
```python
import hmac, hashlib
secret = b"whsec_test"
sig = sign_payload(secret, b'{"order": 1}', "1000")
print(sig == hmac.new(secret, b'1000.{"order": 1}', hashlib.sha256).hexdigest())
print(len(sig))
```

And its output :
```text
True
64
```
