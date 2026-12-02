"""Set and report the two similarity floors that decide whether `study` shows a core.

    python3 eval/study/measure_floor.py

Rule, fixed before the floors were used: each floor is the highest similarity an unrelated question reaches
among the 30 calibration questions in negative_controls.json, rounded up to two decimals.
  SHOW_ALONE       highest similarity of any core to a calibration question
  SHOW_WITH_WORDS  highest similarity of a core that shares a rare word with a calibration question
Nothing else is fitted. The held-out unrelated questions, the 204 synthetic questions and the ten real
questions are only reported. The floors depend on the core index: run this again after the index changes,
and copy the two numbers into engine/v3/study.py (tests/test_core_index.py fails if they differ).
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402
import study  # noqa: E402


def main():
    cores = rosetta.load(ROOT)
    phrases = study.load_asked_as(ROOT)
    ranked = lambda q: study.hybrid(q, cores, phrases, ROOT, floor=False)
    controls = json.loads((ROOT / "eval/study/negative_controls.json").read_text())
    cal = [ranked(q) for q in controls["calibration"]]
    up = lambda v: math.ceil(v * 100) / 100
    alone = up(max(value for rows in cal for _, _, value in rows))
    with_words = up(max(value for rows in cal for _, shared, value in rows if shared))
    shown = lambda rows: [c for c, shared, value in rows if value >= alone or (shared and value >= with_words)][:3]

    held = [(q, shown(ranked(q))) for q in controls["held_out"]]
    data = json.loads((ROOT / "eval/study/questions.json").read_text())
    pairs = [(core_id, q) for core_id, qs in sorted(data["items"].items()) for q in qs]
    tally = {"n": len(pairs), "first": 0, "top3": 0, "nothing_shown": 0, "first_without_floor": 0, "top3_without_floor": 0}
    silent = []
    for core_id, q in pairs:
        rows = ranked(q)
        got, free = shown(rows), [c for c, _, _ in rows][:3] if any(shared for _, shared, _ in rows) else []
        tally["first"] += bool(got) and got[0] == core_id
        tally["top3"] += core_id in got
        tally["nothing_shown"] += not got
        tally["first_without_floor"] += bool(free) and free[0] == core_id
        tally["top3_without_floor"] += core_id in free
        if not got:
            silent.append({"core": core_id, "question": q})
    real = []
    for item in json.loads((ROOT / "eval/study/real_questions.json").read_text())["items"]:
        got = shown(ranked(item["question"]))
        real.append({"id": item["id"], "accept": item["accept"], "shown": got,
                     "first_ok": bool(got) and got[0] in item["accept"], "top3_ok": any(c in item["accept"] for c in got)})
    out = {"rule": "each floor = highest similarity reached by the calibration questions, rounded up to 2 decimals",
           "cores": len(cores), "show_alone": alone, "show_with_words": with_words,
           "calibration": {"n": len(cal), "nothing_shown": sum(not shown(rows) for rows in cal)},
           "held_out": {"n": len(held), "nothing_shown": sum(not got for _, got in held),
                        "shown_anyway": [{"question": q, "cores": got} for q, got in held if got]},
           "synthetic": tally, "synthetic_nothing_shown": silent, "real": real}
    (ROOT / "eval/study/results_floor.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    brief = dict(out)
    brief.pop("synthetic_nothing_shown")
    print(json.dumps(brief, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
