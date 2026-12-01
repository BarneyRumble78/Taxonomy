"""The pyramid index joins each canonical pyramid cell to its cards and cores."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import pyramid_index  # noqa: E402
from rosetta import RosettaError  # noqa: E402

INDEX = pyramid_index.build(ROOT)


def test_every_field_has_one_canonical_pyramid_in_thirteen_sections():
    assert set(INDEX["fields"]) == set(pyramid_index.FIELDS)
    for field in pyramid_index.FIELDS:
        found = pyramid_index.sections((ROOT / "pyramids" / f"{field}.md").read_text(encoding="utf-8"))
        assert sorted(found) == list(range(1, 14)), field
        assert INDEX["fields"][field]["governing_thought"], field
        assert 2 <= len(INDEX["fields"][field]["key_line"]) <= 5, field


def test_ma_keeps_every_cell_id_and_all_63_msc_classes():
    text = (ROOT / "pyramids" / "MA.md").read_text(encoding="utf-8")
    registry = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
    ma = [row["id"] for row in registry if row["owner"] == "MA"]
    assert len(ma) == len(set(ma)) and {"MA.O.A1", "MA.O.A2", "MA.O.A3", "MA.O.A4", "MA.O.A5"} <= set(ma)
    assert [c for c in INDEX["fields"]["MA"]["top_cells"] if c.startswith("MA.O.")] == [f"MA.O.A{n}" for n in range(1, 6)]
    table = text[text.index("## 7."):text.index("### Correspondences")]
    classes = [code for row in table.splitlines() if row.startswith("| C")
               for code in __import__("re").findall(r"\b\d\d\b", row.split("|")[3])]
    assert len(classes) == 63 and len(set(classes)) == 63


def test_index_file_matches_a_fresh_build():
    on_disk = json.loads((ROOT / pyramid_index.INDEX).read_text(encoding="utf-8"))
    assert on_disk == json.loads(json.dumps(INDEX))


def test_every_card_and_every_binding_is_counted_once():
    counts = INDEX["counts"]
    assert sum(len(cell["cards"]) for cell in INDEX["cells"].values()) == counts["cards"]
    cores = pyramid_index.load(ROOT)
    assert counts["bindings_on_a_cell"] + counts["bindings_at_field_level"] == sum(len(c["bindings"]) for c in cores)
    assert sum(len(cell["linked_cores"]) for cell in INDEX["cells"].values()) == counts["card_links"]


def test_parents_and_children_agree():
    for cell_id, cell in INDEX["cells"].items():
        for child in cell["children"]:
            assert INDEX["cells"][child]["parent"] == cell_id
        if cell["parent"]:
            assert cell_id.startswith(cell["parent"] + ".") and cell_id in INDEX["cells"][cell["parent"]]["children"]


def test_a_conflicting_catalogue_is_reported_and_not_attached():
    economics = INDEX["fields"]["EC"]["catalogue"]
    assert economics["agrees_with_key_line"] is False
    assert all("cell" not in pillar for pillar in economics["pillars"])
    business = INDEX["fields"]["BU"]["catalogue"]
    assert business["agrees_with_key_line"] is True
    assert [pillar["cell"] for pillar in business["pillars"]] == [f"BU.O.A{n}" for n in range(1, 6)]
    assert sorted(INDEX["counts"]["catalogues_conflicting"]) == ["AG", "EC", "EN", "IS", "MA", "PH", "PL"]


def test_a_hole_is_a_linked_core_with_no_binding_in_the_field():
    for cell_id in INDEX["fields"]["PH"]["top_cells"]:
        for gap in pyramid_index.holes(INDEX, cell_id):
            core = next(c for c in pyramid_index.load(ROOT) if c["id"] == gap["core"])
            assert all(binding["field"] != "PH" for binding in core["bindings"])


def test_reports_name_the_cell_its_children_and_its_cores():
    report = pyramid_index.render_cell(INDEX, "EC.O.A2")
    assert "EC.O.A2.1" in report and "RC-nash-equilibrium" in report and "pyramids/EC.md:" in report
    field = pyramid_index.render_field(INDEX, "EC")
    assert "Welfare and public choice" in field and "uses a different key line" in field


def test_an_unknown_name_is_an_error_with_near_matches():
    with pytest.raises(RosettaError) as caught:
        pyramid_index.lookup(INDEX, "EC.O.A9")
    assert "neither a field code nor a cell ID" in str(caught.value)
    with pytest.raises(RosettaError) as caught:
        pyramid_index.lookup(INDEX, "EC.O.A2.")
    assert "EC.O.A2.1" in str(caught.value)
    assert pyramid_index.main(["ZZ"]) == 2


def test_a_missing_index_file_is_an_error(tmp_path):
    with pytest.raises(RosettaError):
        pyramid_index.read(tmp_path)
