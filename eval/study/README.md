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
| Words, with asked-as phrases (default) | 73/204 (36%, 30% to 43%) | 115/204 (56%, 50% to 63%) |
| `--ask`, model picks from the full list of 102 (40-question sample; superseded) | 16/40 (40%, 26% to 55%) | 23/40 (57%, 42% to 71%) |
| `--ask`, model picks from a word shortlist of 15 (current) | 140/204 (69%, 62% to 75%) | 164/204 (80%, 74% to 85%) |

Intervals are Wilson 95%. The `--ask` model was `qwen2.5:14b-instruct`. The full-list run took about 30 seconds a question; the shortlist run about 5.

## What changed
- `rosetta/asked_as.json`: eight phrases per core that people use when they need it, written by `qwen2.5:14b-instruct`. The word ranking indexes them. They are never shown as claims.
- `--ask` now works in two stages. Words cut the list to 15; the model reads fuller entries for those and picks.

## Limits
- **Synthetic questions.** Each was written to fit exactly one core, by a model. Real questions are vaguer and may fit several cores or none. Expect lower figures in use.
- **Not held out from design.** The shortlist size and the two-stage design were chosen after seeing the first results on these same questions. No other setting was tried on them.
- **Ceiling.** The shortlist holds the right core for 168 of 204 questions (82%), so `--ask` cannot exceed that. Matching by meaning would raise it; no embedding model is installed.
- **One model each.** Other local models were not tried.
- **Finding the right core is not the same as the core being right.** See `docs/CORE_AUDIT.md`.
