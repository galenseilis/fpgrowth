# Contributing to fpgrowth

Thanks for taking the time to contribute.

## Development setup

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/galenseilis/fpgrowth.git
cd fpgrowth
python -m pip install -e ".[docs]" pytest
```

## Before opening a pull request

```bash
python -m pytest -q
```

- Keep a pull request to one logical change.
- Add or update tests for behaviour changes; the new test should fail without
  your change.
- Update the documentation when you change public behaviour.
- Describe the problem and the fix in the pull request body, and link the issue
  it closes.

## Reporting bugs

Use the bug report template and include a small reproducer, the fpgrowth
version, and your Python version. Questions and design ideas are welcome in the
issue tracker.
