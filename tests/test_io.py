"""Tests for :mod:`fpgrowth.io`."""

from __future__ import annotations

import os
import tempfile
import unittest

from fpgrowth import (
    format_itemset,
    parse_transaction_line,
    read_database,
    read_transactions,
    write_frequent_itemsets,
)


class ParseTransactionLineTests(unittest.TestCase):
    """Tests for :func:`fpgrowth.io.parse_transaction_line`."""

    def test_parses_three_fields(self):
        transaction_id, count, items = parse_transaction_line("1\t3\t1 3 4\n")
        self.assertEqual(transaction_id, 1)
        self.assertEqual(count, 3)
        self.assertEqual(items, frozenset({1, 3, 4}))

    def test_custom_item_parser(self):
        _, _, items = parse_transaction_line("2\t2\ta b", item_parser=str)
        self.assertEqual(items, frozenset({"a", "b"}))

    def test_rejects_wrong_field_count(self):
        with self.assertRaises(ValueError):
            parse_transaction_line("1 3 1 3 4")


class ReadDatabaseTests(unittest.TestCase):
    """Tests for reading transaction databases."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._dir.name, "data.txt")
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("4\n")
            handle.write("1\t3\t1 3 4\n")
            handle.write("2\t3\t2 3 5\n")
            handle.write("3\t4\t1 2 3 5\n")
            handle.write("4\t2\t2 5\n")

    def tearDown(self):
        self._dir.cleanup()

    def test_read_database(self):
        declared, transactions = read_database(self.path)
        self.assertEqual(declared, 4)
        self.assertEqual(
            transactions,
            [
                frozenset({1, 3, 4}),
                frozenset({2, 3, 5}),
                frozenset({1, 2, 3, 5}),
                frozenset({2, 5}),
            ],
        )

    def test_read_transactions_matches_read_database(self):
        self.assertEqual(
            read_transactions(self.path), read_database(self.path)[1]
        )

    def test_blank_lines_ignored(self):
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write("\n")
        _, transactions = read_database(self.path)
        self.assertEqual(len(transactions), 4)


class WriteFrequentItemsetsTests(unittest.TestCase):
    """Tests for :func:`fpgrowth.io.write_frequent_itemsets`."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self._dir.cleanup()

    def test_writes_count_and_sorted_lines(self):
        path = os.path.join(self._dir.name, "out.txt")
        itemsets = {
            frozenset({2, 1}): 5,
            frozenset({1}): 7,
            frozenset({3}): 6,
        }
        count = write_frequent_itemsets(path, itemsets)
        self.assertEqual(count, 3)
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        self.assertEqual(lines[0], "|FPs| = 3")
        self.assertEqual(lines[1], "1 : 7")
        self.assertEqual(lines[2], "3 : 6")
        self.assertEqual(lines[3], "1 2 : 5")

    def test_creates_parent_directories(self):
        path = os.path.join(self._dir.name, "nested", "deeper", "out.txt")
        write_frequent_itemsets(path, {frozenset({1}): 1})
        self.assertTrue(os.path.exists(path))

    def test_empty_itemsets(self):
        path = os.path.join(self._dir.name, "empty.txt")
        count = write_frequent_itemsets(path, {})
        self.assertEqual(count, 0)
        with open(path, "r", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "|FPs| = 0\n")


class FormatItemsetTests(unittest.TestCase):
    """Tests for :func:`fpgrowth.io.format_itemset`."""

    def test_sorted_and_space_separated(self):
        self.assertEqual(format_itemset({3, 1, 2}), "1 2 3")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
