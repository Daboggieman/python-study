# API Route Dispatch

Source: api_route_dispatch

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `dispatch(routes: dict, method: str, path: str) -> str` — a tiny router. `routes` maps `"METHOD /path"` (exact) to a handler name. Return the handler name on a match; `"404"` when no route has that path; `"405"` when the path exists but with a different method.

Expected function
```python
def dispatch(routes, method, path):
    pass
```

Here is a possible program to test your function :
```python
routes = {"GET /notes": "list_notes", "POST /notes": "create_note", "GET /notes/1": "get_note"}
print(dispatch(routes, "GET", "/notes"))
print(dispatch(routes, "PUT", "/notes"))
print(dispatch(routes, "GET", "/users"))
```

And its output :
```text
list_notes
405
404
```
