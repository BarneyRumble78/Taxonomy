# How well does `study` find the right structure?

1 December 2026. Scripts: `make.py`, `measure.py`. Data: `questions.json`, `results_words.json`, `results_ask.json`.

## Test set
204 questions, two for each of the 102 cores. A local model (`gemma4:26b`) wrote them from each core's description.
It was told to describe a concrete situation and to avoid the core's name and technical terms.
A question counts as answered when its own core appears in the report.

## Results

| Method | Right core first | Right core in the first three |
|---|---|---|
| Words, core text only | 56/204 (27%, 22% to 34%) | 90/204 (44%, 37% to 51%) |
| Words, with asked-as phrases | 73/204 (36%, 30% to 43%) | 115/204 (56%, 50% to 63%) |
| Words and meaning, no language model (default) | 93/204 (46%, 39% to 52%) | 134/204 (66%, 59% to 72%) |
| `--ask`, model picks from the full list of 102 (40-question sample; superseded) | 16/40 (40%, 26% to 55%) | 23/40 (57%, 42% to 71%) |
| `--ask`, model picks from a word shortlist of 15 (superseded) | 140/204 (69%, 62% to 75%) | 164/204 (80%, 74% to 85%) |
| `--ask`, model picks from a words-and-meaning shortlist of 15 (current) | 155/204 (76%, 70% to 81%) | 175/204 (86%, 80% to 90%) |

Intervals are Wilson 95%. The `--ask` model was `qwen2.5:14b-instruct`.
The shortlist of 15 holds the right core for 168 of 204 questions by words, and 189 of 204 by words and meaning.

## After 13 more cores
The figures above were measured with 102 cores. Thirteen mathematics cores were then added, with no test questions of their own.
With 115 cores, words and meaning gave 94/204 first and 132/204 in the first three; the fused shortlist held the right core for 187.
The `--ask` run was not repeated with 115 cores. Stored result files are the 102-core runs.
Two real questions changed. Topological defects (Q3) now returns `RC-topological-defects` first; its key, fixed earlier, still says no core fits.
Phantom traffic jams (Q2) now shows `RC-shock-formation` second, behind queueing.

## What changed
- `rosetta/asked_as.json`: eight phrases per core that people use when they need it, written by `qwen2.5:14b-instruct`. They are never shown as claims.
- `rosetta/core_index.json`: one local embedding per core (`BAAI/bge-small-en-v1.5` through fastembed). It embeds the name, structure, roles, conditions, guarantee and asked-as phrases, and leaves out field bindings.
- The word list and the meaning list are joined by reciprocal rank fusion with the usual constant of 60. No weight was fitted.
- A question that shares no rare word with any core returns nothing from the cores. Meaning alone is not shown.
- `--ask` works in two stages. The fused ranking cuts the list to 15; the model reads fuller entries and picks.

## Ten real questions

`real_questions.json`, run by `measure_real.py`; results in `results_real_ask.json`.
One person wrote the questions and fixed the acceptable cores from the list of core names before running.
Nine questions have an acceptable core. Question 3 (defects in liquid crystals and tissues) has none in the catalogue.

| Method | Acceptable core first | In the first three |
|---|---|---|
| Words | 6 of 9 | 6 of 9 |
| Words and meaning | 6 of 9 | 8 of 9 |
| `--ask` on the fused shortlist | 6 of 9 | 8 of 9 |

Nine questions cannot support a rate. Read them case by case:
- **Antibiotic combinations (Q1).** Words missed. Meaning put selection dynamics first. The model moved it to third, behind the commons dilemma.
- **Phantom traffic jams (Q2).** Every method answered queueing and missed wave propagation and tipping. This is a failure of all three.
- **Topological defects (Q3).** No core fits. Every method still showed three cores and none said that nothing fits. The catalogue has no topology core.
- **Species from more sampling (Q5).** Words missed. Meaning had capture-recapture third; the model put it first.
- **Rumour spread (Q6).** Words had the branching threshold first. Meaning moved it down: percolation came second, and the model put branching second.
- Manuscripts, central bank timing, fireflies, court and historian, and record extremes were first under every method.

## Saying that nothing fits (2 December 2026)

An independent audit found two faults. An unrelated question still got three cores. A question that shared no rare word with any core got none, however close in meaning.

`study` now shows a core only if it is close enough to the question:

- similarity of 0.62 or more, with or without a shared word; or
- similarity of 0.55 or more, and at least one shared rare word.

Each floor is the highest similarity that 30 unrelated questions reached, rounded up. Those questions are the `calibration` half of `negative_controls.json`. Nothing else was fitted, and `questions.json` was not used to set either floor. `python3 eval/study/measure_floor.py` repeats the measurement and writes `results_floor.json`.

| Measured on | Result |
|---|---|
| 30 held-out unrelated questions | 29 show no core; 1 still shows three |
| 204 synthetic questions, right core first | 92 (was 93 without the floors) |
| 204 synthetic questions, right core in the first three | 128 (was 133) |
| 204 synthetic questions that now show no core | 7 |
| Ten real questions, the nine with an accepted core | first 6 of 9, first three 8 of 9 |

What this does not show:

- **A single floor does not work.** Unrelated questions reach a best similarity of 0.62. The right core's median similarity on the synthetic questions is 0.61. The two-part rule works only because unrelated questions rarely share a rare word with a core that is also close.
- **The unrelated questions are one writer's choice.** They are recipes, household tasks, trivia and travel. A question from a real field that the catalogue does not cover is a harder case and was not tested. Real question 3 is one: it still shows three cores.
- **`--ask` was not rerun.** The model is now asked only when some core passes the floors. Seven synthetic questions pass none. In the earlier run, at 102 cores, the model put the right core first on five of those seven and in the first three on six. So the `--ask` figures above would fall by at most that much.
- **The floors belong to this index.** They must be measured again when cores or asked-as phrases change. A test fails if the catalogue size and the measured file disagree.
- **Cards are not covered.** Toolkit cards still match on words alone, so an unrelated question can still list cards. The report says so.

### After 20 more cores (135 in all)

Measured again on 2 December 2026 after the algorithm cores were added. The floors came out the same, 0.62 and 0.55. On the 204 synthetic questions the right core is first 89 times and in the first three 125 times, with 7 showing no core. Without the floors the figures are 91 and 130. The questions cover only the first 102 cores, so the 33 newer cores can only take places from them. Held-out unrelated questions: 29 of 30 show no core, as before.

## Limits
- **Synthetic questions.** Each was written to fit exactly one core, by a model. Real questions are vaguer and may fit several cores or none. Expect lower figures in use.
- **Not held out from design.** The shortlist size and the two-stage design were chosen after seeing the first results on these same questions. The embedding model, the embedded text and the fusion rule were fixed before the hybrid run, and one setting was run.
- **Saying that nothing fits.** Added on 2 December 2026; see the next section. Before that, a question with any known word always got three cores.
- **Ceiling.** The fused shortlist holds the right core for 189 of 204 questions (93%), so `--ask` cannot exceed that.
- **Ten real questions are one person's set and one person's key.** They are not independent.
- **One model each.** Other local models were not tried.
- **Finding the right core is not the same as the core being right.** See `docs/CORE_AUDIT.md`.
