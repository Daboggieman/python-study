# API Basic Auth Header

Source: api_basic_auth_header

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `basic_auth_header(user: str, password: str) -> str` building the `Authorization: Basic <base64(user:password)>` header value — the WHOLE value, scheme included. (base64 is encoding, not encryption — the header is safe only inside HTTPS.)

Expected function
```python
def basic_auth_header(user, password):
    pass
```

Here is a possible program to test your function :
```python
print(basic_auth_header("user", "pass"))
```

And its output :
```text
Basic dXNlcjpwYXNz
```
