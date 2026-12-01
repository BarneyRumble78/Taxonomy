# Pyramids: one canonical file per field

Written 1 December 2026 on branch `v4-generative-rebuild`. Figures below were observed on that date.

## The rule

`pyramids/XX.md` is the canonical Minto pyramid of field XX. All 25 files now have the same 13 numbered sections.
The engine reads cells, cards and cores through one index, `registry/pyramid_index.json`.

    python3 scripts/build_pyramid_index.py     # rebuild after changing a pyramid, card, core or link rule
    python3 taxonomy.py pyramid EC             # a field: governing thought, key line, cells, holes
    python3 taxonomy.py pyramid EC.O.A2        # a cell: up, down, cards, tools, cores, holes

`scripts/check.py` fails if the index is missing or out of date.

## What the index holds

| Item | Count |
|---|---|
| Fields | 25 |
| Cells (registry rows) | 2,113 |
| Toolkit cards, each on one cell | 8,295 |
| Cores | 102 |
| Core bindings that name a cell | 266 |
| Core bindings that name only a field | 248 |
| Card-to-core links | 754 |

Eight registry rows are ranges, such as `CS.M.1–5`. They have no single statement line in their file.

## Mathematics

`pyramids/MA.md` was moved into the 13-section layout. Every line of the old file is kept.
No cell ID and no MSC placement changed. Sections 6, 9 and 13 are new.
Sections 6 and 9 collect warrant lines and refusals already stated elsewhere in the file.
Section 13 is a self-check. It records R5, R10 and R11 as not checked.

## The second set of files

`pyramids/XX.json` and `pyramids/XX_minto.md` are catalogue pyramids. They group published subfield lists.
They were built in October 2026 by `scripts/minto_pass.py`. They are not the canonical pyramid.

In 18 fields the catalogue uses the field's own key line. The index attaches each pillar to its cell.

In 7 fields the catalogue uses a different key line: AG, EC, EN, IS, MA, PH and PL.
Each was given its own key line in `pyramids/keylines/` (MA in `pyramids/rebuild/`).
The index reports the conflict and attaches nothing. These files have not been moved or changed.

Moving them needs the owner's decision, for two reasons.
The API worker serves `pyramids/XX.json` at `/v1/pyramids/XX`.
Regrouping every subfield under the canonical key line is a model task, and the first build used a paid model.

## The older classifier

`engine/taxonomy_engine.py` embeds sections 2 to 4 of each pyramid file.
The old `MA.md` had no numbered sections, so mathematics had 1 chunk of 955. Other fields average about 40.
With numbered sections mathematics would have 31 chunks, and the classifier's answers change.

Measured on the frozen set of 203 claims (`pilot/heldout.tsv`):

| | MA as 1 chunk | MA as 31 chunks |
|---|---|---|
| Claims answered | 102 | 108 |
| Answered with the right owner | 99 | 105 |
| Distractor failures (locked test) | 0 | 1 (H158, an ED claim, placed in MA) |

The locked tests in `tests/test_eval_gate.py` were not edited.
`engine/retrieval_frozen.json` holds the old mathematics text, so the index and the classifier are unchanged.
Removing that file is a separate decision for the owner.
