# Taxonomy v4: working prototype

1 December 2026. Branch `v4-mvp`. This page says what the prototype does, how to use it and what it cannot yet be trusted for.

## What it does

You ask a question or name a method. It returns a report that shows:

1. the shared structures that bear on the question, each with the conditions it needs and what those conditions guarantee;
2. each field that uses the structure, which conditions hold there, and where it breaks;
3. matching toolkit cards from all 25 fields, with the checks each tool needs.

## Use

```
python3 taxonomy.py study "is this scheduling problem too hard to solve exactly"
python3 taxonomy.py study "Kalman filter" --out report.md
python3 taxonomy.py study "does this scoring rule treat groups fairly" --ask
python3 taxonomy.py study --list
```

- Without `--ask` no language model is used. Structures are ranked by shared words and by closeness in meaning, from a small local embedding model. Add `--words-only` to skip the embedding.
- With `--ask` a local Ollama model picks the structures from a shortlist of 15 that this ranking makes. This is much the better mode. Set the model with `TAXONOMY_MODEL`. Nothing is sent off the machine.
- `--list` shows all 102 structures.

Follow-up commands:

```
python3 taxonomy.py rosetta translate RC-monte-carlo PH BU    # restate a structure in another field's terms
python3 taxonomy.py rosetta distance ...                      # how far apart two uses are, by shared conditions
python3 taxonomy.py rosetta holes --core RC-quorum-agreement  # fields with no recorded use
python3 taxonomy.py transfer RC-quorum-agreement AG           # a brief for carrying it into a new field
```

## For the study of algorithms

Twelve structures and two procedures were added for this (`rosetta/cores_algorithms.json`):
divide and conquer, greedy choice, gradient descent, Monte Carlo estimation, explore and exploit, hardness by reduction, contraction iteration,
generalisation bounds, conditioning and stability, quorum agreement, search by halving, local search with annealing,
comparison on held-out cases, and audit of a rule for unequal treatment of groups.

The quantitative method is in `flash_demo/`. It measures whether algorithms that share assumptions fail together. Read `flash_demo/SUMMARY.md`.

## What holds it up

| Part | Size | State |
|---|---|---|
| Shared structures (cores) | 102, with 514 uses across fields | Draft |
| Links from cards to cores | 754 | Rule-based, sampled |
| Toolkit cards | 8,295 (2,205 with tools) | Draft |
| Tests | 375 passing | |

## What it cannot yet be trusted for

- **The cores are drafts.** An independent audit checked 25 against textbooks and found 15 missing a condition (`docs/audit/ANTIGRAVITY_AUDIT.md`).
  The ones it named are corrected. About 63 older cores have had no textbook check. The 14 algorithm cores are new and unchecked by anyone else.
- **Ranking is measured on synthetic questions only.** On 204 model-written questions, the ranking without a language model puts the right structure first 46% of the time.
  With `--ask` it is 76% (86% in the first three). On ten real questions every method missed the same one, and none can say that nothing fits. Real questions are vaguer, so expect less. Details: `eval/study/README.md`. Prefer `--ask`.
- **No evidence yet that the tool beats a good local model working alone.** The development benchmark showed no gain (`bench/SUMMARY.md`).
- **Not reviewed by subject experts.** Treat every report as a list of leads to check.
