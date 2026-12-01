"""Pyramid index: every pyramid cell joined to its cards, tools and cores.

pyramids/XX.md is the one canonical pyramid per field. This module reads those
files, the registry, the toolkit cards and the formal cores, and joins them on
the cell ID. It calls no model and adds no content.

    python3 scripts/build_pyramid_index.py        # writes registry/pyramid_index.json
    python3 taxonomy.py pyramid EC                # a field
    python3 taxonomy.py pyramid EC.O.A2           # a cell

The catalogue pyramids (pyramids/XX.json, built over the subfield maps) are a
separate layer. Where a catalogue's key line is the field's own key line, its
pillars are attached to the cells. Where it is not, the index says so and
attaches nothing.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rosetta import RosettaError, load  # noqa: E402

INDEX = "registry/pyramid_index.json"
FIELDS = "MA PH CH BI EA MD EN CS MS EC BU ST PO LA PL HI LN AR RE ED DE AG EV IS IK".split()
FACES = {"O": "Objects", "M": "Methods", "W": "Warrants", "B": "Bridges"}
CELL_RE = re.compile(r"^[A-Z]{2}\.[OMWB]\.")
HEADING_RE = re.compile(r"(?m)^## (\d+)\. (.+)$")


def _json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RosettaError(f"cannot read {path}: {exc}") from exc


def sections(text):
    """Numbered sections of a pyramid file: {number: (title, body)}."""
    marks = list(HEADING_RE.finditer(text))
    found = {}
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        found[int(mark.group(1))] = (mark.group(2).strip(), text[mark.end():end].strip())
    return found


def key_line_members(body):
    """The numbered or dotted members of a key-line section, in the file's words."""
    numbered = re.findall(r"(?m)^\s*\d+\.\s+(.+?)\s*$", body)
    if numbered:
        return [re.sub(r"\*\*", "", item) for item in numbered]
    bulleted = [item for item in re.findall(r"(?m)^[-*]\s+(.+?)\s*$", body)
                if not re.match(r"\*{0,2}(Logic|Plural noun|Dimension|Order|Members)\b", item)]
    return [re.sub(r"\*\*", "", item) for item in bulleted]


def parent_of(cell_id, known):
    """The nearest ancestor of a cell that the registry defines, or None."""
    parts = cell_id.split(".")
    while len(parts) > 3:
        parts = parts[:-1]
        candidate = ".".join(parts)
        if candidate in known:
            return candidate
    return None


def defining_line(cell_id, field, lines):
    """Line number and text where a cell is stated in its pyramid file, or (None, None).

    Prose lines are tried first, then table rows outside the registry rows of section 12.
    """
    short = cell_id.split(".", 2)[2]
    lead = r"^[#\-*\s]*(?:\d+\.\s+)?\*{0,2}"
    full = re.compile(lead + re.escape(cell_id) + r"(?![\w.]*\d)")
    brief = re.compile(r"^[#\-\s]*" + re.escape(short) + r"\s") if field == "MA" else None
    row = re.compile(r"^\|\s*\*{0,2}(?:" + re.escape(cell_id) + (("|" + re.escape(short)) if field == "MA" else "") + r")(?![\w.]*\d)")
    registry_from = next((n for n, line in enumerate(lines, 1) if line.startswith("## 12.")), len(lines) + 1)
    registry_to = next((n for n, line in enumerate(lines, 1) if line.startswith("## 13.")), len(lines) + 1)
    for number, line in enumerate(lines, 1):
        if not line.startswith("|") and (full.match(line) or (brief and brief.match(line))):
            return number, " ".join(line.strip().lstrip("#-* ").split())
    for number, line in enumerate(lines, 1):
        if line.startswith("|") and not registry_from < number < registry_to and row.match(line):
            return number, " ".join(part.strip() for part in line.strip("| ").split("|"))
    return None, None


