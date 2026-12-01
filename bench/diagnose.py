"""Error analysis of the development run. Reads the answer key. Development use only.

Asks, for each problem, where the chain broke:
  1. coverage   is the answer anywhere in the knowledge base?
  2. retrieval  where did Connect rank it?
  3. delivery   was it in the context shown to the model?
  4. use        did the model's answer hit when the lead was there?

    python3 -m bench.diagnose
"""
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import connect_all as ca  # noqa: E402
from bench import harness, score  # noqa: E402

BIG = 10 ** 6


def load():
    key = {a["id"]: score.parse_answer(a) for a in json.loads(score.ANSWERS.read_text(encoding="utf-8"))["answers"]}
    raw = {a["id"]: a for a in json.loads(score.ANSWERS.read_text(encoding="utf-8"))["answers"]}
    problems = {p["id"]: p["problem"] for p in harness.problems()}
    runs = {name: json.loads((score.RUNS / f"{name}.json").read_text(encoding="utf-8"))["outputs"]
            for name in ("local_model", "model_with_connect", "model_with_placebo", "connect_full")}
    return key, raw, problems, runs


def full_ranking(connect, text):
    """Every matching card and core in score order, with no per-field cap and no cut."""
    out = ca.connect_all(text, root=ROOT, **connect.data, top=BIG, per_field=BIG, max_cores=BIG)
    return out["candidates"], out["via_cores"]


def analyse():
    key, raw, problems, runs = load()
    connect = harness.Connect()
    all_tools = sorted({tool["name"] for card in connect.data["cards"] for tool in card["tools"]})
    core_names = {core["id"]: [core["name"]] + [b["tool"] for b in core["bindings"]] for core in connect.data["cores"]}
    rows = []
    for pid, wanted in key.items():
        tool_words, classes = wanted["tool"], wanted["msc"]
        cards, cores = full_ranking(connect, problems[pid])
        # 1. coverage
        card_has = any(score.tool_hit(name, tool_words) for name in all_tools)
        core_has = [cid for cid, names in core_names.items() if any(score.tool_hit(n, tool_words) for n in names)]
        # 2. retrieval: rank of the first card carrying a hitting tool; rank of the first hitting core
        card_rank = next((i for i, c in enumerate(cards, 1) if any(score.tool_hit(t["name"], tool_words) for t in c["tools"])), None)
        core_rank = next((i for i, c in enumerate(cores, 1) if c["core"] in core_has), None)
        msc_card_rank = next((i for i, c in enumerate(cards, 1)
                              if harness.msc_class(connect.card_of[c["card"]].get("node")) in classes), None) if classes else None
        # 3. delivery: was a hitting lead in the context the model saw?
        context = harness.connect_context(connect, problems[pid])
        lead_in_context = any(score.tool_hit(line, tool_words) for line in context.splitlines())
        class_in_context = any(f"MSC:{c}" in context for c in classes) or any(
            harness.msc_class(connect.card_of[c["card"]].get("node")) in classes for c in cards[:harness.CONTEXT_CARDS]) if classes else None
        hit = lambda name, target: (score.first_hit(runs[name][pid][{"tool": "tools", "msc": "msc"}[target]], wanted[target], target) or 99) <= 5
        rows.append({"id": pid, "card_has": card_has, "core_has": bool(core_has), "card_rank": card_rank, "core_rank": core_rank,
                     "msc": bool(classes), "msc_card_rank": msc_card_rank, "lead_in_context": lead_in_context,
                     "class_in_context": class_in_context, "matched_cards": len(cards),
                     "tool_unaided": hit("local_model", "tool"), "tool_with": hit("model_with_connect", "tool"),
                     "tool_placebo": hit("model_with_placebo", "tool"),
                     "msc_unaided": hit("local_model", "msc") if classes else None,
                     "msc_with": hit("model_with_connect", "msc") if classes else None,
                     "problem_words": len(set(ca.words(problems[pid]))), "answer_tool": raw[pid]["tool"], "answer_field": raw[pid]["field"],
                     "problem": problems[pid], "top_cards": [f"{c['field']}: {c['name']}" for c in cards[:3]],
                     "top_cores": [c["core"] for c in cores[:3]], "model_tools_with": runs["model_with_connect"][pid]["tools"][:3],
                     "model_tools_unaided": runs["local_model"][pid]["tools"][:3]})
    return rows


