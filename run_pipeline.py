"""Backwards-compatible shim: prefer `python -m free_school_meals` or the
`free-school-meals-build` console script."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from free_school_meals.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
