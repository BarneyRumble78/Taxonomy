#!/usr/bin/env python3
"""Write registry/pyramid_index.json: every pyramid cell with its cards, tools and cores.

No model calls. Run after changing a pyramid, the registry, a card, a core or the link rules.

    python3 scripts/build_pyramid_index.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
from pyramid_index import INDEX, build  # noqa: E402
from rosetta import RosettaError  # noqa: E402


def main():
    try:
        index = build(ROOT)
    except RosettaError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    (ROOT / INDEX).write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(index["counts"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
