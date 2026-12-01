#!/usr/bin/env python3
"""Write rosetta/core_index.json: one local embedding per core. Run after changing a core or the asked-as phrases.

    python3 scripts/build_core_index.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import core_index  # noqa: E402
import rosetta  # noqa: E402
import study  # noqa: E402


def main():
    try:
        index = core_index.build(rosetta.load(ROOT), study.load_asked_as(ROOT))
    except rosetta.RosettaError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    (ROOT / core_index.INDEX).write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {core_index.INDEX}: {len(index['ids'])} cores, model {index['model']}, sha256 {index['passages_sha256'][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
