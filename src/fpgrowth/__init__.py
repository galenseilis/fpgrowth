"""Pure-Python implementation of the FP-Growth frequent itemset miner.

The package exposes a small library API and a command-line interface::

    from fpgrowth import mine_frequent_itemsets

    transactions = [{1, 2, 3}, {1, 2}, {1, 3}]
    patterns = mine_frequent_itemsets(transactions, min_support=0.5)

See :func:`fpgrowth.core.mine_frequent_itemsets` for the algorithm and
:func:`fpgrowth.cli.main` for the CLI entry point.
"""

from __future__ import annotations

from .core import FPNode, FPTree, mine_frequent_itemsets
from .io import (
    format_itemset,
    parse_transaction_line,
    read_database,
    read_transactions,
    write_frequent_itemsets,
)

__version__ = "0.2.0"

__all__ = [
    "FPNode",
    "FPTree",
    "mine_frequent_itemsets",
    "format_itemset",
    "parse_transaction_line",
    "read_database",
    "read_transactions",
    "write_frequent_itemsets",
    "__version__",
]
