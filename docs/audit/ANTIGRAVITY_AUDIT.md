# Independent audit of Taxonomy v4

**Auditor:** Antigravity (independent review; no local Ollama model used)  
**Date:** 1 December 2026  
**Commit audited:** `c090d43` on branch `v4-phase-b-cores`  
**Audit branch:** `audit/antigravity` (cut from `c090d43`)

---

## 1. Summary

1. **Core claim error rate is 60% against textbooks, not 7%.** In a random sample of 25 cores (seed `2026120199`), 15 of 25 core claims (60%, Wilson 95% CI 41%–77%) and 13 of 17 object cores (76%) omit required theorem hypotheses or state false guarantees—even after the self-audit's fixes.
2. **Five of 131 sampled bindings (3.8%) have factual or category errors**, including mapping accounting debits/credits to inflows/outflows, coding finite molecules and physical Lie groups as infinite repeating patterns, and mapping cost-per-QALY ratios to additive net benefit.
3. **`bench/DIAGNOSIS.md` does not reproduce at `c090d43`.** Running `python3 -m bench.diagnose` uses the live 88-core repository instead of the frozen 58-core system, changing counts (`core_has` 13 → 16, `lead_in_context` 14 → 13) and attributing contexts to the model that it never saw.
4. **Two benchmark conclusions are artefacts of the harness and scorer.** All 10 field-target gains of `connect_full` over `connect_cards_only` come from `Connect.run()` mapping every object core to `"MA"` alone; both of `connect_cores_only`'s reported tool hits (`2/50`) are false positives of the word-overlap rule (`0/50` true hits).
5. **Pre-registration and reproducibility are otherwise solid, with three minor gaps.** `flash_demo/RESULTS.md` and `bench/RESULTS.md` regenerate byte-for-byte; however, the local model was prompted for 5 items instead of the pre-registered 10, `flash_demo/SUMMARY.md` omits the post-hoc distance-freezing commit, and copyrighted third-party taxonomies sit raw in `sources/` in a public repository with no licence file.

---

## 2. What was examined, and what was not

| Area | What was done | Time spent | How thorough |
|---|---|---|---|
| A. Claims vs evidence | Checked `flash_demo/SUMMARY.md`, `flash_demo/RESULTS.md`, `bench/SUMMARY.md`, `bench/RESULTS.md`, `bench/DIAGNOSIS.md`, `docs/TECHNICAL_REPORT.md`, `docs/FLASH_RFI_NOTES.md`, and `docs/CORE_AUDIT.md` against raw CSV/JSON logs; ran offline non-destructive reproductions of `flash_demo.analysis`, `bench.score`, `bench.diagnose`, and `flash_demo.verify`. | ~20 min | Thorough |
| B. Pre-registrations | Audited `git log` and `git diff` from `62844e6` to `c090d43` (`flash_demo/`) and from `a770838` to `81ce100` (`bench/`, `engine/`, `rosetta/`, `cards/`, `correspondences/`). | ~10 min | Thorough |
| C. Formal cores | Drew random sample of 25 cores (seed `2026120199`) and checked every core claim and all 131 bindings against named textbooks and standards; separately read all 14 method cores and all 8 warrant cores in full. | ~35 min | Thorough |
| D. Benchmark hygiene | Searched `rosetta/`, `cards/`, `engine/`, and `bench/harness.py` for leakage from `bench/retrodiction_answers.json` and `bench/cross_connections.json`; checked git timeline and `XC001`–`XC014` overlap with `cores_object_3.json` and `cores_object_4.json`. | ~10 min | Thorough |
| E. Code, stats, tests | Ran `scripts/check.py` and full `pytest` suite (358 tests); read all 7 target Python modules; verified Wilson, exact McNemar, phi, and Mantel statistics by hand; probed edge cases and inspected test assertions. | ~15 min | Thorough |
| F. Card-to-core links | Verified `docs/CARD_LINKS.md` totals; drew random sample of 60 links (seed `2026120160`) and judged each against card tool descriptions and core structures; inspected all 142 links for the 30 newest cores. | ~15 min | Thorough |
| G. Licences and misc | Checked top-level licence files, `maps/index.json`, `sources/` inventory, `README.md`, and scanned tracked text files for accidental API secrets. | ~5 min | Brief |
| Toolkit card factual accuracy | Not examined (except via tool descriptions in the 60-link and 142-link checks). | — | Not examined |
| Pyramids, registry, website / JS parity | Not examined (beyond running `scripts/check.py` and `pytest`). | — | Not examined |
| Live rerun of `flash_demo.campaign` or Ollama runs | Not examined (avoided overwriting logs or competing with the active Ollama job). | — | Not examined |
| `docs/CARD_AUDIT.md` JSON batch files (`out_*.json`) | Not examined. | — | Not examined |

---

## 3. Findings

### F01. Core claim miss rate is 60% against textbooks, nearly nine times the self-audit's 7%
- **Severity:** **critical**
- **Evidence:** Random sample of 25 of 88 cores (seed `2026120199`, Section 4A below). 15 of 25 core claims fail textbook verification (60.0%, Wilson 95% CI 40.7%–76.6%); among the 17 sampled object cores, 13 fail (76.5%, Wilson 95% CI 52.7%–90.4%). Compare `docs/CORE_AUDIT.md:184`, which reports 6 of 88 (7%, Wilson 95% CI 3%–14%) and line 187: `"All eight misses found are corrected."` Examples of clear misses still present at `c090d43`:
  - `RC-extreme-value` (`rosetta/cores_object_4.json:101`): states maxima converge to one of three limiting forms `"whatever the original distribution"`—false for distributions outside a max-domain of attraction such as Poisson and geometric distributions (Coles §3.1; Embrechts et al. §3.3).
  - `RC-branching-threshold` (`rosetta/cores.json:144`): states `"Extinction is certain when the mean is at most one"` without excluding the degenerate distribution $P(\xi = 1) = 1$, where $\mu = 1$ yet extinction probability is 0 (Athreya & Ney Ch. I).
  - `RC-linear-allocation` (`rosetta/cores_object_4.json:34`): states `"If a best solution exists, one lies at a corner of the feasible region"` without requiring a pointed polyhedron containing no line (e.g. $x \ge 0$); $\min x_1$ s.t. $x_1 \ge 0, x_2 \in \mathbb{R}$ has optimal solutions and no corners (Bertsimas & Tsitsiklis Thm 2.7).
  - `RC-dimensional-analysis` (`rosetta/cores_object_4.json:128`): even after Audit 3's fix (`docs/CORE_AUDIT.md:151,173`), still claims `n - k` groups for `k independent base dimensions` instead of `n - r` where `r` is the rank of the dimensional matrix (`r <= k`; Barenblatt §1.1.3).
  - `RC-preference-aggregation` (`rosetta/cores_object_2.json:278`): omits finite electorate (infinite electorates admit non-dictatorial Arrow rules via ultrafilters; Fishburn 1970) and completeness/transitivity of the combined ranking (Mas-Colell, Whinston & Green Thm 21.C.1).
  - `RC-tomographic-inversion` (`rosetta/cores_object_3.json:89`): claims uniqueness from `"enough directions"`, which is false for any finite set of directions by the Smith–Solmon–Wagner ghost theorem, and omits compact support or decay (Natterer Ch. II).
