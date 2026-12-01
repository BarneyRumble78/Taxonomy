"""Benchmark harness and scorer, tested on synthetic data only. No benchmark answer is read here."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bench import harness, score  # noqa: E402


def test_harness_never_opens_the_answer_key():
    text = (ROOT / "bench" / "harness.py").read_text(encoding="utf-8")
    assert "retrodiction_answers" not in text and "cross_connections" not in text


def test_scorer_never_writes_an_answer_field():
    text = (ROOT / "bench" / "score.py").read_text(encoding="utf-8")
    writes = [line for line in text.splitlines() if "lines" in line and ("answer[" in line or 'a["tool"]' in line or 'a["field"]' in line)]
    assert writes == []


def test_parse_answer_splits_fields_classes_and_tool_words():
    parsed = score.parse_answer({"id": "X", "field": "PH MA 35", "tool": "Heat-equation methods"})
    assert parsed["field"] == {"PH", "MA"} and parsed["msc"] == {"35"}
    assert parsed["tool"] == set(score.ca.words("Heat-equation methods"))
    assert score.parse_answer({"field": "EN", "tool": "x"})["msc"] == set()


def test_first_hit_and_tool_rule():
    assert score.first_hit(["EC", "PH", "MA"], {"MA"}, "field") == 3
    assert score.first_hit(["EC"], {"MA"}, "field") is None
    wanted = set(score.ca.words("Markov chain stationary distribution"))
    assert score.first_hit(["Fourier transform", "Markov chain analysis"], wanted, "tool") == 2    # 2 of 4 words
    assert score.first_hit(["Chain rule"], wanted, "tool") is None                                # 1 of 4 words
    assert score.tool_hit("anything", set()) is False


def test_summary_counts_and_mrr():
    s = score.summarise({"a": 1, "b": 4, "c": 8, "d": None})
    assert (s["n"], s["top1"], s["top5"]) == (4, 1, 2)
    assert s["mrr"] == pytest.approx((1 + 1 / 4 + 1 / 8) / 4)


def test_wilson_and_mcnemar():
    low, high = score.wilson(5, 10)
    assert low == pytest.approx(0.237, abs=0.005) and high == pytest.approx(0.763, abs=0.005)
    assert score.wilson(0, 0) == (0.0, 0.0)
    assert score.mcnemar_exact(0, 0) == 1.0
    assert score.mcnemar_exact(5, 5) == 1.0
    assert score.mcnemar_exact(10, 0) == pytest.approx(2 / 2 ** 10)


def test_score_run_skips_targets_that_do_not_apply_and_rejects_missing_problems():
    key = {"p1": {"field": {"MA"}, "msc": {"42"}, "tool": set(score.ca.words("Fourier transform"))},
           "p2": {"field": {"EC"}, "msc": set(), "tool": set(score.ca.words("auction"))}}
    outputs = {"p1": {"fields": ["MA"], "msc": ["60", "42"], "tools": ["Fast Fourier transform"]},
               "p2": {"fields": ["PH"], "msc": [], "tools": []}}
    ranks = score.score_run(outputs, key)
    assert ranks["field"] == {"p1": 1, "p2": None}
    assert ranks["msc"] == {"p1": 2}
    assert ranks["tool"] == {"p1": 1, "p2": None}
    with pytest.raises(SystemExit):
        score.score_run({"p1": outputs["p1"]}, key)


def test_msc_class_and_first_unique():
    assert harness.msc_class("MSC:42Axx") == "42" and harness.msc_class("MSC:42-XX") == "42"
    assert harness.msc_class("PhySH:x") is None and harness.msc_class(None) is None
    assert harness.first_unique(["a", None, "a", "b"], depth=2) == ["a", "b"]


def test_model_reply_parsing_is_strict():
    good = harness.parse_model_reply({"fields": ["ma", "Physics", "EC"], "msc": [42, "60J", "x"], "tools": ["Fourier", "Fourier"]})
    assert good == {"fields": ["MA", "EC"], "msc": ["42", "60"], "tools": ["Fourier"]}
    for bad in (["list"], {"fields": "MA", "msc": [], "tools": []}, {"fields": [], "msc": []}):
        with pytest.raises(ValueError):
            harness.parse_model_reply(bad)


def test_a_failed_model_call_is_logged_not_hidden():
    def broken(prompt, max_tokens=0):
        raise RuntimeError("no model")
    out = harness.local_model("a problem", {"MA": "Mathematics"}, broken)
    assert out["fields"] == [] and "RuntimeError" in out["error"]


def test_prompt_holds_the_problem_and_no_taxonomy_context():
    prompt = harness.model_prompt("How do things spread?", {"MA": "Mathematics", "PH": "Physics"})
    assert "How do things spread?" in prompt and "MA = Mathematics" in prompt
    assert not re.search(r"RC-|TK\.|core|card", prompt)


def test_connect_systems_return_ranked_lists():
    connect = harness.Connect()
    text = "customers arrive at random and wait for a free server"
    full, cards, cores = connect.run(text), connect.run(text, cores=False), connect.run(text, cards=False)
    for out in (full, cards, cores):
        assert set(out) == {"fields", "msc", "tools"} and all(len(v) <= 10 for v in out.values())
    assert "Waiting lines" in cores["tools"] and "Waiting lines" not in cards["tools"]
    assert cores["fields"] in (["MA"], [])


def test_context_prompt_adds_leads_and_keeps_the_question():
    connect = harness.Connect()
    context = harness.connect_context(connect, "customers arrive at random and wait for a free server")
    assert context.startswith("Cards:") and "Shared structures:" in context
    assert len([l for l in context.splitlines() if l.startswith("- ")]) <= harness.CONTEXT_CARDS + harness.CONTEXT_CORES
    names = {"MA": "Mathematics"}
    plain = harness.model_prompt("How do things spread?", names)
    with_context = harness.model_prompt_with_context("How do things spread?", names, context)
    assert context in with_context and "may be wrong or irrelevant" in with_context
    assert with_context.replace(context, "").count("Reply with JSON only") == plain.count("Reply with JSON only") == 1
    assert with_context.endswith(plain[plain.index("Name the fields"):])
