"""Cross-field Connect: rank toolkit cards across all 25 fields. No model calls.

Input is a problem stated in plain words, a problem signature, or both.
Output has two parts:

  candidates   toolkit cards from any field whose stated problems or
               signature match, with each tool's conditions to check
  via_cores    formal cores that match the problem, either by their own
               description or through the matched cards, with the tools and
               bindings in other fields that share the structure

Scoring is deterministic. Words and signature values that occur on many cards
count for less (inverse document frequency). Everything returned is a lead
with status "proposed" (R15); nothing here is verified.

    python3 taxonomy.py connect-all "customers arrive at random and wait for a free server"
    python3 taxonomy.py connect-all "..." --sig '{"task":["predict"]}' --home BU --away
    python3 taxonomy.py connect-all "..." --abstract        # a model restates the problem abstractly first
"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rosetta  # noqa: E402
from connect import WEIGHTS, _vals  # noqa: E402
from crosslinks import FIELDS  # noqa: E402
from rosetta import ROOT, RosettaError  # noqa: E402

STOP = set("""a an and are as at be by can do does for from has have how if in into is it its many may more most not of on or
our than that the their them then there these they this to under was we what when where which who why will with within without
would you your one two each any all some such so also between over about must should could using use used given find""".split())
TEXT_WEIGHT = 0.5          # share of the score from words when a signature is also given
POOL = 40                  # top cards whose cores feed the via_cores list
CORE_TEXT_WEIGHT = 0.6     # share of a core's score from its own description; the rest comes through matched cards


SUFFIXES = ("ations", "ation", "ings", "ing", "ed", "es", "ers", "er", "als", "al", "ly", "s", "e")


def stem(word):
    """Crude stemmer: trims one common ending so that arrive, arrivals and arriving meet."""
    if word.endswith("ies") and len(word) > 5:
        return word[:-3] + "i"
    for suffix in SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[:-len(suffix)]
            break
    if word.endswith("y") and len(word) > 3:
        word = word[:-1] + "i"
    return word


def words(text):
    """Lower-case content words, stemmed."""
    return [stem(word) for word in re.findall(r"[a-z][a-z\-]+", text.lower()) if word not in STOP and len(word) >= 3]


def load_cards(root=ROOT):
    """Every toolkit card that carries at least one tool."""
    folder = Path(root) / "cards" / "toolkit"
    cards = []
    for path in sorted(folder.glob("*.json")):
        for card in json.loads(path.read_text(encoding="utf-8")):
            if card.get("tools"):
                cards.append(card)
    if not cards:
        raise RosettaError(f"no toolkit cards with tools under {folder}")
    return cards


def card_text(card):
    parts = [card["name"]] + list(card.get("solves") or [])
    for tool in card["tools"]:
        parts += [tool["name"], tool.get("does", "")]
    return " ".join(parts)


class Index:
    """Cards with their words and signature values, and how rare each is."""

    def __init__(self, cards):
        self.cards = cards
        self.card_words = [set(words(card_text(card))) for card in cards]
        self.card_values = [{(facet, value) for facet, raw in (card.get("signature") or {}).items() for value in _vals(raw)}
                            for card in cards]
        count = len(cards)
        word_df = Counter(word for found in self.card_words for word in found)
        value_df = Counter(value for found in self.card_values for value in found)
        self.word_idf = {word: math.log(1 + count / df) for word, df in word_df.items()}
        self.value_idf = {value: math.log(1 + count / df) for value, df in value_df.items()}

    def score(self, position, problem_words, problem_values):
        """(score 0..1, matched words, matched signature values) for one card."""
        text_score, hit_words = 0.0, []
        if problem_words:
            known = [w for w in problem_words if w in self.word_idf]
            total = sum(self.word_idf[w] for w in known)
            hit_words = sorted(w for w in known if w in self.card_words[position])
            text_score = sum(self.word_idf[w] for w in hit_words) / total if total else 0.0
        sig_score, hit_values = 0.0, []
        if problem_values:
            weight = lambda value: WEIGHTS.get(value[0], 1.0) * self.value_idf.get(value, 0.0)
            total = sum(weight(v) for v in problem_values)
            hit_values = sorted(v for v in problem_values if v in self.card_values[position])
            sig_score = sum(weight(v) for v in hit_values) / total if total else 0.0
        if len(hit_words) == 1 and len(problem_words) >= 4:
            text_score *= 0.5              # one shared word is weak evidence
        if problem_words and problem_values:
            score = TEXT_WEIGHT * text_score + (1 - TEXT_WEIGHT) * sig_score
        else:
            score = text_score if problem_words else sig_score
        return score, hit_words, hit_values


def core_text(core):
    """A core's own words: structure, roles, assumptions, guarantee, and each field's tool and role fillers."""
    parts = [core["name"], core["structure"], core["guarantee"]] + list(core["roles"].values())
    parts += [item["text"] for item in core["assumptions"]]
    for binding in core["bindings"]:
        parts += [binding["tool"]] + list(binding["roles"].values())
    return " ".join(parts)


def match_cores(problem_words, cores):
    """core id -> (score 0..1, matched words): the problem's words against each core's own description."""
    docs = {core["id"]: set(words(core_text(core))) for core in cores}
    df = Counter(word for found in docs.values() for word in found)
    idf = {word: math.log(1 + len(docs) / count) for word, count in df.items()}
    known = [w for w in problem_words if w in idf]
    total = sum(idf[w] for w in known)
    out = {}
    for core_id, found in docs.items():
        hits = sorted(w for w in known if w in found)
        if len(hits) >= 2 or (hits and len(known) <= 2):
            out[core_id] = (sum(idf[w] for w in hits) / total, hits)
    return out


def connect_all(text="", signature=None, home=None, away=False, top=12, per_field=3, max_cores=8,
                root=ROOT, cards=None, links=None, cores=None, graph=None, meaning=False):
    """Rank toolkit cards across every field and follow their cores to other fields.

    home      the asker's own field. With a graph, each candidate reports its lineage distance from it.
    away      leave the home field out of the candidates.
    per_field at most this many candidates from any one field, so one field cannot fill the list.
    meaning   also rank cores by closeness in meaning (local embedding, rosetta/core_index.json). The three core
              rankings (own words, matched cards, meaning) are joined by reciprocal rank fusion. Off by default,
              so earlier runs reproduce. Its effect on connect-all has not been measured.
    """
    problem_words = sorted(set(words(text or "")))
    problem_values = {(facet, value) for facet, raw in (signature or {}).items() for value in _vals(raw)}
    if not problem_words and not problem_values:
        raise RosettaError("give a problem in words, a signature, or both")
    if home is not None and home not in FIELDS:
        raise RosettaError(f"unknown field {home}")
    if away and home is None:
        raise RosettaError("--away needs a home field")
    cards = load_cards(root) if cards is None else cards
    links = rosetta.load_links(root) if links is None else links
    cores = rosetta.load(root) if cores is None else cores
    core_of = {core["id"]: core for core in cores}
    links_by_card = {}
    for link in links:
        links_by_card.setdefault(link["card"], []).append(link)

    index = Index(cards)
    scored = []
    for position, card in enumerate(cards):
        score, hit_words, hit_values = index.score(position, problem_words, problem_values)
        if score > 0 and not (away and card["field"] == home):
            scored.append((score, card["id"], position, hit_words, hit_values))
    scored.sort(key=lambda row: (-row[0], row[1]))

    candidates, taken = [], Counter()
    for score, _, position, hit_words, hit_values in scored:
        card = cards[position]
        if taken[card["field"]] >= per_field:
            continue
        taken[card["field"]] += 1
        item = {
            "card": card["id"], "field": card["field"], "name": card["name"], "cell": card.get("taxonomy_cell"),
            "score": round(score, 3),
            "matched_words": hit_words, "matched_signature": [f"{facet}: {value}" for facet, value in hit_values],
            "solves": card.get("solves") or [],
            "tools": [{"name": tool["name"], "does": tool.get("does", ""), "check_conditions": tool.get("hypotheses") or []}
                      for tool in card["tools"]],
            "cores": sorted({link["core"] for link in links_by_card.get(card["id"], [])}),
            "card_status": card.get("status", "draft"), "status": "proposed"}
        if home and graph is not None and item["cell"]:
            item["lineage_distance_from_home"] = graph.distance(home, item["cell"])
        candidates.append(item)
        if len(candidates) >= top:
            break

    via_cards, core_from = Counter(), {}
    for score, _, position, _, _ in scored[:POOL]:
        card = cards[position]
        for link in links_by_card.get(card["id"], []):
            via_cards[link["core"]] += score
            core_from.setdefault(link["core"], []).append({"card": card["id"], "field": card["field"], "tool": link["tool"]})
    direct = match_cores(problem_words, cores) if problem_words else {}
    top_via = max(via_cards.values(), default=0.0)
    ranked = []
    for core_id in set(via_cards) | set(direct):
        by_text = direct.get(core_id, (0.0, []))
        by_cards = via_cards[core_id] / top_via if top_via else 0.0
        combined = CORE_TEXT_WEIGHT * by_text[0] + (1 - CORE_TEXT_WEIGHT) * by_cards if problem_words else by_cards
        ranked.append((combined, core_id, by_text, by_cards))
    ranked.sort(key=lambda row: (-row[0], row[1]))
    similarity = {}
    if meaning and problem_words:
        import core_index
        import study
        meant = core_index.by_meaning(text, cores, study.load_asked_as(root), root)
        similarity = {core_id: value for value, core_id in meant}
        rows = {row[1]: row for row in ranked}
        worded = [core_id for _, core_id in sorted(((-rows[c][2][0], c) for c in rows if rows[c][2][0] > 0))]
        carded = [core_id for _, core_id in sorted(((-rows[c][3], c) for c in rows if rows[c][3] > 0))]
        fused = core_index.fuse(worded, carded, [core_id for _, core_id in meant])
        ranked = [(value, core_id) + (rows[core_id][2:] if core_id in rows else ((0.0, []), 0.0)) for value, core_id in fused]
    via_cores = []
    for combined, core_id, by_text, by_cards in ranked[:max_cores]:
        core = core_of[core_id]
        reached_in = {entry["field"] for entry in core_from.get(core_id, [])}
        skip = reached_in | ({home} if away else set())
        elsewhere = {field: items for field, items in rosetta.tools_for(core_id, links).items() if field not in skip}
        via_cores.append({
            "core": core_id, "face": core["face"], "name": core["name"], "structure": core["structure"],
            "score": round(combined, 3), "matched_core_words": by_text[1], "score_from_cards": round(by_cards, 3),
            **({"similarity": round(similarity[core_id], 3)} if core_id in similarity else {}),
            "reached_through": core_from.get(core_id, []),
            "check_assumptions": [a["text"] for a in core["assumptions"]], "guarantee_if_all_hold": core["guarantee"],
            "tools_in_other_fields": elsewhere,
            "bindings_in_other_fields": [{"field": b["field"], "tool": b["tool"], "maturity": b["maturity"], "breaks": b["breaks"]}
                                         for b in core["bindings"] if b["field"] not in skip],
            "core_status": core["status"], "status": "proposed"})

    return {"kind": "connect-all", "text": text or "", "signature": signature or {}, "home": home, "away": away,
            "cards_searched": len(cards), "cards_matched": len(scored),
            "fields_in_candidates": sorted({item["field"] for item in candidates}),
            "candidates": candidates, "via_cores": via_cores,
            "note": "Leads only. Cards and cores are drafts; check each tool's conditions before use."}


def connect_abstract(text, llm, model_name="unknown", **options):
    """Restate the problem abstractly with a model, then search on the restatement and its signature.

    The original wording is not used for matching. The result carries the restatement under "framed".
    """
    import abstract as abstraction
    framed = abstraction.abstract(text, llm, model_name=model_name)
    out = connect_all(framed["search_text"], framed["signature"] or None, **options)
    out["kind"], out["original"], out["framed"] = "connect-all-abstract", text, framed
    out["note"] = "Searched on a model's abstract restatement, not the original wording. " + out["note"]
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog="connect-all", description=__doc__.split("\n")[0])
    parser.add_argument("text", nargs="?", default="", help="the problem in plain words")
    parser.add_argument("--sig", help="JSON signature, facets from signatures/vocabulary.json")
    parser.add_argument("--home", help="the asker's field code, such as EN")
    parser.add_argument("--away", action="store_true", help="leave the home field out")
    parser.add_argument("--top", type=int, default=12)
    parser.add_argument("--per-field", type=int, default=3)
    parser.add_argument("--brief", action="store_true", help="print a short table, not JSON")
    parser.add_argument("--abstract", action="store_true",
                        help="first restate the problem abstractly with the local model, then search on that")
    parser.add_argument("--meaning", action="store_true",
                        help="also rank cores by closeness in meaning, using the local embedding index")
    args = parser.parse_args(argv)
    try:
        signature = json.loads(args.sig) if args.sig else None
        if signature is not None and not isinstance(signature, dict):
            raise RosettaError("--sig must be a JSON object")
        graph = rosetta.Graph() if args.home else None
        options = {"home": args.home, "away": args.away, "top": args.top, "per_field": args.per_field, "graph": graph, "meaning": args.meaning}
        if args.abstract:
            from llm import LLMError, get_llm
            llm = get_llm()
            try:
                out = connect_abstract(args.text, llm, model_name=getattr(llm, "model", type(llm).__name__), **options)
            except LLMError as error:
                raise RosettaError(f"model call failed: {error}") from error
        else:
            out = connect_all(args.text, signature, **options)
    except (RosettaError, ValueError) as error:
        print(f"connect-all: {error}", file=sys.stderr)
        return 2
    if args.brief:
        if "framed" in out:
            print(f"restated as: {out['framed']['abstract']}")
            print(f"signature: {json.dumps(out['framed']['signature'])}  carried-over words: {out['framed']['carried_over_share']:.0%}")
        print(f"{out['cards_matched']} of {out['cards_searched']} cards matched; fields: {', '.join(out['fields_in_candidates'])}")
        for item in out["candidates"]:
            tools = "; ".join(tool["name"] for tool in item["tools"][:3])
            print(f"  {item['score']:.2f}  {item['field']}  {item['name'][:38]:38s}  {tools[:70]}")
        for core in out["via_cores"][:6]:
            other = ", ".join(sorted(set(core["tools_in_other_fields"]) | {b["field"] for b in core["bindings_in_other_fields"]}))
            print(f"  core {core['score']:.2f}  {core['core']}  [{', '.join(core['matched_core_words'][:6])}]  also in: {other}")
    else:
        print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
