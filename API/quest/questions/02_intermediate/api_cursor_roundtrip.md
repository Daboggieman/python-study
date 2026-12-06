# API Cursor Roundtrip

Source: api_cursor_roundtrip

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `make_cursor(last_id: int) -> str` (base64url of a JSON {"id": ...}, no padding) and `read_cursor(cursor) -> int | None` (returns None for garbage — never crashes, the caller answers 400). Opaque to the client, structured inside.

Expected function
```python
def make_cursor(last_id):
    pass

def read_cursor(cursor):
    pass
```

Here is a possible program to test your function :
```python
c = make_cursor(1234)
print(read_cursor(c))
print(read_cursor("garbage"))
```

And its output :
```text
1234
None
```
