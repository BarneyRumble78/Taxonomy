"""Study report: one question in, one readable report out. No model.

Given a question, a method name or a core id, the report shows:
  1. the shared structures (cores) that match, each with its conditions and what they guarantee;
  2. where each structure is used in other fields, which conditions hold there, and where it breaks;
  3. the toolkit cards that match, across all fields, with the checks each tool needs.

Everything shown is draft material. The report says so, and says when nothing matches.
Ranking fuses two lists: rare words shared with the question, and closeness in meaning from a local
embedding (rosetta/core_index.json). Measured figures: eval/study/README.md.

    python3 taxonomy.py study "which estimators fail together under sensor bias"
    python3 taxonomy.py study "simulated annealing" --out report.md
    python3 taxonomy.py study "why do redundant systems fail together" --ask    (a local model picks the structures)
    python3 taxonomy.py study "..." --words-only                             (no embedding model)
    python3 taxonomy.py study --list
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import connect_all as ca  # noqa: E402
import core_index  # noqa: E402
import rosetta  # noqa: E402
from rosetta import RosettaError  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CODE_WORDS = {"y": "holds", "~": "roughly", "n": "fails", "?": "unknown"}
MIN_NAME = 6          # shortest name counted as a mention in the question
ASKED_AS = "rosetta/asked_as.json"
SHORTLIST = 15        # cores the word ranking passes to the model when --ask is used
ROUGH = 5             # letters kept by the rough stem
MIN_SHARED = 2        # rare words a core must share with the question
FILLER = {w[:ROUGH] for w in "get gets need needs too different field fields why which what when where does this that these those much way ways work works use used using problem problems method methods".split()}
MIN_SCORE = 0.25      # share of the question's weighted words a core must cover
# A core is shown by meaning only when it is close enough. Both floors are set by one rule from the 30 calibration
# questions in eval/study/negative_controls.json (unrelated questions) and by nothing else: run
# eval/study/measure_floor.py after the core index changes. Figures: eval/study/README.md.
SHOW_ALONE = 0.62     # similarity at which a core is shown although it shares no rare word with the question
SHOW_WITH_WORDS = 0.55  # similarity at which a core that shares a rare word is shown


def named_in(text, cores):
    """Cores the question mentions outright: by id, by name, or by the name of a tool bound to them."""
    low = " ".join(text.lower().split())
    found = []
    for core in cores:
        names = [core["id"].lower(), core["name"].lower()] + [b["tool"].lower() for b in core["bindings"]]
        if any((len(name) >= MIN_NAME and name in low) or (len(low) >= MIN_NAME and low in name) for name in names):
            found.append(core["id"])
    return found


def rough(word):
    """A cruder stem than Connect's, so 'fairly' meets 'fairness' and 'treats' meets 'treatment'."""
    return word[:ROUGH] if len(word) > ROUGH else word


def load_asked_as(root=ROOT):
    """Phrases people use when they need each core: core id -> [phrase]. Empty if the file is absent.

    The phrases are written by a local model (rosetta/asked_as.json, generated-unverified). They widen the
    words a core can be found by; they are never shown as claims.
    """
    path = Path(root) / ASKED_AS
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))["items"]
    except (json.JSONDecodeError, KeyError) as exc:
        raise RosettaError(f"{ASKED_AS} is malformed: {exc}")


def by_own_words(text, cores, asked_as=None, min_shared=None):
    """Cores ranked by rare words shared with the question. Returns [(score, core id, shared words)]."""
    asked_as = asked_as or {}
    docs = {core["id"]: {rough(w) for w in ca.words(ca.core_text(core) + " " + " ".join(asked_as.get(core["id"], [])))} for core in cores}
    seen_in = Counter(word for found in docs.values() for word in found)
    asked = {rough(w) for w in ca.words(text)} - FILLER
    weight = {w: math.log(1 + len(docs) / seen_in[w]) for w in asked if w in seen_in}
    total = sum(weight.values())
    ranked = []
    for core_id, found in docs.items():
        shared = sorted(w for w in weight if w in found)
        if len(shared) >= (MIN_SHARED if min_shared is None else min_shared):
            ranked.append((sum(weight[w] for w in shared) / total, core_id, shared))
    return sorted(ranked, key=lambda row: (-row[0], row[1]))


