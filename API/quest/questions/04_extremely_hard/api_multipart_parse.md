# API Multipart Parse

Source: api_multipart_parse

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `parse_multipart(body: bytes, boundary: str) -> list` that parses a `multipart/form-data` body into `[{"name": ..., "filename": ..., "value": bytes}, ...]` — split on `--boundary`, for each part parse the `Content-Disposition` header's `name` (and optional `filename`), and the raw bytes after the blank line as the value. Strip the trailing CRLF of each part. `filename` is None for plain fields.

Expected function
```python
def parse_multipart(body, boundary):
    pass
```

Here is a possible program to test your function :
```python
body = (b"--XX\r\n"
        b'Content-Disposition: form-data; name="field1"\r\n'
        b"\r\n"
        b"value1\r\n"
        b"--XX\r\n"
        b'Content-Disposition: form-data; name="file1"; filename="a.txt"\r\n'
        b"\r\n"
        b"file-bytes\r\n"
        b"--XX--\r\n")
parts = parse_multipart(body, "XX")
print([(p["name"], p["filename"], p["value"]) for p in parts])
```

And its output :
```text
[('field1', None, b'value1'), ('file1', 'a.txt', b'file-bytes')]
```
