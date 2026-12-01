"""Cross-field Connect: mechanics and error handling. These tests do not measure ranking quality."""
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import connect_all as ca  # noqa: E402
import rosetta  # noqa: E402

QUEUE = "customers arrive at random and wait for a free server; how long is the wait"


@pytest.fixture(scope="module")
def data():
    return {"cards": ca.load_cards(ROOT), "links": rosetta.load_links(ROOT), "cores": rosetta.load(ROOT)}


def run(data, *args, **kwargs):
    return ca.connect_all(*args, root=ROOT, **data, **kwargs)


def test_stemmer_joins_word_forms():
    assert ca.stem("arrive") == ca.stem("arrivals") == ca.stem("arriving")
    assert ca.stem("copy") == ca.stem("copies")
    assert ca.words("The servers are waiting") == [ca.stem("servers"), ca.stem("waiting")]


def test_searches_every_field_and_ranks_in_order(data):
    out = run(data, QUEUE)
    assert out["kind"] == "connect-all" and out["cards_searched"] == len(data["cards"]) > 2000
    scores = [item["score"] for item in out["candidates"]]
    assert scores == sorted(scores, reverse=True) and scores[0] > 0
    assert len(out["fields_in_candidates"]) >= 2


def test_per_field_cap_and_top_are_respected(data):
    out = run(data, QUEUE, top=9, per_field=2)
    assert len(out["candidates"]) <= 9
    assert max(Counter(item["field"] for item in out["candidates"]).values()) <= 2


def test_every_candidate_lists_conditions_and_is_only_proposed(data):
    out = run(data, QUEUE)
    for item in out["candidates"]:
        assert item["status"] == "proposed" and item["tools"]
        assert all("check_conditions" in tool for tool in item["tools"])
        assert item["matched_words"] or item["matched_signature"]


def test_cores_carry_assumptions_and_breaks(data):
    out = run(data, QUEUE)
    assert out["via_cores"]
    for core in out["via_cores"]:
        assert core["status"] == "proposed" and core["check_assumptions"] and core["guarantee_if_all_hold"]
        assert all(binding["breaks"] for binding in core["bindings_in_other_fields"])


def test_smoke_a_queueing_problem_reaches_the_queueing_core(data):
    out = run(data, QUEUE)
    assert out["via_cores"][0]["core"] == "RC-queueing"
    assert any("queue" in tool["name"].lower() for item in out["candidates"] for tool in item["tools"])


def test_signature_alone_works(data):
    out = run(data, signature={"task": ["verify"], "constraints": ["legal_or_normative"]})
    assert out["candidates"] and all(item["matched_signature"] for item in out["candidates"])


def test_away_leaves_the_home_field_out(data):
    home = run(data, QUEUE, home="BU")
    away = run(data, QUEUE, home="BU", away=True)
    assert "BU" in {item["field"] for item in home["candidates"]}
    assert "BU" not in {item["field"] for item in away["candidates"]}
    for core in away["via_cores"]:
        assert "BU" not in core["tools_in_other_fields"]
        assert all(binding["field"] != "BU" for binding in core["bindings_in_other_fields"])


def test_lineage_distance_is_reported_with_a_graph(data):
    graph = rosetta.Graph(ROOT, cores=data["cores"])
    out = run(data, QUEUE, home="BU", graph=graph, top=4)
    assert all(isinstance(item["lineage_distance_from_home"], int) for item in out["candidates"])


def test_results_are_deterministic(data):
    assert run(data, QUEUE) == run(data, QUEUE)


@pytest.mark.parametrize("kwargs, message", [
    ({}, "words, a signature, or both"),
    ({"text": "the of and"}, "words, a signature, or both"),
    ({"text": QUEUE, "home": "ZZ"}, "unknown field"),
    ({"text": QUEUE, "away": True}, "needs a home field"),
])
def test_bad_requests_are_errors(data, kwargs, message):
    with pytest.raises(rosetta.RosettaError, match=message):
        run(data, **kwargs)


def test_cli(capsys):
    assert ca.main([QUEUE, "--top", "3"]) == 0
    assert json.loads(capsys.readouterr().out)["kind"] == "connect-all"
    assert ca.main([]) == 2
    assert ca.main([QUEUE, "--sig", "[1]"]) == 2
