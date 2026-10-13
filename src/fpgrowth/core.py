"""Core data structures and mining routines for the FP-Growth algorithm.

FP-Growth (frequent pattern growth) mines the complete set of frequent
itemsets from a transaction database without generating candidate itemsets.
It does so in two phases:

1. **Build a compressed prefix tree.** Every transaction is inserted into an
   FP-tree exactly once, and transactions that share a prefix share tree
   nodes. Each node stores how many transactions passed through it, so the
   tree is a lossless summary of the database.
2. **Mine conditional FP-trees.** For each frequent item, the algorithm
   collects that item's prefix paths, builds a smaller *conditional* FP-tree
   from them, and recurses.

This module contains only the algorithm and the tree types. File parsing and
serialization live in :mod:`fpgrowth.io`; the command line lives in
:mod:`fpgrowth.cli`.

The public API is :func:`mine_frequent_itemsets` together with the
:class:`FPTree` and :class:`FPNode` types.
"""

from __future__ import annotations

from collections import Counter
from typing import Dict, FrozenSet, Hashable, Iterable, Iterator, List, Optional, Set

__all__ = ["FPNode", "FPTree", "mine_frequent_itemsets"]


class FPNode:
    """A single node of an FP-tree.

    A node stores an item label, the number of transactions routed through it,
    a pointer to its parent, a mapping of its children keyed by item, and a
    link to the next node in the tree that carries the same item. The chain of
    same-item links is called the *node links*; it lets the mining routine
    visit every occurrence of an item without walking the entire tree.

    Args:
        item: The item label stored in this node. The root uses ``None``.
        count: Number of transactions routed through this node.
        parent: The parent node, or ``None`` for the root.

    Attributes:
        item: The item label stored in this node.
        count: Number of transactions routed through this node.
        parent: The parent node, or ``None`` for the root.
        children: Mapping from item label to the child :class:`FPNode`.
        link: Next node in the same-item link chain, or ``None``.
    """

    __slots__ = ("item", "count", "parent", "children", "link")

    def __init__(self, item: Hashable, count: int = 1, parent: Optional["FPNode"] = None):
        self.item = item
        self.count = count
        self.parent = parent
        self.children: Dict[Hashable, "FPNode"] = {}
        self.link: Optional["FPNode"] = None

    @property
    def is_root(self) -> bool:
        """bool: ``True`` when this node is the tree root (carries no item)."""
        return self.item is None

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return "FPNode(item={!r}, count={!r})".format(self.item, self.count)


class FPTree:
    """A prefix tree over transactions with per-item node-link chains.

    Build a tree by calling :meth:`add_transaction` for every transaction.
    Each transaction must already be sorted in the *global item order*
    (conventionally descending support, with ties broken deterministically).
    Applying one consistent order to every transaction is what allows
    transactions to share prefixes; it is also what makes the conditional
    trees produced during mining correct.

    Attributes:
        root: The root :class:`FPNode`.
        header: Mapping from item to the first node of that item's link chain.
    """

    def __init__(self) -> None:
        self.root = FPNode(None, 0, None)
        self.header: Dict[Hashable, FPNode] = {}
        self._tail: Dict[Hashable, FPNode] = {}

    def add_transaction(self, items: Iterable[Hashable], count: int = 1) -> None:
        """Insert a single transaction into the tree.

        Args:
            items: Items already sorted in the global item order.
            count: Weight of the transaction. ``1`` for a normal transaction;
                larger values are used when inserting weighted prefix paths
                while building conditional trees.
        """
        node = self.root
        for item in items:
            child = node.children.get(item)
            if child is None:
                child = FPNode(item, count, node)
                node.children[item] = child
                self._register(child)
            else:
                child.count += count
            node = child

    def _register(self, node: FPNode) -> None:
        """Append a newly created node to its item's link chain."""
        item = node.item
        tail = self._tail.get(item)
        if tail is None:
            self.header[item] = node
        else:
            tail.link = node
        self._tail[item] = node

    def nodes(self, item: Hashable) -> Iterator[FPNode]:
        """Iterate over every node in the tree labelled with ``item``.

        Args:
            item: The item to search for.

        Yields:
            Each :class:`FPNode` whose ``item`` equals ``item``, following the
            node links. Yields nothing when the item is absent from the tree.
        """
        node = self.header.get(item)
        while node is not None:
            yield node
            node = node.link

    def support(self, item: Hashable) -> int:
        """Return the total count of every node labelled with ``item``.

        Args:
            item: The item to measure.

        Returns:
            The summed ``count`` of all matching nodes, or ``0`` if the item is
            not present.
        """
        return sum(node.count for node in self.nodes(item))

    def prefix_paths(self, item: Hashable) -> List[List[FPNode]]:
        """Return the prefix paths of ``item``.

        A prefix path is the sequence of nodes from the root down to a node
        labelled ``item`` (the root is excluded, ``item``'s node is the last
        element). One path is returned per occurrence of ``item``.

        Args:
            item: The item whose prefix paths are wanted.

        Returns:
            A list of paths, each a list of :class:`FPNode` ordered from the
            root's child down to the matching node.
        """
        paths: List[List[FPNode]] = []
        for node in self.nodes(item):
            path: List[FPNode] = []
            while node is not None and not node.is_root:
                path.append(node)
                node = node.parent
            path.reverse()
            paths.append(path)
        return paths


