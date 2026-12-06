# API ETag 304

Source: api_etag_304

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `etag_of(payload: dict) -> str` (sha256 of the sorted-keys JSON, first 16 hex chars) and `should_304(payload: dict, if_none_match: str | None) -> bool` — True only when the client's `If-None-Match` equals the payload's CURRENT etag (then the server answers 304 Not Modified with no body).

Expected function
```python
def etag_of(payload):
    pass

def should_304(payload, if_none_match):
    pass
```

Here is a possible program to test your function :
```python
body = {"id": 1, "title": "hello"}
tag = etag_of(body)
print(should_304(body, tag))
print(should_304({**body, "title": "changed"}, tag))
print(should_304(body, None))
```

And its output :
```text
True
False
False
```
