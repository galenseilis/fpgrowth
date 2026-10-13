# Use the Python API

This guide shows how to call the miner and the file helpers directly from
Python.

## Mine itemsets from in-memory transactions

```python
from fpgrowth import mine_frequent_itemsets

transactions = [
    {1, 3, 4},
    {2, 3, 5},
    {1, 2, 3, 5},
    {2, 5},
]

# Relative support: 50% of transactions.
patterns = mine_frequent_itemsets(transactions, min_support=0.5)

# Absolute support: at least 2 transactions.
patterns = mine_frequent_itemsets(transactions, min_support=2, absolute=True)
```

The return value maps each frequent itemset (a `frozenset`) to its absolute
support count. Only non-empty itemsets that actually occur are returned.

## Use non-integer items

Any hashable object works as an item:

```python
from fpgrowth import mine_frequent_itemsets

transactions = [
    {"bread", "milk"},
    {"bread", "diapers", "beer", "eggs"},
    {"milk", "diapers", "beer", "cola"},
    {"bread", "milk", "diapers", "beer"},
    {"bread", "milk", "diapers", "cola"},
]

patterns = mine_frequent_itemsets(transactions, min_support=0.6)
```

## Read a database file

```python
from fpgrowth import read_database, read_transactions

declared_count, transactions = read_database("data.txt")
transactions = read_transactions("data.txt")          # count discarded
transactions = read_transactions("data.txt", item_parser=str)  # string items
```

## Write results to a file

```python
from fpgrowth import mine_frequent_itemsets, write_frequent_itemsets

patterns = mine_frequent_itemsets(read_transactions("data.txt"), min_support=0.5)
count = write_frequent_itemsets("results.txt", patterns)
```

## Chain the whole pipeline

```python
from fpgrowth import read_transactions, mine_frequent_itemsets, write_frequent_itemsets

transactions = read_transactions("data.txt")
patterns = mine_frequent_itemsets(transactions, min_support=0.5)
write_frequent_itemsets("results.txt", patterns)
```

This is exactly what the command line tool does internally.

## Handle the degenerate zero threshold

A relative `min_support` of `0.0` is allowed but degenerate: the miner can only
report itemsets that occur in the data, so it behaves like an absolute
threshold of `1`. Prefer a positive threshold unless you specifically want every
occurring itemset.

## Error handling

`mine_frequent_itemsets` raises `ValueError` when `absolute=False` and
`min_support` is outside `[0, 1]`. File helpers may raise `OSError` (I/O) or
`ValueError` (malformed lines); see the [API reference](../reference/api.md).
