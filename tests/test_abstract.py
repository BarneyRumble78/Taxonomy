"""Abstraction step: prompt, validation and wiring into Connect. Fake model only."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import abstract as ab  # noqa: E402
import connect_all as ca  # noqa: E402
import rosetta  # noqa: E402

PROBLEM = "Patients with willing but incompatible kidney donors cannot transplant. How can pairs be combined?"
GOOD = {"abstract": "Units come in linked pairs that cannot be matched directly, and exchanges among pairs are sought.",
        "known": "which units are compatible with which", "sought": "a set of exchanges covering as many pairs as possible",
        "difficulty": "each exchange must close into a cycle",
        "signature": {"task": ["optimise"], "structure": ["graph_network"], "bogus_facet": ["x"], "linearity": ["combinatorial", "nonsense"]}}


class Fake:
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def __call__(self, prompt, max_tokens=0):
        self.prompts.append(prompt)
        return self.reply


def test_prompt_states_the_rules_and_holds_no_bench_material():
    prompt = ab.prompt_for(PROBLEM)
    assert PROBLEM in prompt and "no word that names the subject" in prompt.lower()
    assert "Do not propose a solution" in prompt and '"task"' in prompt
    assert "retrodiction" not in prompt and "answer" not in prompt.lower().replace("reply", "")


def test_good_reply_gives_a_record_with_a_cleaned_signature():
    record = ab.abstract(PROBLEM, Fake(GOOD), model_name="fake")
    assert record["status"] == "generated-unverified" and record["model"] == "fake"
    assert record["signature"] == {"task": ["optimise"], "structure": ["graph_network"], "linearity": ["combinatorial"]}
    assert record["search_text"].startswith("Units come in linked pairs")
    assert "kidney" not in record["search_text"]
    assert record["carried_over_share"] < 0.5 and "warning" not in record


def test_a_restatement_that_keeps_the_subject_is_flagged():
    echo = dict(GOOD, abstract=PROBLEM, known="incompatible kidney donors", sought="transplant pairs combined", difficulty="patients willing")
    record = ab.abstract(PROBLEM, Fake(echo))
    assert record["carried_over_share"] > 0.5 and "may still name the subject" in record["warning"]
    assert "kidney" in "".join(record["carried_over_words"]) or any(w.startswith("kidn") for w in record["carried_over_words"])


@pytest.mark.parametrize("change, expect", [
    (lambda r: r.pop("sought"), "'sought' must be"),
    (lambda r: r.update(abstract="too short"), "at least 8 words"),
    (lambda r: r.update(difficulty="  "), "'difficulty' must be"),
    (lambda r: r.update(signature=["task"]), "'signature' must be an object"),
])
def test_malformed_replies_are_rejected(change, expect):
    reply = dict(GOOD)
    change(reply)
    with pytest.raises(rosetta.RosettaError, match=expect):
        ab.abstract(PROBLEM, Fake(reply))


def test_non_object_reply_and_empty_problem_are_errors():
    with pytest.raises(rosetta.RosettaError, match="not a JSON object"):
        ab.abstract(PROBLEM, Fake("text"))
    with pytest.raises(rosetta.RosettaError, match="give a problem"):
        ab.abstract("  ", Fake(GOOD))


def test_connect_searches_on_the_restatement_not_the_original():
    out = ca.connect_abstract(PROBLEM, Fake(GOOD), model_name="fake", root=ROOT)
    assert out["kind"] == "connect-all-abstract" and out["original"] == PROBLEM
    assert out["text"] == out["framed"]["search_text"] and out["signature"] == out["framed"]["signature"]
    assert out["candidates"]
    used = {word for item in out["candidates"] for word in item["matched_words"]}
    assert not any(word.startswith("kidn") or word.startswith("transplant") for word in used)
    assert any(item["matched_signature"] for item in out["candidates"])
