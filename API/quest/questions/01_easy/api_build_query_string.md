# API Build Query String

Source: api_build_query_string

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `build_query(params: dict) -> str` that turns a dict into a URL query string using `urllib.parse.urlencode` — values encoded, never glued (a value containing `&` or spaces must survive the round trip).

Expected function
```python
def build_query(params):
    pass
```

Here is a possible program to test your function :
```python
print(build_query({"q": "cats & dogs", "page": 2}))
```

And its output :
```text
q=cats+%26+dogs&page=2
```
