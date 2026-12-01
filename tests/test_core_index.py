"""The core embedding index and the hybrid ranking built on it."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import connect_all  # noqa: E402
import core_index  # noqa: E402
import rosetta  # noqa: E402
import study  # noqa: E402

CORES = rosetta.load(ROOT)
PHRASES = study.load_asked_as(ROOT)


def test_index_covers_every_core_with_unit_vectors_and_matches_the_cores():
    index = core_index.load(CORES, PHRASES, ROOT)
    assert index["ids"] == [core["id"] for core in CORES] and index["model"] == core_index.MODEL
    for vector in index["vectors"]:
        assert len(vector) == core_index.DIM and abs(sum(x * x for x in vector) - 1) < 1e-3


def test_embedded_text_leaves_out_field_bindings():
    core = next(c for c in CORES if c["id"] == "RC-linear-gaussian-estimation")
    passage = core_index.core_passage(core, PHRASES[core["id"]])
    assert core["structure"] in passage and core["guarantee"] in passage
    for binding in core["bindings"]:
        assert binding["tool"] not in passage


def test_a_changed_core_makes_the_index_stale_and_a_missing_one_is_an_error(tmp_path):
    changed = json.loads(json.dumps(CORES))
    changed[0]["guarantee"] += " Extra."
    with pytest.raises(rosetta.RosettaError, match="out of date"):
        core_index.load(changed, PHRASES, ROOT)
    with pytest.raises(rosetta.RosettaError, match="missing"):
        core_index.load(CORES, PHRASES, tmp_path)


def test_fusion_rewards_agreement_between_lists():
    fused = [item for _, item in core_index.fuse(["a", "b", "c"], ["c", "a", "d"])]
    assert fused[0] == "a" and set(fused) == {"a", "b", "c", "d"}
    assert fused.index("c") < fused.index("b") and fused.index("c") < fused.index("d")


def test_meaning_finds_a_core_whose_words_the_question_does_not_use():
    question = "why do slowdowns on a busy motorway travel backwards through the cars"
    ranked = [core_id for _, core_id in core_index.by_meaning(question, CORES, PHRASES, ROOT)]
    assert "RC-wave-propagation" in ranked[:10]


def test_hybrid_returns_nothing_for_a_question_with_no_known_word():
    assert study.hybrid("zzzz qqqq", CORES, PHRASES, ROOT) == []
    rows = study.hybrid("is this scheduling problem too hard to solve exactly", CORES, PHRASES, ROOT)
    assert rows[0][0] == "RC-hardness-by-reduction" and 0 < rows[0][2] <= 1


def test_study_says_how_each_structure_was_found():
    report = study.study("is this scheduling problem too hard to solve exactly")
    assert report["chosen_by"] == "shared words and meaning"
    assert "close in meaning (similarity" in report["structures"][0]["why_shown"]
    plain = study.study("is this scheduling problem too hard to solve exactly", use_meaning=False)
    assert plain["chosen_by"] == "shared words"


def test_connect_all_is_unchanged_unless_meaning_is_asked_for():
    text = "estimate a hidden state from noisy measurements over time"
    before = connect_all.connect_all(text)
    assert all("similarity" not in core for core in before["via_cores"])
    after = connect_all.connect_all(text, meaning=True)
    assert after["candidates"] == before["candidates"]
    assert after["via_cores"] and all("similarity" in core for core in after["via_cores"])
