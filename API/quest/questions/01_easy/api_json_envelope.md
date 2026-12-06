# API JSON Envelope

Source: api_json_envelope

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `ok(data)` and `fail(message)` — the two envelope builders: `ok` returns `{"data": <data>, "error": None}`; `fail` returns `{"data": None, "error": <message>}`. One shape for success, one for failure — the client's error path never guesses.

Expected function
```python
def ok(data):
    pass

def fail(message):
    pass
```

Here is a possible program to test your function :
```python
print(ok([1, 2]))
print(fail("note 5 not found"))
```

And its output :
```text
{'data': [1, 2], 'error': None}
{'data': None, 'error': 'note 5 not found'}
```
