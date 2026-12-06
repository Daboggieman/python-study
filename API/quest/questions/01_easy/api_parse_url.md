# API Parse URL

Source: api_parse_url

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `parse_url(url) -> tuple` that returns `(scheme, host, path, query)` for a URL, using `urllib.parse.urlparse`. The query is the raw string (not parsed into lists).

Expected function
```python
def parse_url(url):
    pass
```

Here is a possible program to test your function :
```python
print(parse_url("https://api.x.dev:8443/v2/users/7?fields=name"))
```

And its output :
```text
('https', 'api.x.dev:8443', '/v2/users/7', 'fields=name')
```
