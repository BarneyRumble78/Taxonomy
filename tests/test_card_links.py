"""Links from toolkit-card tools to formal cores, and the bridge query built on them."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "v3"))
sys.path.insert(0, str(ROOT / "scripts"))
import build_card_links  # noqa: E402
import rosetta  # noqa: E402


@pytest.fixture(scope="module")
def cores():
    return rosetta.load(ROOT)


@pytest.fixture(scope="module")
def links():
    return rosetta.load_links(ROOT)


def linked(links, tool_pattern, core=None):
    rx = re.compile(tool_pattern, re.I)
    return [l for l in links if rx.search(l["tool"]) and (core is None or l["core"] == core)]


def test_stored_links_match_the_rules(links):
    built, _ = build_card_links.build()
    assert links == built


def test_every_link_names_a_real_core_and_a_real_tool(links, cores):
    core_ids = {core["id"] for core in cores}
    tools = {(card, tool) for card, _, _, tool in build_card_links.toolkit_tools()}
    assert len(links) > 400
    for link in links:
        assert link["core"] in core_ids
        assert (link["card"], link["tool"]) in tools
        assert link["status"] == "generated-unverified" and link["rule"]


def test_rules_name_only_existing_cores(cores):
    data = json.loads((ROOT / "rosetta" / "link_rules.json").read_text(encoding="utf-8"))
    assert (set(data["rules"]) | set(data["exclude"])) <= {core["id"] for core in cores}


def test_expected_links_are_present(links):
    assert linked(links, r"^kalman filter$", "RC-linear-gaussian-estimation")
    assert linked(links, r"randomised controlled trial", "RM-controlled-comparison")
    assert linked(links, r"difference-in-differences", "RW-causal-identification")
    assert linked(links, r"fourier's law", "RC-diffusion")


def test_known_false_matches_are_excluded(links):
    assert not linked(links, r"kalman rank condition", "RC-linear-gaussian-estimation")
    assert not linked(links, r"fourier's law", "RC-fourier-diagonalisation")
    assert not linked(links, r"quadratic|quadrature", "RM-probability-sampling")
    assert not linked(links, r"logistic regression|rasch", "RC-logistic-growth")
    assert not linked(links, r"lyapunov exponent", "RC-lyapunov-stability")
    assert not linked(links, r"kirchhoff.love|debye", "RC-network-laplacian")
    assert not linked(links, r"lasker", "RC-variational-control")
    assert not linked(links, r"multi-factor authentication")


def test_tools_for_groups_by_field(links, cores):
    by_field = rosetta.tools_for("RC-diffusion", links, cores)
    assert len(by_field) >= 3
    with pytest.raises(rosetta.RosettaError):
        rosetta.tools_for("RC-nope", links, cores)


def test_bridge_reaches_other_fields(links, cores):
    card = next(l["card"] for l in links if l["core"] == "RM-descent-reconstruction" and l["field"] == "LN")
    out = rosetta.bridge(card, links, cores)
    hit = next(o for o in out if o["core"] == "RM-descent-reconstruction")
    assert "BI" in hit["same_structure_in_other_fields"]
    assert "LN" not in hit["same_structure_in_other_fields"]
    assert hit["status"] == "generated-unverified" and hit["assumptions"] and hit["guarantee"]
    assert all(b["breaks"] for b in hit["bindings_elsewhere"])


def test_bridge_errors_are_explicit(links, cores, tmp_path):
    with pytest.raises(rosetta.RosettaError, match="no linked tool"):
        rosetta.bridge("NOPE.TK.1", links, cores)
    with pytest.raises(rosetta.RosettaError, match="cannot read"):
        rosetta.load_links(tmp_path)


def test_cli_links_and_bridge(capsys, links):
    assert rosetta.main(["links", "RC-queueing"]) == 0
    assert json.loads(capsys.readouterr().out)
    assert rosetta.main(["bridge", "NOPE.TK.1"]) == 2