def count(rows, test):
    return sum(1 for r in rows if test(r))

FROZEN_CORES = 58   # cores in the system the logged runs used (commit a770838)


def main():
    rows = analyse()
    n = len(rows)
    print(f"problems: {n}")
    print("\n1. COVERAGE (tool target, word-overlap rule)")
    print(f"  a tool on some card matches the answer:        {count(rows, lambda r: r['card_has'])}/{n}")
    print(f"  a core name or binding matches the answer:     {count(rows, lambda r: r['core_has'])}/{n}")
    print(f"  neither:                                       {count(rows, lambda r: not r['card_has'] and not r['core_has'])}/{n}")
    have = [r for r in rows if r["card_has"]]
    print("\n2. RETRIEVAL (of the problems where a matching card exists)")
    ranked = [r for r in have if r["card_rank"]]
    print(f"  matching card retrieved at any rank:           {len(ranked)}/{len(have)}")
    for cut in (8, 30, 100):
        print(f"  matching card within top {cut:3d}:                  {count(have, lambda r: r['card_rank'] and r['card_rank'] <= cut)}/{len(have)}")
    if ranked:
        print(f"  median rank when retrieved:                    {statistics.median(r['card_rank'] for r in ranked):.0f}  (median cards matched per problem: {statistics.median(r['matched_cards'] for r in rows):.0f})")
    cored = [r for r in rows if r["core_has"]]
    print(f"  matching core within top 6 (of {len(cored)} with one):     {count(cored, lambda r: r['core_rank'] and r['core_rank'] <= 6)}/{len(cored)}")
    m = [r for r in rows if r["msc"]]
    print(f"  card of the right MSC class within top 8:      {count(m, lambda r: r['msc_card_rank'] and r['msc_card_rank'] <= 8)}/{len(m)}")
    print(f"  card of the right MSC class within top 100:    {count(m, lambda r: r['msc_card_rank'] and r['msc_card_rank'] <= 100)}/{len(m)}")
    print("\n3. DELIVERY")
    print(f"  a matching lead was in the model's context:    {count(rows, lambda r: r['lead_in_context'])}/{n}")
    print(f"  right MSC class was in the model's context:    {count(m, lambda r: r['class_in_context'])}/{len(m)}")
    print("\n4. USE (tool target, top-5)")
    for label, group in (("lead in context", [r for r in rows if r["lead_in_context"]]), ("lead not in context", [r for r in rows if not r["lead_in_context"]])):
        g = len(group)
        if g:
            print(f"  {label:20s} n={g:2d}  unaided {count(group, lambda r: r['tool_unaided'])}  with Connect {count(group, lambda r: r['tool_with'])}  placebo {count(group, lambda r: r['tool_placebo'])}")
    print(f"  gained with Connect (missed unaided, hit with): {[r['id'] for r in rows if r['tool_with'] and not r['tool_unaided']]}")
    print(f"  lost with Connect (hit unaided, missed with):   {[r['id'] for r in rows if r['tool_unaided'] and not r['tool_with']]}")
    print(f"  unaided model already hits:                     {count(rows, lambda r: r['tool_unaided'])}/{n}")
    print(f"\n  median content words per problem statement:     {statistics.median(r['problem_words'] for r in rows):.0f}")
    import rosetta
    cores = len(rosetta.load(ROOT))
    if cores != FROZEN_CORES:
        print(f"\nNOT SAVED. The logged runs used {FROZEN_CORES} cores (commit a770838); this tree has {cores}.\n"
              "The contexts above were rebuilt from this tree, so they are not what the model saw.\n"
              "bench/diagnosis_rows.json is left as it was.")
        return
    (ROOT / "bench" / "diagnosis_rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
