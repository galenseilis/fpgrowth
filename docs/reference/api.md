# API reference

The package exposes its public API from the top-level `fpgrowth` namespace:

```python
from fpgrowth import (
    FPNode,
    FPTree,
    mine_frequent_itemsets,
    parse_transaction_line,
    read_database,
    read_transactions,
    format_itemset,
    write_frequent_itemsets,
)
```

## Mining

::: fpgrowth.core.mine_frequent_itemsets

## Tree types

::: fpgrowth.core.FPTree

::: fpgrowth.core.FPNode

## Reading and writing

::: fpgrowth.io.read_database

::: fpgrowth.io.read_transactions

::: fpgrowth.io.parse_transaction_line

::: fpgrowth.io.format_itemset

::: fpgrowth.io.write_frequent_itemsets
