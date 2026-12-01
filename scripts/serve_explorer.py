#!/usr/bin/env python3
"""Start the local web explorer. Same as: python3 taxonomy.py explore [--port N]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine" / "v3"))
import explorer  # noqa: E402

if __name__ == "__main__":
    sys.exit(explorer.main())
