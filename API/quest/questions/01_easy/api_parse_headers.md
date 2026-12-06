# API Parse Headers

Source: api_parse_headers

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `parse_headers(raw: str) -> dict` that parses raw header text — one `Name: value` per line — into a dict with STRIPPED keys and values (no stray spaces). Skip empty lines.

Expected function
```python
def parse_headers(raw):
    pass
```

Here is a possible program to test your function :
```python
raw = "Content-Type: application/json\nHost: x.dev\n"
print(parse_headers(raw))
```

And its output :
```text
{'Content-Type': 'application/json', 'Host': 'x.dev'}
```
