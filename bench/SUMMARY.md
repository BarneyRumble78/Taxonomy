# Retrodiction benchmark, development run: what it shows

1 December 2026. Tables: `bench/RESULTS.md`. Method fixed in advance: `bench/PREREGISTRATION.md` (commit `f80e71f`).
System under test frozen at `a770838`. Cost: USD 0.

**This run is not evidence that the engine works.** The set is contaminated, as stated before the run.
What follows is a reading of a development run.

## Headline

**The engine did not beat a local model given no Taxonomy context. On two of three targets it did clearly worse.**

| Target | Engine (`connect_full`), top-5 | Local model, top-5 | Paired test |
|---|---|---|---|
| Source field | 42/50 (84%) | 41/50 (82%) | No difference (p = 1.0) |
| Mathematics area | 15/29 (52%) | 26/29 (90%) | Model better (p = 0.003) |
| Tool, by word overlap | 8/50 (16%) | 31/50 (62%) | Model better (p < 0.001) |

## Findings

1. **The field target tells us nothing here.** A fixed list that ignores the problem scores 42/50, the same as the engine.
   Most answers name mathematics, so any system that puts mathematics first does well. This was predicted in the pre-registration.
2. **On the mathematics area, the local model wins by a wide margin.** It finds the right two-digit class in its top five for 26 of 29 problems; the engine for 15.
   The model has read about these famous cases. The engine has 58 cores and name-matching rules.
3. **On the tool, the engine is weak.** Part of this is the scoring rule: a core named "Waiting lines" shares no words with an answer that says "queueing".
   Part is real: the right tool was often not in the list at all.
4. **The cores help the engine on the mathematics area only.** Adding cores raised that target from 7 to 15 of 29 (p = 0.021).
   The rise on the field target, from 32 to 42, is an artefact and is withdrawn. The harness returned "MA" for every object core, and 30 of 50 answers include MA.
   All ten gains were problems whose answer includes MA (independent audit, finding F03).
   On the tool target they did not help (8 against 11; p = 0.25), because core names push tool names down the list.
5. **Retrieval over the pyramids is poor at this task**: 16/50 and 13/50 on the field target. The pyramids hold little mathematics text in the indexed sections.
6. **Where the engine missed the mathematics area**, it had returned classes every time; in 13 of 29 the right one was simply not among them. The failure is in ranking and coverage, not in returning nothing.

## What this means

- **The benchmark, as built, rewards recall.** A model that has read the literature will score well with no help. To measure what the engine adds, the test must use cases the model cannot recall.
- **The comparison that matters was not run.** The handover's question is whether the model does better *with* Taxonomy context than without. This run compared the engine alone against the model alone. That is a harder and less relevant test for a tool designed to be called by a model.
- **Fifty-eight cores are too few** to cover fifty diverse historical cases. Coverage, not correctness, looks like the first limit.
- **The matching is shallow.** Connect matches words. It was given no signature, and it has no understanding of the problem.

## What the run does not show

- It does not show the engine is useless. It shows the engine alone recalls famous cases worse than a model that has memorised them.
- It does not show the cores are wrong. The audits address that separately.
- It says nothing about new problems, which is what the engine is for.

## Suggested next tests

1. **Model with engine against model without.** Give the local model the Connect output as context and compare with the same model unaided. This is baseline (a) against the full system as the handover intended.
2. **A held-out set the model cannot recall.** Either cross-field results published after the model's training cut-off, or problems written by someone who has seen neither cards nor cores.
3. **A fairer tool rule.** Score tools by a judge who reads meanings, or by links to a shared identifier, not by shared words.
4. **A target other than the source field**, since a fixed list saturates it.

## Deviations from the pre-registration
- The local model ran at temperature 0 with seed 1, as registered. The harness calls Ollama directly to set those options.
- The breakdown in finding 6 was added after the results were seen. It uses output shapes and hit ranks only, with no answer read.
- No system, rule, weight or threshold was changed after the pre-registration.
- **Found by the independent audit (F05):** the prompt asked the local model for at most five items of each kind. The pre-registration says up to 10.
  Top-1 and top-5 figures are unaffected. Reciprocal-rank figures are biased against the three local-model conditions.
- **Found by the independent audit (F03):** the two tool hits scored for the cores-only run are word-overlap accidents. Its true count is 0 of 50.

---

# Addendum 1: the model with the engine against the model without

1 December 2026. Registered in `bench/PREREGISTRATION.md` (commit `f8fb93d`) before either new condition was run.

## Headline

**Giving the local model the engine's output made no detectable difference. The real leads did no better than leads for a different problem.**

Top-5 hits:

| Target | Unaided | With Connect | With placebo |
|---|---|---|---|
| Source field | 41/50 | 44/50 | 44/50 |
| Mathematics area | 26/29 | 24/29 | 25/29 |
| Tool, by word overlap | 31/50 | 28/50 | 29/50 |

| Comparison | Target | Connect only | Other only | Exact McNemar p |
|---|---|---|---|---|
| With Connect against unaided | field | 5 | 2 | 0.45 |
| | mathematics area | 1 | 3 | 0.63 |
| | tool | 2 | 5 | 0.45 |
| With Connect against placebo | field | 2 | 2 | 1.00 |
| | mathematics area | 1 | 2 | 1.00 |
| | tool | 2 | 3 | 1.00 |

No reply from the model failed to parse in either condition.

## Reading

1. **The engine's content added nothing measurable.** On every target, real leads and placebo leads gave the same result within one or two problems.
2. **The small gain on the source field came from having extra text, not from the engine.** The placebo produced the same gain.
3. **The leads did not clearly hurt either.** The falls on the mathematics area and the tool are within noise.
4. **Both stated expectations held.** There was little room to improve, and the context did not help.

## What this does and does not show

- On famous historical cases that the model already knows, the engine as it stood (58 cores, word matching, no signature) does not help a 27-billion-parameter local model.
- With n = 50 and a ceiling near 90% on one target, a small real effect in either direction could not have been detected.
- It does not test the case the engine is for: a problem whose answer the model has not memorised.
- It was run on the frozen 58-core system. The 30 cores added since were not used, and rerunning on them would not be a fair test because their author had seen some answers.

## Deviations
No system, rule, weight or threshold was changed. The five-item prompt deviation listed above applies here too.
