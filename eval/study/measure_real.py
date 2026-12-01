"""Run the ten real questions (eval/study/real_questions.json) through each ranking method.

    python3 eval/study/measure_real.py                 words alone, then words and meaning
    python3 eval/study/measure_real.py --ask MODEL     adds a local model picking from the shortlist

Ten questions is too few for a rate. The table is for reading case by case.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import study  # noqa: E402
from rosetta import RosettaError  # noqa: E402


def top3(question, **options):
    try:
        return [s["core"] for s in study.study(question, root=ROOT, **options)["structures"]][:3]
    except RosettaError as exc:
        return [f"ERROR: {exc}"]


def main():
    items = json.loads((ROOT / "eval/study/real_questions.json").read_text(encoding="utf-8"))["items"]
    methods = {"words": {"use_meaning": False}, "words_and_meaning": {"use_meaning": True}}
    if "--ask" in sys.argv:
        from llm import Ollama
        model = sys.argv[sys.argv.index("--ask") + 1]
        methods[f"ask_{model}"] = {"use_meaning": True, "llm": Ollama(model), "model_name": model}
    rows = []
    for item in items:
        row = {"id": item["id"], "question": item["question"], "accept": item["accept"]}
        for name, options in methods.items():
            got = top3(item["question"], **options)
            row[name] = {"got": got, "first_ok": bool(got) and got[0] in item["accept"], "top3_ok": any(g in item["accept"] for g in got)}
        rows.append(row)
        print(item["id"], *(f"\n   {name:22s} {'1st' if row[name]['first_ok'] else 'top3' if row[name]['top3_ok'] else 'miss':5s} {row[name]['got']}" for name in methods))
    with_key = [r for r in rows if r["accept"]]
    summary = {name: {"first": sum(r[name]["first_ok"] for r in with_key), "top3": sum(r[name]["top3_ok"] for r in with_key), "n": len(with_key)} for name in methods}
    print(json.dumps(summary))
    out = ROOT / ("eval/study/results_real_ask.json" if "--ask" in sys.argv else "eval/study/results_real.json")
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
