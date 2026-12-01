"""Read-only tools over the pyramids, cards and cores. One layer for the MCP server and the web explorer.

Every tool is deterministic and calls no language model. `study` uses the local embedding index unless
words_only is set. A bad argument raises RosettaError; nothing returns empty in place of an error.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pyramid_index  # noqa: E402
import rosetta  # noqa: E402
from rosetta import RosettaError  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
_CACHE = {}


def _cores():
    if "cores" not in _CACHE:
        _CACHE["cores"] = rosetta.load(ROOT)
    return _CACHE["cores"]


def _index():
    if "index" not in _CACHE:
        _CACHE["index"] = pyramid_index.read(ROOT)
    return _CACHE["index"]


def _need(value, name):
    if not isinstance(value, str) or not value.strip():
        raise RosettaError(f"'{name}' is required")
    return value.strip()


def study(question, words_only=False, max_cores=3, max_cards=6):
    """Matching cores with conditions, uses by field and breaks, then matching toolkit cards."""
    import study as study_module
    return study_module.study(_need(question, "question"), root=ROOT, max_cores=int(max_cores), max_cards=int(max_cards),
                              use_meaning=not words_only)


def pyramid(name):
    """A field (EC) or a cell (EC.O.A2): what is above and below, its cards, cores and open holes."""
    index = _index()
    kind, key = pyramid_index.lookup(index, _need(name, "name"))
    if kind == "field":
        record = dict(index["fields"][key])
        record["kind"], record["field"] = "field", key
        record["cells"] = [{"id": cid, "label": index["cells"][cid]["label"], "face": index["cells"][cid]["face"],
                            "cells_below": len(pyramid_index.subtree(index, cid)) - 1} for cid in record["top_cells"]]
        return record
    cell = dict(index["cells"][key])
    below = pyramid_index.subtree(index, key)
    cell["kind"], cell["id"] = "cell", key
    cell["children"] = [{"id": cid, "label": index["cells"][cid]["label"]} for cid in cell["children"]]
    cell["cards_here_and_below"] = sum(len(index["cells"][cid]["cards"]) for cid in below)
    cell["bindings_here_and_below"] = [dict(b, cell=cid) for cid in below for b in index["cells"][cid]["bindings"]]
    cell["linked_cores_here_and_below"] = [dict(link, cell=cid) for cid in below for link in index["cells"][cid]["linked_cores"]]
    cell["open_holes"] = pyramid_index.holes(index, key)
    return cell


def fields():
    """The 25 fields with their titles and key lines."""
    index = _index()
    return [{"field": code, "title": record["title"], "key_line": record["key_line"]} for code, record in index["fields"].items()]


def cores():
    """Every core: id, face, name and the fields it is used in."""
    return [{"core": c["id"], "face": c["face"], "name": c["name"], "status": c["status"],
             "fields": sorted({b["field"] for b in c["bindings"]})} for c in _cores()]


def core(core_id):
    """One core in full."""
    return rosetta.core_by_id(_cores(), _need(core_id, "core"))


def translate(core, source, target, source_tool=None, target_tool=None):
    """Map one field's use of a core onto another field's use, role by role and condition by condition."""
    found = rosetta.core_by_id(_cores(), _need(core, "core"))
    return rosetta.translate(found, rosetta.one_binding(found, _need(source, "source"), source_tool),
                             rosetta.one_binding(found, _need(target, "target"), target_tool))


def relax(core, drop):
    """Drop one or more conditions of a core (a2, or a1,a2) and see what is recorded to follow."""
    found = rosetta.core_by_id(_cores(), _need(core, "core"))
    items = drop if isinstance(drop, list) else [part.strip() for part in _need(drop, "drop").split(",")]
    return rosetta.relax(found, [item for item in items if item], rosetta.load_relations(ROOT), _cores())


def collide(core_a, core_b):
    """Two cores side by side: shared fields, their conditions, and open questions."""
    return rosetta.collide(rosetta.core_by_id(_cores(), _need(core_a, "core_a")),
                           rosetta.core_by_id(_cores(), _need(core_b, "core_b")), rosetta.load_links(ROOT))


def holes(core=None, field=None):
    """Fields where a core has no recorded use. Give a core, a field, or both."""
    if not core and not field:
        raise RosettaError("give a core, a field, or both")
    return rosetta.holes(_cores(), core or None, field.upper() if field else None)


def transfer(core, field):
    """A brief for carrying a core into a field where it has no recorded use. No model is called."""
    import transfer as transfer_module
    if "graph" not in _CACHE:
        _CACHE["graph"] = rosetta.Graph(cores=_cores())
    return transfer_module.brief(rosetta.core_by_id(_cores(), _need(core, "core")), _need(field, "field").upper(), _CACHE["graph"])


def _text(description):
    return {"type": "string", "description": description}


# name -> (function, one-line description, JSON schema of the arguments)
TOOLS = {
    "study": (study, "Find the shared structures (cores) and toolkit cards that bear on a question. Returns each core's conditions, guarantee, uses by field and where it breaks. Draft material.",
              {"type": "object", "properties": {"question": _text("a question, a method name or a core id"),
                                                "words_only": {"type": "boolean", "description": "rank by shared words alone, without the local embedding index"}},
               "required": ["question"]}),
    "pyramid": (pyramid, "Walk a field's Minto pyramid. Give a field code (EC) or a cell ID (EC.O.A2). Returns the governing thought and key line, or the cell with what is above and below it, its cards, bound cores and open holes.",
                {"type": "object", "properties": {"name": _text("a field code such as EC, or a cell ID such as EC.O.A2")}, "required": ["name"]}),
    "translate": (translate, "Map one field's use of a core onto another field's use: which thing plays each role, and which conditions hold in each field.",
                  {"type": "object", "properties": {"core": _text("core id, such as RC-diffusion"), "source": _text("field code to translate from"),
                                                    "target": _text("field code to translate to"),
                                                    "source_tool": _text("part of a tool name, if the core has several uses in the source field"),
                                                    "target_tool": _text("part of a tool name, if the core has several uses in the target field")},
                   "required": ["core", "source", "target"]}),
    "relax": (relax, "Drop one or more conditions of a core. Returns the conditions kept, the guarantee no longer licensed, the recorded result (a core or an open hole), and the fields where the condition already fails.",
              {"type": "object", "properties": {"core": _text("core id"), "drop": _text("condition ids, comma separated, such as a2 or a1,a2")},
               "required": ["core", "drop"]}),
    "collide": (collide, "Set two cores side by side: fields where both are used, their conditions, and fields where only one is used, each posed as an open question.",
                {"type": "object", "properties": {"core_a": _text("first core id"), "core_b": _text("second core id")}, "required": ["core_a", "core_b"]}),
    "holes": (holes, "List fields where a core has no recorded use, with the questions to ask before trying it there. Give a core, a field, or both.",
              {"type": "object", "properties": {"core": _text("core id"), "field": _text("field code")}}),
    "transfer": (transfer, "A brief for carrying a core into a field: roles to fill, conditions to check, the nearest fields that already use it. No model is called; the brief is a set of questions.",
                 {"type": "object", "properties": {"core": _text("core id"), "field": _text("field code")}, "required": ["core", "field"]}),
}


def call(name, arguments):
    """Run a tool by name with a dict of arguments. Unknown tools and unknown arguments are errors."""
    if name not in TOOLS:
        raise RosettaError(f"unknown tool '{name}'; tools are: {', '.join(TOOLS)}")
    function, _, schema = TOOLS[name]
    arguments = arguments or {}
    if not isinstance(arguments, dict):
        raise RosettaError("arguments must be an object")
    extra = sorted(set(arguments) - set(schema["properties"]))
    if extra:
        raise RosettaError(f"{name} does not take: {', '.join(extra)}")
    missing = [key for key in schema.get("required", []) if key not in arguments]
    if missing:
        raise RosettaError(f"{name} needs: {', '.join(missing)}")
    return function(**arguments)
