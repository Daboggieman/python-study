# DB Transaction Transfer

Source: db_transaction_transfer

Files to submit
- solution.py

Allowed functions
- --allow-builtin

Instructions
Write `transfer(conn, src, dst, amount)` moving `amount` between rows of `accounts (id, balance)` — debit + credit inside ONE `with conn:` block (atomic). If `src`'s balance is less than `amount`, raise `ValueError` INSIDE the `with` block (so the debit rolls back) and let it propagate. Return `(src_balance, dst_balance)` after the operation.

Expected function
```python
def transfer(conn, src, dst, amount):
    pass
```

Here is a possible program to test your function :
```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER)")
conn.execute("INSERT INTO accounts VALUES (1, 100), (2, 0)")
print(transfer(conn, 1, 2, 50))
try:
    transfer(conn, 2, 1, 200)
except ValueError:
    print("refused")
print(transfer(conn, 2, 1, 50))
```

And its output :
```text
(50, 50)
refused
(0, 100)
```
