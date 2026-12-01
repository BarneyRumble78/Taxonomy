# Proposal: separate the core tool from the older subsystems

Written 1 December 2026 on branch `v4-generative-rebuild`. This is a proposal. Nothing has been moved or deleted.
File counts and sizes are tracked files on that branch, observed on that date.

## Why

The repository holds three things under one root: a knowledge tool, a public website with a live API, and the working files of several one-off builds.
A reader who wants the tool has to find it among the rest. The live site and API also deploy from this tree, so every change to the tool sits next to deployable code.

## The core tool

These folders are what `study`, `pyramid`, `rosetta`, `transfer`, `connect-all`, `explore` and `mcp` need.

| Folder | Files | Size (KB) | Role |
|---|---|---|---|
| `standard/` | 2 | 20 | the rules |
| `pyramids/XX.md` | 26 | part of 39,808 | the 25 canonical pyramids and `ANZSRC45.md` |
| `registry/` | 3 | 2,408 | generated: stable IDs and the pyramid index |
| `cards/` | 129 | 9,128 | lens and toolkit cards |
| `rosetta/` | 13 | 1,100 | cores, relations, link rules, links, embedding index |
| `correspondences/` | 3 | 1,852 | generated edges |
| `maps/` | 108 | 45,092 | subfield maps, each node on a cell |
| `schemas/`, `signatures/` | 8 | 32 | schemas and the signature vocabulary |
| `engine/v3/` | 29 | 436 | the engine |
| `explorer/` | 1 | 20 | the local web page |
| `taxonomy.py` | 1 | | the command line |

Of the 29 files in `engine/v3/`, the commands reach 20. `minto_check.py` is also used by `scripts/check.py`.
Eight are used only by the catalogue-pyramid builds: `budget.py`, `cost_cap.py`, `field_rebuild.py`, `group_former.py`, `minto_build.py`, `pyramid.py`, `question_pyramid.py` and `shortlist.py`.

## Evidence that should stay where it is

| Folder | Files | Why it stays |
|---|---|---|
| `bench/` | 26 | pre-registered benchmark; `bench/runs/` is evidence |
| `flash_demo/` | 15 | pre-registered experiment; `flash_demo/results/` is evidence |
| `eval/` | 11 | ranking measurements |
| `pilot/` | 13 | the 50-claim pilot and the frozen 203-claim set |
| `docs/` | 54 | reports and audits |
| `tests/` | 40 | 413 tests |

## Proposed moves, each for the owner's decision

Each row is a proposal. "Blocked by" names what must change first, so that nothing breaks.

| # | What | Files | Proposed place | Blocked by |
|---|---|---|---|---|
| 1 | Public website: `site/`, `marketing/` | 113 | its own repository, or `apps/site/` | `scripts/build_site.py`, `tests/test_eval_gate.py` (builds the site), Cloudflare Pages settings |
| 2 | API worker: `worker/`, `wrangler.toml`, `package.json`, `engine/*.mjs` | 11 | with the website | `.github/workflows/eval.yml`, parity tests between `engine/taxonomy_engine.py` and `engine/rules.mjs` |
| 3 | v2 classifier: `engine/taxonomy_engine.py`, `engine/adjudicator.py`, lexicons and retrieval index | 11 | `engine/v2/` | the website's JS port must stay a faithful copy; `taxonomy.py check`; many tests import it |
| 4 | Catalogue pyramids: `pyramids/XX.json`, `XX_minto.md`, `XX_minto_groups.md`, `queues/`, `rebuild/`, `keylines/`, `rules/`, `curated/`, `questions/`, `tests/` | about 178 | `catalogue/` | the worker serves `pyramids/XX.json`; `tests/test_pyramid.py`, `test_minto_build.py`, `test_field_rebuild.py`; `scripts/check.py` reads `pyramids/EV.json` |
| 5 | Catalogue build code: the eight `engine/v3/` files above | 8 | `engine/catalogue/` | the tests in row 4 |
| 6 | One-off build scripts (list below) | 17 | `scripts/archive/` | `tests/test_budget.py` and `tests/test_minto_build.py` import some of them |
| 7 | Raw downloads: `sources/` | 73 | kept out of the public tree; see `docs/THIRD_PARTY_LICENSES.md` | `scripts/build_maps*.py` read them to rebuild `maps/` |

One-off scripts in row 6: `add_keywords_curated.py`, `anzsrc_placement.py`, `cleanup_misplaced.py`, `fold_reviews.py`, `judge_question_pyramids.py`, `minto_pass.py`, `ph_free_fix.py`, `quality_pass.py`, `rebuild_classification.py`, `rebuild_ev_classification.py`, `rebuild_sections_opus.py`, `render_groups_minto.py`, `retrieval_test.py`, `retrieval_test_v2.py`, `run_all_fields.py`, `run_group_former.py`, `run_pyramid_queue.py`.
This list is a reading of file names and docstrings. Each script should be checked for a caller before it moves.

## A suggested order

1. **Row 7 first**, if the repository stays public. It is the only row with an outside risk.
2. **Row 4 next.** It also settles the seven catalogue pyramids whose key lines differ from the canonical ones (`docs/PYRAMIDS.md`). The API route needs a decision at the same time: keep serving the catalogue, or serve the canonical pyramid.
3. **Rows 5 and 6** follow row 4 with little risk.
4. **Rows 1 to 3 last.** They touch the live site and API, and gain the least for the tool.

## What this does not propose

- No change to `main`, the live site, the live API or Cloudflare.
- No deletion. Every row is a move, and git history keeps the files.
- No change to `bench/runs/` or `flash_demo/results/`.
- No change to the locked tests. Row 3 would need them updated, with the owner's approval.

## Smaller hygiene items found on the way

- `docs/TECHNICAL_REPORT.md` and `docs/FLASH_RFI_NOTES.md` are dated 11 November and quote counts that are now out of date. The independent audit noted this.
- `README.md` describes the standard and the site. It does not mention the cross-field tools; `docs/MVP.md` and `docs/INTERFACES.md` do.
- The repository has no `LICENSE` file.
- `engine/retrieval_frozen.json` pins the v2 classifier's mathematics text (`docs/PYRAMIDS.md`). It is a decision waiting, not a permanent fix.
- 254 of 560 core bindings name a field and no cell.