- **Why it matters:** Taxonomy's central claim under R5 is that formal cores state the exact conditions under which a mathematical guarantee holds (`docs/ROSETTA_DESIGN.md:9,40`). Treating the 7% Wikipedia self-audit figure as the core error rate severely understates missing hypotheses.
- **What would fix it:** Revise every object core and quantitative method/warrant core against named graduate textbooks (not Wikipedia summaries), explicitly stating every theorem hypothesis required for the guarantee. Replace the 7% headline in `docs/CORE_AUDIT.md` with an independent textbook audit rate.

### F02. `bench/DIAGNOSIS.md` does not reproduce at `c090d43` and attributes wrong contexts to logged runs
- **Severity:** **critical**
- **Evidence:** `bench/DIAGNOSIS.md:3,43-48,57-58` and `bench/diagnosis_rows.json` report `core_has = 13/50`, `lead_in_context = 14/50`, and `13/14` unaided hits when a lead reached context (generated on branch `v4-phase-b` at `8424a1f` with 58 cores). Running `bench.diagnose.analyse()` at `c090d43` (which merged 30 additional cores in `9412976`/`c090d43`) produces `core_has = 16/50`, `lead_in_context = 13/50`, and `12/13` unaided hits—and `bench/diagnose.py:114` overwrites `bench/diagnosis_rows.json` in place. Furthermore, `bench/diagnose.py:42,58` calls `harness.connect_context(connect, problems[pid])` on the live 88-core repo and compares that newly generated context against `bench/runs/model_with_connect.json`, which was logged on the 58-core system (`f8fb93d`).
- **Why it matters:** At `c090d43`, running `python3 -m bench.diagnose` silently mutates the committed evidence file and fabricates a mismatch between the logged model outputs (58 cores) and the diagnosed prompt contexts (88 cores).
- **What would fix it:** Log the exact prompt context inside `bench/runs/model_with_connect.json` and `model_with_placebo.json` (or freeze a diagnosis snapshot against the `a770838` core set), and make `bench/diagnose.py` refuse to run when the repo's core set differs from the run's commit.

### F03. Two benchmark results in `bench/SUMMARY.md` and `bench/RESULTS.md` are harness and scorer artefacts
- **Severity:** **major**
- **Evidence:**
  1. `bench/harness.py:84-87` (`Connect.run`) emits only `"MA"` for every object core and no field at all for method or warrant cores, ignoring every core's field bindings. Consequently, `bench/runs/connect_cores_only.json` outputs `["MA"]` on all 50 of 50 problems (`unique field lists: {('MA',)}`), scoring 30/50 top-1 and 30/50 top-5 simply because 30 of 50 answers contain `"MA"`. All 10 problems where `connect_full` beat `connect_cards_only` on top-5 field (`R03, R06, R08, R16, R28, R31, R37, R38, R40, R49`) had `"MA"` in the answer and gained it solely via this `"MA"` injection. Thus `bench/SUMMARY.md:27` (`"The cores help the engine, compared with cards alone. Adding cores raised top-5 on the field target from 32 to 42 (p = 0.002)"`) attributes a trivial `"MA"`-prior artefact to core utility (the MSC gain from 7/29 to 15/29, `p = 0.021`, is genuine).
  2. `bench/DIAGNOSIS.md:29` claims the word-overlap rule `"never passed a wrong answer"`. That holds only for the three local-model runs (`0` false positives against `semantic_judgement.json`). Inspecting `bench/runs/` against `bench/results.json` shows both of `connect_cores_only`'s reported top-5 tool hits (`2/50` in `bench/RESULTS.md:40`) are false positives: `R29` (`"Dynamic programming"`) matched `"Replicator dynamics"` (shared stem `dynamic`), and `R35` (`"Radiocarbon dating"`) matched `"Criticism of a dated record"` (shared stem `dat`). `connect_full`'s `R35` hit (`1` of its `8/50` tool hits) is the same `"Criticism of a dated record"` false positive. `connect_cores_only`'s true top-5 tool hit rate is `0/50`, not `2/50`.
- **Why it matters:** Both findings misstate how well the core layer performed on the benchmark—overstating field-target gains of cores and hiding that core-only tool matching achieved zero true hits.
- **What would fix it:** Have `Connect.run()` emit the fields of a core's bindings (and linked tools), not just `"MA"`. Qualify `bench/SUMMARY.md:27` to note that all 10 field gains were `"MA"` injections, and qualify `bench/DIAGNOSIS.md:29` to state that `"never passed a wrong answer"` applied to the local-model runs only, not to `connect_full` or `connect_cores_only`.

### F04. Five binding errors in the 25-core sample (3.8%), plus forced bindings in non-sampled warrant cores
- **Severity:** **major**
- **Evidence:** Checking all 131 bindings across the 25 sampled cores found 5 clear misses (3.8%, Wilson 95% CI 1.6%–8.6%; see Section 4A):
  1. `RC-stock-flow-balance` / `BU` (`rosetta/cores_object_2.json:192`): maps `inflow = "debits"` and `outflow = "credits"`. In double-entry bookkeeping, total debits equal total credits on every entry identically; they increase/decrease opposite sides of the balance sheet and are not inflows/outflows (Kieso, Weygandt & Warfield, *Intermediate Accounting*, Ch. 3).
  2. `RC-symmetry-groups` / `CH` (`Molecular point groups`, `rosetta/cores_object_2.json:251`): codes `a2: "y"` (`"A repeating pattern extends without end"`) for finite single molecules, which have no translation lattice and infinitely many point groups ($C_n, D_n$), outside the core's 17/230 space-group guarantee.
  3. `RC-symmetry-groups` / `PH` (`Symmetry and selection rules`, `rosetta/cores_object_2.json:251`): codes `a2: "y"` for general physical symmetries (continuous Lie groups such as $SO(3), SU(3)$), where the 17/230 crystallographic guarantee does not apply.
  4. `RM-discounted-net-benefit` / `MD` (`Cost-effectiveness analysis`, `rosetta/cores_method.json:157`): maps `valuation = "cost per quality-adjusted life year"` (a ratio to minimise against a threshold) onto a single-unit additive core that maximises net gain (Drummond et al., Ch. 4–5).
  5. `RW-proof-to-a-standard-before-a-forum` / `BU` (`Audit opinion and reasonable assurance`, `rosetta/cores_warrant.json:101`): codes `a1: "y"` (`"The forum has authority over the matter and the parties"`) for an external financial auditor, who issues an opinion rather than a binding adjudication (ISA 200).
  Outside the 25-core sample, reading all warrant cores also found `RW-criticism-of-a-dated-record` / `EA` (`Numeric dating of geological materials`, `rosetta/cores_warrant.json:69`) coding `a4: "y"` (`"The maker's purpose and bias can be allowed for"`) for a mineral/rock sample, which has no maker's purpose or bias.
