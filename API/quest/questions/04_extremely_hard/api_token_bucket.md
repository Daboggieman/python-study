# API Token Bucket

Source: api_token_bucket

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write a `TokenBucket` class: `TokenBucket(capacity, refill_rate)` — `refill_rate` tokens per second. Method `try_consume(tokens=1, now=None) -> bool`: refill the bucket based on elapsed time since the last call (tokens = min(capacity, stored + elapsed * rate)), then consume if enough are available (return True); otherwise return False without going negative.

Expected function
```python
class TokenBucket:
    def __init__(self, capacity, refill_rate):
        pass

    def try_consume(self, tokens=1, now=None):
        pass
```

Here is a possible program to test your function :
```python
bucket = TokenBucket(capacity=2, refill_rate=0.5)   # 1 token per 2s
print(bucket.try_consume(now=0.0))    # burst: full bucket
print(bucket.try_consume(now=0.0))    # second burst token
print(bucket.try_consume(now=0.5))    # 0.25 refilled -- not enough
print(bucket.try_consume(now=3.0))    # 1.5 stored + 1.25 refilled -> 1 available
```

And its output :
```text
True
True
False
True
```
