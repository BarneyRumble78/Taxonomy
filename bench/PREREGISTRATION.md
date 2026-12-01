# Pre-registration: retrodiction benchmark, development run

Committed 1 December 2026, before any system was run on the benchmark problems.
The git history is the timestamp. Changes after this commit are listed under "Deviations" in `bench/RESULTS.md`.

## What this run is, and is not
This is a **development run** on the existing 50 problems in `bench/retrodiction_problems.json`.
It cannot count as evidence that the engine works. The reasons are stated below and will be repeated in the results.
Its purposes are to exercise the harness, to set a baseline, and to show where the engine fails.

## Contamination, stated in advance
1. **The cores were written by a model that knows the famous cases.** The 58 formal cores were drafted from general knowledge.
   Famous cross-field transfers are exactly what a good core records, so overlap with the answer key is expected.
2. **The local-model baseline also knows the answers.** These are well-known historical results, in any model's training data.
3. **Disclosure: the harness author saw 14 answers.** On 1 December 2026, while reading `scripts/build_bench.py` to learn the
   file format, the author's command printed the first 14 rows of the cross-connection catalogue, with answers.
   This happened after the cores, link rules and Connect code were committed (`a770838`) and before this file was written.
4. **Freeze.** The system under test is the repository at commit `a770838`. No core, link rule, card or scoring weight is changed
   between that commit and the run. The harness added here reads the system; it does not alter it.
5. **Format inspection.** To write the scorer, the author inspected the answer key's structure and value formats
   (key names, value types, counts), not its contents per problem, apart from the 14 rows in item 3.

A held-out set, written by someone who has seen neither the cards nor the cores, is still required before any claim.

## Question
Given a historical problem stated as it stood before its cross-field solution, does the system rank the source field,
the source area of mathematics and the tool that solved it?

## Systems
All take the problem text only. None sees the answer key.

| Name | What it is |
|---|---|
| `connect_full` | `connect_all` output: toolkit cards and formal cores merged into one list by score |
| `connect_cards_only` | Ablation: the same with cores removed (the "analogy operator removed" condition) |
| `connect_cores_only` | Ablation: cores only |
| `pyramid_embedding` | Baseline: embedding retrieval over the pyramid chunks (`engine/retrieval_index.json`, bge-small); fields ranked by best chunk |
| `pyramid_keyword` | Baseline: word overlap, weighted by rarity, over the same chunks; fields ranked by best chunk |
| `local_model` | Baseline: `qwen3.6:27b` on local Ollama with no Taxonomy context, temperature 0, seed 1 |
| `fixed_prior` | Baseline: the same fixed list for every problem: MA, PH, EC, CS, EN, BI, ST, CH, MD, MS |

Settings for `connect_all`: text only, no signature, `top=30`, `per_field=30`, `max_cores=10`.
Each system returns up to 10 ranked fields, up to 10 ranked two-digit MSC classes and up to 10 ranked tool names.
Pyramid baselines and the fixed prior return fields only.
A model reply that cannot be parsed is logged as an error and scored as a miss. Errors are counted in the results.

## Targets and hit rules
Each answer has a `field` string and a `tool` string.

| Target | Taken from the answer | A ranked entry hits when |
|---|---|---|
| Source field | every two-letter field code in `field` | it equals one of those codes |
| Mathematics area | every two-digit number in `field` (MSC class); problems without one are left out | it equals one of those classes |
| Tool | the content words of `tool`, stemmed as in `connect_all.words` | it contains at least half of those words |

The tool rule is crude. It can miss a correct tool named differently and can pass a wrong one that shares words. It is a secondary measure.

## Metrics
For each system and target: top-1 and top-5 hit rates as k/n with Wilson 95% intervals, and mean reciprocal rank over the top 10.

## Comparisons
On top-5 hits, by exact McNemar test (two-sided), for each target where both systems return entries:
1. `connect_full` against `local_model`.
2. `connect_full` against `connect_cards_only`.
3. `connect_full` against `pyramid_embedding` (field target only).

With n = 50 a Wilson interval spans roughly ±13 points, so only large differences can be detected. No threshold for success is set:
this run does not test a hypothesis.

## Reporting
- Every table is reported, including any in which the engine loses to a baseline.
- Outputs of every system are logged in `bench/runs/` so that `python3 -m bench.score` rebuilds the results offline.
- Results never print an answer. They report hits by problem id only.
- Cost: USD 0. The local model runs on the owner's machine.

## Known weaknesses, stated in advance
1. Contamination, as above. The run measures recall of known cases more than generation.
2. The fixed prior may score well on the field target if most answers name mathematics. That would show the field target is uninformative here.
3. The mathematics pyramid has almost no numbered sections, so the pyramid baselines hold little mathematics text.
4. `connect_all` gets no signature, because framing a signature needs a model. Its signature scoring is not exercised.
5. Scoring weights in `connect_all` were tried on six problems written by the author before this run. None was a benchmark problem.
6. One author wrote the system, the harness and the hit rules.

---

# Addendum 1: the model with the engine against the model without

Committed 1 December 2026, after the first development run was scored and before either new condition was run.

## Why
The first run compared the engine alone with a local model alone. The engine is meant to be called by a model.
The question here is whether the same model does better when given the engine's output.

## Conditions
All use `qwen3.6:27b` on local Ollama, temperature 0, seed 1, and the same instructions and reply format as `local_model`.

| Name | Extra context in the prompt |
|---|---|
| `local_model` | None. Already run; its logged output is reused unchanged. |
| `model_with_connect` | The `connect_all` output for the same problem |
| `model_with_placebo` | The `connect_all` output for a *different* problem: the next one in file order, wrapping at the end |

The placebo has the same form and length as the real context but is unrelated to the problem.
It separates the effect of the engine's content from the effect of having extra text in the prompt.

## Context given to the model
Built by `bench.harness.connect_context` from `connect_all` with the registered settings:
- the top 8 cards: field code, card name and up to three tool names each;
- the top 6 cores: name, one-sentence structure, and the mathematics node for object cores.

The prompt says the leads come from a tool, may be wrong or irrelevant, and should be used only if they help.
The system under test remains frozen at `a770838`.

## Comparisons
Exact McNemar tests on top-5 hits, for each of the three targets:
1. `model_with_connect` against `local_model`.
2. `model_with_connect` against `model_with_placebo`.

## Expectations, stated in advance
- **Little room to improve.** The unaided model already scores 26/29 on the mathematics area and 41/50 on the source field. Any gain there must be small.
  The tool target (31/50) has the most room.
- **The context may hurt.** The first run showed the engine's lists often lack the right entry. Wrong leads can pull a model away from an answer it knew.
- The result is reported whichever way it falls, including no difference.

## Limits carried over
The set is contaminated and rewards recall. One author. The tool rule is crude. n = 50.
The scorer gains two system names and two comparisons for this addendum; its rules are unchanged.
