"""Make params.py and model.py importable from the tests.

The reference model is a handful of scripts, not a package, so the tests put
its directory on the import path rather than installing anything.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
