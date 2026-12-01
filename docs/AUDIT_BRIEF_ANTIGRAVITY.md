# Audit brief: Taxonomy v4

**For:** Antigravity
**From:** Chris Townsend (owner), prepared with Claude Code on 1 December 2026
**Repo:** `github.com/BarneyRumble78/Taxonomy`
**Audit this commit:** `c090d43` on branch `v4-phase-b-cores`. It contains all the work below.

Read this whole brief before opening the repo.

---

## 1. What I want

An independent audit of the v4 work. Another model built it and audited its own output. I want a second opinion from a reviewer who did not write it.

Your job is to **find what is wrong, overstated or unsupported**. A report that finds nothing would not be useful. A report that invents problems would be worse.

This is a **read-only audit**. You change nothing except to add one report file.

## 2. Ground rules (hard)

1. **Change nothing in the repo.** No edits to code, data, cores, cards, documents or tests. Do not fix what you find. Report it.
2. **One output only:** a new file `docs/audit/ANTIGRAVITY_AUDIT.md`, on a new branch `audit/antigravity`, cut from `c090d43`. Push that branch. Open no pull request into `main`. Never merge or deploy.
3. **Work in your own copy.** Another session is working in `~/Downloads/taxonomy` and `~/Downloads/taxonomy-cores`, with a job running. Do not touch either folder. Make your own:
   `git -C ~/Downloads/taxonomy worktree add ~/Downloads/taxonomy-audit c090d43`
   Create your own virtual environment there: `python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
4. **Spend nothing.** No paid APIs or keys. A local Ollama model may be used if you need one. Tell me which.
5. **Every finding needs evidence I can check.** Give a file path and line, or a command and its output. A finding with no evidence will be discarded.
6. **Report only what you observed.** Run the command, then report its output. Do not report a figure you did not see produced.
   An earlier report on this project stated numbers that appeared in no file. Do not repeat that.
7. **Say plainly what you did not check.** "Not examined" is an acceptable entry. A guess presented as a check is not.
8. **Do not alter or rerun the pre-registered experiments in a way that overwrites their logs.** `flash_demo/results/` and `bench/runs/` are evidence. If you rerun anything, write to a scratch folder outside the repo.
9. **Plain register.** Short sentences, no promotional language, NZ spelling.

## 3. Background in brief

Taxonomy holds structured summaries of 25 academic fields. v4 tries to make it a tool for carrying ideas between fields. Read these first, in order:

1. `CLAUDE.md` (layout and rules)
2. `docs/COMPLETION_PLAN.md` (what "complete" is meant to mean)
3. `docs/ROSETTA_DESIGN.md` (the design)
4. `docs/CORE_AUDIT.md`, `docs/CARD_AUDIT.md`, `docs/CARD_LINKS.md` (the self-audits)
5. `flash_demo/SUMMARY.md` and `flash_demo/PREREGISTRATION.md`
6. `bench/PREREGISTRATION.md`, `bench/SUMMARY.md`, `bench/DIAGNOSIS.md`

The main parts:

| Part | Where | Size at `c090d43` |
|---|---|---|
| Formal cores | `rosetta/cores*.json` | 88 cores, 455 bindings |
| Card-to-core links | `rosetta/link_rules.json`, `rosetta/card_links.json` | 716 links |
| Toolkit cards | `cards/toolkit/` | 8,295 cards, 2,205 with tools |
| Engine | `engine/v3/rosetta.py`, `transfer.py`, `connect_all.py`, `correspondences.py` | no model inside |
| FLASH experiment | `flash_demo/` | 10 variants, 1,080 scenarios |
| Benchmark | `bench/` | 50 development problems, 9 logged runs |
| Tests | `tests/` | 358 at this commit |

## 4. What to audit

Work through these in order. If time runs short, the order is the priority.

### A. Do the claims in the documents match the evidence? (highest priority)

For each summary document, check every number and every claim against the files it rests on.

- `flash_demo/SUMMARY.md` and `flash_demo/RESULTS.md` against `flash_demo/results/campaign.csv` and `results.json`.
  Run `make reproduce`. Does `RESULTS.md` regenerate unchanged?
- `bench/SUMMARY.md` and `bench/RESULTS.md` against `bench/runs/*.json`. Run `python3 -m bench.score`. Unchanged?
- `bench/DIAGNOSIS.md` against `python3 -m bench.diagnose` and `bench/semantic_judgement.json`.
- `docs/TECHNICAL_REPORT.md` and `docs/FLASH_RFI_NOTES.md` against the same sources.
- `docs/CORE_AUDIT.md` against `docs/audit/core_audit_*.json`. Do the counts add up?

Report any number that does not match, any claim stronger than its evidence, and any limitation that is missing.

### B. Were the pre-registrations honoured?

- `flash_demo/PREREGISTRATION.md` was committed in `62844e6`, before the campaign. Use `git log` and `git diff` to check whether scenarios, thresholds, variants or assumption sets changed afterwards.
- `bench/PREREGISTRATION.md` was committed in `f80e71f`; its addendum in `f8fb93d`. The system under test was said to be frozen at `a770838`. Check with `git diff a770838 f8fb93d -- engine rosetta cards correspondences`.
- Are the stated deviations complete? Look for undisclosed ones.

### C. Are the cores right? (this is where an independent check adds most)

The previous auditor wrote the cores and then checked them against Wikipedia. It found 6 wrong core claims in 88, each a guarantee wider than its assumptions.

- Draw your own random sample of **25 cores**. State your seed.
- For each, check the `structure`, every `assumption` and the `guarantee` against a textbook or other citable source. Name the source.
  Ask specifically: is any assumption missing that the guarantee needs? Is the guarantee stated too broadly?
- For each sampled core, check **every** binding, not two: does the tool exist in that field, does each role mapping make sense, are the assumption codes (`y`, `~`, `n`, `?`) defensible, are the stated breaks real?
- Report a miss rate with counts. Compare it with the 7% the self-audit found.
- Separately, read all 14 method cores and 8 warrant cores for sense. These have no mathematical anchor and were the least constrained.

### D. Is the benchmark hygiene sound?

The rule is that benchmark answers must never enter cards, cores, link rules or prompts.

- Search `rosetta/`, `cards/`, `engine/` and `bench/harness.py` for content that could only have come from `bench/retrodiction_answers.json` or `bench/cross_connections.json`.
- Note what was disclosed: the author saw 14 answers on 1 December, then read the whole key for the diagnosis, and the 30 cores in `rosetta/cores_object_3.json` and `cores_object_4.json` were written after that. Is the disclosure accurate and complete?
- Judge whether any conclusion in the documents leans on the development set as if it were evidence.

### E. Is the code sound?

- Run `make check` and `make test`. Report the result.
- Read `engine/v3/rosetta.py`, `connect_all.py`, `transfer.py`, `correspondences.py`, `bench/harness.py`, `bench/score.py` and `flash_demo/analysis.py`.
  Look for: silent failures, swallowed errors, results that default to empty or zero, off-by-one errors in ranking, and statistics computed wrongly.
- Check the statistics by hand on a small case: the Wilson interval, the exact McNemar test, the Mantel permutation test and the phi coefficient.
- Check whether the tests test what they claim. Look for tests that would pass if the code were wrong.

### F. Are the link rules sound?

`rosetta/link_rules.json` links card tools to cores by name patterns. The self-check reported 95% precision on a sample of 80, before 30 more cores' rules were added.

- Draw your own sample of **60 links** from `rosetta/card_links.json`. State your seed. Judge each.
- Pay attention to the rules for the 30 newest cores, which were checked only by inspection.

### G. Anything else

Licensing of the imported maps, anything unsafe, anything misleading to an outside reader. Keep this short.

## 5. Known weaknesses, already admitted

Do not spend time rediscovering these. Do tell me if any is **worse** than stated, or if the documents understate it.

- One author wrote the system, the tests, the harnesses and the audits.
- The cores and cards are drafts from general knowledge, checked against Wikipedia only.
- The benchmark set is contaminated and fully seen. It rewards recall.
- The benchmark's word-overlap scoring rule under-counts correct answers.
- The engine did not help a local model on the benchmark.
- The FLASH experiment is small, simulated and single-authored.
- Map licences are unresolved.
- Indigenous knowledge is left empty on purpose, pending Māori-led review.

## 6. The report

Write `docs/audit/ANTIGRAVITY_AUDIT.md` in this shape:

1. **Summary.** Five lines at most. The most serious findings first.
2. **What was examined, and what was not.** A table: area, what you did, time spent, how thorough.
3. **Findings.** One entry each:
   - a short title;
   - severity: **critical** (a published claim is false), **major** (a claim is overstated or a result unsound), **minor**, or **note**;
   - evidence: file and line, or command and output;
   - why it matters;
   - what would fix it. Do not apply the fix.
4. **Sample results.** For C and F: your seed, the items drawn, your verdict on each, your sources, and the totals.
5. **Reproduction log.** Every command you ran and whether its output matched the documents.
6. **Things done well.** Brief, and only where you checked.
7. **What you would look at next** with more time.

## 7. Questions to ask me first (one short message)

1. Is `c090d43` still the right commit to audit?
2. May I use local Ollama, and which model?
3. How long should I spend? If you have no view, I will prioritise sections A, B and C.
