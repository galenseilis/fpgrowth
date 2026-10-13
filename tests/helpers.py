"""Shared test helpers: a brute-force oracle and random database generation."""

from __future__ import annotations

import itertools
import random
from typing import Dict, FrozenSet, Iterable, List, Set

Transaction = Set[int]


def brute_force(
    transactions: Iterable[Iterable[int]],
    threshold: float,
) -> Dict[FrozenSet[int], int]:
    """Return every itemset whose absolute support is at least ``threshold``.

    This enumerates all subsets of the item universe and therefore only
    practical for tiny databases. It is used as an independent oracle against
    which the FP-Growth implementation is compared.

    Args:
        transactions: The transaction database.
        threshold: Absolute minimum support count.

    Returns:
        Mapping from itemset to support count for all frequent itemsets.
    """
    transactions = [set(t) for t in transactions]
    items = set()
    for transaction in transactions:
        items.update(transaction)
    items = sorted(items, key=str)

    result: Dict[FrozenSet[int], int] = {}
    for size in range(1, len(items) + 1):
        for combo in itertools.combinations(items, size):
            itemset = frozenset(combo)
            count = sum(1 for transaction in transactions if itemset <= transaction)
            if count >= threshold:
                result[itemset] = count
    return result


def random_databases(
    seed: int = 0,
    trials: int = 100,
    max_transactions: int = 15,
    max_items: int = 7,
    allow_zero_item: bool = False,
) -> List[List[Transaction]]:
    """Generate reproducible random transaction databases for testing.

    Args:
        seed: Seed for the random number generator.
        trials: Number of databases to generate.
        max_transactions: Maximum number of transactions per database.
        max_items: Size of the item universe (items are ``1..max_items``, or
            ``0..max_items-1`` when ``allow_zero_item`` is true).
        allow_zero_item: Whether item ``0`` may appear. Exercises code paths
            that must not rely on item truthiness.

    Returns:
        A list of databases, each a list of sets of integer items.
    """
    rng = random.Random(seed)
    low = 0 if allow_zero_item else 1
    databases: List[List[Transaction]] = []
    for _ in range(trials):
        n_transactions = rng.randint(1, max_transactions)
        database: List[Transaction] = []
        for _ in range(n_transactions):
            size = rng.randint(1, max_items)
            database.append(set(rng.sample(range(low, low + max_items), size)))
        databases.append(database)
    return databases
