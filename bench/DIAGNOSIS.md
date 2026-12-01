# Why the engine's leads did not help: error analysis of the development run

1 December 2026. Code: `bench/diagnose.py`. Per-problem data: `bench/diagnosis_rows.json`. Judgements by meaning: `bench/semantic_judgement.json`.

**Reproduction.** The figures here were produced on the 58-core system the runs used (commit `a770838`). `bench/diagnose.py` rebuilds contexts from the current tree.
On a tree with more cores it prints different counts, and it now refuses to overwrite `bench/diagnosis_rows.json` (independent audit, finding F02).
In the engine runs the word rule did pass wrong answers: "Replicator dynamics" for dynamic programming and "Criticism of a dated record" for radiocarbon dating.

**This analysis read the answer key in full.** The owner approved that. The 50-problem set is now fully seen by the harness author and can never serve as evidence. Any change made after this is fitted to it.

## Governing thought

The engine did not help because of four separate faults, in this order of importance:
the benchmark was saturated, the scoring rule was wrong, retrieval finds the problem's own field, and the model copies leads word for word.

## 1. The benchmark was saturated: the model already knew the answers

Judged by meaning, the unaided local model named the right method in its top five for **43 of 50** problems.
The word-overlap rule had reported 31 of 50.

| Condition | Word-overlap rule | Judged by meaning |
|---|---|---|
| Unaided | 31/50 | 43/50 |
| With Connect's leads | 28/50 | 40/50 |
| With placebo leads | 29/50 | 39/50 |

With seven problems left to gain, no tool could have shown a benefit here.
Four of those seven are cases whose source is practical or Indigenous knowledge (commons governance, cultural burning, a traditional medical text, wayfinding).
The engine holds nothing on those, by design, and the model did not name them either.

## 2. The scoring rule was wrong in one direction

The rule required half the answer's words to appear in a tool name. In the three local-model runs it never passed a wrong answer, but it failed a right one in 10 to 12 problems per condition.

Examples it marked wrong: "Fast Fourier Transform" against the key's "FFT"; "SU(3) symmetry" against "SU(3) eightfold way";
"Bayesian phylogenetic analysis" against "Bayesian relaxed-clock trees"; "Hodgkin-Huxley model" against "Hodgkin-Huxley equivalent circuit".

The rule also overstated what the knowledge base held. It counted a core as matching "Deferred acceptance" because a binding was named "Acceptance testing".
The coverage figures in section 3 use that rule and should be read as rough.

## 3. Retrieval finds the problem's own field, not the distant one

Traced through the chain, by the word-overlap rule:

| Step | Count |
|---|---|
| A tool matching the answer exists on some card | 30/50 |
| A core or binding matches the answer | 13/50 |
| Of the 30: the matching card was retrieved at any rank | 21/30 |
| Of the 30: it was in the top 8 | 12/30 |
| A matching lead reached the model's context | 14/50 |
| A card of the right mathematics class was in the top 8 | 5/29 |

Problems are stated in the words of their own field: kidney donors, hadrons, a call option, an action potential.
Cards and cores are written in abstract words. Word matching therefore returns cards from the field the problem came from.
For the action-potential problem the top cards were all neurobiology. The answer came from electrical engineering.

This is the opposite of the intended move. The design bridges fields through an abstract problem signature.
Connect was run without a signature, because producing one needs a model. So the bridging step was never exercised.

**Where retrieval worked, it was redundant.** A matching lead reached the model in 14 problems. The model already hit 13 of those unaided.
Among the 19 problems the model missed by the rule, a matching lead arrived in one.
The engine and the model succeed on the same famous cases.

## 4. The model copies leads word for word

| Condition | Problems where a core name was copied verbatim | Names copied |
|---|---|---|
| Unaided | 0 | 0 |
| With Connect's leads | 11 | 26 |
| With placebo leads | 10 | 25 |

The model copied lead names into its answer as often when the leads were for a different problem as when they were for the right one.
Each copied name displaced one of the model's own answers. That is how leads cost three correct answers:
asked about the redundancy of written English, the unaided model said "Shannon entropy"; with leads it said "Capacity of a noisy channel, Linear regression by least squares, Cumulative advantage".

The prompt asked for method names and the leads were a list of method names. The format invited copying.

## What this means

- **The null result is real for this set-up, and largely uninformative about the engine's purpose.** Nothing here tested a problem the model could not already answer.
- **The engine's own weak point is retrieval.** It matches surface words, so it stays in the problem's home field.
- **The harness had two faults of its own**: a scoring rule that under-counted, and a prompt that invited copying.

## What to change, in order

1. **Use problems the model cannot answer.** Results after its training cut-off, or problems written by someone outside. Without this no benefit can show.
2. **Score by meaning.** An independent judge, or answers keyed to shared identifiers. The word rule should be retired.
3. **Exercise the signature.** Let a model frame the problem's abstract shape, then match on that. This is the designed route across fields and it has not been tested.
4. **Present leads as questions, not as candidate answers.** For each structure, state its assumptions and ask whether they hold. Ask the model to answer first and consult second.
5. **Report coverage of practical and Indigenous knowledge honestly.** The engine has none, and four of the seven hard cases were of that kind.

## Limits of this analysis

- **One judge.** The judgements by meaning were made by the harness author, with the answer key open. Seven or eight are borderline.
  A stricter or more lenient reading moves each total by two or three.
- **Fitted to this set.** Every recommendation above comes from looking at these 50 problems.
- **The 58-core system.** The 30 cores added later were not used.

---

# Follow-up: the abstraction step, measured

1 December 2026. Code: `engine/v3/abstract.py`, `bench/abstract_dev.py`. Restatements logged in `bench/runs/abstractions.json`.

**A development measurement on a set that has been read in full. Not evidence.** Run on the 88-core system.

## What was tried
A local model (`qwen3.6:27b`, temperature 0, seed 1) restated each of the 50 problems with its subject removed and gave a signature.
Connect then searched on the restatement and signature instead of the original wording.

## Result

**The restatements were good. Retrieval did not measurably improve.**

| Measure | Original wording | Abstract restatement | Exact McNemar p |
|---|---|---|---|
| A card of the right mathematics class in the top 8 | 5/29 | 7/29 | 0.73 |
| A core of the right mathematics class in the top 6 | 15/29 | 14/29 | 1.00 |
| A lead matching the answer in the model's context (word rule) | 12/50 | 14/50 | 0.75 |
| Mean share of the top 8 cards from a source field | 0.19 | 0.23 | n/a |

- All 50 restatements parsed. The median restatement kept 25% of the original's content words. Five kept more than half and were flagged.
- Example. The option-pricing problem became: "Determine the unique valuation of a contingent claim on a stochastic process when the underlying probability measure is not uniquely specified by observable data."
- Each measure moved by two problems or fewer. None is distinguishable from no change.

## Reading

Removing the subject words was necessary but not sufficient. The search still matches on shared words, now between an abstract restatement and the cards.
The restatement says "contingent claim on a stochastic process"; the card that holds the answer says "heat equation". They share no words.

So the remaining fault is the matcher, not the wording of the query. Two things would address it:
1. **Match on meaning.** Embed the restatement and each card's "solves" lines, and rank by similarity. The repository already uses a local embedding model that costs nothing.
2. **Richer card signatures.** Cards average 1.6 signature facets, and 72 distinct values across 2,205 cards. That is too coarse to separate them.

The measures here are also crude: the word rule under-counts, as shown above, and a two-digit mathematics class is a blunt target.
A real effect of a few problems could be hidden. A large one could not.