def close_enough(shared, similarity):
    """Whether a core may be shown: close in meaning alone, or sharing a rare word and fairly close."""
    return similarity >= SHOW_ALONE or (bool(shared) and similarity >= SHOW_WITH_WORDS)


def hybrid(text, cores, asked_as=None, root=ROOT, vector=None, floor=True):
    """Cores ranked by words and meaning together. Returns [(core id, shared words, similarity)], best first.

    The two lists are joined by reciprocal rank fusion. With floor, only cores that pass close_enough are
    returned, so an unrelated question returns nothing and a question in fresh words can still be found by
    meaning. With floor=False every core is returned in fused order.
    """
    asked_as = asked_as or {}
    worded = by_own_words(text, cores, asked_as, min_shared=1)
    shared = {core_id: found for _, core_id, found in worded}
    meant = core_index.by_meaning(text, cores, asked_as, root, vector)
    similarity = {core_id: value for value, core_id in meant}
    fused = core_index.fuse([core_id for _, core_id, _ in worded], [core_id for _, core_id in meant])
    rows = [(core_id, shared.get(core_id, []), similarity[core_id]) for _, core_id in fused]
    return [row for row in rows if close_enough(row[1], row[2])] if floor else rows


def ask_prompt(text, cores, limit):
    lines = "\n".join(f"{core['id']}: {core['name']}. {core['structure']} Used for: {'; '.join(b['tool'] for b in core['bindings'][:5])}." for core in cores)
    return (f"A researcher asks: {text}\n\nBelow is a catalogue of shared structures, one per line, as 'id: name. description'.\n"
            f"Choose up to {limit} that bear most directly on the question, best first. Choose fewer, or none, if fewer fit.\n"
            "Use ids exactly as written. Do not invent ids.\n\n"
            f"{lines}\n\nReply with JSON only:\n"
            '{"choices": [{"id": "an id from the catalogue", "reason": "one sentence on why it bears on the question"}]}')


def ask_model(text, cores, llm, limit):
    """A local model's choice of cores. Returns [(core id, reason)]. A malformed reply or an unknown id is an error."""
    reply = llm(ask_prompt(text, cores, limit), max_tokens=600)
    choices = reply.get("choices") if isinstance(reply, dict) else None
    if not isinstance(choices, list):
        raise RosettaError("the model's reply had no list of choices")
    known = {core["id"] for core in cores}
    picked = []
    for choice in choices[:limit]:
        if not isinstance(choice, dict) or choice.get("id") not in known:
            raise RosettaError(f"the model named a structure that does not exist: {choice.get('id') if isinstance(choice, dict) else choice!r}")
        if choice["id"] not in {c for c, _ in picked}:
            picked.append((choice["id"], " ".join(str(choice.get("reason", "")).split())))
    return picked


def core_section(core, why):
    """One core as plain data for the report."""
    codes = Counter()
    rows = []
    for binding in core["bindings"]:
        met = binding["assumptions_met"]
        for key, code in met.items():
            if code in ("n", "~"):
                codes[key] += 1
        rows.append({"field": binding["field"], "tool": binding["tool"], "maturity": binding["maturity"],
                     "conditions": {key: met[key] for key in sorted(met)},
                     "guarantee_carries": all(code == "y" for code in met.values()),
                     "breaks": binding["breaks"]})
    text = {a["id"]: a["text"] for a in core["assumptions"]}
    weakest = [{"condition": key, "text": text[key], "fields_where_weak": count} for key, count in codes.most_common(2)]
    return {"core": core["id"], "face": core["face"], "name": core["name"], "anchor": rosetta.anchor_of(core),
            "why_shown": why, "structure": core["structure"],
            "conditions": [{"id": a["id"], "text": a["text"]} for a in core["assumptions"]],
            "guarantee": core["guarantee"], "uses": rows, "conditions_most_often_weak": weakest,
            "status": core["status"]}