def _order_key(item: Hashable) -> str:
    """Return a deterministic, type-agnostic sort key for tie-breaking."""
    return str(item)


def mine_frequent_itemsets(
    transactions: Iterable[Iterable[Hashable]],
    min_support: float = 0.5,
    *,
    absolute: bool = False,
) -> Dict[FrozenSet[Hashable], int]:
    """Mine every frequent itemset in ``transactions`` with FP-Growth.

    Args:
        transactions: An iterable of transactions, each an iterable of items.
            Duplicate items within a transaction are ignored. Items may be any
            hashable objects, though integers and strings are typical.
        min_support: The minimum support threshold. By default this is a
            *relative* frequency in ``[0, 1]`` and is multiplied by the number
            of transactions to obtain an absolute count. When ``absolute`` is
            ``True`` it is interpreted directly as an absolute count.
        absolute: When ``True``, treat ``min_support`` as an absolute count
            rather than a relative frequency.

    Returns:
        A dictionary mapping each frequent itemset (a :class:`frozenset`) to
        its absolute support count. Only non-empty itemsets are returned. An
        empty dictionary means no itemset met the threshold.

    Raises:
        ValueError: If ``absolute`` is ``False`` and ``min_support`` is outside
            the closed interval ``[0, 1]``.

    Examples:
        >>> mine_frequent_itemsets([{1, 2}, {1, 3}, {1, 2, 3}], 2 / 3, absolute=True)
        {frozenset({1}): 3, frozenset({3}): 2, frozenset({1, 3}): 2, frozenset({2}): 2, frozenset({1, 2}): 2}
    """
    transactions = [frozenset(t) for t in transactions]

    if absolute:
        threshold: float = min_support
    else:
        if not 0.0 <= min_support <= 1.0:
            raise ValueError(
                "min_support must be a relative frequency between 0 and 1 when "
                "absolute=False; got {!r}".format(min_support)
            )
        threshold = min_support * len(transactions)

    if not transactions:
        return {}

    item_counts: Counter = Counter()
    for transaction in transactions:
        item_counts.update(transaction)

    frequent_items = {
        item: count for item, count in item_counts.items() if count >= threshold
    }
    if not frequent_items:
        return {}

    order = {
        item: rank
        for rank, item in enumerate(
            sorted(
                frequent_items,
                key=lambda item: (-frequent_items[item], _order_key(item)),
            )
        )
    }

    tree = FPTree()
    for transaction in transactions:
        items = sorted(
            (item for item in transaction if item in frequent_items),
            key=order.__getitem__,
        )
        if items:
            tree.add_transaction(items)

    results: Dict[FrozenSet[Hashable], int] = {}
    _mine(tree, threshold, frozenset(), results)
    return results


def _conditional_tree(tree: FPTree, item: Hashable, threshold: float) -> FPTree:
    """Build the conditional FP-tree of ``item``.

    The conditional tree is built from the prefix paths of ``item``. Each path
    is inserted with a weight equal to the count of ``item``'s node at the end
    of that path, and items whose conditional support falls below ``threshold``
    are pruned.

    Args:
        tree: The FP-tree to project.
        item: The item whose conditional tree is wanted.
        threshold: Absolute minimum support.

    Returns:
        A new :class:`FPTree`. Its ``header`` is empty when no conditional item
        meets the threshold.
    """
    paths = tree.prefix_paths(item)

    conditional_counts: Counter = Counter()
    for path in paths:
        weight = path[-1].count
        for node in path[:-1]:
            conditional_counts[node.item] += weight

    frequent = {i for i, count in conditional_counts.items() if count >= threshold}
    if not frequent:
        return FPTree()

    projected = FPTree()
    for path in paths:
        weight = path[-1].count
        items = [node.item for node in path[:-1] if node.item in frequent]
        if items:
            projected.add_transaction(items, weight)
    return projected


def _mine(
    tree: FPTree,
    threshold: float,
    suffix: FrozenSet[Hashable],
    results: Dict[FrozenSet[Hashable], int],
) -> None:
    """Recursively mine a (conditional) FP-tree, populating ``results``.

    Args:
        tree: The current FP-tree (the initial tree or a conditional tree).
        threshold: Absolute minimum support.
        suffix: Items already chosen on the path from the root of the recursion.
        results: Accumulator mapping itemsets to support counts.
    """
    for item in list(tree.header):
        support = tree.support(item)
        if support < threshold or item in suffix:
            continue
        itemset = suffix | {item}
        results[frozenset(itemset)] = support
        conditional = _conditional_tree(tree, item, threshold)
        if conditional.header:
            _mine(conditional, threshold, itemset, results)
