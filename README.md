# fpgrowth

[![docs](https://github.com/galenseilis/fpgrowth/actions/workflows/docs.yml/badge.svg)](https://galenseilis.github.io/fpgrowth/)
[![tests](https://github.com/galenseilis/fpgrowth/actions/workflows/tests.yml/badge.svg)](https://github.com/galenseilis/fpgrowth/actions/workflows/tests.yml)

A dependency-free, pure-Python implementation of the **FP-Growth** algorithm
for mining frequent itemsets from a transaction database. FP-Growth builds a
compressed prefix tree (the FP-tree) and mines it recursively, avoiding the
candidate-generation step of Apriori.

- Standard library only — no third-party runtime dependencies.
- Importable Python API and a command-line interface.
- Deterministic output and a full test suite, including a brute-force oracle.

**Documentation:** <https://galenseilis.github.io/fpgrowth/>

## Installation

From a checkout:

```console
python3 -m pip install .
# or, for development:
python3 -m pip install -e .
```

This installs the `fpgrowth` package and the `fpgrowth` console script. No
third-party packages are required at runtime (Python 3.11+).

## Quickstart

### Command line

```console
# Relative minimum support (default 0.5); writes MiningResults.txt
fpgrowth -i data.txt

# Explicit threshold and output file
fpgrowth -i data.txt -m 0.5 -o frequent_patterns_data.txt

# Absolute minimum support (at least 3 transactions)
fpgrowth -i data.txt -m 3 -a
```

Without installing, run it from the repository root:

```console
PYTHONPATH=src python3 -m fpgrowth -i data.txt -m 0.5 -o out.txt
```

`-m/--min_supp` is a **relative** support in `[0, 1]` by default; it is
multiplied by the number of transactions to obtain the absolute count. Add
`-a/--absolute` to interpret `-m` as an absolute count instead.

### Python API

```python
from fpgrowth import mine_frequent_itemsets

transactions = [
    {1, 3, 4},
    {2, 3, 5},
    {1, 2, 3, 5},
    {2, 5},
]

patterns = mine_frequent_itemsets(transactions, min_support=0.5)
# {frozenset({1}): 2, frozenset({2}): 3, ..., frozenset({2, 3, 5}): 2}
```

Use `absolute=True` to pass an absolute support count instead of a relative
frequency.

## Input format

The first line is the number of transactions. Every following line is
tab-separated: `transaction_id <TAB> item_count <TAB> space-delimited items`.

```
4
1	3	1 3 4
2	3	2 3 5
3	4	1 2 3 5
4	2	2 5
```

See `data.txt` for a worked example.

## Output format

The result file starts with `|FPs| = <count>` and then lists one itemset per
line as `<items> : <support>`, sorted by size and content:

```
|FPs| = 9
1 : 2
2 : 3
...
2 3 5 : 2
```

## Testing

The test suite uses only the standard library:

```console
python3 -m unittest discover -s tests -t .
```

It compares the miner against an independent brute-force oracle over
randomized databases, so it needs no special setup.

## Profiling

```console
python3 -m cProfile -o data.prof -m fpgrowth -i data.txt
snakeviz data.prof   # requires: pip install snakeviz
```

## Documentation

Full documentation, organized with the [Diátaxis](https://diataxis.fr/)
framework, is published at <https://galenseilis.github.io/fpgrowth/>.

## License

Released under the GNU General Public License v3.0. See [LICENSE](LICENSE).
