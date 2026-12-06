# API Retry Backoff

Source: api_retry_backoff

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `backoff_schedule(base: float, retries: int, cap: float) -> list` — the exponential pauses `base * 2**n` for n in 0..retries-1, each CAPPED at `cap`, rounded to 2 decimals.

Expected function
```python
def backoff_schedule(base, retries, cap):
    pass
```

Here is a possible program to test your function :
```python
print(backoff_schedule(0.2, 4, 1.0))
```

And its output :
```text
[0.2, 0.4, 0.8, 1.0]
```
