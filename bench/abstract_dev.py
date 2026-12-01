"""Development measurement: does the abstraction step improve retrieval?

Compares connect_all on the original wording with connect_all on a model's
abstract restatement, on the 50 development problems. Reads the answer key.
The development set is fully seen, so this is a development measurement and
not evidence. Abstractions are logged in bench/runs/abstractions.json.

    python3 -m bench.abstract_dev            # make abstractions (slow), then compare
    python3 -m bench.abstract_dev --compare  # compare from the logged abstractions
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import abstract as abstraction  # noqa: E402
import connect_all as ca  # noqa: E402
from bench import harness, score  # noqa: E402

LOG = ROOT / "bench" / "runs" / "abstractions.json"
BIG = 10 ** 6
CARDS, CORES = harness.CONTEXT_CARDS, harness.CONTEXT_CORES


def make_abstractions():
    done = json.loads(LOG.read_text(encoding="utf-8"))["abstractions"] if LOG.is_file() else {}
    todo = harness.problems()
    for number, p in enumerate(todo, 1):
        if p["id"] in done:
            continue
        try:
            done[p["id"]] = abstraction.abstract(p["problem"], harness.ollama, model_name=harness.MODEL)
        except Exception as error:                  # logged, never hidden
            done[p["id"]] = {"error": f"{type(error).__name__}: {error}"[:300]}
        print(f"  {number}/{len(todo)} {p['id']} {'ERROR' if 'error' in done[p['id']] else 'ok'}", flush=True)
        LOG.write_text(json.dumps({"model": harness.MODEL, "temperature": 0, "seed": 1, "abstractions": done},
                                  indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return done


def measures(connect, text, signature, wanted):
    """Retrieval measures for one problem and one way of searching."""
    out = ca.connect_all(text, signature or None, root=ROOT, **connect.data, top=BIG, per_field=BIG, max_cores=BIG)
    cards, cores = out["candidates"], out["via_cores"]
    card_class = lambda c: harness.msc_class(connect.card_of[c["card"]].get("node"))
    core_class = lambda c: harness.msc_class(connect.core_of[c["core"]].get("ma_node"))
    lead_lines = ["; ".join(t["name"] for t in c["tools"][:3]) for c in cards[:CARDS]] + [c["name"] for c in cores[:CORES]]
    top_fields = [c["field"] for c in cards[:CARDS]]
    return {
        "class_in_top_cards": any(card_class(c) in wanted["msc"] for c in cards[:CARDS]) if wanted["msc"] else None,
        "class_in_top_cores": any(core_class(c) in wanted["msc"] for c in cores[:CORES]) if wanted["msc"] else None,
        "lead_by_words": any(score.tool_hit(line, wanted["tool"]) for line in lead_lines),
        "source_field_share": sum(1 for f in top_fields if f in wanted["field"]) / len(top_fields) if top_fields else 0.0,
        "fields_in_top_cards": len(set(top_fields)),
    }


def compare(abstractions):
    key = {a["id"]: score.parse_answer(a) for a in json.loads(score.ANSWERS.read_text(encoding="utf-8"))["answers"]}
    connect = harness.Connect()
    rows = []
    for p in harness.problems():
        framed = abstractions.get(p["id"], {"error": "missing"})
        if "error" in framed:
            rows.append({"id": p["id"], "error": framed["error"]})
            continue
        rows.append({"id": p["id"], "carried_over_share": framed["carried_over_share"],
                     "plain": measures(connect, p["problem"], None, key[p["id"]]),
                     "abstract": measures(connect, framed["search_text"], framed["signature"], key[p["id"]])})
    ok = [r for r in rows if "error" not in r]
    print(f"problems: {len(rows)}; abstraction errors: {len(rows) - len(ok)}; cores in system: {len(connect.data['cores'])}")
    print(f"median share of original content words carried into the restatement: {sorted(r['carried_over_share'] for r in ok)[len(ok) // 2]:.2f}")

    def paired(name, applies=lambda r: True):
        group = [r for r in ok if applies(r)]
        a = sum(1 for r in group if r["plain"][name]); b = sum(1 for r in group if r["abstract"][name])
        only_plain = sum(1 for r in group if r["plain"][name] and not r["abstract"][name])
        only_abs = sum(1 for r in group if r["abstract"][name] and not r["plain"][name])
        print(f"  {name:22s} plain {a:2d}/{len(group)}   abstract {b:2d}/{len(group)}   (plain only {only_plain}, abstract only {only_abs}, exact McNemar p = {score.mcnemar_exact(only_plain, only_abs):.3f})")

    has_class = lambda r: r["plain"]["class_in_top_cards"] is not None
    paired("class_in_top_cards", has_class)
    paired("class_in_top_cores", has_class)
    paired("lead_by_words")
    mean = lambda name, which: sum(r[which][name] for r in ok) / len(ok)
    print(f"  mean share of top-{CARDS} cards from a source field: plain {mean('source_field_share', 'plain'):.2f}   abstract {mean('source_field_share', 'abstract'):.2f}")
    print(f"  mean number of fields among top-{CARDS} cards:        plain {mean('fields_in_top_cards', 'plain'):.1f}    abstract {mean('fields_in_top_cards', 'abstract'):.1f}")
    (ROOT / "bench" / "abstract_dev_rows.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["--compare"]:
        compare(json.loads(LOG.read_text(encoding="utf-8"))["abstractions"])
    else:
        compare(make_abstractions())
