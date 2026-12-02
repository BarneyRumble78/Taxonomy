"""Shape of the reference-list map, and the multi-use translate the explorer relies on."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
sys.path.insert(0, str(ROOT / "eval" / "algorithms"))
import build_reference_map  # noqa: E402
import explorer  # noqa: E402
import rosetta  # noqa: E402
import tools  # noqa: E402

DATA = json.loads((ROOT / "eval/algorithms/reference_map.json").read_text())
ROWS = DATA["rows"]
CORES = {core["id"]: core for core in rosetta.load(ROOT)}
OBJECTS = {"graph", "matrix", "continuous_function", "distribution", "sequence", "lattice", "dynamical_system", "discrete_set",
           "number", "geometry", "signal", "game", "tensor", "program"}


def test_map_is_marked_unverified_and_matches_its_table():
    assert DATA["status"] == "generated-unverified"
    assert ROWS == build_reference_map.rows(), "run eval/algorithms/build_reference_map.py"
    assert 150 <= len(ROWS)


def test_every_row_has_the_stated_fields_and_valid_values():
    names = {row["algorithm"] for row in ROWS}
    assert len(names) == len(ROWS)
    for row in ROWS:
        assert list(row) == DATA["fields"], row["algorithm"]
        assert row["object_type"] in OBJECTS and len(row["field"]) == 2
        assert all(core in CORES for core in row["secondary_cores"])
        if row["primary_core"] is None:
            assert row["fit"] is None and row["key_assumptions"] == []
        else:
            assert row["primary_core"] in CORES and row["fit"] in ("instance", "related")
            assert set(row["key_assumptions"]) <= {a["id"] for a in CORES[row["primary_core"]]["assumptions"]}
        parent = row["relaxed_from"]
        assert parent is None or parent in CORES or parent in names


def test_unmapped_rows_are_reported_not_forced():
    unmapped = {row["algorithm"] for row in ROWS if row["primary_core"] is None}
    assert {"Fortran optimising compiler", "RSA", "DES, AES and ChaCha20", "Hindley–Milner type inference", "AlphaFold"} <= unmapped
    text = (ROOT / "docs/ALGORITHMS_COVERAGE.md").read_text()
    assert "Fortran optimising compiler" in text and "Algorithms with no core" in text


def test_translate_needs_a_tool_when_a_field_has_two_uses_and_works_with_one():
    with pytest.raises(rosetta.RosettaError):
        tools.call("translate", {"core": "RC-symplectic-integration", "source": "PH", "target": "CH"})
    result = tools.call("translate", {"core": "RC-symplectic-integration", "source": "PH", "target": "CH", "source_tool": "Boris"})
    assert result["source"]["tool"].startswith("Boris") and result["roles"]
    status, body = explorer.answer("/api/translate", {"core": "RC-symplectic-integration", "source": "PH", "target": "PH",
                                                      "source_tool": "Boris", "target_tool": "Wisdom"})
    assert status == 200 and body["ok"]
    page = (ROOT / "explorer" / "index.html").read_text()
    assert "source_tool: from.tool" in page and '["holes","Holes"]' in page and '["transfer","Transfer"]' in page
