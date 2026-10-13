# AGENTS.md

## Overview
Dependency-free, pure-Python FP-Growth frequent-itemset miner. `src/` layout package `fpgrowth` (Python 3.7+). Stdlib only at runtime — do not add third-party runtime imports. The original single-file `fpgrowth.py` was converted into this package and removed (still in git history).

## Commands
```
python3 -m unittest discover -s tests -t .     # run all tests (no install needed)
python3 -m pip install -e .                     # install package + `fpgrowth` console script
PYTHONPATH=src python3 -m fpgrowth -i data.txt  # run CLI uninstalled
mkdocs serve                                    # preview docs (needs: pip install -e ".[docs]")
mkdocs build --strict                           # build docs (CI uses this)
```
- `tests/__init__.py` prepends `src/` to `sys.path`, so tests run from a bare checkout. Run them from the repo root.
- Tests use `unittest`, not pytest (no pytest installed). `pyproject.toml` sets `pythonpath`/`testpaths` for pytest compatibility but it is optional.

## Package layout
- `src/fpgrowth/core.py` — `FPNode`, `FPTree`, `mine_frequent_itemsets` (the algorithm).
- `src/fpgrowth/io.py` — transaction-database parsing and results serialization.
- `src/fpgrowth/cli.py` — argparse CLI; `__main__.py` enables `python -m fpgrowth`.
- `src/fpgrowth/__init__.py` — public API re-exports and `__version__`.
- `tests/helpers.py` — brute-force oracle (`brute_force`) + `random_databases` generator.

## Correctness constraints (easy to break)
- FP-Growth requires **one global item order** applied consistently to every transaction before inserting into the FP-tree. `mine_frequent_itemsets` sorts by descending support (ties broken deterministically). Inserting `frozenset`s in native iteration order produces silently wrong supports for the least-frequent items — this was the original bug. Do not reintroduce it.
- `FPTree.nodes(item)` must yield nothing (not raise) for an absent item.
- `-m/--min_supp` is a **relative** float in `[0,1]`, default 0.5; multiplied by transaction count to get the absolute threshold. `absolute=True` in `mine_frequent_itemsets` treats it as a raw count. `ValueError` if relative and out of range.
- Itemsets with support 0 are never returned (the algorithm only reports itemsets present in the data). A relative threshold of 0 therefore behaves like an absolute threshold of 1.

## Input format (strict)
- Line 1: integer transaction count.
- Remaining lines: `t_id<TAB>item_count<TAB>space-delimited items` (tab-delimited, not comma/space). Blank lines are skipped. `data.txt` is the tiny worked example.
- Output: first line `|FPs| = <count>`, then `<space-separated items> : <support>`, sorted for determinism.

## Docs & CI
- Diátaxis-structured MkDocs Material site in `docs/`, config `mkdocs.yml` (`mkdocstrings` renders `src/fpgrowth` docstrings — keep them Google-style).
- GitHub Pages is already enabled with **workflow** build type; `docs.yml` deploys on push to `main`. `tests.yml` runs the suite.
- License is GPLv3 (`LICENSE` and source headers). The README previously ended with stale MIT text; it now points to `LICENSE`. Do not change licensing.
