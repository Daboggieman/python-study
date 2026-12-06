# API Bearer Token

Source: api_bearer_token

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `bearer_token(auth_header: str) -> str | None` that extracts the token from an `Authorization: Bearer <token>` header — or None when the header is missing, doesn't start with `Bearer `, or has no token. (Case-insensitive on the scheme: real clients send `bearer` too.)

Expected function
```python
def bearer_token(auth_header):
    pass
```

Here is a possible program to test your function :
```python
print(bearer_token("Bearer abc123"))
print(bearer_token("bearer xyz"))
print(bearer_token("Basic dXNlcjpwYXNz"))
print(bearer_token(None))
```

And its output :
```text
abc123
xyz
None
None
```
