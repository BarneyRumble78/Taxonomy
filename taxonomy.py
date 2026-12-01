"""Taxonomy command line.

    python3 taxonomy.py --help              every command, by group
    python3 taxonomy.py <command> --help    one command's options

Cross-field tools (no language model unless a flag says so):
  study, pyramid, rosetta, transfer, connect-all
Interfaces:
  explore (local web page), mcp (local tool server for a model client)
Single-field modes from v3 (call the local model, except check):
  check, frame, survey, consult, connect

Model backend for the v3 modes: TAXONOMY_LLM=ollama (default, local) | manual | anthropic.
Anthropic also needs TAXONOMY_ADJUDICATE_PAID=1 (see engine/v3/llm.py). check calls a model only when
TAXONOMY_ADJUDICATE=1. survey, consult and connect save a run record in runs/. A failed run is saved
before the error is reported, and the message is one line plus that path.
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "engine" / "v3"))
sys.path.insert(0, str(ROOT / "engine"))

# Queue reasons are the ones a reviewer would see. The phrase is the public line.
_REVIEW = {"low_confidence", "stages_disagree", "no_cue"}
_OTHER = {
    "instruction": "This reads as an instruction, not a claim.",
    "multi_sentence": "These sentences do not share one owner.",
}


def abstain_line(reason):
    if reason in _OTHER:
        return _OTHER[reason]
    return "unsure, sent to review"


def _module(name):
    """A command that lives in engine/v3/<name>.py and has its own parser and main(argv)."""
    def run(rest):
        import importlib
        return importlib.import_module(name).main(rest)
    return run


def _legacy(mode):
    """A v3 mode handled by _main below. Errors are one line; a run record path is added when there is one."""
    def run(rest):
        try:
            _main([mode] + rest)
        except SystemExit:
            raise
        except Exception as exc:
            line = str(exc).strip().splitlines()[0] if str(exc).strip() else exc.__class__.__name__
            path = getattr(exc, "path", None)
            print(f"{line} ({path})" if path else line, file=sys.stderr)
            sys.exit(1)
        return None
    return run


# group, command, handler, one-line help. This table is the whole command tree.
COMMANDS = [
    ("Cross-field tools", "study", _module("study"), "one readable report for a question: matching cores, their conditions, uses and breaks, and matching cards"),
    ("Cross-field tools", "pyramid", _module("pyramid_index"), "walk a field's pyramid: a field (EC) or a cell (EC.O.A2), with its cards, cores and open holes"),
    ("Cross-field tools", "rosetta", _module("rosetta"), "work with cores: find, translate, holes, matrix, links, bridge, distance, relax, collide"),
    ("Cross-field tools", "transfer", _module("transfer"), "a brief for carrying a core into a new field (--fill asks the local model)"),
    ("Cross-field tools", "connect-all", _module("connect_all"), "rank toolkit cards across all fields for a problem and follow their cores"),
    ("Interfaces", "explore", _module("explorer"), "start the local web explorer on this machine"),
    ("Interfaces", "mcp", _module("mcp_server"), "start the local read-only tool server for a model client (MCP over stdio)"),
    ("Single-field modes (v3)", "check", _legacy("check"), "place one claim with the v2 classifier (--verdict for a ClaimGuard verdict)"),
    ("Single-field modes (v3)", "frame", _legacy("frame"), "restate a problem and give its signature (local model)"),
    ("Single-field modes (v3)", "survey", _legacy("survey"), "view a subject from several fields (local model)"),
    ("Single-field modes (v3)", "consult", _legacy("consult"), "consult one field on a problem (local model)"),
    ("Single-field modes (v3)", "connect", _legacy("connect"), "rank one field's toolkit cards for a problem (local model)"),
]


def build_parser():
    """The top-level parser. Each command keeps its own options: run '<command> --help' to see them."""
    groups = []
    for group in dict.fromkeys(row[0] for row in COMMANDS):
        lines = [f"  {name:12s} {text}" for g, name, _, text in COMMANDS if g == group]
        groups.append(group + ":\n" + "\n".join(lines))
    parser = argparse.ArgumentParser(
        prog="taxonomy.py", formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Taxonomy: 25 field pyramids, toolkit cards and shared formal cores, with tools to move ideas between fields.",
        epilog="\n\n".join(groups) + "\n\nRun 'python3 taxonomy.py <command> --help' for a command's options.")
    sub = parser.add_subparsers(dest="command", metavar="<command>", help="one of the commands listed below")
    for _, name, _, _ in COMMANDS:
        sub.add_parser(name, add_help=False)
    return parser


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    parser = build_parser()
    if not args or args[0] in ("-h", "--help"):
        parser.print_help()
        sys.exit(0 if args else 2)
    handlers = {name: handler for _, name, handler, _ in COMMANDS}
    if args[0] not in handlers:
        parser.error(f"unknown command '{args[0]}'. Commands: {', '.join(handlers)}")
    code = handlers[args[0]](args[1:])
    if code is not None:
        sys.exit(code)


def _main(argv=None):
    ap = argparse.ArgumentParser(prog="taxonomy.py", description="Single-field modes from v3: check, frame, survey, consult, connect.")
    ap.add_argument("mode", choices=["frame", "survey", "consult", "connect", "check"])
    ap.add_argument("text")
    ap.add_argument("--field", default="MA")
    ap.add_argument("--fields")
    ap.add_argument("--deepen", type=int, default=3)
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--llm")
    ap.add_argument("--verdict", action="store_true", help="Check mode: print a ClaimGuard verdict")
    ap.add_argument("--sources", help="JSON file of sources for --verdict")
    ap.add_argument("--tool-outputs", help="JSON file of tool outputs for --verdict")
    a = ap.parse_args(argv)
    if a.mode == "check" and a.verdict:
        from claimguard import verify
        sources = json.loads(Path(a.sources).read_text(encoding="utf-8")) if a.sources else None
        tools = json.loads(Path(a.tool_outputs).read_text(encoding="utf-8")) if a.tool_outputs else None
        llm = None
        if a.llm:
            from llm import get_llm
            backend = get_llm(a.llm)

            def llm(prompt, _backend=backend):
                raw = _backend(prompt)
                if isinstance(raw, dict):
                    return raw
                text = str(raw)
                start, end = text.find("{"), text.rfind("}")
                if start < 0 or end < start:
                    return {}
                return json.loads(text[start:end + 1])
        print(json.dumps(verify(a.text, sources, tools, llm=llm, split="model" if llm else "rule"), indent=1, ensure_ascii=False))
        return
    if a.mode == "check":
        import taxonomy_engine as te
        # None follows TAXONOMY_ADJUDICATE. Off, the default, calls no model.
        # --llm without --verdict does not call a model.
        detail = te.place_detail(a.text)
        placed = detail.get("placement")
        if not placed:
            print(abstain_line(detail.get("reason")))
            return
        print(json.dumps(placed, indent=1, ensure_ascii=False))
        return
    import core
    from llm import get_llm
    llm = get_llm(a.llm)
    if a.mode == "frame":
        out = core.frame(a.text, llm)
    elif a.mode == "survey":
        out = core.survey(a.text, llm, fields=a.fields.split(",") if a.fields else None)
    elif a.mode == "consult":
        out = core.consult(a.text, a.field, llm, deepen=a.deepen)
    else:
        out = core.connect_run(a.text, a.field, llm, top=a.top)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
