"""The twenty algorithm cores added on 2 December 2026, and the cell pinning of all algorithm cores."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402

NEW = json.loads((ROOT / "rosetta" / "cores_algorithms_2.json").read_text())["cores"]
OLD = json.loads((ROOT / "rosetta" / "cores_algorithms.json").read_text())["cores"]
CELLS = set(json.loads((ROOT / "registry" / "pyramid_index.json").read_text())["cells"])
EXPECTED = {"RC-newton-linearisation", "RC-krylov-subspace", "RC-matrix-factorisation", "RC-adjoint-sensitivity",
            "RC-symplectic-integration", "RC-operator-splitting", "RC-multiscale-coarsening", "RC-self-consistent-field",
            "RC-tensor-compression", "RC-randomised-projection", "RC-message-passing", "RC-variational-approximation",
            "RC-optimal-transport", "RC-kernel-feature-lift", "RC-augmenting-path-flow", "RC-branch-and-bound",
            "RC-submodular-optimisation", "RC-online-regret-weights", "RC-entropy-coding", "RC-lattice-reduction"}


def test_the_twenty_cores_exist_once_and_load_with_the_rest():
    assert {core["id"] for core in NEW} == EXPECTED and len(NEW) == 20
    loaded = [core["id"] for core in rosetta.load(ROOT)]
    assert len(loaded) == len(set(loaded)) and EXPECTED <= set(loaded)
    assert rosetta.check(ROOT) == []


def test_each_new_core_is_a_draft_with_three_to_five_conditions_and_uses_in_three_fields():
    for core in NEW:
        assert core["status"] == "draft" and core["face"] == "object" and core["ma_node"].startswith("MSC:")
        assert 3 <= len(core["assumptions"]) <= 5, core["id"]
        assert 3 <= len(core["bindings"]) <= 5, core["id"]
        assert len({b["field"] for b in core["bindings"]}) >= 3, core["id"]


def test_every_reference_is_marked_unverified():
    for core in NEW + OLD:
        assert core["sources"], core["id"]
        assert all("UNVERIFIED" in source for source in core["sources"]), core["id"]


def test_every_algorithm_use_names_a_real_cell_in_its_field_and_says_where_it_breaks():
    for core in NEW + OLD:
        ids = {a["id"] for a in core["assumptions"]}
        for use in core["bindings"]:
            assert use["cell"] in CELLS and use["cell"].startswith(use["field"] + "."), (core["id"], use["cell"])
            assert set(use["assumptions_met"]) == ids and set(use["roles"]) == set(core["roles"]), (core["id"], use["tool"])
            assert use["breaks"] and all(code in "y~n?" for code in use["assumptions_met"].values())


def test_new_cores_have_asked_as_phrases_and_no_accidental_links():
    phrases = json.loads((ROOT / "rosetta" / "asked_as.json").read_text())["items"]
    assert all(phrases.get(core_id) for core_id in EXPECTED)
    links = json.loads((ROOT / "rosetta" / "card_links.json").read_text())
    links = links["links"] if isinstance(links, dict) else links
    tools = {(link["core"], link["tool"]) for link in links}
    # Names that an early draft of the rules matched by accident.
    assert not any(core == "RC-operator-splitting" and "Szemer" in tool for core, tool in tools)
    assert ("RC-kernel-feature-lift", "Kernel regression") not in tools
    assert ("RC-multiscale-coarsening", "Density-matrix renormalisation group") not in tools


def test_algorithm_relations_are_valid_unverified_and_cover_the_named_transitions():
    relations = rosetta.load_relations(ROOT)
    cores = rosetta.load(ROOT)
    assert rosetta.check_relations(cores, relations) == []
    algorithm = {core["id"] for core in NEW + OLD}
    mine = [r for r in relations if r["from"] in algorithm]
    assert len(mine) >= 35
    # A relation may have no source. One that names a source must mark it as unverified.
    assert all(r["status"] == "generated-unverified" and (r.get("source") is None or "UNVERIFIED" in r["source"]) for r in mine)
    found = {(r["from"], tuple(r["drop"])): r["to"] for r in mine}
    for key, to in {("RC-divide-and-conquer", ("a3",)): "RC-dynamic-programming",
                    ("RC-monte-carlo", ("a2",)): "RC-markov-stationary",
                    ("RC-message-passing", ("a2",)): "RC-variational-approximation",
                    ("RC-online-regret-weights", ("a3",)): "RC-explore-exploit",
                    ("RC-contraction-iteration", ("a3",)): "RC-operator-splitting",
                    ("RC-greedy-exchange", ("a3",)): "RC-submodular-optimisation",
                    ("RC-krylov-subspace", ("a2",)): None,
                    ("RC-symplectic-integration", ("a1",)): None}.items():
        assert key in found and found[key] == to, key


def test_relax_reads_a_new_relation():
    by_id = {core["id"]: core for core in rosetta.load(ROOT)}
    result = rosetta.relax(by_id["RC-search-by-halving"], ["a3"], rosetta.load_relations(ROOT), list(by_id.values()))
    assert result["recorded"] and result["recorded"][0]["exact"]
    assert "RC-channel-capacity" in json.dumps(result)
