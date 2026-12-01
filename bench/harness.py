"""Run each system on the retrodiction problems and log its ranked outputs.

This module never opens the answer key. It reads problem statements only.
Scoring is a separate step: bench/score.py.

    python3 -m bench.harness                 # every system except the local model
    python3 -m bench.harness local_model     # the local-model baseline (slow)
    python3 -m bench.harness model_with_connect | model_with_placebo   # addendum 1 (slow)
"""
import json
import re
import math
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine" / "v3"))
sys.path.insert(0, str(ROOT / "engine"))
import connect_all as ca  # noqa: E402
import rosetta  # noqa: E402
from crosslinks import FIELDS  # noqa: E402

PROBLEMS = ROOT / "bench" / "retrodiction_problems.json"
RUNS = ROOT / "bench" / "runs"
DEPTH = 10
FIXED_PRIOR = ["MA", "PH", "EC", "CS", "EN", "BI", "ST", "CH", "MD", "MS"]
MODEL = "qwen3.6:27b"
CONNECT_SETTINGS = {"top": 30, "per_field": 30, "max_cores": 10}


def problems():
    return json.loads(PROBLEMS.read_text(encoding="utf-8"))["problems"]


def first_unique(items, depth=DEPTH):
    out = []
    for item in items:
        if item and item not in out:
            out.append(item)
        if len(out) == depth:
            break
    return out


def msc_class(node):
    """Two-digit MSC class of a map node such as MSC:42Axx or MSC:42-XX, else None."""
    if isinstance(node, str) and node.startswith("MSC:") and node[4:6].isdigit():
        return node[4:6]
    return None


# ------------------------------------------------------------------ Connect

class Connect:
    """connect_all with cards, cores or both. Loads the data once."""

    def __init__(self):
        self.data = {"cards": ca.load_cards(ROOT), "links": rosetta.load_links(ROOT), "cores": rosetta.load(ROOT)}
        self.core_of = {core["id"]: core for core in self.data["cores"]}
        self.card_of = {card["id"]: card for card in self.data["cards"]}

    def items(self, text, cards=True, cores=True):
        """One ranked list of (score, kind, id) over cards and cores."""
        out = ca.connect_all(text, root=ROOT, **self.data, **CONNECT_SETTINGS)
        rows = []
        if cards:
            rows += [(item["score"], "card", item["card"]) for item in out["candidates"]]
        if cores:
            rows += [(core["score"], "core", core["core"]) for core in out["via_cores"]]
        return sorted(rows, key=lambda row: (-row[0], row[1], row[2]))

    def run(self, text, cards=True, cores=True):
        fields, classes, tools = [], [], []
        for _, kind, key in self.items(text, cards, cores):
            if kind == "card":
                card = self.card_of[key]
                fields.append(card["field"])
                classes.append(msc_class(card.get("node")))
                tools += [tool["name"] for tool in card["tools"]]
            else:
                core = self.core_of[key]
                if core["face"] == "object":
                    fields.append("MA")
                    classes.append(msc_class(core["ma_node"]))
                tools.append(core["name"])
        return {"fields": first_unique(fields), "msc": first_unique(classes), "tools": first_unique(tools)}


# ---------------------------------------------------------- pyramid baselines