def catalogue_of(field, root, object_cells):
    """The catalogue pyramid's pillars, attached to cells only when the key lines agree."""
    path = Path(root) / "pyramids" / f"{field}.json"
    if not path.exists():
        return None
    points = _json(path)["key_line"]["points"]
    pillars = [{"id": point["id"], "statement": point["statement"]} for point in points]
    agrees = len(pillars) == len(object_cells) and all(
        pillar["statement"].lower().startswith(("the " + cell["label"]).lower())
        or pillar["statement"].lower().startswith(cell["label"].lower())
        for pillar, cell in zip(pillars, object_cells))
    if agrees:
        for pillar, cell in zip(pillars, object_cells):
            pillar["cell"] = cell["id"]
    return {"file": f"pyramids/{field}.json", "agrees_with_key_line": agrees, "pillars": pillars}


def build(root=ROOT):
    """Build the whole index in memory. Raises RosettaError on unreadable input."""
    root = Path(root)
    rows = _json(root / "registry" / "registry.json")
    known = {row["id"] for row in rows}
    cells, fields = {}, {}
    for row in rows:
        cells[row["id"]] = {
            "field": row["owner"], "face": row["id"].split(".")[1], "label": row["label"],
            "parent": parent_of(row["id"], known), "children": [], "uses": row["uses"],
            "line": None, "text": None, "cards": [], "tools": 0, "bindings": [], "linked_cores": [],
        }
    for cell_id, cell in cells.items():
        if cell["parent"]:
            cells[cell["parent"]]["children"].append(cell_id)

    for field in FIELDS:
        path = root / "pyramids" / f"{field}.md"
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise RosettaError(f"cannot read {path}: {exc}") from exc
        lines = text.splitlines()
        found = sections(text)
        missing = [n for n in range(1, 14) if n not in found]
        if missing:
            raise RosettaError(f"pyramids/{field}.md lacks numbered sections {missing}")
        for cell_id, cell in cells.items():
            if cell["field"] == field:
                cell["line"], cell["text"] = defining_line(cell_id, field, lines)
        tops = [{"id": cid, "label": c["label"]} for cid, c in cells.items()
                if c["field"] == field and c["parent"] is None]
        object_cells = [t for t in tops if t["id"].split(".")[1] == "O"]
        fields[field] = {
            "title": lines[0].lstrip("# ").strip(), "canonical": f"pyramids/{field}.md",
            "governing_thought": found[2][1], "key_line": key_line_members(found[3][1]),
            "top_cells": [t["id"] for t in tops],
            "catalogue": catalogue_of(field, root, object_cells),
            "field_level_bindings": [], "cores_without_binding": [],
        }

    card_cell = {}
    for path in sorted((root / "cards" / "toolkit").glob("*.json")):
        for card in _json(path):
            cell = cells.get(card.get("taxonomy_cell"))
            if cell is None:
                raise RosettaError(f"card {card.get('id')} names a cell the registry lacks: {card.get('taxonomy_cell')}")
            card_cell[card["id"]] = card["taxonomy_cell"]
            cell["cards"].append({"id": card["id"], "name": card.get("name", "")})
            cell["tools"] += len(card.get("tools") or [])

    cores = load(root)
    bound_fields = {}
    for core in cores:
        for binding in core["bindings"]:
            entry = {"core": core["id"], "name": core["name"], "tool": binding["tool"], "maturity": binding.get("maturity")}
            bound_fields.setdefault(core["id"], set()).add(binding["field"])
            target = binding.get("cell") or ""
            if target in cells:
                cells[target]["bindings"].append(entry)
            elif CELL_RE.match(target):
                raise RosettaError(f"{core['id']} binds to a cell the registry lacks: {target}")
            elif binding["field"] in fields:
                fields[binding["field"]]["field_level_bindings"].append(entry)

    links = _json(root / "rosetta" / "card_links.json")["links"]
    names = {core["id"]: core["name"] for core in cores}
    for link in links:
        cell_id = card_cell.get(link["card"])
        if cell_id is None:
            raise RosettaError(f"card link names an unknown card: {link['card']}")
        cells[cell_id]["linked_cores"].append({
            "core": link["core"], "name": names.get(link["core"], "?"), "card": link["card"], "tool": link["tool"],
            "bound_in_field": cells[cell_id]["field"] in bound_fields.get(link["core"], set()),
        })
    for field, record in fields.items():
        record["cores_without_binding"] = sorted(
            core["id"] for core in cores
            if field not in bound_fields.get(core["id"], set()) and not (field == "MA" and core["face"] == "object"))

    return {
        "note": "Generated by scripts/build_pyramid_index.py. Do not edit by hand.",
        "sources": ["pyramids/*.md", "registry/registry.json", "cards/toolkit/*.json", "rosetta/cores*.json",
                    "rosetta/card_links.json", "pyramids/*.json (catalogue key lines only)"],
        "counts": {"fields": len(fields), "cells": len(cells), "cards": len(card_cell), "cores": len(cores),
                   "bindings_on_a_cell": sum(len(c["bindings"]) for c in cells.values()),
                   "bindings_at_field_level": sum(len(f["field_level_bindings"]) for f in fields.values()),
                   "card_links": len(links),
                   "catalogues_agreeing": sorted(f for f, r in fields.items() if r["catalogue"] and r["catalogue"]["agrees_with_key_line"]),
                   "catalogues_conflicting": sorted(f for f, r in fields.items() if r["catalogue"] and not r["catalogue"]["agrees_with_key_line"])},
        "fields": fields, "cells": cells,
    }


