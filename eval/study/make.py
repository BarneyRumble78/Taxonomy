"""Generate, with local models only, (a) test questions and (b) 'asked as' phrases for each core.

    python3 eval/study/make.py questions gemma4:26b     -> eval/study/questions.json   (test set; never used to build the index)
    python3 eval/study/make.py asked_as  qwen2.5:14b-instruct -> rosetta/asked_as.json  (index expansion)

Two different models are used so that the test questions are not written by the model that wrote the index phrases.
Both outputs are generated-unverified. A malformed reply is retried once and then recorded as a failure, never as an empty entry.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402
from llm import Ollama  # noqa: E402

PROMPTS = {
 "questions": ("Below is a general idea used in several fields.\n\nIDEA: {structure}\nIT HOLDS WHEN: {conditions}\nTHEN: {guarantee}\nUSED IN: {tools}\n\n"
               "Write 2 questions that a working researcher or practitioner might type when this idea is what they need, without knowing its name.\n"
               "Each question is about a concrete situation, one sentence, under 25 words. Use two different fields.\n"
               "Do not use the idea's name or any technical term from the text above.\n"
               'Reply with JSON only: {{"items": ["question one", "question two"]}}', 2),
 "asked_as": ("Below is a general idea used in several fields.\n\nNAME: {name}\nIDEA: {structure}\nIT HOLDS WHEN: {conditions}\nTHEN: {guarantee}\nUSED IN: {tools}\n\n"
              "Write 8 short phrases, 3 to 8 words each, that people use when they need this idea. Mix everyday wording, other fields' names for it, and the symptoms that show it is needed.\n"
              'Reply with JSON only: {{"items": ["phrase", "phrase", "..."]}}', 8),
}


def main():
    kind, model = sys.argv[1], sys.argv[2]
    template, wanted = PROMPTS[kind]
    out_path = ROOT / ("eval/study/questions.json" if kind == "questions" else "rosetta/asked_as.json")
    done = json.loads(out_path.read_text()) if out_path.exists() else {"kind": kind, "model": model, "status": "generated-unverified", "items": {}, "failed": []}
    llm = Ollama(model)
    for core in rosetta.load(ROOT):
        if core["id"] in done["items"]:
            continue
        prompt = template.format(name=core["name"], structure=core["structure"], guarantee=core["guarantee"],
                                 conditions=" ".join(a["text"] for a in core["assumptions"]), tools="; ".join(b["tool"] for b in core["bindings"]))
        items = None
        for _ in range(2):
            try:
                reply = llm(prompt, max_tokens=400)
                got = reply.get("items") if isinstance(reply, dict) else None
                if isinstance(got, list) and len(got) >= wanted and all(isinstance(x, str) and x.strip() for x in got):
                    items = [" ".join(x.split()) for x in got[:wanted]]
                    break
            except Exception as exc:  # recorded below as a failure
                print(core["id"], "error:", exc, flush=True)
        if items is None:
            done["failed"] = sorted(set(done["failed"]) | {core["id"]})
        else:
            done["items"][core["id"]] = items
            done["failed"] = [x for x in done["failed"] if x != core["id"]]
        out_path.write_text(json.dumps(done, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(core["id"], "ok" if items else "FAILED", flush=True)
    print("done:", len(done["items"]), "failed:", done["failed"])


if __name__ == "__main__":
    main()