class Pyramids:
    """Retrieval over the pyramid chunks, by embedding or by words."""

    def __init__(self):
        import taxonomy_engine as te
        self.te = te
        self.index = te.load_index()
        chunks = json.loads((ROOT / "engine" / "retrieval_text.json").read_text(encoding="utf-8"))["chunks"]
        self.chunk_fields = [chunk["field"] for chunk in chunks]
        self.chunk_words = [set(ca.words(chunk["text"])) for chunk in chunks]
        df = Counter(word for found in self.chunk_words for word in found)
        self.idf = {word: math.log(1 + len(chunks) / count) for word, count in df.items()}

    @staticmethod
    def rank_fields(scored):
        best = {}
        for score, field in scored:
            if score > best.get(field, -1e300):
                best[field] = score
        return [field for field, _ in sorted(best.items(), key=lambda row: (-row[1], row[0]))][:DEPTH]

    def embedding(self, text):
        query = self.te.embed_queries([text])[0]
        norm = math.sqrt(sum(x * x for x in query))
        scored = []
        for field, vector in zip(self.index["fields"], self.index["vectors"]):
            dot = sum(a * b for a, b in zip(query, vector))
            scored.append((dot / (norm * math.sqrt(sum(b * b for b in vector))), field))
        return {"fields": self.rank_fields(scored), "msc": [], "tools": []}

    def keyword(self, text):
        query = [word for word in set(ca.words(text)) if word in self.idf]
        scored = [(sum(self.idf[w] for w in query if w in found), field)
                  for found, field in zip(self.chunk_words, self.chunk_fields)]
        return {"fields": self.rank_fields([row for row in scored if row[0] > 0]), "msc": [], "tools": []}


# ------------------------------------------------------------- local model

def field_names():
    names = {}
    for field in FIELDS:
        cards = json.loads((ROOT / "cards" / "lens" / f"{field}.json").read_text(encoding="utf-8"))
        names[field] = next(card["name"] for card in cards if card["id"] == field)
    return names


def model_prompt(text, names):
    listing = "; ".join(f"{code} = {name}" for code, name in names.items())
    return (
        "A problem is stated below as it stood before it was solved. It was solved by a method from another field.\n"
        f"PROBLEM: {text}\n\n"
        f"Fields: {listing}\n\n"
        "Name the fields the solving method most likely came from, the areas of mathematics involved, and the method itself.\n"
        "Reply with JSON only, most likely first, at most five of each:\n"
        '{"fields": ["two-letter codes"], "msc": ["two-digit Mathematics Subject Classification numbers"], "tools": ["method names"]}')


CONTEXT_CARDS, CONTEXT_CORES = 8, 6


def connect_context(connect, text):
    """The engine's leads for one problem, as plain text for a model prompt."""
    out = ca.connect_all(text, root=ROOT, **connect.data, **CONNECT_SETTINGS)
    lines = ["Cards:"]
    for item in out["candidates"][:CONTEXT_CARDS]:
        tools = "; ".join(tool["name"] for tool in item["tools"][:3])
        lines.append(f"- {item['field']} | {item['name']} | {tools}")
    lines.append("Shared structures:")
    for core in out["via_cores"][:CONTEXT_CORES]:
        node = connect.core_of[core["core"]].get("ma_node")
        lines.append(f"- {core['name']}: {core['structure']}" + (f" ({node})" if node else ""))
    return "\n".join(lines)


def model_prompt_with_context(text, names, context):
    base = model_prompt(text, names)
    head, tail = base.split("Name the fields", 1)
    return (head + "A knowledge tool returned the leads below. They may be wrong or irrelevant. Use them only if they help.\n"
            + context + "\n\nName the fields" + tail)


def parse_model_reply(reply):
    """Validated ranked lists from a model reply. Raises ValueError when malformed."""
    if not isinstance(reply, dict):
        raise ValueError("reply is not a JSON object")
    out = {}
    for key in ("fields", "msc", "tools"):
        value = reply.get(key)
        if not isinstance(value, list) or not all(isinstance(item, (str, int)) for item in value):
            raise ValueError(f"'{key}' is not a list of strings")
        out[key] = [str(item).strip() for item in value]
    out["fields"] = first_unique([f.upper() for f in out["fields"] if f.upper() in FIELDS])
    out["msc"] = first_unique([m.group(1).zfill(2) for m in (re.match(r"\s*(?:MSC[:\s]*)?(\d{1,2})", item, re.I) for item in out["msc"]) if m])
    out["tools"] = first_unique(out["tools"])
    return out


def local_model(text, names, llm):
    try:
        return parse_model_reply(llm(model_prompt(text, names), max_tokens=600))
    except Exception as error:                      # logged and scored as a miss; never hidden
        return {"fields": [], "msc": [], "tools": [], "error": f"{type(error).__name__}: {error}"[:200]}