def read(root=ROOT):
    path = Path(root) / INDEX
    if not path.exists():
        raise RosettaError(f"{INDEX} is missing. Run: python3 scripts/build_pyramid_index.py")
    return _json(path)


def subtree(index, cell_id):
    """A cell and everything below it."""
    out, stack = [], [cell_id]
    while stack:
        current = stack.pop()
        out.append(current)
        stack.extend(reversed(index["cells"][current]["children"]))
    return out


def holes(index, cell_id):
    """Cores reached from this cell's cards that have no binding in the cell's field."""
    seen, out = set(), []
    for cid in subtree(index, cell_id):
        for link in index["cells"][cid]["linked_cores"]:
            if not link["bound_in_field"] and link["core"] not in seen:
                seen.add(link["core"])
                out.append(link)
    return out


def _core_lines(index, ids):
    bound, linked = {}, {}
    for cid in ids:
        for b in index["cells"][cid]["bindings"]:
            bound.setdefault((b["core"], b["name"]), []).append(f"{b['tool']} [{cid}]")
        for link in index["cells"][cid]["linked_cores"]:
            linked.setdefault((link["core"], link["name"]), set()).add(link["tool"])
    return bound, linked


def render_field(index, field):
    record = index["fields"][field]
    out = [f"# {record['title']}", "", f"Field {field}. Canonical pyramid: {record['canonical']}", "",
           "## Governing thought", record["governing_thought"], "", "## Key line"]
    out += [f"{n}. {member}" for n, member in enumerate(record["key_line"], 1)]
    for face, face_name in FACES.items():
        tops = [cid for cid in record["top_cells"] if cid.split(".")[1] == face]
        if not tops:
            continue
        out += ["", f"## Face {face}: {face_name}"]
        for cid in tops:
            ids = subtree(index, cid)
            cards = sum(len(index["cells"][i]["cards"]) for i in ids)
            tools = sum(index["cells"][i]["tools"] for i in ids)
            bound, linked = _core_lines(index, ids)
            out.append(f"- {cid}  {index['cells'][cid]['label']}: {len(ids) - 1} cells below, {cards} cards, "
                       f"{tools} tools, {len(bound)} cores bound, {len(linked)} cores linked by cards")
    catalogue = record["catalogue"]
    out += ["", "## Subfield catalogue"]
    if catalogue is None:
        out.append("None.")
    elif catalogue["agrees_with_key_line"]:
        out.append(f"{catalogue['file']} groups the published subfields under the same key line.")
    else:
        out.append(f"{catalogue['file']} uses a different key line. It is not attached to these cells:")
        out += [f"- {pillar['statement']}" for pillar in catalogue["pillars"]]
    out += ["", f"## Cores bound to {field} with no cell stated ({len(record['field_level_bindings'])})"]
    out += [f"- {b['core']}  {b['name']}: {b['tool']}" for b in record["field_level_bindings"]] or ["None."]
    out += ["", f"## Open holes: cores with no binding in {field} ({len(record['cores_without_binding'])})"]
    out.append(", ".join(record["cores_without_binding"]) or "None.")
    out += ["", f"Go down with: python3 taxonomy.py pyramid {record['top_cells'][0]}"]
    return "\n".join(out)


