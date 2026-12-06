# API Should Retry

Source: api_should_retry

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `should_retry(status: int, method: str) -> bool` — the retry decision table (lesson 10): retry 429 and 5xx always; NEVER retry other 4xx; a timeout (status 0) is retryable only for idempotent methods (GET, PUT, DELETE — not POST).

Expected function
```python
def should_retry(status, method):
    pass
```

Here is a possible program to test your function :
```python
print(should_retry(429, "GET"))
print(should_retry(404, "GET"))
print(should_retry(500, "DELETE"))
print(should_retry(0, "POST"))
print(should_retry(0, "GET"))
```

And its output :
```text
True
False
True
False
True
```
