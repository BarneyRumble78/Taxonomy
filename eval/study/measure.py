"""Measure how often `study` puts the intended core first, or in its first three.

    python3 eval/study/measure.py            word ranking, without and with the asked-as phrases
    python3 eval/study/measure.py --ask MODEL [N]   a local model picks, on the first N questions per seed order

The test questions (eval/study/questions.json) were written by a local model from each core's description.
They are synthetic and easier than real questions: each was written to fit one core. Read the figures as a
comparison between ranking methods, not as accuracy in real use.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import study  # noqa: E402
from rosetta import RosettaError  # noqa: E402

SEED = 20261201


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p, d = k / n, 1 + z * z / n
    centre, half = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (centre - half, centre + half)


def run(pairs, **options):
    first = top3 = errors = 0
    rows = []
    for core_id, question in pairs:
        try:
            got = [s["core"] for s in study.study(question, root=ROOT, **options)["structures"]][:3]
        except RosettaError:
            got, errors = [], errors + 1
        first += bool(got) and got[0] == core_id
        top3 += core_id in got
        rows.append({"core": core_id, "question": question, "got": got})
    return {"n": len(pairs), "first": first, "top3": top3, "no_match": errors, "rows": rows}


def line(label, r):
    lo, hi = wilson(r["first"], r["n"])
    lo3, hi3 = wilson(r["top3"], r["n"])
    return (f"{label:34s} first {r['first']:3d}/{r['n']} ({r['first']/r['n']:.0%}, {lo:.0%}–{hi:.0%})   "
            f"top three {r['top3']:3d}/{r['n']} ({r['top3']/r['n']:.0%}, {lo3:.0%}–{hi3:.0%})   no match {r['no_match']}")


def main():
    data = json.loads((ROOT / "eval/study/questions.json").read_text())
    pairs = [(core_id, q) for core_id, qs in sorted(data["items"].items()) for q in qs]
    results = {"questions_by": data["model"], "seed": SEED}
    if "--ask" in sys.argv:
        from llm import Ollama
        model = sys.argv[sys.argv.index("--ask") + 1]
        n = int(sys.argv[sys.argv.index("--ask") + 2]) if len(sys.argv) > sys.argv.index("--ask") + 2 else 40
        sample = random.Random(SEED).sample(pairs, n)
        meaning = "--words-only" not in sys.argv
        results["shortlist_from"] = "words and meaning" if meaning else "words"
        results["ranking_same_sample"] = run(sample, use_meaning=meaning)
        results["ask"] = run(sample, llm=Ollama(model), model_name=model, use_meaning=meaning)
        print(line("ranking alone (same sample)", results["ranking_same_sample"]))
        print(line(f"picked by {model}", results["ask"]))
        out = ROOT / ("eval/study/results_ask_hybrid.json" if meaning else "eval/study/results_ask.json")
    else:
        results["words_only"] = run(pairs, use_asked_as=False, use_meaning=False)
        print(line("word ranking, core text only", results["words_only"]))
        results["words_with_asked_as"] = run(pairs, use_asked_as=True, use_meaning=False)
        print(line("word ranking, with asked-as phrases", results["words_with_asked_as"]))
        results["words_and_meaning"] = run(pairs, use_asked_as=True, use_meaning=True)
        print(line("words and meaning (default)", results["words_and_meaning"]))
        cores, phrases = study.rosetta.load(ROOT), study.load_asked_as(ROOT)
        for label, size in (("words", None), ("meaning", True)):
            held = 0
            for core_id, question in pairs:
                if size:
                    short = [c for c, _, _ in study.hybrid(question, cores, phrases, ROOT, floor=False)[:study.SHORTLIST]]
                else:
                    short = [c for _, c, _ in study.by_own_words(question, cores, phrases, min_shared=1)[:study.SHORTLIST]]
                held += core_id in short
            key = "shortlist_holds_right_core_" + ("words_and_meaning" if size else "words")
            results[key] = {"held": held, "n": len(pairs)}
            print(f"shortlist of {study.SHORTLIST} holds the right core ({'words and meaning' if size else 'words'}): {held}/{len(pairs)}")
        out = ROOT / "eval/study/results_words.json"
    out.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
