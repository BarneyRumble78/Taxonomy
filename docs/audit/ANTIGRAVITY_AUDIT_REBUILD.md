# Independent audit of the v4 rebuild: findings and what was done

Antigravity audited branch `v4-generative-rebuild` at commit `adbdcec` on 2 December 2026. The audit was read-only. This file records its findings on the cores and the explorer, and what was changed in answer. The audit's own text was supplied by the owner and is not copied here.

Nothing below has been checked against a textbook. The corrections were written from memory, as the cores were. Every core stays `draft` and every reference stays marked UNVERIFIED.

## What the audit reported as run

- `scripts/check.py`: all checks pass.
- Seven test files for the rebuild: 101 passed.
- `flash_demo/results/` and `bench/runs/` unchanged between `f8dbd72` and `adbdcec`.
- Figures in `eval/study/README.md` agree with the results files.

## Findings on the 13 mathematics cores, and the change made

| Core | Finding | Change |
|---|---|---|
| `RC-holonomy` | The guarantee said the change is zero where the curvature is zero. That fails for a loop round an excluded region (Aharonov–Bohm). | New condition a5: the loop bounds a surface on which the rule of transport is defined. The guarantee now states the curvature integral under a5 only, and names the failure without it. The Berry-phase use is marked `~` on a5. |
| `RC-group-representation` | The single-number form of Schur's lemma needs complex scalars. Decomposition for a compact group needs a continuous unitary action on a Hilbert space. | Condition a1 now states a complex Hilbert space and a continuous unitary action. The guarantee names the need for complex scalars. The chemistry and engineering uses, which work with real coordinates, are marked `~` on a1 with the reason. |
| `RC-topological-defects` | The order-parameter space must be connected. Labels are classes up to the action of the fundamental group, so they do not always combine by the group law. | Condition a2 now requires a connected space. The guarantee states labels up to that action, and limits the group-law rule to the case where the action is trivial. The nematic use records that charges q and −q are one defect in three dimensions. |
| `RC-linking-number` | Condition a1 allowed open strands with fixed ends. The linking number is an integer invariant for closed curves only. | Condition a1 now reads "Both strands are closed curves." |
| `RC-universal-construction` | The physics use (field theory as a functor) and the language use (categorial distributional semantics) are functors, not objects fixed by a universal property. | Both uses replaced. Physics: the tensor product of state spaces of a composite system. Language: meaning assignment as the one homomorphism from a freely built syntax algebra (Montague grammar). Both are new text and unaudited. |
| `RC-linking-number` | The chemistry use joined catenanes and molecular knots to a ribbon. Neither is a ribbon. | The use is narrowed to the linking of the two rings of a catenane. Twist and writhe are recorded as not defined, a3 is marked `n`, and molecular knots are stated to be outside the core. |

The audit also listed smaller points that were not changed: `RC-shock-formation` (smoothness of the flux, bounded data), `RC-spectral-decomposition` (separable space, generator fixed in time) and `RC-soliton` (decay of the initial data; "one direction" fits one equation better than others).

Replacing three uses changed seven generated edges in `correspondences/rosetta_edges.json`. Their identifiers come from the content of the use, so the old ones are gone and new ones exist. The old ones lived for one day on this unmerged branch.

## Finding on the web explorer, and the change made

The Translate page chose a source and target field only. Thirteen core-and-field pairs have two uses of the core in one field, and Translate failed on them. The page now lists one option per use and passes the chosen use to the engine. A core can also be translated between its two uses in one field.

The audit also noted that the engine served Holes and Transfer but the page had no tab for them. Both tabs now exist.

## Finding on `study`, and the change made

An unrelated question (a bread recipe) still got three cores. A question sharing no rare word with any core got none. `study` now shows a core only above one of two measured similarity floors, and the word gate is gone. On 30 held-out unrelated questions, 29 show no core. On the 204 synthetic questions the right core is in the first three 128 times, down from 133. Method, figures and limits: `eval/study/README.md`.

One of the audit's six live questions (spinning tops) still gets a wrong first core, which shares the word "top" and sits just above the floor.

## Findings left open

- 254 of 560 uses name a field and no cell.
- Seven catalogue pyramids use a key line that differs from the canonical one.
- Thirty relations cover 115 cores.
- Licence questions in `docs/THIRD_PARTY_LICENSES.md`.

## Audit of the algorithm cores (branch `v4-algorithms-audit`)

Antigravity audited the branch at `7d48914`. The owner approved the two loosened tests and the decision to record no core for the Fortran compiler and no relation for entropic transport or random features. Seven fixes were asked for and made, again from memory:

| Where | Change |
|---|---|
| `RC-optimal-transport`, guarantee | The p-th root of the least cost is the Wasserstein metric, for p at least one and finite p-th moments. |
| `RC-operator-splitting`, a2 | Both parts proper; the relative interiors of their domains meet. |
| `RC-lattice-reduction`, guarantee | The factor is stated for a general reduction parameter, with 2^((n−1)/2) as the case δ = 3/4. |
| `RC-krylov-subspace`, guarantee | The bound is on the error after k steps against the initial error, with the factor of two. |
| `RC-self-consistent-field`, a3 | The map sends a non-empty compact convex set into itself. |
| `RC-variational-approximation`, a3 | Each member's support lies within the target's, so the divergence is finite. |
| Reference map, Quicksort | `related`, not `instance`: its splits are not a fixed fraction. |