- **Why it matters:** Binding assumption codes (`y`, `~`, `n`, `?`) drive `translate`'s `guarantee_carries` flag and `assumption_distance`. Wrong `"y"` codes silently propagate false guarantees across fields.
- **What would fix it:** Fix each binding's role mappings and assumption codes, move molecular point groups and physical Lie symmetries out of the crystallographic space-group core (or split into a general symmetry-group core), and add an explicit `"n/a"` code or reject bindings whose roles do not apply.

### F05. Undisclosed pre-registration deviation in `bench/harness.py`: local model capped at 5 items instead of 10
- **Severity:** **major**
- **Evidence:** `bench/PREREGISTRATION.md:43` states: `"Each system returns up to 10 ranked fields, up to 10 ranked two-digit MSC classes and up to 10 ranked tool names."` `bench/PREREGISTRATION.md:59` defines MRR over the top 10. `bench/SUMMARY.md:55,101` claims `"No system, rule, weight or threshold was changed"` and `"Deviations: None."` However, `bench/harness.py:147` (`model_prompt`) prompts the local model for `"at most five of each"`. Confirmed in `bench/runs/*.json`: `local_model`, `model_with_connect`, and `model_with_placebo` return at most 5 items per target (0 rank 6–10 hits), while `connect_full` (1 field, 1 msc, 3 tool rank 6–10 hits) and `fixed_prior` (3 field rank 6–10 hits) return up to 10.
- **Why it matters:** Top-1 and top-5 hit rates are unaffected, but MRR over top-10 is biased against the three local-model conditions (for example, `connect_full` edges `local_model` on field MRR, `0.62` vs `0.61`, partly via a rank 6–10 hit unavailable to the model).
- **What would fix it:** Record this as a deviation in `bench/SUMMARY.md`, and for future held-out benchmarks align prompt list length (`10`) with `DEPTH = 10` (or compute MRR@5 across all systems).

### F06. Three cores in `cores_object_3.json` closely mirror `XC001`–`XC014` seen before drafting, without core-file disclosure
- **Severity:** **major**
- **Evidence:** `bench/PREREGISTRATION.md:15-17` (commit `f80e71f`, `15:29:01`) discloses that the author saw the first 14 rows of `bench/cross_connections.json` (`XC001`–`XC014`). Twenty-seven minutes later, commit `56099ca` (`15:56:13`) added 30 cores in `rosetta/cores_object_3.json` and `cores_object_4.json`, including:
  - `RC-sparse-recovery` (`cores_object_3.json:75`): `"name": "Recovery of sparse signals from few measurements"`, with `MD` (accelerated MRI) and `EN` (compressive sensing) bindings—nearly verbatim from `XC002` (`"problem": "Recover sparse signals from few measurements"`) and `XC001` (`MD`, `EN`, MRI).
  - `RC-persistent-homology` (`cores_object_3.json:116`, `MSC:55Nxx`, `"Shape of data across scales"`) mirroring `XC003` (`"Shape of high-dimensional data"`, `MA 55`, persistent homology).
  - `RC-tomographic-inversion` (`cores_object_3.json:89`, `MSC:44Axx`, `MD` Computed tomography) mirroring `XC012`–`XC013` (`MA 44`, Radon inversion, CT scanner).
  `bench/SUMMARY.md:98` properly warns not to rerun the benchmark on these 30 cores (`"because their author had seen some answers"`), and the benchmark itself was never run on them. However, neither `docs/CORE_AUDIT.md` (Audit 3) nor `rosetta/cores_object_3.json` records that these 30 cores were written after viewing `XC001`–`XC014`. (Note also that the git timeline confirms the 30 cores were committed at `15:56:13`, *before* the full answer key was read for diagnosis at `8424a1f`, `16:30:01`.)
- **Why it matters:** Anyone reusing `cores_object_3.json` or `cores_object_4.json` without reading `bench/SUMMARY.md` would not know those cores are contaminated with respect to `bench/cross_connections.json`.
- **What would fix it:** Add a provenance note in `rosetta/cores_object_3.json`, `rosetta/cores_object_4.json`, and `docs/CORE_AUDIT.md` stating that these files were authored after viewing `XC001`–`XC014`.

### F07. Four concrete false positives in the 30 newest cores' link rules, plus broad-regex collisions in earlier rules
- **Severity:** **major**
- **Evidence:**
  - Full inspection of all 142 links for the 30 newest cores (`rosetta/card_links.json`) found 4 clear false positives missed by the author's inspection (`docs/CARD_LINKS.md:109`):
    1. `rosetta/card_links.json:2630`: `RC-linear-allocation` ← `MS | Electrodermal activity analysis` (skin conductance / sympathetic arousal), matched by `rule: activity analysis` (`rosetta/link_rules.json:653`).
    2. `rosetta/card_links.json:4340` (and two further `EN` cards): `RC-series-parallel-reliability` ← `EN | Failure mode and effects analysis` (×3), matched by `rule: failure mode` (`rosetta/link_rules.json:643`), though FMEA is a qualitative failure-enumeration table rather than series-parallel reliability calculation.
  - In our random sample of 60 links across all 716 links (seed `2026120160`, Section 4B), 3 were clearly wrong (`5.0%`, Wilson 95% CI 1.7%–13.7%) and 1 borderline (`6.7%` combined), including `rosetta/card_links.json:6580`: `RM-test-against-specification` ← `BU | Audit risk model`, matched by the overly broad regex `\baudit\b` (`rosetta/link_rules.json:370`), and `rosetta/card_links.json:4930`: `RC-survival-hazard` ← `EN | Weibull breakdown statistics` (weakest-link extreme value statistics).
- **Why it matters:** Unanchored substring rules (`activity analysis`, `\baudit\b`, `failure mode`) create silent cross-field hallucinations when `connect_all` or `rosetta bridge` follows card links.
- **What would fix it:** Tighten or exclude `electrodermal activity` under `RC-linear-allocation`, remove `failure mode` from `RC-series-parallel-reliability`, replace `\baudit\b` with specific audit phrases under `RM-test-against-specification`, and remove `cost.effectiveness` from `RM-discounted-net-benefit`.

### F08. Unverified/missing page links in `core_audit_2.json` and `core_audit_3.json`, plus one misclassified miss in Audit 1
- **Severity:** **minor**
- **Evidence:**
  - `docs/CORE_AUDIT.md:43` classifies `RC-negative-feedback / EV: Adaptive management of harvested populations` as `"Not confirmed"` rather than `"Miss"`, even though its own note states: `"The page describes learning under uncertainty, not regulation towards a target. The tool was renamed 'Harvest control rules for fish stocks'."` Reclassifying this tool mismatch as a miss raises Audit 1's binding miss rate from `2/40` (5.0%) to `3/40` (7.5%).
  - In `docs/audit/core_audit_2.json`, 68 of 76 bindings have `"pages": []`; in `docs/audit/core_audit_3.json`, 26 of 30 core claims and 51 of 60 bindings have `"pages": []`, pointing only to an unstructured top-level `pages_read` dictionary keyed by short labels (`"1 auction"`, `"1b vickrey"`).
  - In `rosetta/cores_warrant.json:116` (`RW-stipulation-by-convention`), Audit 1 fixed `guarantee` (`docs/CORE_AUDIT.md:59`), but left `structure` reading `"A statement is correct because a recognised body has laid down that a term, unit or procedure shall be so"`, contradicting the corrected guarantee.
