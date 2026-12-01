"""Link toolkit-card tools to formal cores by explicit rules. No model calls.

Reads rosetta/link_rules.json and every cards/toolkit/<FIELD>*.json.
Writes rosetta/card_links.json. A link says a tool is an instance or direct
application of a core. Every link is generated-unverified and records the
rule that made it.

Run: python3 scripts/build_card_links.py [--report]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402

RULES = ROOT / "rosetta" / "link_rules.json"
OUT = ROOT / "rosetta" / "card_links.json"


def load_rules(known):
    data = json.loads(RULES.read_text(encoding="utf-8"))
    unknown = (set(data["rules"]) | set(data["exclude"])) - known
    if unknown:
        raise SystemExit(f"link_rules.json names cores that do not exist: {sorted(unknown)}")
    compiled = {core: [(p, re.compile(p, re.I)) for p in patterns] for core, patterns in data["rules"].items()}
    excluded = {core: [re.compile(p, re.I) for p in patterns] for core, patterns in data["exclude"].items()}
    return compiled, excluded


def toolkit_tools():
    """(card id, field, card name, tool name) for every tool on every toolkit card."""
    for path in sorted((ROOT / "cards" / "toolkit").glob("*.json")):
        for card in json.loads(path.read_text(encoding="utf-8")):
            for tool in card.get("tools") or []:
                yield card["id"], card["field"], card["name"], tool["name"]


def build():
    cores = {core["id"]: core for core in rosetta.load(ROOT)}
    compiled, excluded = load_rules(set(cores))
    links, seen = [], set()
    for card, field, card_name, tool in toolkit_tools():
        for core_id, patterns in compiled.items():
            if any(rx.search(tool) for rx in excluded.get(core_id, [])):
                continue
            hit = next((pattern for pattern, rx in patterns if rx.search(tool)), None)
            if hit and (card, tool, core_id) not in seen:
                seen.add((card, tool, core_id))
                links.append({"card": card, "field": field, "card_name": card_name, "tool": tool,
                              "core": core_id, "face": cores[core_id]["face"], "rule": hit,
                              "status": "generated-unverified"})
    links.sort(key=lambda link: (link["core"], link["field"], link["card"], link["tool"]))
    return links, cores


def main():
    links, cores = build()
    body = {"source": "rosetta/link_rules.json applied to cards/toolkit/*.json",
            "generated_by": "scripts/build_card_links.py",
            "note": "Generated. Do not edit by hand; edit the rules and rerun.", "links": links}
    OUT.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    per_core = Counter(link["core"] for link in links)
    print(f"{OUT.relative_to(ROOT)}: {len(links)} links, {len({(l['card'], l['tool']) for l in links})} tools linked, "
          f"{len(per_core)} of {len(cores)} cores linked")
    if "--report" in sys.argv:
        for core_id in sorted(cores):
            mine = [link for link in links if link["core"] == core_id]
            fields = Counter(link["field"] for link in mine)
            names = sorted({link["tool"] for link in mine})
            print(f"\n{core_id}: {len(mine)} links, fields {dict(fields.most_common(6))}")
            print("   " + " | ".join(names[:9]))


if __name__ == "__main__":
    main()
