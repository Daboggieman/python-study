# API Is JSON Response

Source: api_is_json_response

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `is_json_response(content_type: str) -> bool` — True when the Content-Type header says JSON (it may carry parameters, e.g. `"application/json; charset=utf-8"`). The habit: check BEFORE parsing (an HTML error page is not JSON).

Expected function
```python
def is_json_response(content_type):
    pass
```

Here is a possible program to test your function :
```python
print(is_json_response("application/json; charset=utf-8"))
print(is_json_response("text/html; charset=utf-8"))
```

And its output :
```text
True
False
```
