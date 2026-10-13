# fpgrowth

A dependency-free, pure-Python implementation of the **FP-Growth** algorithm
for mining frequent itemsets from a transaction database.

FP-Growth (frequent pattern growth) discovers every itemset whose support meets
a threshold without the candidate-generation step used by Apriori. It builds a
compressed prefix tree — the *FP-tree* — and mines it recursively.

## Features

- **Standard library only.** No third-party packages are required at runtime.
- **Two interfaces.** A `fpgrowth` command-line tool and an importable Python
  API.
- **Correct by construction.** The test suite compares the miner against an
  independent brute-force oracle over randomized databases.
- **Deterministic.** The same input always produces the same output ordering.

## Where to start

This documentation follows the [Diátaxis](https://diataxis.fr/) framework, so
each section serves a different need:

- **Tutorials** — learning-oriented lessons. Start with
  [Getting started](tutorials/getting-started.md).
- **How-to guides** — task-oriented recipes. See
  [Run the command line tool](how-to/run-the-cli.md) or
  [Use the Python API](how-to/use-as-a-library.md).
- **Reference** — information-oriented specifications. See the
  [API reference](reference/api.md) and [file formats](reference/file-formats.md).
- **Explanation** — understanding-oriented discussion. See
  [How FP-Growth works](explanation/fp-growth.md).

## A thirty-second example

```python
from fpgrowth import mine_frequent_itemsets

transactions = [
    {1, 3, 4},
    {2, 3, 5},
    {1, 2, 3, 5},
    {2, 5},
]

patterns = mine_frequent_itemsets(transactions, min_support=0.5)
for itemset, support in sorted(patterns.items(), key=lambda kv: (len(kv[0]), sorted(kv[0]))):
    print(sorted(itemset), support)
```

## License

Released under the GNU General Public License v3.0. See
[LICENSE](https://github.com/galenseilis/fpgrowth/blob/main/LICENSE).