# -------------------------------------------------------------------- driver

def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def save(name, outputs, config):
    RUNS.mkdir(exist_ok=True)
    body = {"system": name, "commit": commit(), "date": date.today().isoformat(), "config": config, "outputs": outputs}
    (RUNS / f"{name}.json").write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    errors = sum(1 for out in outputs.values() if "error" in out)
    print(f"bench/runs/{name}.json: {len(outputs)} problems, {errors} errors")


def run_deterministic():
    todo = problems()
    connect, pyramids = Connect(), Pyramids()
    systems = {
        "connect_full": (lambda t: connect.run(t), CONNECT_SETTINGS),
        "connect_cards_only": (lambda t: connect.run(t, cores=False), CONNECT_SETTINGS),
        "connect_cores_only": (lambda t: connect.run(t, cards=False), CONNECT_SETTINGS),
        "pyramid_embedding": (pyramids.embedding, {"model": "BAAI/bge-small-en-v1.5"}),
        "pyramid_keyword": (pyramids.keyword, {}),
        "fixed_prior": (lambda t: {"fields": FIXED_PRIOR, "msc": [], "tools": []}, {"order": FIXED_PRIOR}),
    }
    for name, (system, config) in systems.items():
        save(name, {p["id"]: system(p["problem"]) for p in todo}, config)


def ollama(prompt, max_tokens=600):
    """One call to local Ollama at temperature 0 with a fixed seed. Returns parsed JSON."""
    import urllib.request
    from llm import parse_json
    body = {"model": MODEL, "prompt": prompt, "stream": False, "think": False,
            "options": {"temperature": 0, "seed": 1, "num_predict": max_tokens}}
    request = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps(body).encode(),
                                     headers={"content-type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=600) as reply:
        return parse_json(json.loads(reply.read())["response"])


def run_local_model():
    names, outputs = field_names(), {}
    todo = problems()
    for number, p in enumerate(todo, 1):
        outputs[p["id"]] = local_model(p["problem"], names, ollama)
        print(f"  {number}/{len(todo)} {p['id']} {'ERROR' if 'error' in outputs[p['id']] else 'ok'}", flush=True)
        save("local_model", outputs, {"model": MODEL, "temperature": 0, "seed": 1, "context": "none"})


def run_model_with_context(placebo=False):
    """The local model given Connect's leads for the problem, or (placebo) for the next problem in file order."""
    name = "model_with_placebo" if placebo else "model_with_connect"
    names, outputs, connect, todo = field_names(), {}, Connect(), problems()
    contexts = [connect_context(connect, p["problem"]) for p in todo]
    if placebo:
        contexts = contexts[1:] + contexts[:1]
    for number, (p, context) in enumerate(zip(todo, contexts), 1):
        prompt_for = lambda text, _names, _context=context: model_prompt_with_context(text, names, _context)
        try:
            outputs[p["id"]] = parse_model_reply(ollama(prompt_for(p["problem"], names), max_tokens=600))
        except Exception as error:                  # logged and scored as a miss; never hidden
            outputs[p["id"]] = {"fields": [], "msc": [], "tools": [], "error": f"{type(error).__name__}: {error}"[:200]}
        print(f"  {name} {number}/{len(todo)} {p['id']} {'ERROR' if 'error' in outputs[p['id']] else 'ok'}", flush=True)
        save(name, outputs, {"model": MODEL, "temperature": 0, "seed": 1,
                             "context": "connect_all for the next problem" if placebo else "connect_all for this problem",
                             "context_cards": CONTEXT_CARDS, "context_cores": CONTEXT_CORES})


if __name__ == "__main__":
    if sys.argv[1:] == ["local_model"]:
        run_local_model()
    elif sys.argv[1:] == ["model_with_connect"]:
        run_model_with_context()
    elif sys.argv[1:] == ["model_with_placebo"]:
        run_model_with_context(placebo=True)
    elif not sys.argv[1:]:
        run_deterministic()
    else:
        sys.exit("usage: python3 -m bench.harness [local_model | model_with_connect | model_with_placebo]")
