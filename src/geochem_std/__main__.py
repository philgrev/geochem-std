"""Allow ``python -m geochem_std`` invocation."""

from __future__ import annotations

import sys

from geochem_std.cli import main

if __name__ == "__main__":
    sys.exit(main())
