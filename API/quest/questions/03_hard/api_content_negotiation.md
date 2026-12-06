# API Content Negotiation

Source: api_content_negotiation

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `negotiate(accept: str, available: list) -> str | None` — parse an `Accept` header's comma-separated types (each may carry `;q=<weight>`, default q=1) and return the best AVAILABLE type: highest q wins; q=0 means "never"; a type NOT in `available` is skipped; return None when nothing acceptable remains.

Expected function
```python
def negotiate(accept, available):
    pass
```

Here is a possible program to test your function :
```python
print(negotiate("text/html;q=0.5, application/json", ["application/json", "text/html"]))
print(negotiate("application/xml;q=1", ["application/json"]))
print(negotiate("application/json;q=0", ["application/json"]))
```

And its output :
```text
application/json
None
None
```