def render_cell(index, cell_id):
    cell = index["cells"][cell_id]
    field = cell["field"]
    out = [f"# {cell_id}  {cell['label']}", ""]
    trail, current = [], cell["parent"]
    while current:
        trail.append(f"{current} {index['cells'][current]['label']}")
        current = index["cells"][current]["parent"]
    out.append("Up: " + " < ".join(trail + [f"{field} (face {cell['face']}: {FACES[cell['face']]})"]))
    if cell["line"]:
        out.append(f"Stated at pyramids/{field}.md:{cell['line']}")
        if cell["text"] != f"{cell_id} {cell['label']}":
            out += ["", cell["text"]]
    else:
        out += ["", f"Listed in section 12 of pyramids/{field}.md. No separate statement was found in the file."]
    if cell["uses"]:
        out += ["", "Uses: " + ", ".join(cell["uses"])]
    out += ["", f"## Down ({len(cell['children'])})"]
    out += [f"- {child}  {index['cells'][child]['label']}" for child in cell["children"]] or ["Nothing below this cell."]
    ids = subtree(index, cell_id)
    cards = [(card, cid) for cid in ids for card in index["cells"][cid]["cards"]]
    tools = sum(index["cells"][i]["tools"] for i in ids)
    out += ["", f"## Toolkit cards here and below: {len(cards)} cards, {tools} tools"]
    out += [f"- {card['id']}  {card['name']}" + ("" if cid == cell_id else f"  [{cid}]") for card, cid in cards[:12]]
    if len(cards) > 12:
        out.append(f"… and {len(cards) - 12} more. Use --json for the full list.")
    bound, linked = _core_lines(index, ids)
    out += ["", f"## Cores bound here and below ({len(bound)})"]
    out += [f"- {core}  {name}: " + "; ".join(uses) for (core, name), uses in bound.items()] or ["None."]
    out += ["", f"## Cores linked through card tools ({len(linked)})"]
    out += [f"- {core}  {name}: " + "; ".join(sorted(uses)[:4]) + (" …" if len(uses) > 4 else "")
            for (core, name), uses in linked.items()] or ["None."]
    gaps = holes(index, cell_id)
    out += ["", f"## Open holes ({len(gaps)})",
            f"Cores that a card tool here points to, with no binding in {field}:" if gaps else "None found from this cell's cards."]
    out += [f"- {gap['core']}  {gap['name']}: via {gap['tool']} ({gap['card']})" for gap in gaps]
    return "\n".join(out)


def lookup(index, name):
    """Resolve a field code or cell ID. Raises RosettaError with near matches if unknown."""
    if name.upper() in index["fields"]:
        return "field", name.upper()
    if name in index["cells"]:
        return "cell", name
    near = sorted(cid for cid in index["cells"] if cid.startswith(name))[:8]
    hint = (" Cells starting with that: " + ", ".join(near) + ".") if near else ""
    raise RosettaError(f"'{name}' is neither a field code nor a cell ID.{hint}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="taxonomy.py pyramid", description="Walk a field's pyramid and see its cards, tools and cores.")
    parser.add_argument("name", help="a field code (EC) or a cell ID (EC.O.A2)")
    parser.add_argument("--json", action="store_true", help="print the index record instead of the report")
    args = parser.parse_args(argv)
    try:
        index = read()
        kind, key = lookup(index, args.name)
    except RosettaError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(index["fields" if kind == "field" else "cells"][key], ensure_ascii=False, indent=1))
    else:
        print(render_field(index, key) if kind == "field" else render_cell(index, key))
    return 0


if __name__ == "__main__":
    sys.exit(main())
