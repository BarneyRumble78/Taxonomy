"""Phase A of docs/COMPLETION_PLAN.md: mathematics is registered, and every lens card says what breaks it."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
MA_ROWS = [row for row in REGISTRY if row["owner"] == "MA"]
FIELDS = "MA PH CH BI EA MD EN CS MS EC BU ST PO LA PL HI LN AR RE ED DE AG EV IS IK".split()


def test_every_field_has_registry_rows():
    owners = {row["owner"] for row in REGISTRY}
    assert owners == set(FIELDS)


def test_mathematics_rows_cover_cells_practices_and_bridges():
    ids = {row["id"] for row in MA_ROWS}
    assert len(ids) == len(MA_ROWS) == 110
    for cell in range(1, 6):
        assert {f"MA.O.A{cell}", f"MA.M.B{cell}", f"MA.B.C{cell}"} <= ids
    assert sum(1 for i in ids if re.fullmatch(r"MA\.O\.A\d\.\d", i)) == 19
    assert sum(1 for i in ids if re.fullmatch(r"MA\.O\.A\d\.\d\.\d", i)) == 76


def test_each_mathematics_sub_cell_has_three_to_five_named_results():
    counts = {}
    for row in MA_ROWS:
        match = re.fullmatch(r"(MA\.O\.A\d\.\d)\.\d", row["id"])
        if match:
            counts[match.group(1)] = counts.get(match.group(1), 0) + 1
    assert len(counts) == 19 and all(3 <= n <= 5 for n in counts.values()), counts


def test_drafted_mathematics_results_are_marked_unverified_or_open():
    text = (ROOT / "pyramids" / "MA.md").read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if re.match(r"^  - MA\.O\.A\d\.\d\.\d ", line)]
    assert len(lines) == 76
    for line in lines:
        assert line.endswith("(UNVERIFIED)") or " OPEN. " in line, line[:60]


def test_every_lens_card_says_what_breaks_it():
    empty = [card["id"] for path in sorted((ROOT / "cards" / "lens").glob("*.json"))
             for card in json.loads(path.read_text(encoding="utf-8")) if not card.get("breaks")]
    assert empty == []