def study(text, root=ROOT, max_cores=3, max_cards=6, llm=None, model_name=None, use_asked_as=True, use_meaning=True, vector=None):
    """Build the report data for a question. Raises RosettaError when nothing matches.

    With llm, a local model chooses the structures from a shortlist; its choices are marked as such.
    use_meaning=False ranks by words alone, as before the embedding index existed.
    """
    if not text or not text.strip():
        raise RosettaError("give a question, a method name or a core id")
    cores = rosetta.load(root)
    by_id = {core["id"]: core for core in cores}
    result = ca.connect_all(text, top=max_cards, max_cores=max_cores, root=root)
    chosen = [(core_id, "named in the question") for core_id in named_in(text, cores)]
    phrases = load_asked_as(root) if use_asked_as else None
    ranked = hybrid(text, cores, phrases, root, vector, floor=False) if use_meaning else None
    fused = [row for row in ranked if close_enough(row[1], row[2])] if use_meaning else None
    closeness = {core_id: value for core_id, _, value in ranked} if use_meaning else {}
    if llm is not None and (fused or not use_meaning):
        # Two stages: the ranking narrows the catalogue to a shortlist, then the model reads fuller entries and picks.
        # With the meaning ranking, the model is asked only when some core is close enough to the question.
        if use_meaning:
            short_ids = [core_id for core_id, _, _ in ranked[:SHORTLIST]]
        else:
            short_ids = [core_id for _, core_id, _ in by_own_words(text, cores, phrases, min_shared=1)[:SHORTLIST]]
        shortlist = [by_id[core_id] for core_id in short_ids] or cores
        for core_id, reason in ask_model(text, shortlist, llm, max_cores):
            if core_id not in {c for c, _ in chosen}:
                chosen.append((core_id, f"chosen by {model_name or 'a local model'} (unverified): {reason}"))
    if fused is not None:
        for core_id, shared, similarity in fused[:max_cores]:
            if core_id not in {c for c, _ in chosen}:
                words_note = f"; shares the words: {', '.join(shared)}" if shared else ""
                chosen.append((core_id, f"close in meaning (similarity {similarity:.2f}){words_note}"))
    else:
        for score, core_id, shared in by_own_words(text, cores, phrases):
            if score >= MIN_SCORE and core_id not in {c for c, _ in chosen}:
                chosen.append((core_id, f"shares the words: {', '.join(shared)}"))
    for item in result["via_cores"]:
        # A core reached through a card is held to the same floor: the card supplies the shared words.
        if use_meaning and not close_enough(True, closeness[item["core"]]):
            continue
        if item["core"] not in {c for c, _ in chosen}:
            chosen.append((item["core"], "linked from a matching toolkit card"))
    chosen = chosen[:max(max_cores, len(named_in(text, cores)))]
    cards = [{"card": c["card"], "field": c["field"], "name": c["name"], "matched_words": c["matched_words"],
              "tools": [{"name": t["name"], "does": t.get("does", ""), "check": t.get("check_conditions", [])} for t in c["tools"]]}
             for c in result["candidates"]]
    # When no core is close enough, name the nearest ones in one line each, marked as below the floor.
    nearest = [{"core": core_id, "name": by_id[core_id]["name"], "similarity": round(value, 2)}
               for core_id, _, value in (ranked or [])[:3]] if use_meaning and not chosen else []
    if not chosen and not cards:
        raise RosettaError("nothing in the cores or cards matches that question; try naming a method or using other words")
    return {"kind": "study", "question": text.strip(), "chosen_by": model_name if llm is not None else ("shared words and meaning" if use_meaning else "shared words"),
            "structures": [core_section(by_id[core_id], why) for core_id, why in chosen],
            "nearest_below_floor": nearest,
            "cards": cards, "cards_searched": result["cards_searched"], "cores_searched": len(cores),
            "status": "draft",
            "note": "Leads, not findings. Cores and cards are drafts written by a model. An independent audit found most core "
                    "claims it sampled were missing a condition. Check each condition against a textbook before relying on it."}


