"""Test package for :mod:`fpgrowth`.

Ensures the ``src`` layout is importable when the tests are run directly from
a checkout without installing the package.
"""

import os
import sys

_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
