#!/usr/bin/env python3
"""Pokretanje: python ackermann_sat.py "a=b & f(a)!=f(b)" --show-steps."""

import sys

from akerman.api import *  # Zadržava stare uvoze, npr. from ackermann_sat import Term.
from akerman.cli import main


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nPrekinuto; nije doneta odluka o zadovoljivosti.", file=sys.stderr)
        raise SystemExit(130)
