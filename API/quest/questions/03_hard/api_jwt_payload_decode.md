# API JWT Payload Decode

Source: api_jwt_payload_decode

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `jwt_payload(token: str) -> dict | None` that DECODES (without verifying — reading, not trusting) the payload of a JWT (`header.payload.signature`, all base64url, no padding). Return the payload dict; None for a malformed token (wrong part count, undecodable, non-JSON).

Expected function
```python
def jwt_payload(token):
    pass
```

Here is a possible program to test your function :
```python
import base64, json
payload = base64.urlsafe_b64encode(json.dumps({"sub": "ana", "exp": 1765000000}).encode()).rstrip(b"=")
token = "eyJhbGciOiJIUzI1NiJ9." + payload.decode() + ".fakesig"
print(jwt_payload(token))
print(jwt_payload("not-a-jwt"))
```

And its output :
```text
{'sub': 'ana', 'exp': 1765000000}
None
```
