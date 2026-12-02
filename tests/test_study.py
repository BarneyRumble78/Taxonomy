"""Study report: one question in, one readable report out."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402
import study  # noqa: E402


def test_a_named_method_leads_the_report():
    report = study.study("Kalman filter")
    assert report["structures"][0]["core"] == "RC-linear-gaussian-estimation"
    assert report["structures"][0]["why_shown"] == "named in the question"


def test_each_structure_carries_conditions_guarantee_and_breaks():
    report = study.study("is this scheduling problem too hard to solve exactly")
    # Branch and bound also answers this question, so hardness need only be among the structures shown.
    first = next(s for s in report["structures"] if s["core"] == "RC-hardness-by-reduction")
    assert first["conditions"] and first["guarantee"]
    for use in first["uses"]:
        assert use["breaks"] and set(use["conditions"]) == {c["id"] for c in first["conditions"]}
        assert use["guarantee_carries"] == all(code == "y" for code in use["conditions"].values())


def test_nothing_matching_is_an_error_not_an_empty_report():
    with pytest.raises(rosetta.RosettaError):
        study.study("zzzz qqqq")
    with pytest.raises(rosetta.RosettaError):
        study.study("   ")
    assert study.main(["zzzz", "qqqq"]) == 1


def test_report_is_marked_draft_and_renders():
    report = study.study("simulated annealing")
    text = study.render(report)
    assert report["status"] == "draft" and "Draft." in text
    assert "| Field | Tool |" in text and "Where it breaks" in text
    assert "No language model was used" in text
    assert "No model was used." in study.render(study.study("simulated annealing", use_meaning=False))


def test_model_choice_is_validated_and_labelled():
    good = lambda prompt, max_tokens=0: {"choices": [{"id": "RM-disparity-audit", "reason": "audits a rule by group"}]}
    report = study.study("does this scoring rule treat groups fairly", llm=good, model_name="fake")
    assert report["structures"][0]["core"] == "RM-disparity-audit"
    assert "chosen by fake (unverified)" in report["structures"][0]["why_shown"]
    assert "unverified" in study.render(report)
    invented = lambda prompt, max_tokens=0: {"choices": [{"id": "RC-does-not-exist", "reason": "x"}]}
    with pytest.raises(rosetta.RosettaError):
        study.study("does this scoring rule treat groups fairly", llm=invented)
    with pytest.raises(rosetta.RosettaError):
        study.study("does this scoring rule treat groups fairly", llm=lambda prompt, max_tokens=0: {"oops": 1})


def test_model_prompt_holds_the_catalogue_and_no_benchmark_answers():
    cores = rosetta.load(ROOT)
    prompt = study.ask_prompt("a question", cores, 3)
    assert all(core["id"] in prompt for core in cores)
    assert "retrodiction_answers" not in prompt and "cross_connections" not in prompt


def test_algorithm_cores_are_present_and_valid():
    cores = {core["id"]: core for core in rosetta.load(ROOT)}
    for core_id in ("RC-divide-and-conquer", "RC-gradient-descent", "RC-monte-carlo", "RC-quorum-agreement", "RM-disparity-audit"):
        assert core_id in cores and len(cores[core_id]["bindings"]) >= 4
    assert rosetta.check(ROOT) == []


def test_listing_names_every_core():
    text = study.listing(ROOT)
    assert all(f"`{core['id']}`" in text for core in rosetta.load(ROOT))


def test_asked_as_phrases_cover_every_core_and_widen_the_match():
    cores = rosetta.load(ROOT)
    phrases = study.load_asked_as(ROOT)
    assert set(phrases) == {core["id"] for core in cores}
    question = "long wait for service at the clinic"
    with_phrases = [c for _, c, _ in study.by_own_words(question, cores, phrases)]
    assert with_phrases and with_phrases[0] == "RC-queueing"


def test_model_picks_from_a_shortlist_not_the_whole_catalogue():
    seen = {}

    def fake(prompt, max_tokens=0):
        seen["prompt"] = prompt
        return {"choices": []}

    study.study("long wait for service at the clinic", llm=fake, model_name="fake")
    listed = [core["id"] for core in rosetta.load(ROOT) if core["id"] + ":" in seen["prompt"]]
    assert "RC-queueing" in listed and len(listed) == study.SHORTLIST
