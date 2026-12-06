# API URL Join

Source: api_url_join

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `url_join(base: str, path: str) -> str` that joins a base URL and a path with EXACTLY one slash between them — no matter how the caller supplied them (`https://x.dev/` + `/users`, `https://x.dev` + `users`, both → `https://x.dev/users`).

Expected function
```python
def url_join(base, path):
    pass
```

Here is a possible program to test your function :
```python
print(url_join("https://x.dev/", "/users"))
print(url_join("https://x.dev", "users"))
```

And its output :
```text
https://x.dev/users
https://x.dev/users
```
