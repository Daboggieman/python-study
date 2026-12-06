# API Pagination Offset

Source: api_pagination_offset

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `offset_page(page: int, size: int) -> tuple` returning the SQL-side `(limit, offset)` for page-based pagination (page starts at 1): `limit=size`, `offset=(page-1)*size`. A page below 1 must raise ValueError.

Expected function
```python
def offset_page(page, size):
    pass
```

Here is a possible program to test your function :
```python
print(offset_page(1, 20))
print(offset_page(3, 20))
```

And its output :
```text
(20, 0)
(20, 40)
```
