"""Abstraction step: restate a problem with its subject matter removed.

Cards and cores are written in abstract terms. A problem arrives in the words
of its own field, so matching on those words finds only that field. This step
asks a model to restate the problem as a shape: what kind of thing is known,
what is sought, and what makes it hard, using no word that names the subject.
It also asks for a signature from the controlled vocabulary.

The restatement is a model's output. It is validated for form and marked
generated-unverified. A malformed reply is an error, never an empty result.

    python3 taxonomy.py connect-all "problem" --abstract
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rosetta import RosettaError  # noqa: E402

PARTS = ("abstract", "known", "sought", "difficulty")
MIN_WORDS = 8
CARRIED_LIMIT = 0.5        # share of the original's content words still present, above which a warning is raised
GENERIC = ("units", "items", "states", "signal", "noise", "measurements", "constraints", "agents", "network", "sequence",
           "rate", "threshold", "structure", "copies", "sources", "resource", "options", "outcome", "population")


def vocabulary():
    from core import VOCAB
    return VOCAB


def prompt_for(text):
    return (
        "Restate the problem below as an abstract shape, so that someone from a completely different field would recognise it as their own kind of problem.\n"
        "Rules:\n"
        "- Use no word that names the subject matter. No organisms, particles, diseases, markets, materials, places or named methods.\n"
        f"- Use generic words such as: {', '.join(GENERIC)}.\n"
        "- Do not propose a solution or name a technique.\n\n"
        f"PROBLEM: {text}\n\n"
        "Then give the problem's signature, using only these facets and values:\n"
        f"{json.dumps(vocabulary())}\n\n"
        "Reply with JSON only:\n"
        '{"abstract": "one or two sentences stating the problem as a shape",\n'
        ' "known": "what kind of thing is given",\n'
        ' "sought": "what kind of thing is wanted",\n'
        ' "difficulty": "what makes it hard",\n'
        ' "signature": {"facet": ["value"]}}')


def validate(reply):
    """Problems with a model's reply. An empty list means it is well formed."""
    if not isinstance(reply, dict):
        return ["the reply is not a JSON object"]
    problems = []
    for part in PARTS:
        value = reply.get(part)
        if not isinstance(value, str) or not value.strip():
            problems.append(f"'{part}' must be a non-empty string")
    if isinstance(reply.get("abstract"), str) and len(reply["abstract"].split()) < MIN_WORDS:
        problems.append(f"'abstract' must have at least {MIN_WORDS} words")
    if not isinstance(reply.get("signature"), dict):
        problems.append("'signature' must be an object")
    return problems


def carried_over(original, restated):
    """Content words of the original that survive in the restatement, and their share."""
    from connect_all import words
    source = set(words(original))
    kept = sorted(source & set(words(restated)))
    return kept, (len(kept) / len(source) if source else 0.0)


def abstract(text, llm, model_name="unknown", max_tokens=700):
    """Ask a model for the abstract restatement and signature. Returns a record."""
    from core import clean_signature
    if not text or not text.strip():
        raise RosettaError("give a problem to restate")
    reply = llm(prompt_for(text), max_tokens=max_tokens)
    problems = validate(reply)
    if problems:
        raise RosettaError("the model's restatement was rejected: " + "; ".join(problems))
    parts = {part: " ".join(reply[part].split()) for part in PARTS}
    search_text = " ".join(parts[part] for part in PARTS)
    kept, share = carried_over(text, search_text)
    record = {
        "kind": "abstraction", "original": text, **parts,
        "signature": clean_signature(reply["signature"]),
        "search_text": search_text,
        "carried_over_words": kept, "carried_over_share": round(share, 2),
        "model": model_name, "status": "generated-unverified",
    }
    if share > CARRIED_LIMIT:
        record["warning"] = "The restatement keeps more than half of the original's content words. It may still name the subject."
    return record