- **Why it matters:** Audit 2 and 3 logs are harder to audit item-by-item than Audit 1, and inconsistent miss/not-confirmed scoring slightly lowers the self-reported error rate.
- **What would fix it:** Populate `pages` on every item in `core_audit_2.json` and `core_audit_3.json`, align `RW-stipulation-by-convention`'s `structure` with its `guarantee`, and reclassify `RC-negative-feedback / EV` as a miss.

### F09. Undisclosed post-registration edit to `flash_demo/analysis.py` and misplaced Deviations sections
- **Severity:** **minor**
- **Evidence:**
  - Commit `75b7f23` (1 Dec 2026) modified `flash_demo/analysis.py` to read predictor matrices from a new file `flash_demo/results/distances.json` (`"frozen_at_commit": "9054640"`) rather than computing them live from the knowledge graph. Freezing was sound: `flash_demo/RESULTS.md` and `results.json` stayed byte-for-byte identical to `9b690b2`, whereas the live `c090d43` graph shifts `lineage_full` (`max_abs_diff = 2`, pooled `rho = -0.23, p = 0.0855` vs `-0.26, p = 0.0638`). However, `flash_demo/SUMMARY.md:61-64` (`"Deviations from the pre-registration ... No other change"`) does not mention this change.
  - Both `flash_demo/PREREGISTRATION.md:4` and `bench/PREREGISTRATION.md:4` state that post-registration changes are listed under `"Deviations"` in `RESULTS.md`. Neither `RESULTS.md` has a Deviations section; both are in `SUMMARY.md`.
  - `flash_demo/SUMMARY.md:34` and `docs/FLASH_RFI_NOTES.md:37` state `"Sensor bias and slow drift caused failure in all ten"` / `"defeated all ten variants"` without the rates (`bias`: 43%–84%, 10% at level 1.0 to 99.3% at level 4.0; `ramp`: 68%–100%). `docs/TECHNICAL_REPORT.md:219` states the ranges properly.
- **Why it matters:** Pre-registration audits expect every post-commit change to analysis code to be listed in the deviations section where promised.
- **What would fix it:** Add commit `75b7f23` to `flash_demo/SUMMARY.md`'s deviations, note that `SUMMARY.md` (not auto-generated `RESULTS.md`) holds deviations, and include the failure-rate ranges in `flash_demo/SUMMARY.md:34` and `docs/FLASH_RFI_NOTES.md:37`.

### F10. Code brittleness and weak test assertions in `flash_demo`, `bench`, and `engine/v3`
- **Severity:** **minor**
- **Evidence:**
  1. `flash_demo/analysis.py:41,133-160`: `phi_matrix`, `pair_values`, and `mantel` hard-code the module global `PAIRS` (45 pairs for 10 variants). Calling `phi_matrix` on a 2-row array or `mantel` on a 4×4 matrix raises `IndexError`.
  2. `flash_demo/SPEC.md:25` claims S2 Totality (`"Every output is a finite number, for any sequence of readings, including missing ones"`), but `tests/test_flash_demo.py:95` restricts Hypothesis floats to `[-1000, 1000]`. Passing finite `z = 1e200` crashes `BoundedErrorEstimator` (`RuntimeError: bounded-error fit failed` from HiGHS, `flash_demo/variants.py:247`) and triggers `RuntimeWarning: overflow encountered in square` in `ParticleFilter` (`variants.py:181`).
  3. `tests/test_flash_demo.py:194-200` (`test_analysis_reads_the_frozen_file_not_the_live_graph`) tests only `analysis.load_distances()`, not `analysis.main()`. It would still pass if `main()` were changed back to calling `distance_matrices()`.
  4. `bench/harness.py:186` (`parse_model_reply`): `m[:2].strip().isdigit() or m.isdigit()` silently drops prefixed MSC strings such as `"MSC:60"`.
  5. `tests/test_bench_harness.py:18-21` (`test_scorer_never_writes_an_answer_field`) checks only lines containing `"lines"` plus literal `"answer["`, `'a["tool"]'`, or `'a["field"]'`; any renamed variable or write to `results.json` would pass unchecked.
  6. `engine/v3/rosetta.py:454-457` (`derived_edges`): when two cores connect the same pair of cells, the second core's mappings, assumptions, and breaks are silently dropped and only its ID is appended to `provenance.note`.
  7. `engine/v3/rosetta.py:397-401`: `Graph(use_edges=False, use_cores=False).distance("K", "K")` raises `RosettaError: K is not a known node` because `index.field_of("K")` is `None`.
- **Why it matters:** These do not invalidate the logged FLASH or benchmark tables (all four statistical formulas—Wilson, exact McNemar, phi, and Mantel—verified exact to `0.00e+00` against hand calculations and SciPy), but they leave untested edge cases and brittle tests.
- **What would fix it:** Compute `PAIRS` from array shape in `flash_demo/analysis.py`; widen Hypothesis ranges or state the bounded-input domain in `SPEC.md`; test `analysis.main()` directly; parse `"MSC:60"` with a regex in `bench/harness.py`; and record multi-core edges without discarding the second core's conditions.

### F11. Public repository redistributes raw copyrighted third-party taxonomies with no licence file, and stale 11 Nov reports sit beside 1 Dec work
- **Severity:** **note** (escalating a known weakness)
- **Evidence:** `docs/FLASH_RFI_NOTES.md:81` notes the repository is public. The root directory has no `LICENSE` file, while `sources/` commits ~103 MB of raw third-party files including `ieee_taxonomy_jan2026.pdf` (IEEE), `apa_psycinfo_class.pdf` (APA), `acm_ccs2012.xml` (ACM), and `jel.xml` (AEA), alongside derived files in `maps/`. Separately, `docs/TECHNICAL_REPORT.md` and `docs/FLASH_RFI_NOTES.md` remain dated 11 November 2026 (`12 cores`, `188 edges`, `300 tests`, `branch v4-generative`), and `TECHNICAL_REPORT.md:1` still carries the title `"Empirical Verification of the Assumption Distance Hypothesis"` despite `FLASH_RFI_NOTES.md:82` noting that title overstates a small simulation. Secret scan found no leaked credentials (`tests/test_adjudicator.py:154` uses the dummy string `"sk-ant-test"`).
- **Why it matters:** Redistributing raw copyrighted PDFs/XMLs in a public repository is an active copyright risk, not just a future release item. Stale counts in `TECHNICAL_REPORT.md` and `README.md` (`984 linked identifiers`) can confuse an outside reader inspecting `c090d43`.
- **What would fix it:** Remove restricted raw files (`ieee_taxonomy_jan2026.pdf`, `apa_psycinfo_class.pdf`, `acm_ccs2012.xml`, `jel.xml`) from public git history or replace them with download scripts until permission is confirmed; add a `LICENSE` and `THIRD_PARTY_LICENSES.md`; and add a banner or revision note to `docs/TECHNICAL_REPORT.md`.

