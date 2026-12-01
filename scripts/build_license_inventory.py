#!/usr/bin/env python3
"""Write docs/THIRD_PARTY_LICENSES.md: every file in sources/ and maps/ with the licence the repo records for it.

The licence text is copied from the 'licence' field of each map file. This script checks nothing online and
gives no legal opinion. The class and the suggested action are one reader's sorting of those recorded statements.

    python3 scripts/build_license_inventory.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# source-file prefix -> scheme key. Each scheme key is matched against the 'scheme' field of the map files.
SOURCE_SCHEME = [
    ("aat_", "Getty AAT"), ("acm_ccs2012", "ACM Computing Classification System 2012"), ("agrovoc_", "AGROVOC"),
    ("apa_psycinfo", "APA PsycInfo classification"), ("apsa_sections", "APSA organized sections"), ("chebi_", "ChEBI"),
    ("dtic", "DTIC subject categories (military)"), ("eric_thesaurus", "ERIC Thesaurus"), ("gcmd_", "GCMD Science Keywords"),
    ("gemet", "GEMET"), ("glottolog_", "Glottolog families"), ("ieee_taxonomy", "IEEE Taxonomy"), ("isic_", "ISIC Rev. 4"),
    ("isko_", "ISKO Encyclopedia of Knowledge Organization"), ("iupac_", "IUPAC Gold Book"), ("jel.xml", "JEL Classification System"),
    ("lcc_text_", "LCC full schedules (C, D, E-F, K, U-V, Z)"), ("lcco_", "Library of Congress Classification outline"),
    ("mesh_", "MeSH 2026 (tree numbers)"), ("naics", "NAICS 2022"), ("pacs2010/", "PACS 2010"), ("philpapers_", "PhilPapers categories"),
    ("physh", "PhySH (Physics Subject Headings)"), ("unesco-thesaurus", "UNESCO Thesaurus"),
]

# scheme key (prefix of the map's 'scheme') -> (class, action). Sorted from the recorded statements only.
CLASS = {
    "PhySH": ("open", "Keep. Credit the source."),
    "GCMD": ("open", "Keep. Credit the source."),
    "ChEBI": ("open", "Keep. Credit the source (CC BY)."),
    "Glottolog": ("open", "Keep. Credit the source (CC BY)."),
    "GEMET": ("open", "Keep. Credit the source (CC BY)."),
    "UNESCO Thesaurus": ("open, share-alike", "Keep. Credit the source; derived maps carry the same share-alike terms."),
    "IUPAC Gold Book": ("open, share-alike", "Keep. Credit the source; derived maps carry the same share-alike terms."),
    "Library of Congress": ("government", "Keep."),
    "LCC full schedules": ("government", "Keep."),
    "MeSH": ("government", "Keep. Acknowledge NLM as its terms ask."),
    "ERIC": ("government", "Keep."),
    "NAICS": ("government", "Keep."),
    "DTIC": ("government", "Keep. Confirm the pages carry no distribution limit (UNVERIFIED)."),
    "ISIC": ("terms not recorded", "Confirm the United Nations terms of use (UNVERIFIED)."),
    "ANZSRC": ("terms not recorded", "Confirm the ABS licence (UNVERIFIED)."),
    "AGROVOC": ("terms not recorded", "Confirm the FAO licence (UNVERIFIED)."),
    "Getty AAT": ("terms not recorded", "Confirm the Getty licence (UNVERIFIED)."),
    "MSC2020": ("restricted: non-commercial, share-alike", "No raw file is stored. The derived map is non-commercial and share-alike; decide before any commercial use."),
    "IEEE": ("restricted: non-commercial, no derivatives", "Remove the raw PDF from a public repository. The derived maps are derivatives; decide whether to keep them."),
    "ACM": ("restricted: non-commercial and educational use", "Remove the raw XML from a public repository; give download instructions. Decide on the derived maps before any commercial use."),
    "JEL": ("restricted: scholarly use", "Remove the raw XML from a public repository; give download instructions. Decide on the derived map before any commercial use."),
    "APA": ("no licence stated", "Remove the raw PDF until APA's terms are confirmed."),
    "APSA": ("no licence stated", "Remove the raw HTML page; the section titles alone could be retyped with a citation."),
    "PhilPapers": ("no licence stated", "Remove both raw HTML snapshots. The site refused automated access; ask PhilPapers or use its API with a key."),
    "PACS": ("no licence stated", "Remove the raw HTML pages until AIP's terms are confirmed."),
    "ISKO": ("no licence stated", "Remove the raw HTML page until ISKO's terms are confirmed."),
}
REMOVE = ("restricted", "no licence stated")


def classify(scheme):
    for key, value in CLASS.items():
        if scheme.startswith(key):
            return value
    raise SystemExit(f"no class recorded for scheme: {scheme}")


def main():
    maps = {}
    for path in sorted((ROOT / "maps").glob("*/*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        maps.setdefault(data["scheme"], {"licence": data.get("licence", ""), "source": data.get("source", ""), "files": []})
        maps[data["scheme"]]["files"].append((path.relative_to(ROOT).as_posix(), len(data.get("nodes", [])), path.stat().st_size))
    other_maps = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "maps").rglob("*") if p.is_file() and p.suffix != ".json" or p.name == "index.json")

    def recorded(scheme_key):
        for scheme, entry in maps.items():
            if scheme.startswith(scheme_key):
                return " ".join(entry["licence"].split())
        return "not recorded in any map file"

    sources, unmatched = [], []
    for path in sorted(p for p in (ROOT / "sources").rglob("*") if p.is_file()):
        rel = path.relative_to(ROOT / "sources").as_posix()
        scheme = next((name for prefix, name in SOURCE_SCHEME if rel.startswith(prefix)), None)
        if scheme is None:
            unmatched.append(rel)
            continue
        kind, action = classify(scheme)
        sources.append((f"sources/{rel}", path.stat().st_size, scheme, kind, action))
    if unmatched:
        raise SystemExit(f"source files with no scheme recorded: {unmatched}")

    remove = [row for row in sources if row[3].startswith(REMOVE)]
    out = ["# Third-party material: inventory and licence notes", "",
           "Generated by `scripts/build_license_inventory.py`. Do not edit by hand.", "",
           "**What this is.** A list of every file in `sources/` and `maps/`, with the licence wording the repository itself records.",
           "The wording is copied from the `licence` field of each map file, written when the file was fetched in October 2026.",
           "**What this is not.** Nothing was checked online for this list, and it is not legal advice. Each class below is one reader's sorting of the recorded wording.",
           "The repository has no `LICENSE` file of its own. Nothing has been deleted.", "",
           "## Summary", "",
           f"- `sources/`: {len(sources)} files, {sum(r[1] for r in sources) / 1e6:.1f} MB. These are raw downloads.",
           f"- `maps/`: {sum(len(e['files']) for e in maps.values())} map files from {len(maps)} schemes, plus `maps/index.json`. These are derived: each node is placed under a Taxonomy cell.",
           f"- Raw files proposed for removal from a public repository: {len(remove)} files, {sum(r[1] for r in remove) / 1e6:.1f} MB (listed below).",
           "- `docs/anzsrc2020_for.xlsx` is also a raw download (ABS). It sits outside `sources/` and is used by the ANZSRC maps.", "",
           "## Raw files proposed for removal, pending the owner's approval", "",
           "Each would be replaced by a line in a download note giving its address, so the maps can still be rebuilt.",
           "Removing a file from the current tree does not remove it from git history.", "",
           "| File | Size (bytes) | Scheme | Class | Recorded licence wording |", "|---|---|---|---|---|"]
    for name, size, scheme, kind, _ in remove:
        out.append(f"| `{name}` | {size} | {scheme} | {kind} | {recorded(scheme.split(' (')[0] if scheme.startswith('LCC') else scheme)} |")
    out += ["", "## Derived maps that share those terms", "",
            "Removing a raw file does not settle the map built from it. These map files hold the same scheme content, placed under Taxonomy cells.", "",
            "| Scheme | Class | Map files | Suggested step |", "|---|---|---|---|"]
    for scheme, entry in maps.items():
        kind, action = classify(scheme)
        if kind.startswith(REMOVE):
            out.append(f"| {scheme} | {kind} | {', '.join(f'`{f}`' for f, _, _ in entry['files'])} | {action} |")
    out += ["", "## Every scheme, with its recorded licence", "", "| Scheme | Class | Map files | Nodes | Recorded licence wording | Recorded source |", "|---|---|---|---|---|---|"]
    for scheme, entry in sorted(maps.items()):
        kind, _ = classify(scheme)
        out.append(f"| {scheme} | {kind} | {len(entry['files'])} | {sum(n for _, n, _ in entry['files'])} | {' '.join(entry['licence'].split())} | {entry['source']} |")
    out += ["", "## Every file in sources/", "", "| File | Size (bytes) | Scheme | Class | Suggested step |", "|---|---|---|---|---|"]
    out += [f"| `{name}` | {size} | {scheme} | {kind} | {action} |" for name, size, scheme, kind, action in sources]
    out += ["", "## Every file in maps/", "", "| File | Scheme | Nodes | Size (bytes) |", "|---|---|---|---|"]
    for scheme, entry in sorted(maps.items()):
        out += [f"| `{name}` | {scheme} | {nodes} | {size} |" for name, nodes, size in entry["files"]]
    out += [f"| `{name}` | index of the maps | | {(ROOT / name).stat().st_size} |" for name in other_maps]
    out += ["", "## Open points", "",
            "- Four schemes have no licence wording recorded: ANZSRC, AGROVOC, Getty AAT and ISIC. Each needs one look at its publisher's terms.",
            "- MSC2020 is recorded as non-commercial and share-alike. Mathematics is the apex field, and its primary map is built from MSC2020.",
            "- The toolkit cards in `cards/toolkit/` take their names from these maps. A decision on a map carries to the cards built on it.",
            "- Taxonomy's own licence is undecided. Share-alike sources (UNESCO, IUPAC, MSC2020) constrain what licence the derived maps can carry.", ""]
    (ROOT / "docs" / "THIRD_PARTY_LICENSES.md").write_text("\n".join(out), encoding="utf-8")
    print(f"sources: {len(sources)} files; maps: {sum(len(e['files']) for e in maps.values())} files, {len(maps)} schemes; proposed for removal: {len(remove)} raw files")


if __name__ == "__main__":
    main()
