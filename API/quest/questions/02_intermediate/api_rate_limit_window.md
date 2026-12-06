# API Rate Limit Window

Source: api_rate_limit_window

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `rate_limit_ok(timestamps: list, now: float, limit: int, window: float) -> bool` — a sliding-window limiter: allowed when the calls within the last `window` seconds (strictly: `ts > now - window`) are FEWER than `limit`. (The caller appends `now` afterwards.)

Expected function
```python
def rate_limit_ok(timestamps, now, limit, window):
    pass
```

Here is a possible program to test your function :
```python
ts = [1.0, 1.5, 2.0]
print(rate_limit_ok(ts, 2.5, limit=3, window=10))    # 3 recent calls: at the limit
print(rate_limit_ok(ts, 2.5, limit=4, window=10))    # room for one more
print(rate_limit_ok(ts, 100.0, limit=3, window=10))  # window slid: all expired
```

And its output :
```text
False
True
True
```
