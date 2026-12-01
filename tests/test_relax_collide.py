"""Generative operators: relax a core's conditions, and set two cores side by side."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402

CORES = rosetta.load(ROOT)
RELATIONS = rosetta.load_relations(ROOT)
BY_ID = {core["id"]: core for core in CORES}


def test_relations_are_valid_and_marked_unverified():
    assert rosetta.check_relations(CORES, RELATIONS) == []
    assert len(RELATIONS) >= 20
    assert all(relation["status"] == "generated-unverified" for relation in RELATIONS)


def test_relation_checks_catch_bad_entries():
    bad = [{"from": "RC-diffusion", "drop": ["a9"], "to": None, "result": "x", "status": "generated-unverified"},
           {"from": "RC-diffusion", "drop": ["a2"], "to": "RC-nothing", "result": "x", "status": "generated-unverified"},
           {"from": "RC-diffusion", "drop": ["a2"], "to": "RC-diffusion", "result": "x", "status": "generated-unverified"},
           {"from": "RC-nothing", "drop": ["a1"], "to": None, "result": "x", "status": "generated-unverified"},
           {"from": "RC-diffusion", "drop": [], "to": None, "result": "x", "status": "generated-unverified"},
           {"from": "RC-diffusion", "drop": ["a1"], "to": None, "result": "", "status": "generated-unverified"},
           {"from": "RC-diffusion", "drop": ["a1"], "to": None, "result": "x", "status": "verified"},
           {"from": "RC-diffusion"}]
    problems = rosetta.check_relations(CORES, bad)
    for needle in ("no condition a9", "unknown target core RC-nothing", "its own relaxation", "unknown core RC-nothing",
                   "non-empty list", "must say what follows", "status must be", "needs from, drop"):
        assert any(needle in problem for problem in problems), needle
    twice = [RELATIONS[0], RELATIONS[0]]
    assert any("duplicate" in problem for problem in rosetta.check_relations(CORES, twice))


def test_relax_names_the_target_core_with_its_own_conditions():
    out = rosetta.relax(BY_ID["RC-linear-allocation"], ["a3"], RELATIONS, CORES)
    assert [d["id"] for d in out["dropped"]] == ["a3"] and "a3" not in [k["id"] for k in out["kept"]]
    assert out["guarantee_no_longer_licensed"] == BY_ID["RC-linear-allocation"]["guarantee"]
    first = out["recorded"][0]
    assert first["exact"] and first["to"] == "RC-hardness-by-reduction"
    assert first["target"]["conditions"] == BY_ID["RC-hardness-by-reduction"]["assumptions"]
    assert first["status"] == "generated-unverified"


def test_relax_marks_an_unwritten_case_as_an_open_hole():
    out = rosetta.relax(BY_ID["RC-diffusion"], ["a2"], RELATIONS, CORES)
    assert out["recorded"][0]["to"] is None and "open_hole" in out["recorded"][0]
    for use in out["fields_where_a_dropped_condition_already_fails"]:
        assert use["dropped_conditions_here"]["a2"] in ("n", "~")


def test_relax_with_two_conditions_prefers_the_exact_relation():
    out = rosetta.relax(BY_ID["RC-wave-propagation"], ["a1", "a2"], RELATIONS, CORES)
    assert out["recorded"][0]["exact"] and out["recorded"][0]["to"] == "RC-soliton"
    assert {entry["to"] for entry in out["recorded"]} >= {"RC-soliton", "RC-shock-formation"}


def test_relax_without_a_record_says_so_and_bad_ids_are_errors():
    out = rosetta.relax(BY_ID["RC-diffusion"], ["a4"], RELATIONS, CORES)
    assert out["recorded"] == [] and out["no_relation_recorded"] is True
    with pytest.raises(rosetta.RosettaError, match="no condition a9"):
        rosetta.relax(BY_ID["RC-diffusion"], ["a9"], RELATIONS, CORES)
    with pytest.raises(rosetta.RosettaError):
        rosetta.relax(BY_ID["RC-diffusion"], [], RELATIONS, CORES)
    assert rosetta.main(["relax", "RC-diffusion", "--drop", "a9"]) == 2


def test_collide_partitions_the_fields_and_asks_only_questions():
    a, b = BY_ID["RC-topological-defects"], BY_ID["RC-reaction-diffusion-patterns"]
    out = rosetta.collide(a, b, rosetta.load_links(ROOT))
    fields_a, fields_b = {x["field"] for x in a["bindings"]}, {x["field"] for x in b["bindings"]}
    assert {row["field"] for row in out["fields_with_both"]} == fields_a & fields_b
    assert {q["field"] for q in out["open_questions"]} == fields_a ^ fields_b
    assert all(q["question"].endswith("?") for q in out["open_questions"])
    assert not set(out["fields_with_neither"]) & (fields_a | fields_b)
    assert out["a"]["conditions"] == a["assumptions"] and out["b"]["guarantee"] == b["guarantee"]
    with pytest.raises(rosetta.RosettaError):
        rosetta.collide(a, a)


def test_new_mathematics_cores_are_draft_cited_and_unverified():
    new = json.loads((ROOT / "rosetta" / "cores_mathematics.json").read_text(encoding="utf-8"))["cores"]
    assert 12 <= len(new) <= 15
    for core in new:
        assert core["status"] == "draft" and core["face"] == "object"
        assert core["sources"] and all("UNVERIFIED" in source for source in core["sources"])
        assert len({binding["field"] for binding in core["bindings"]}) >= 3
    classes = {core["ma_node"][4:6] for core in new}
    assert {"55", "57", "53", "35", "46", "47", "22", "06", "18"} <= classes
