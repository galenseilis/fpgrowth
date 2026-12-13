"""Command-line interface for the FP-Growth miner.

This module exposes :func:`main`, which is also installed as the ``fpgrowth``
console script and invoked by ``python -m fpgrowth``.
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__
from .core import mine_frequent_itemsets
from .io import read_database, write_frequent_itemsets

__all__ = ["build_parser", "main"]

_DESCRIPTION = """A CLI that performs the FP-Growth pattern learning algorithm.

This program expects an input text file with a particular format. The first
line of the input file should be the number of transactions in the transaction
database. All subsequent lines are expected to have a tab-delimited format
where the first column is the transaction ID, the second column is the number
of items in the transaction, and the third column is a space-delimited set of
items. Failure to format the input file correctly may result in errors or
unexpected behaviour."""


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the command-line interface.

    Returns:
        A configured :class:`argparse.ArgumentParser`.
    """
    parser = argparse.ArgumentParser(
        prog="fpgrowth",
        description=_DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version="%(prog)s {}".format(__version__),
    )
    required = parser.add_argument_group("required arguments")
    required.add_argument(
        "-i",
        "--in_file",
        type=str,
        required=True,
        help="Input data file.",
    )
    parser.add_argument(
        "-o",
        "--out_file",
        type=str,
        default="MiningResults.txt",
        help="Output results file. (default='MiningResults.txt')",
    )
    parser.add_argument(
        "-m",
        "--min_supp",
        type=float,
        default=0.5,
        help="Minimum support threshold. Relative frequency between 0 and 1, "
        "or an absolute count with --absolute. (default=0.5)",
    )
    parser.add_argument(
        "-a",
        "--absolute",
        action="store_true",
        help="Interpret --min_supp as an absolute support count instead of a "
        "relative frequency.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Run the FP-Growth command-line interface.

    Args:
        argv: Argument list to parse. Defaults to :data:`sys.argv[1:]` when
            ``None``.

    Returns:
        ``0`` on success.

    Raises:
        ValueError: If ``--min_supp`` is outside ``[0, 1]`` (relative mode) or
            negative (absolute mode).
        OSError: If the input file cannot be read.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.absolute:
        if args.min_supp < 0:
            raise ValueError(
                "--min_supp must be a non-negative count when --absolute is set; "
                "got {!r}".format(args.min_supp)
            )
    elif not 0.0 <= args.min_supp <= 1.0:
        raise ValueError(
            "--min_supp must be a relative frequency between 0 and 1; got {!r}".format(
                args.min_supp
            )
        )

    print("Reading transactions from {!r}...".format(args.in_file))
    _, transactions = read_database(args.in_file)

    print(
        "Mining frequent patterns with min_supp={}{}...".format(
            args.min_supp, " (absolute)" if args.absolute else ""
        )
    )
    itemsets = mine_frequent_itemsets(
        transactions, args.min_supp, absolute=args.absolute
    )

    print("Writing frequent patterns to {!r}...".format(args.out_file))
    count = write_frequent_itemsets(args.out_file, itemsets)
    print("|FPs| = {}".format(count))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
