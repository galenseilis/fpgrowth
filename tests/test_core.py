"""Tests for :mod:`fpgrowth.core`."""

from __future__ import annotations

import unittest

from fpgrowth import FPTree, mine_frequent_itemsets

from tests.helpers import brute_force, random_databases


class FPTreeTests(unittest.TestCase):
    """Tests for the FP-tree structure itself."""

    def test_nodes_missing_item_is_empty(self):
        tree = FPTree()
        tree.add_transaction([1, 2, 3])
        self.assertEqual(list(tree.nodes(99)), [])
        self.assertEqual(tree.support(99), 0)

    def test_support_accumulates_shared_prefixes(self):
        tree = FPTree()
        tree.add_transaction([1, 2, 3])
        tree.add_transaction([1, 2, 4])
        tree.add_transaction([1, 5])
        self.assertEqual(tree.support(1), 3)
        self.assertEqual(tree.support(2), 2)
        self.assertEqual(tree.support(3), 1)
        self.assertEqual(tree.support(4), 1)
        self.assertEqual(tree.support(5), 1)

    def test_prefix_paths_are_root_to_node(self):
        tree = FPTree()
        tree.add_transaction([1, 2, 3])
        paths = tree.prefix_paths(3)
        self.assertEqual([[node.item for node in path] for path in paths], [[1, 2, 3]])

    def test_root_node_is_flagged(self):
        tree = FPTree()
        self.assertTrue(tree.root.is_root)
        tree.add_transaction([1])
        child = tree.root.children[1]
        self.assertFalse(child.is_root)


class MineFrequentItemsetsTests(unittest.TestCase):
    """Tests for :func:`fpgrowth.core.mine_frequent_itemsets`."""

    def test_worked_example(self):
        transactions = [
            {1, 3, 4},
            {2, 3, 5},
            {1, 2, 3, 5},
            {2, 5},
        ]
        result = mine_frequent_itemsets(transactions, min_support=0.5)
        expected = {
            frozenset({1}): 2,
            frozenset({2}): 3,
            frozenset({3}): 3,
            frozenset({5}): 3,
            frozenset({1, 3}): 2,
            frozenset({2, 3}): 2,
            frozenset({2, 5}): 3,
            frozenset({3, 5}): 2,
            frozenset({2, 3, 5}): 2,
        }
        self.assertEqual(result, expected)
        self.assertNotIn(frozenset({4}), result)

    def test_matches_brute_force_absolute(self):
        for database in random_databases(seed=1, trials=120):
            for threshold in range(1, len(database) + 2):
                with self.subTest(database=database, threshold=threshold):
                    expected = brute_force(database, threshold)
                    actual = mine_frequent_itemsets(
                        database, min_support=threshold, absolute=True
                    )
                    self.assertEqual(actual, expected)

    def test_matches_brute_force_with_item_zero(self):
        for database in random_databases(seed=7, trials=80, allow_zero_item=True):
            for threshold in range(1, len(database) + 1):
                with self.subTest(database=database, threshold=threshold):
                    expected = brute_force(database, threshold)
                    actual = mine_frequent_itemsets(
                        database, min_support=threshold, absolute=True
                    )
                    self.assertEqual(actual, expected)

    def test_matches_brute_force_relative(self):
        for database in random_databases(seed=3, trials=40, max_transactions=12):
            for numerator in range(1, len(database) + 1):
                min_support = numerator / len(database)
                threshold = min_support * len(database)
                with self.subTest(database=database, min_support=min_support):
                    expected = brute_force(database, threshold)
                    actual = mine_frequent_itemsets(database, min_support=min_support)
                    self.assertEqual(actual, expected)

    def test_zero_min_support_mines_only_occurring_itemsets(self):
        # A relative threshold of 0 is degenerate: no itemset can have support
        # below 0, but FP-Growth still only reports itemsets that actually
        # occur. It therefore behaves like an absolute threshold of 1.
        database = [{4, 5}, {1, 4, 6, 7}, {1, 2, 7}, {6}, {3, 5}, {1, 4, 5, 6, 7}]
        self.assertEqual(
            mine_frequent_itemsets(database, min_support=0.0),
            brute_force(database, 1),
        )

    def test_regression_inconsistent_item_order(self):
        # A previously failing dataset: mining used to produce too-low support
        # for itemsets containing the least frequent item because transactions
        # were inserted in inconsistent order.
        database = [
            {4, 6, 7},
            {4, 7},
            {2, 3, 6, 7, 8},
            {2},
            {1, 3, 4, 5, 6, 7, 8},
            {1, 2, 5},
            {1, 2, 3, 4, 6},
            {1, 3, 5, 6},
            {5, 6, 7},
            {5},
            {1, 2, 3, 4, 6, 7},
            {2, 3, 6},
            {1, 2, 3, 4, 5, 6, 7, 8},
            {2, 3, 5, 6, 8},
            {8, 3, 4, 7},
            {5},
            {1, 2, 3, 4, 5, 7, 8},
            {1, 3, 5, 6, 7, 8},
            {1, 2, 3, 4},
            {3},
            {1, 2, 3, 4, 5},
            {1, 3, 4, 7},
            {1, 2, 3, 4, 5, 6, 7, 8},
            {8, 1, 2, 3},
            {1, 2, 3, 6, 7, 8},
            {2, 3, 5, 7},
            {1, 2, 4, 5, 6, 7},
            {8, 2, 6},
            {1, 2, 3, 4, 5, 6, 7, 8},
        ]
        actual = mine_frequent_itemsets(database, min_support=1, absolute=True)
        expected = brute_force(database, 1)
        self.assertEqual(actual, expected)
        self.assertEqual(actual[frozenset({2, 8})], 9)
        self.assertEqual(actual[frozenset({1, 8})], 8)

    def test_empty_database_returns_empty(self):
        self.assertEqual(mine_frequent_itemsets([]), {})

    def test_no_frequent_items_returns_empty(self):
        self.assertEqual(
            mine_frequent_itemsets([{1}, {2}, {3}], min_support=1.0), {}
        )

    def test_duplicate_items_within_transaction_ignored(self):
        result = mine_frequent_itemsets([{1, 1, 2, 2}, {1, 2}], min_support=1.0)
        self.assertEqual(result[frozenset({1, 2})], 2)

    def test_string_items(self):
        result = mine_frequent_itemsets(
            [{"a", "b"}, {"a", "b"}, {"a"}], min_support=2, absolute=True
        )
        self.assertEqual(result[frozenset({"a"})], 3)
        self.assertEqual(result[frozenset({"a", "b"})], 2)

    def test_invalid_relative_min_support(self):
        with self.assertRaises(ValueError):
            mine_frequent_itemsets([{1, 2}], min_support=1.5)
        with self.assertRaises(ValueError):
            mine_frequent_itemsets([{1, 2}], min_support=-0.1)

    def test_min_support_one_returns_only_universal_itemset(self):
        transactions = [{1, 2, 3}, {1, 2, 3}, {1, 2}]
        result = mine_frequent_itemsets(transactions, min_support=1.0)
        expected = {
            frozenset({1}): 3,
            frozenset({2}): 3,
            frozenset({1, 2}): 3,
        }
        self.assertEqual(result, expected)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
