# skiplistkit

A small, dependency-free sorted map in Python, backed by a skip list.

- insert, lookup and delete in expected O(log n)
- ordered iteration and half-open range queries
- `floor` and `ceiling` lookups
- seedable for reproducible tests

```python
from skiplistkit import SkipList

s = SkipList(seed=1)
for k in (10, 20, 30, 40):
    s[k] = str(k)

list(s.range(15, 40))   # [(20, '20'), (30, '30')]
s.ceiling(25)           # (30, '30')
s.floor(25)             # (20, '20')
```

Run the tests with `python -m unittest`.
