"""Reading and writing transaction databases and mining results.

The transaction database format used throughout this project is a plain text
file:

* The **first line** is a single integer: the number of transactions.
* Every **subsequent line** describes one transaction and has three
  tab-separated fields:

  1. the transaction id (an integer),
  2. the number of items in the transaction,
  3. the items themselves, separated by single spaces.

Example::

    4
    1\t3\t1 3 4
    2\t3\t2 3 5
    3\t4\t1 2 3 5
    4\t2\t2 5

The mining result file starts with a ``|FPs| = <count>`` line followed by one
line per frequent itemset, formatted as ``<items> : <support>`` where
``<items>`` are separated by spaces.
"""

from __future__ import annotations

import os
from typing import Callable, Dict, FrozenSet, Hashable, Iterable, List, Mapping, Tuple

__all__ = [
    "parse_transaction_line",
    "read_database",
    "read_transactions",
    "format_itemset",
    "write_frequent_itemsets",
]


def parse_transaction_line(
    line: str,
    item_parser: Callable[[str], Hashable] = int,
) -> Tuple[int, int, FrozenSet[Hashable]]:
    """Parse one transaction line from a transaction database file.

    Args:
        line: A single line such as ``"1\\t3\\t1 3 4"``. A trailing newline is
            ignored.
        item_parser: Callable converting each item token to an item. Defaults to
            :class:`int`.

    Returns:
        A tuple ``(transaction_id, item_count, items)`` where ``items`` is a
        :class:`frozenset`.

    Raises:
        ValueError: If the line does not have exactly three tab-separated
            fields or the id/count fields are not integers.
    """
    fields = line.rstrip("\n").split("\t")
    if len(fields) != 3:
        raise ValueError(
            "expected 3 tab-separated fields "
            "(transaction id, item count, items); got {!r}".format(line)
        )
    transaction_id = int(fields[0])
    item_count = int(fields[1])
    items = frozenset(item_parser(token) for token in fields[2].split(" ") if token)
    return transaction_id, item_count, items


def read_database(
    path: str,
    item_parser: Callable[[str], Hashable] = int,
) -> Tuple[int, List[FrozenSet[Hashable]]]:
    """Read a transaction database file in full.

    Args:
        path: Path to the transaction database file.
        item_parser: Callable converting each item token to an item.

    Returns:
        A tuple ``(declared_count, transactions)``. ``declared_count`` is the
        integer read from the first line; ``transactions`` is the list of
        parsed transactions. The two are not required to agree.
    """
    with open(path, "r", encoding="utf-8") as handle:
        declared_count = int(handle.readline().rstrip("\n"))
        transactions = [
            parse_transaction_line(line, item_parser=item_parser)[2]
            for line in handle
            if line.strip()
        ]
    return declared_count, transactions


def read_transactions(
    path: str,
    item_parser: Callable[[str], Hashable] = int,
) -> List[FrozenSet[Hashable]]:
    """Read only the transactions from a transaction database file.

    This is a convenience wrapper around :func:`read_database` that discards
    the declared transaction count.

    Args:
        path: Path to the transaction database file.
        item_parser: Callable converting each item token to an item.

    Returns:
        The list of parsed transactions.
    """
    return read_database(path, item_parser=item_parser)[1]


def format_itemset(itemset: Iterable[Hashable]) -> str:
    """Render an itemset as a stable, space-separated string.

    Items are ordered by their string representation so that output is
    deterministic across runs and independent of set iteration order.

    Args:
        itemset: The items to render.

    Returns:
        The items joined by single spaces.
    """
    return " ".join(sorted((str(item) for item in itemset)))


def write_frequent_itemsets(
    path: str,
    itemsets: Mapping[FrozenSet[Hashable], int],
) -> int:
    """Write frequent itemsets and their supports to a text file.

    The first line is ``|FPs| = <count>``. Each following line is
    ``<items> : <support>``. Lines are sorted by itemset size and then by
    their rendered text so that the file is deterministic.

    Args:
        path: Destination file path. Parent directories are created if needed.
        itemsets: Mapping from itemset (a :class:`frozenset`) to its absolute
            support count.

    Returns:
        The number of itemsets written.
    """
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    rendered = [
        (sorted(str(item) for item in itemset), support)
        for itemset, support in itemsets.items()
    ]
    rendered.sort(key=lambda pair: (len(pair[0]), pair[0]))

    with open(path, "w", encoding="utf-8") as handle:
        handle.write("|FPs| = {}\n".format(len(rendered)))
        for items, support in rendered:
            handle.write("{} : {}\n".format(" ".join(items), support))
    return len(rendered)
