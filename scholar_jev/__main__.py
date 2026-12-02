"""Allow python3 -m scholar_jev invocation."""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