def render(report):
    """The report as Markdown."""
    out = [f"# Study: {report['question']}", "",
           f"*Draft. {report['note']}*", "",
           f"Searched {report['cores_searched']} shared structures and {report['cards_searched']} toolkit cards. "
           + ("No language model was used; a local embedding model helped rank the structures." if report["chosen_by"] == "shared words and meaning"
              else "No model was used." if report["chosen_by"] == "shared words" else f"Structures were chosen by the local model {report['chosen_by']}; its choices are unverified."), ""]
    if not report["structures"]:
        out += ["## Shared structures", "", "No shared structure is close enough to this question. The cards below matched on words alone and may be unrelated.", ""]
        if report.get("nearest_below_floor"):
            out += ["Nearest structures, each too far from the question to show in full: "
                    + "; ".join(f"`{n['core']}` {n['name']} (similarity {n['similarity']:.2f})" for n in report["nearest_below_floor"]) + ".", ""]
    for number, s in enumerate(report["structures"], 1):
        out += [f"## {number}. {s['name']}", "",
                f"`{s['core']}` · {s['face']} core · anchor {s['anchor']} · {s['why_shown']}", "",
                s["structure"], "", "**It holds when:**", ""]
        out += [f"- **{c['id']}** {c['text']}" for c in s["conditions"]]
        out += ["", f"**Then:** {s['guarantee']}", "", "**Where it is used, and which conditions hold there:**", ""]
        ids = [c["id"] for c in s["conditions"]]
        out += ["| Field | Tool | " + " | ".join(ids) + " | All hold? |", "|---|---|" + "---|" * (len(ids) + 1)]
        for use in s["uses"]:
            cells = " | ".join(CODE_WORDS[use["conditions"][key]] for key in ids)
            out.append(f"| {use['field']} | {use['tool']} ({use['maturity']}) | {cells} | {'yes' if use['guarantee_carries'] else 'no'} |")
        out += ["", "**Where it breaks:**", ""]
        out += [f"- {use['field']}, {use['tool']}: {' '.join(use['breaks'])}" for use in s["uses"]]
        if s["conditions_most_often_weak"]:
            out += ["", "**Conditions that most often fail or hold only roughly:**", ""]
            out += [f"- {w['condition']} ({w['fields_where_weak']} of {len(s['uses'])} uses): {w['text']}" for w in s["conditions_most_often_weak"]]
        out.append("")
    if report["cards"]:
        out += ["## Toolkit cards that match", ""]
        for card in report["cards"]:
            out += [f"### {card['field']}: {card['name']}", f"`{card['card']}` · matched on: {', '.join(card['matched_words']) or 'signature'}", ""]
            for tool in card["tools"]:
                check = f" Check: {'; '.join(tool['check'])}." if tool["check"] else ""
                out.append(f"- **{tool['name']}**: {tool['does']}.{check}".replace("..", "."))
            out.append("")
    out += ["## Next steps", "",
            "- `python3 taxonomy.py rosetta translate <core> <from field> <to field>` restates a structure in another field's terms.",
            "- `python3 taxonomy.py rosetta holes --core <core>` lists fields where the structure has no recorded use.",
            "- `python3 taxonomy.py transfer <core> <field>` writes a brief for carrying it into a new field.", ""]
    return "\n".join(out)


def listing(root=ROOT):
    """Every core, grouped by face, as Markdown."""
    out = ["# Shared structures available", ""]
    cores = rosetta.load(root)
    for face, title in (("object", "Mathematical structures"), ("method", "Shared procedures"), ("warrant", "Standards of acceptance")):
        out += [f"## {title}", ""]
        out += [f"- `{c['id']}`: {c['name']} ({len(c['bindings'])} fields)" for c in cores if c["face"] == face]
        out.append("")
    return "\n".join(out)


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(prog="taxonomy.py study", description="One readable report for a question, a method name or a core id.")
    parser.add_argument("text", nargs="*", help="the question, in plain words")
    parser.add_argument("--ask", action="store_true", help="let a local model pick the cores from the shortlist (set TAXONOMY_MODEL)")
    parser.add_argument("--words-only", action="store_true", help="rank by shared words alone, without the local embedding index")
    parser.add_argument("--out", metavar="FILE", help="write the report to this file")
    parser.add_argument("--json", action="store_true", help="print the report as JSON, not Markdown")
    parser.add_argument("--list", action="store_true", help="list every core and stop")
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        if args.list:
            print(listing())
            return 0
        llm = name = None
        if args.ask:
            from llm import LLMError, get_llm
            try:
                llm = get_llm()
            except LLMError as exc:
                raise RosettaError(str(exc))
            name = getattr(llm, "model", type(llm).__name__)
        try:
            report = study(" ".join(args.text), llm=llm, model_name=name, use_meaning=not args.words_only)
        except RosettaError:
            raise
        except Exception as exc:
            if llm is None:
                raise
            raise RosettaError(f"the local model failed ({exc}). Is Ollama running? Run again without --ask for the report without it.")
        body = json.dumps(report, indent=1, ensure_ascii=False) if args.json else render(report)
        if args.out:
            Path(args.out).write_text(body + "\n", encoding="utf-8")
            print(f"wrote {args.out}")
        else:
            print(body)
        return 0
    except RosettaError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
