# API Next Page Link

Source: api_next_page_link

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `next_page_link(base: str, items: list, size: int) -> str | None` — the pagination link from a page of dicts (each has "id", ascending): when the page has `size` items there may be more — return `base + "?after=<last id>"`; a short page means DONE — return None.

Expected function
```python
def next_page_link(base, items, size):
    pass
```

Here is a possible program to test your function :
```python
full = [{"id": i} for i in range(1, 4)]
tail = [{"id": 9}]
print(next_page_link("https://x.dev/items", full, 3))
print(next_page_link("https://x.dev/items", tail, 3))
```

And its output :
```text
https://x.dev/items?after=3
None
```
