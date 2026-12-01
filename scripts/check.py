"""Conformance checks across pyramids/: key-line agreement (R7), stated sub-cell counts (R2), dangling IDs (R1/R12)."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CODES = "MA PH CH BI EA MD EN CS MS EC BU ST PO LA PL HI LN AR RE ED DE AG EV IS IK".split()
IDRE = re.compile(r"\b(%s)\.([OMWB])\.([A-Z]?[0-9]+(?:\.[0-9]+)*)" % "|".join(CODES))
defined, refs, problems = set(), [], []
for f in sorted((ROOT / "pyramids").glob("*.md")):
    code, s = f.stem, f.read_text(encoding="utf-8")
    for m in IDRE.finditer(s):
        i = m.group(0)
        (defined.add(i) if m.group(1) == code else refs.append((code, i)))
    if code == "ANZSRC45":
        continue
    sec3 = re.search(r"## 3\..*?\n(.*?)\n## 4", s, re.S)
    mem = re.findall(r"^\d+\.\s+\*{0,2}(?:[A-Z]{2}\.O\.A\d\s*)?([^*\n(]+?)\*{0,2}(?:\s*\(.*)?\s*$", sec3.group(1), re.M) if sec3 else []
    v = (re.search(r"## 11\..*?(?=\n## 12|\Z)", s, re.S) or [""])[0]
    for x in mem:
        if x.strip().rstrip(".:").lower() not in v.lower():
            problems.append(f"R7 {code}: key-line member '{x.strip()}' not repeated in Validation")
    body = s.split("## 5.")[0]
    sub = set(re.findall(r"\b%s\.O\.A\d\.\d+\b(?!\.\d)" % code, body))
    m = re.search(r"Face O[^.\n]*?(\d+)\s*(?:cells)?\s*\+\s*(\d+)\s*sub-cells", s)
    if m and int(m.group(2)) != len(sub):
        problems.append(f"R2 {code}: states {m.group(2)} sub-cells, file defines {len(sub)}")
for c in ("MA.B.C1", "MA.B.C2", "MA.B.C3", "MA.B.C4", "MA.B.C5"):
    defined.add(c)
for code, r in refs:
    r = r.rstrip(".")
    if r not in defined and not any(d.startswith(r + ".") for d in defined):
        problems.append(f"R1 {code}: cites undefined {r}")
# Minto checks for a classification pyramid that states a basis on each group.
sys.path.insert(0, str(ROOT / "engine" / "v3"))
from minto_check import minto_counts
from crosslinks import check as cross_check
import json
ev_path = ROOT / "pyramids" / "EV.json"
if ev_path.exists():
    counts = minto_counts(json.loads(ev_path.read_text(encoding="utf-8")))
    for name, count in counts.items():
        if count:
            problems.append(f"Minto EV: {name} {count}")
# The pyramid index must match what the pyramids, cards and cores now say.
import pyramid_index
index_path = ROOT / pyramid_index.INDEX
if not index_path.exists():
    problems.append("Pyramid index: registry/pyramid_index.json is missing; run scripts/build_pyramid_index.py")
elif json.loads(index_path.read_text(encoding="utf-8")) != json.loads(json.dumps(pyramid_index.build(ROOT))):
    problems.append("Pyramid index: registry/pyramid_index.json is out of date; run scripts/build_pyramid_index.py")
# The core embedding index must match the cores and asked-as phrases. Checked by digest; nothing is embedded here.
import core_index, rosetta as _rosetta, study as _study
try:
    core_index.load(_rosetta.load(ROOT), _study.load_asked_as(ROOT), ROOT)
except _rosetta.RosettaError as exc:
    problems.append(f"Core index: {exc}")
found = cross_check(ROOT)
for item in found["dangling"]:
    problems.append(f"Cross-link: {item}")
for item in found["routes"]:
    problems.append(f"Cross-link route: {item}")
# Correspondence edges: schema, node resolution, status and provenance rules.
from correspondences import check as correspondence_check
for item in correspondence_check(ROOT):
    problems.append(f"Correspondence: {item}")
# Rosetta layer: formal cores, bindings, and the edges derived from them.
from rosetta import check as rosetta_check, derived_edges, load as rosetta_load
rosetta_problems = rosetta_check(ROOT)
for item in rosetta_problems:
    problems.append(f"Rosetta: {item}")
if not rosetta_problems:
    stored = json.loads((ROOT / "correspondences" / "rosetta_edges.json").read_text(encoding="utf-8"))["edges"]
    if stored != derived_edges(rosetta_load(ROOT)):
        problems.append("Rosetta: correspondences/rosetta_edges.json is stale; run scripts/build_rosetta_edges.py")
# Card links: every link names a real core, and the stored file matches the rules.
sys.path.insert(0, str(ROOT / "scripts"))
import build_card_links
try:
    built, _ = build_card_links.build()
    stored_links = json.loads((ROOT / "rosetta" / "card_links.json").read_text(encoding="utf-8"))["links"]
    if stored_links != built:
        problems.append("Card links: rosetta/card_links.json is stale; run scripts/build_card_links.py")
except (OSError, ValueError, SystemExit) as error:
    problems.append(f"Card links: {error}")
print("\n".join(sorted(set(problems))) or "All checks pass.")
sys.exit(1 if problems else 0)
