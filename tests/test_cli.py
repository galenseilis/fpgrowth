"""Tests for :mod:`fpgrowth.cli`."""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

import fpgrowth
from fpgrowth.cli import build_parser, main

_SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(fpgrowth.__file__)))


class CliParserTests(unittest.TestCase):
    """Tests for argument parsing."""

    def test_requires_input_file(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                build_parser().parse_args([])

    def test_defaults(self):
        args = build_parser().parse_args(["-i", "data.txt"])
        self.assertEqual(args.out_file, "MiningResults.txt")
        self.assertEqual(args.min_supp, 0.5)
        self.assertFalse(args.absolute)

    def test_absolute_flag(self):
        args = build_parser().parse_args(["-i", "data.txt", "-m", "3", "-a"])
        self.assertTrue(args.absolute)
        self.assertEqual(args.min_supp, 3.0)


class CliMainTests(unittest.TestCase):
    """End-to-end tests for :func:`fpgrowth.cli.main`."""

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.in_file = os.path.join(self._dir.name, "data.txt")
        self.out_file = os.path.join(self._dir.name, "out.txt")
        with open(self.in_file, "w", encoding="utf-8") as handle:
            handle.write("4\n")
            handle.write("1\t3\t1 3 4\n")
            handle.write("2\t3\t2 3 5\n")
            handle.write("3\t4\t1 2 3 5\n")
            handle.write("4\t2\t2 5\n")

    def tearDown(self):
        self._dir.cleanup()

    def test_main_writes_results(self):
        with contextlib.redirect_stdout(io.StringIO()):
            exit_code = main(["-i", self.in_file, "-o", self.out_file, "-m", "0.5"])
        self.assertEqual(exit_code, 0)
        with open(self.out_file, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        self.assertEqual(lines[0], "|FPs| = 9")
        self.assertIn("2 3 5 : 2", lines)

    def test_invalid_min_support_raises(self):
        with self.assertRaises(ValueError):
            with contextlib.redirect_stdout(io.StringIO()):
                main(["-i", self.in_file, "-m", "2.0"])

    def test_absolute_min_support(self):
        with contextlib.redirect_stdout(io.StringIO()):
            exit_code = main(
                ["-i", self.in_file, "-o", self.out_file, "-m", "3", "-a"]
            )
        self.assertEqual(exit_code, 0)
        with open(self.out_file, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        self.assertEqual(lines[0], "|FPs| = 4")
        self.assertIn("2 5 : 3", lines)
        self.assertNotIn("2 3 5 : 2", lines)

    def test_negative_absolute_min_support_raises(self):
        with self.assertRaises(ValueError):
            with contextlib.redirect_stdout(io.StringIO()):
                main(["-i", self.in_file, "-m", "-1", "-a"])

    def test_module_entry_point(self):
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join(
            filter(None, [_SRC_DIR, env.get("PYTHONPATH", "")])
        )
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "fpgrowth",
                "-i",
                self.in_file,
                "-o",
                self.out_file,
                "-m",
                "0.5",
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
