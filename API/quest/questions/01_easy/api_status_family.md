# API Status Family

Source: api_status_family

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `status_family(code: int) -> str` mapping a status code to its family's meaning: `"success"` (2xx), `"redirect"` (3xx), `"client_error"` (4xx), `"server_error"` (5xx), `"informational"` (1xx), and `"unknown"` for anything else.

Expected function
```python
def status_family(code):
    pass
```

Here is a possible program to test your function :
```python
print(status_family(201))
print(status_family(404))
print(status_family(500))
```

And its output :
```text
success
client_error
server_error
```