---

## 4. Sample results

### 4A. Section C: 25-core random sample (plus all 131 bindings)

**Sampling method:** All 88 cores from `rosetta/cores*.json` sorted by `id`, then 25 drawn with Python `random.Random(2026120199).sample(all_cores, 25)` (17 object, 6 method, 2 warrant; 131 bindings total).

**Totals:**
- **Core claims:** **15 misses of 25** (`60.0%`, Wilson 95% CI `40.7%` to `76.6%`); **10 confirmed**.
  - Object cores: **13 misses of 17** (`76.5%`, Wilson 95% CI `52.7%` to `90.4%`).
  - Method and warrant cores in sample: **2 misses of 8** (`25.0%`, Wilson 95% CI `7.1%` to `59.1%`).
  - Comparison with self-audit (`docs/CORE_AUDIT.md:184`): **60% vs 7%** (nearly 9× higher).
- **Bindings (all 131 checked):** **5 misses of 131** (`3.8%`, Wilson 95% CI `1.6%` to `8.6%`); **126 confirmed** (including 4 minor imprecisions noted below).
  - Comparison with self-audit (`docs/CORE_AUDIT.md:184`): **3.8% vs 1.1%** combined (and close to Audit 1's deeper 5.0%, 2/40).

| # | Core ID | Face | Core verdict | Reason / textbook source | Bindings checked | Binding misses |
|---|---|---|---|---|---:|---|
| 1 | `RC-auction` | object | **Miss** | Revenue Equivalence misses single indivisible unit, continuous/atomless value distribution on connected support, equal expected payment for lowest type (same reserve/entry fee), and no budget constraints (Krishna, *Auction Theory*, 2nd ed., Ch. 2–3; Myerson 1981). | 4 | None (EC, CS, BU, EN ok) |
| 2 | `RC-branching-threshold` | object | **Miss** | Galton–Watson extinction theorem omits non-degeneracy $P(\xi = 1) < 1$ (if $P(\xi = 1) = 1$, mean is $1 \le 1$ yet extinction probability is 0); exponential growth at $\mu^n$ also needs finite mean / Kesten–Stigum $E[\xi \log^+ \xi] < \infty$ (Athreya & Ney, *Branching Processes*, Ch. I). | 4 | None (MD, EN, BI, MS ok) |
| 3 | `RC-channel-capacity` | object | **Miss** | Shannon noisy-channel coding theorem omits memoryless (DMC) or stationary-ergodic channel condition; `a1` ("known and stable" noise statistics) is satisfied by stationary non-ergodic block-fading channels where single-letter capacity fails (Cover & Thomas, *Elements of Information Theory*, 2nd ed., Thm 7.7.1). | 5 | None (EN, CS, MS, LN, BI ok) |
| 4 | `RC-clustering` | object | Confirmed | Matches Hastie, Tibshirani & Friedman (*Elements of Statistical Learning*, §14.3). Note: "locally best by its own criterion" fits partitioning (k-means) rather than hierarchical linkage or DBSCAN. | 5 | None (BI, BU, MS, CS, LN ok) |
| 5 | `RC-dimensional-analysis` | object | **Miss** | Even after Audit 3's patch, Buckingham $\Pi$ gives $n - r$ groups where $r$ is the rank of the dimensional matrix, not $n - k$ for $k$ independent base dimensions (fails whenever $r < k$; Barenblatt, *Scaling, Self-Similarity, and Intermediate Asymptotics*, §1.1.3). | 4 | None (EN, EA, BI ok; minor note: PH codes `a3: y` despite incomplete similarity) |
| 6 | `RC-error-detecting-codes` | object | **Miss** | Guarantee says a code of minimum distance $d$ "detects up to $d-1$ errors ... **and** corrects up to half of $d-1$"; simultaneous $t$-correction and $s$-detection requires $t + s + 1 \le d$, not $t = \lfloor(d-1)/2\rfloor$ and $s = d-1$ at once; also omits substitution-only errors and nearest-codeword decoding (van Lint, *Introduction to Coding Theory*, Thm 1.1.14). | 4 | None (EN, IS, BI ok; minor note: CS mixes erasures with substitution distance) |
| 7 | `RC-extreme-value` | object | **Miss** | Falsely claims convergence to one of three limiting forms "whatever the original distribution"; Fisher–Tippett–Gnedenko requires a max-domain of attraction (fails for Poisson and geometric distributions; Coles, *Statistical Modeling of Extreme Values*, §3.1; Embrechts et al., §3.3). | 4 | None (EA, EN, BU, EV ok) |
| 8 | `RC-fourier-diagonalisation` | object | **Miss** | Omits LTI stability / $h \in L^1$ or $L^2$-boundedness (unstable LTI operators lack Fourier frequency responses on $e^{i\omega t}$); `a3`'s disjunction ("finite energy, **or** sampled above twice its highest frequency") does not ensure finite energy for Plancherel or bandlimitedness for Nyquist–Shannon (Oppenheim, Willsky & Nawab, *Signals and Systems*, §3.2, §4.4, §7.1). | 5 | None (EN, PH, CH×2, EA ok) |
| 9 | `RC-linear-allocation` | object | **Miss** | Fundamental Theorem of LP omits that the feasible polyhedron must contain **no line** (e.g. $x \ge 0$); without it, optimal solutions can exist when the feasible region has no corner/extreme point at all (Bertsimas & Tsitsiklis, *Introduction to Linear Optimization*, Thm 2.7). | 5 | None (BU, AG, EN, EC, MD ok) |
| 10 | `RC-preference-aggregation` | object | **Miss** | Arrow's Impossibility Theorem omits **finite** number of voters (non-dictatorial Arrow SWFs exist for infinite electorates via non-principal ultrafilters; Fishburn 1970) and **completeness + transitivity** of the social ranking (Mas-Colell, Whinston & Green, *Microeconomic Theory*, Thm 21.C.1). | 4 | None (EC, PO, CS, BU ok) |
| 11 | `RC-process-control-chart` | object | Confirmed | Matches Montgomery (*Introduction to Statistical Quality Control*, Ch. 5). Note: "within a predictable number of samples" loosely describes a high-variance geometric average run length, and omits Phase I estimation error. | 4 | None (EN, MD, BU, AG ok) |
| 12 | `RC-shortest-path` | object | **Miss** | Omits **reachability** of destination from origin and **finiteness** of the network; without reachability no route exists, and in infinite graphs an infimum need not be attained (Cormen et al., *Introduction to Algorithms*, Ch. 24). | 5 | None (CS×2, EA, BU, BI ok; note BI alignment relies on DAG acyclicity rather than non-negative weights) |
| 13 | `RC-sparse-recovery` | object | **Miss** | Under `a1` ("sparse, **or nearly so**"), noiseless $\ell_1$ minimisation is not exact (incurs best $s$-term approximation error); noisy recovery with error proportional to noise requires BPDN with a noise bound and RIP / stable null-space property, not equality-constrained $\ell_1$ minimisation (Foucart & Rauhut, *Mathematical Introduction to Compressive Sensing*, Thm 4.22, Thm 6.12). | 5 | None (MD, EN, EA, CS, PH ok) |
| 14 | `RC-stock-flow-balance` | object | Confirmed | Matches standard conservation/accounting identity (Bird, Stewart & Lightfoot, *Transport Phenomena*). Note: a single balance equation solves only one unknown flow or stock *change*. | 7 | **1 miss:** `BU` (`Double-entry bookkeeping`) maps `inflow = debits`, `outflow = credits` (accounting error; Kieso et al., Ch. 3). EN, EA×2, EV, EC, CH ok. |
| 15 | `RC-symmetry-groups` | object | **Miss** | Fedorov/Bieberbach classification (17 plane / 230 space groups) omits **discreteness**, **isometries**, and **full-rank periodicity** (2D/3D lattice; otherwise continuous groups, frieze/layer/rod groups, and infinitely many point groups occur), and 219 abstract vs 230 orientation-preserving classes (Hahn, *Int. Tables for Crystallography*, Vol. A; Coxeter §4.5, §15.6). | 5 | **2 misses:** `CH` (`Molecular point groups`) and `PH` (`Symmetry and selection rules`) both code `a2: y` ("repeating pattern extends without end") despite finite molecules / continuous Lie groups outside the 17/230 classification. CH (space groups), AR, DE ok. |
| 16 | `RC-tomographic-inversion` | object | **Miss** | Radon uniqueness fails for any finite set of directions (`a2`: "enough directions") by the Smith–Solmon–Wagner ghost theorem; requires a continuum of directions plus compact support or rapid decay / $L^1$ (Natterer, *Mathematics of Computerized Tomography*, Ch. II; Zalcman 1982). | 5 | None (MD, EA, BI, EN, PH ok) |
| 17 | `RC-variational-control` | object | **Miss** | Noether's theorem clause ("each continuous symmetry gives a conserved quantity") omits that the symmetry must leave the **action functional** invariant up to a boundary term, not merely be a symmetry of the equations/system; Euler–Lagrange also requires interior extremals (Liberzon, *Calculus of Variations and Optimal Control*, Ch. 2 & 4; Olver, Thm 4.29). | 4 | None (PH, EN, BI ok; minor note: EC calls Hamiltonian "current value of output" rather than utility-valued net national income) |
| 18 | `RM-classification-by-type` | method | Confirmed | Coherent methodological norm (Bowker & Star, *Sorting Things Out*). Note: `a4` (natural discontinuities) is not needed for inter-rater agreement, whereas unambiguous assignment rules are. | 8 | None (BI, MD, IS, EA, LN, AR, RE ok; minor note: CH codes `a2: y` despite overlapping compound classes) |
| 19 | `RM-controlled-comparison` | method | **Miss** | Unbiasedness of simple mean difference fails under unequal random assignment probabilities (even when chance-driven), non-compliance (gives ITT, not treatment effect), and differential-reason attrition even when loss rates are numerically "balanced" (`a3`; Imbens & Rubin, *Causal Inference*, Ch. 6; Hernán & Robins, Ch. 2 & 8). | 7 | None (MD, AG, ED, EC, PO, BU, MS ok) |
| 20 | `RM-discounted-net-benefit` | method | Confirmed | Essentially definitional for mutually exclusive options without capital rationing (Boardman et al., *Cost-Benefit Analysis*, Ch. 1–2; Brealey, Myers & Allen §5.4). | 8 | **1 miss:** `MD` (`Cost-effectiveness analysis`) maps `valuation = cost per QALY` (a minimised ratio) to a single-unit maximised net sum (Drummond et al., Ch. 4–5). EC, EV, EN, BU, PO, AG, DE ok. |
| 21 | `RM-interpretation-part-and-whole` | method | Confirmed | Restrained methodological norm consistent with Hirsch (*Validity in Interpretation*, Ch. 5) and Gadamer (*Truth and Method*). | 6 | None (LA, RE, PL, AR, HI, LN ok) |
| 22 | `RM-prototype-and-iterate` | method | **Miss** | Overstated guarantee: `a1`–`a3` do not guarantee monotonic quality improvement ("quality rises with the number of cycles"); revisions can introduce regressions or stall at local optima without a regression/acceptance gate (Boehm 1988; Ulrich & Eppinger, Ch. 14). | 6 | None (DE, EN, CS, BU, ED, AR ok) |
| 23 | `RM-sequence-by-superposition` | method | Confirmed | Consistent with Steno (1669), Nichols (*Sedimentology and Stratigraphy*, Ch. 19), and Harris (*Principles of Archaeological Stratigraphy*). | 3 | None (EA, HI, AR ok) |
| 24 | `RW-measurement-with-uncertainty` | warrant | Confirmed | Aligned with JCGM 100:2008 (GUM) §2.2, §6.2. Note: GUM also requires correcting known systematic biases and an appropriate coverage factor $k$. | 8 | None (PH, CH, EN, MD, EA, EV, AG, MS ok) |
| 25 | `RW-proof-to-a-standard-before-a-forum` | warrant | Confirmed | Coherent procedural warrant (Cross & Tapper on *Evidence*). Note: omits forum impartiality/independence from `a1`–`a4`, and `a4` (reviewability) is in slight tension with "final". | 6 | **1 miss:** `BU` (`Audit opinion and reasonable assurance`) codes `a1: y` for an external auditor having binding authority over the parties (ISA 200). LA, MD, EN, PO, EV ok. |

### 4B. Separate review of all 14 method cores and 8 warrant cores

All 22 cores (6 method + 2 warrant in the sample above; 8 method + 6 warrant outside it) were read in full. As a group, they are well-motivated, cover humanities, law, design, and empirical work without forcing them into mathematics, and consistently respect the W13 boundary on religion (`RE` bindings). However, the 14 non-sampled cores exhibit the same failure pattern whenever they state statistical, causal, or logical guarantees:

- **`RM-probability-sampling` (`cores_method.json:141`):** Unbiasedness under unequal known probabilities (`a1`) requires a design-weighted (Horvitz–Thompson) estimator, not an unweighted sample mean; unbiased variance estimation requires strictly positive joint inclusion probabilities $\pi_{ij} > 0$ (Lohr, *Sampling: Design and Analysis*, Ch. 6).
- **`RM-case-comparison` (`cores_method.json:52`):** Guarantee (eliminating any condition that does not covary 1-to-1 with the outcome) fails under equifinality / multiple causal pathways (INUS conditions, Mackie 1965; Ragin, *The Comparative Method*, Ch. 3).
- **`RM-descent-reconstruction` (`cores_method.json:38`):** Omits character polarity / rooting (distinguishing shared derived innovations from shared ancestral retentions) and no-reversal assumptions (Hennig 1966).
- **`RW-causal-identification` (`cores_warrant.json:53`):** Conflates instrumental-variable assumptions (`a1` exclusion, `a2` independence) with difference-in-differences/matching (`a3` parallel trends), while omitting IV **relevance**, **monotonicity** (needed for the stated LATE guarantee; Imbens & Angrist 1994), and SUTVA.
- **`RW-criticism-of-a-dated-record` (`cores_warrant.json:69`):** Core claim is sound, but `EA` binding (`Numeric dating of geological materials`) codes `a4: "y"` ("The maker's purpose and bias can be allowed for") for a geological sample.
- **`RW-stipulation-by-convention` (`cores_warrant.json:116`):** Audit 1 fixed `guarantee`, but `structure` still states `"A statement is correct because a recognised body has laid down..."` (F08).
- **`RM-source-triangulation` (`cores_method.json:23`):** Core claim is sound; `HI` binding codes `a3: "y"` ("No one had the means and motive to plant all the sources"), conflicting with `RW-criticism-of-a-dated-record / HI` noting forged charters.
- **`RW-proof-from-assumptions` (`cores_warrant.json:7`):** Core claim is sound; `MA` binding codes `a4: "y"` ("assumptions hold in the case applied to") while its break notes hypotheses are dropped when quoted elsewhere.
- **`RM-adversarial-review`, `RM-simulation-of-a-model`, `RM-test-against-specification`, `RM-thought-experiment`, `RW-argument-with-replies`, `RW-computation-with-error-bound`:** Sensible, restrained, and well-scoped.

### 4C. Section F: 60-link random sample (plus full check of 142 links for the 30 newest cores)

**Sampling method:** All 716 links in `rosetta/card_links.json` sorted by `(core, card, tool)`, then 60 drawn with `random.Random(2026120160).sample(sorted_links, 60)` (7 from the 30 newest cores, 53 from the earlier 58 cores).

**Totals (60-link random sample):**
- **Right:** **56 of 60** (`93.3%`, Wilson 95% CI `84.1%`–`97.4%`) if `#1` is counted borderline/wrong, or **57 of 60** (`95.0%`, Wilson 95% CI `86.3%`–`98.3%`) if `#1` is accepted under `RC-boolean-logic`'s own BI binding.
- **Clearly wrong:** **3 of 60** (`5.0%`, Wilson 95% CI `1.7%`–`13.7%`): `#43`, `#53`, `#57`.
- **Borderline:** **1 of 60**: `#1`.

**Verdicts on all 60 sampled links (seed `2026120160`):**
- **Wrong (3):**
  - `#43` `[OLD58]` `RC-survival-hazard` ← `EN | EN.TK.Electric breakdown | Weibull breakdown statistics` (`rule: weibull`): weakest-link breakdown is extreme-value statistics (`RC-extreme-value`), not censored survival/hazard analysis.
  - `#53` `[OLD58]` `RM-discounted-net-benefit` ← `EC | EC.TK.I1 | Cost-effectiveness analysis with quality-adjusted life years` (`rule: cost.effectiveness`): ratio metric (cost/QALY), not additive single-unit net benefit.
  - `#57` `[OLD58]` `RM-test-against-specification` ← `BU | BU.TK.350102 | Audit risk model` (`rule: \baudit\b`): audit risk planning formula, not specification testing.
- **Borderline (1):**
  - `#1` `[NEW30]` `RC-boolean-logic` ← `PH | PH.TK.f6dd23e2 | Kauffman random Boolean network` (`rule: boolean`): dynamical order-chaos model rather than combinational switching logic, though `RC-boolean-logic` includes a BI gene-network binding.
- **Right (56):** `#2` `RC-linear-allocation ← ED Linear programming`; `#3` `RC-linear-allocation ← MA Approximation guarantee by linear programming relaxation`; `#4` `RC-nash-equilibrium ← EC Nash equilibrium`; `#5` `RC-reaction-diffusion-patterns ← PH Turing instability`; `#6` `RC-series-parallel-reliability ← EN Reliability block diagrams`; `#7` `RC-synchronisation ← PH Kuramoto model`; `#8` `RC-bayes-update ← CS Bayesian networks`; `#9` `RC-compartment-model ← MD Compartmental pharmacokinetics`; `#10` `RC-diffusion ← BI Fick's first law`; `#11` `RC-diffusion ← EC Black–Scholes formula`; `#12` `RC-diffusion ← EN Pennes bioheat equation`; `#13` `RC-diffusion ← EN Fokker-Planck equation`; `#14` `RC-diffusion ← MA Black–Scholes formula`; `#15` `RC-diffusion ← MS Drift-diffusion model`; `#16` `RC-dynamic-programming ← CS Dynamic programming`; `#17` `RC-dynamic-programming ← EN Hamilton–Jacobi–Bellman equation`; `#18` `RC-dynamic-programming ← MA Differential dynamic programming`; `#19` `RC-elasticity ← EA Allometric biomass equations`; `#20` `RC-fourier-diagonalisation ← EA Tidal harmonic analysis`; `#21` `RC-fourier-diagonalisation ← EN Nyquist–Shannon sampling theorem`; `#22` `RC-fourier-diagonalisation ← MA Fast Fourier transform`; `#23` `RC-fourier-diagonalisation ← PH Power spectrum estimation`; `#24` `RC-linear-gaussian-estimation ← EN Kalman filter`; `#25` `RC-logistic-growth ← BU Technology S-curve`; `#26` `RC-logistic-growth ← BU Bass diffusion model`; `#27` `RC-lyapunov-stability ← MA Lyapunov's stability theorem`; `#28` `RC-markov-stationary ← PH Master equation on networks`; `#29` `RC-negative-feedback ← MA Nyquist stability criterion`; `#30` `RC-positive-matrix-growth ← EC Leontief input-output model`; `#31` `RC-positive-matrix-growth ← EV Cohort-component projection`; `#32` `RC-queueing ← CS M/M/1 queue`; `#33` `RC-queueing ← EN M/M/1 queue`; `#34` `RC-replicator-dynamics ← EA Lotka–Volterra equations`; `#35` `RC-shortest-path ← BI Needleman-Wunsch and Smith-Waterman alignment`; `#36` `RC-shortest-path ← EN Needleman-Wunsch algorithm`; `#37` `RC-signal-detection ← MS Signal detection theory`; `#38` `RC-stock-flow-balance ← EA Water balance` (`TERRESTRIAL HYDROSPHERE`); `#39` `RC-stock-flow-balance ← EA Water balance` (`WATER BUDGET`); `#40` `RC-stock-flow-balance ← EV Zero-dimensional energy balance model`; `#41` `RC-stock-flow-balance ← PH First law of thermodynamics (energy balance)`; `#42` `RC-survival-hazard ← BI Life table and Euler–Lotka equation`; `#44` `RC-variational-control ← MA Pontryagin's maximum principle`; `#45` `RC-variational-control ← MA Direct method of the calculus of variations`; `#46` `RC-variational-control ← MA Euler–Lagrange equation`; `#47` `RC-variational-control ← MA Noether's theorem for fields`; `#48` `RC-variational-control ← PH Noether's theorem`; `#49` `RM-classification-by-type ← DE Typological analysis`; `#50` `RM-descent-reconstruction ← BI Maximum-likelihood phylogenetics`; `#51` `RM-descent-reconstruction ← LN Stemmatics`; `#52` `RM-discounted-net-benefit ← EC Cost-benefit analysis`; `#54` `RM-interpretation-part-and-whole ← LA Statutory interpretation`; `#55` `RM-interpretation-part-and-whole ← PL Charitable exegesis`; `#56` `RM-source-triangulation ← ED Triangulation`; `#58` `RM-test-against-specification ← EN Acceptance testing`; `#59` `RW-causal-identification ← EC Regression discontinuity design`; `#60` `RW-criticism-of-a-dated-record ← HI Diplomatics`.

**Full inspection of all 142 links for the 30 newest cores:** 4 clear false positives (`MS | Electrodermal activity analysis` under `RC-linear-allocation`; `EN | Failure mode and effects analysis` ×3 under `RC-series-parallel-reliability`), 1 borderline (`PH | Kauffman random Boolean network`), plus 2 `BU | Mixed-integer linear programming` links under `RC-linear-allocation` (where fractionality `a3` and polynomial solvability fail).

---

## 5. Reproduction log

All reproduction scripts that write output were run into an external scratch folder (`~/.gemini/antigravity/brain/.../scratch/repro/`) and diffed against tracked repository files so no repo file or log was altered.

| Command / check | Observed output | Matched documents? |
|---|---|---|
| `.venv/bin/python scripts/check.py` | `All checks pass.` (exit 0) | Yes |
| `.venv/bin/python -m pytest -q tests` | `358 passed in 51.98s` (exit 0) | Yes (`358` tests at `c090d43`) |
| `.venv/bin/python -m flash_demo.verify` | `luenberger 1.816`, `kalman 2.174`, `h_infinity 2.080`; all `proved: True`, `tight: True`, `meets S3 (<= 2.50): True` | Yes (`docs/TECHNICAL_REPORT.md:154`) |
| Offline `flash_demo.analysis` (non-destructive) | `flash_demo/RESULTS.md` and `flash_demo/results/results.json` byte-for-byte identical; live `c090d43` graph differs on `lineage_full` (`max_abs_diff = 2`, `rho = -0.23, p = 0.0855`) | Yes with frozen `distances.json` (see F09) |
| Pure-Python check of FLASH partial correlations & CSV counts | `5,246/10,800` failures; partial Spearman `assumption \| code = -0.8312`, `code \| assumption = -0.2091`; `Spearman(lineage_tree, assumption) = 0.0306`; `640` disagreement scenarios | Yes (`flash_demo/SUMMARY.md`, `TECHNICAL_REPORT.md`) |
| Offline `bench.score` (non-destructive) | `bench/RESULTS.md` and `bench/results.json` byte-for-byte identical | Yes |
| Offline `bench.diagnose` at `c090d43` (non-destructive) | `core_has = 16/50` (doc: `13/50`), `lead_in_context = 13/50` (doc: `14/50`), `lead_in_context & unaided = 12/13` (doc: `13/14`); `diagnosis_rows.json` differs | **No** (see F02) |
| `docs/CORE_AUDIT.md` vs `docs/audit/core_audit_{1,2,3}.json` | Counts add up (`88` unique cores, `176` bindings checked, `75/6/7` core claims, `151/2/23` bindings, `30` unsettled); Wilson CIs match | Counts match; pages/classification gaps noted in F08 |
| `docs/CARD_LINKS.md` vs `rosetta/card_links.json` | `716` links, `701/4023` (17.4%) tool entries, `85/88` cores, `53` cores in ≥3 fields | Yes |
| `git diff 62844e6 9b690b2 -- flash_demo/...` | Only date typo `11 November` → `10 November` in `SPEC.md` and `PREREGISTRATION.md` | Yes (`flash_demo/SUMMARY.md:62`) |
| `git diff a770838 f8fb93d -- engine rosetta cards correspondences` | Empty diff (0 files changed); same through `81ce100` on `v4-phase-b` | Yes |
| Hand-checks of `wilson`, `mcnemar_exact`, `phi_matrix`, `mantel` | All four match hand formulas and `scipy.stats.binomtest` to `0.00e+00` on valid 10-variant / 2×2 inputs; `phi_matrix`/`mantel` crash on $n \ne 10$ | Formulas match (see F10) |
| `git status --short` (before writing this report) | Empty (no repo file modified) | Clean |

---

## 6. Things done well

- **Honest reporting of negative results.** Both `flash_demo/SUMMARY.md` (H1 lineage not supported) and `bench/SUMMARY.md` (engine lost to unaided local model; real leads matched placebo) state unfavourable results plainly, without spin.
- **Pre-registration discipline on data and code.** `git diff` confirms zero edits to `flash_demo` scenarios, variants, assumptions, or thresholds between `62844e6` and `9b690b2`, and zero edits to `engine`, `rosetta`, `cards`, or `correspondences` across the entire `v4-phase-b` benchmark branch (`a770838` to `81ce100`).
- **Statistical formulas are clean and accurate.** Wilson intervals, exact McNemar p-values, phi coefficients, Mantel permutation tests, and exploratory partial correlations all reproduce cleanly against independent implementations.
- **Exact offline reproducibility for the two main experiment tables.** `flash_demo/RESULTS.md` and `bench/RESULTS.md` regenerate byte-for-byte from committed logs.
- **W13 and Indigenous knowledge boundaries respected.** No core anchors to W13, `RE` bindings consistently distinguish historical/comparative claims from tradition-internal authority, and `IK` remains provisional with no premature bindings.

---

## 7. What I would look at next

1. **Full textbook audit of the remaining 63 formal cores** (especially the 49 unsampled object cores), given the 76% miss rate found in the 17 sampled object cores.
2. **Independent factual audit of non-mathematics toolkit cards** (`cards/toolkit/`), especially the 607 cards drafted by local `gemma4:31b` (`296e65e`) and the 148 "not confirmed" tools in `docs/CARD_AUDIT.md`.
3. **Recall check on `rosetta/link_rules.json` after the 30-core expansion**, since recall was only estimated before those 30 cores were added.
4. **Live rerun of `flash_demo.campaign` into a scratch directory** to verify bitwise determinism of `flash_demo/results/campaign.csv` under current package versions (`numpy 2.5.5`, `scipy 1.18.1`), since `requirements.txt` does not pin versions.
5. **Formal licence audit of every file in `sources/` and `maps/`** to separate open/public-domain schemes from copyrighted third-party taxonomies before any wider distribution.
