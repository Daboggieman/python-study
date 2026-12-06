# API Sort Whitelist

Source: api_sort_whitelist

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `sort_column(param: str | None) -> str` — the whitelist pattern (values are parameters, STRUCTURE is whitelisted): map `None` (default) and "created" to "created_at", "views" to "views"; anything else raises ValueError. A user-controlled column name must never reach SQL/API unwrapped.

Expected function
```python
def sort_column(param):
    pass
```

Here is a possible program to test your function :
```python
print(sort_column(None))
print(sort_column("views"))
try:
    sort_column("password_hash; --")
except ValueError as e:
    print("refused")
```

And its output :
```text
created_at
views
refused
```
