# Core audit

> **Read this first.** An independent audit on 1 December 2026 (`docs/audit/ANTIGRAVITY_AUDIT.md`) checked 25 cores against graduate textbooks.
> It found 15 of 25 core claims missing a needed hypothesis (60%, Wilson 95% 41% to 77%), and 5 of 131 bindings wrong.
> The 7% figure below came from the cores' own author checking against Wikipedia. It measures contradiction by an encyclopaedia page, not completeness of hypotheses. Do not quote it as the error rate.
> The 21 core claims and 9 bindings the independent audit named are corrected (commit on branch `v4-mvp`). Its textbook citations have not been checked by the author.
> The 63 cores outside its sample have had no textbook check and should be assumed to have a similar rate.
> The 30 cores in `cores_object_3.json` and `cores_object_4.json` were written after their author had seen 14 rows of `bench/cross_connections.json`.

## Audit 1: random sample of 20 cores

Date: 1 December 2026. Auditor: claude-fable-5-2, the same model that drafted the cores. **This is not an independent review.**

**Sample.** 20 of the 58 cores drawn at random with seed `20261201`, and two bindings drawn at random from each. The sample holds 15 object cores, 2 method cores and 3 warrant cores.

**Method.** For each core, the structure, assumptions and guarantee were compared with the English Wikipedia page for the result. For each binding, the page for the field's tool was read.
Pages were fetched as plain text on 1 December 2026 and searched for the passages bearing on the claim. Wikipedia can be cited but is not a textbook. A specialist check would be stronger.

**Rule.** The same rule as `docs/CARD_AUDIT.md`. *Miss*: a stated element is wrong, or a needed condition is absent. *Not confirmed*: the page neither supports nor contradicts a stated element. *Confirmed*: the passages read support the claim.

**What 'confirmed' covers.** For a binding, it means the tool exists in the field and the passages read support the mapping or a stated break. Not every role and every assumption code was checked one by one.

### Result

| | Core claims (20) | Bindings (40) | All (60) |
|---|---:|---:|---:|
| Confirmed | 16 | 32 | 48 |
| Miss | 2 (10%, Wilson 95% 3% to 30%) | 2 (5%, 1% to 17%) | 4 (7%, 3% to 16%) |
| Not confirmed | 2 | 6 | 8 |

Read plainly: about one item in fifteen was wrong as drafted, and a further one in eight could not be settled from the page read. The intervals are wide because the sample is small.

### Misses

| Item | What was wrong | Page |
|---|---|---|
| `RC-harmonic-oscillator` (core claim) | The guarantee ignored damping: a damped oscillation decays, and a resonance peak exists only when damping is light. | Harmonic oscillator |
| `RW-stipulation-by-convention` (core claim) | The guarantee called a stipulation 'correct by definition'. The page says a stipulative definition cannot be correct or incorrect. | Stipulative definition |
| `RC-cumulative-advantage` / LN: Word-frequency distributions | Marked 'standard'. The page gives preferential attachment as one possible cause and says the reason is not well understood. | Zipf's law |
| `RC-elasticity` / EA: Climate sensitivity and feedback factors | A category error. Climate sensitivity is warming per unit forcing, with units. It is a sensitivity, not a ratio of proportional changes. | Climate sensitivity |

### Not confirmed

| Item | What the page did not settle | Page |
|---|---|---|
| `RC-maximum-entropy` (core claim) | Exponential form with one multiplier per constraint is supported. Uniqueness of the maximiser was not found on the page. | Principle of maximum entropy |
| `RM-interpretation-part-and-whole` (core claim) | The part-and-whole structure is supported. The guarantee is a methodological norm the page does not state. | Hermeneutic circle |
| `RC-convex-duality` / EN: Limit analysis of structures | Lower- and upper-bound theorems and perfect plasticity are supported. The page does not frame them as a dual pair. | Limit analysis |
| `RC-linear-gaussian-estimation` / EC: State-space models of economic fluctuations | The page read does not mention filtering or state-space estimation. | Dynamic stochastic general equilibrium |
| `RC-negative-feedback` / EV: Adaptive management of harvested populations | The page describes learning under uncertainty, not regulation towards a target. The tool was renamed 'Harvest control rules for fish stocks'. | Adaptive management |
| `RW-measurement-with-uncertainty` / EV: Environmental monitoring | The page read does not cover calibration, drift or representativeness. | Air pollution measurement |
| `RW-measurement-with-uncertainty` / MD: Clinical laboratory measurement | The page read does not cover assay traceability or biological variation. | Reference range |
| `RW-stipulation-by-convention` / LA: Statutory definitions | The page read does not discuss definition sections. | Statutory interpretation |

Four of the six unsettled bindings reflect the page chosen, not a doubt about the binding. They need a better source.

### What the misses have in common

- **Guarantees stated too broadly.** Two core guarantees claimed more than their assumptions support (damping; the status of a stipulation).
- **A category error.** One binding matched on a shared word (sensitivity) where the structure differs.
- **Maturity overstated.** One binding was marked standard where the field treats the explanation as unsettled.

### What was done afterwards

- `RC-harmonic-oscillator`: guarantee rewritten to separate the undamped and lightly damped cases.
- `RW-stipulation-by-convention`: guarantee rewritten. Usage that follows a stipulation is correct by convention; the stipulation itself is neither true nor false.
- `RC-cumulative-advantage` / LN: maturity lowered to specialist, and a break added saying the cause is contested.
- `RC-elasticity` / EA climate sensitivity: binding removed.
- `RC-negative-feedback` / EV: tool renamed to 'Harvest control rules for fish stocks'.

**The figures above describe the cores as drafted, before these corrections.** The other 38 cores were not checked, so a similar error rate should be expected in them until they are.

Every verdict, page and note is in `docs/audit/core_audit_1.json`.

## Audit 2: the remaining 38 cores

Date: 1 December 2026. Same auditor, source and rule as audit 1. **Not an independent review.**

**Scope.** Every core not in audit 1: 21 object cores, 12 method cores and 5 warrant cores. For each, the core claim and two bindings drawn at random (seed `20261202`). 114 items.

**Depth.** Shallower than audit 1 for bindings: one page and usually one passage per binding. A binding is confirmed when the tool exists in the field and the passage supports the mapping or a stated break.

### Result

| | Core claims (38) | Bindings (76) | All (114) |
|---|---:|---:|---:|
| Confirmed | 33 | 68 | 101 |
| Miss | 2 (5%, Wilson 95% 1% to 17%) | 0 (0%, 0% to 5%) | 2 (2%, 0% to 6%) |
| Not confirmed | 3 | 8 | 11 |

### Misses

| Item | What was wrong | Page |
|---|---|---|
| `RC-positive-matrix-growth` (core claim) | Convergence to a fixed mix needs a primitive matrix. The assumption stated irreducibility only; an irreducible but periodic matrix cycles. | Perron–Frobenius theorem |
| `RC-replicator-dynamics` (core claim) | The guarantee said stable rest points 'correspond to' evolutionarily stable states. An evolutionarily stable state is stable, but the converse can fail. | Replicator equation |

### Not confirmed

| Item | What the page did not settle | Page |
|---|---|---|
| `RC-compartment-model` (core claim) | Homogeneous compartments are supported. 'Sums of exponentials' was not found on the page. | Multi-compartment model |
| `RC-survival-hazard` (core claim) | Censoring is described. Unbiasedness under censoring unrelated to risk was not found in the passages read. | Survival analysis; Proportional hazards model |
| `RM-adversarial-review` (core claim) | Opposing parties before a neutral adjudicator is supported. The guarantee is a methodological norm the page does not state. | Adversarial system |
| `RC-dynamic-programming` / BU: Inventory and revenue management | The page mentions economics but not inventory or revenue management. | Dynamic programming |
| `RC-least-squares-regression` / AG: Yield response functions | Diminishing returns to inputs are described. Fitting yield response by regression was not found. | Diminishing returns |
| `RC-lyapunov-stability` / BI: Stability of interacting-species models | The page mentions Lyapunov exponents, not a Lyapunov function. | Competitive Lotka–Volterra equations |
| `RC-percolation-threshold` / EV: Habitat connectivity thresholds | No mention of percolation or a connectivity threshold. | Habitat fragmentation |
| `RC-principal-components` / EC: Factor models of asset returns and indicators | Multi-factor models are described. Principal components were not mentioned. | Arbitrage pricing theory |
| `RM-case-comparison` / ST: Comparison of historical cases | The page is too short to settle the use of case comparison. | Strategic studies |
| `RM-probability-sampling` / MD: Prevalence and health surveys | Survey studies are mentioned without the sampling design. | Prevalence |
| `RW-criticism-of-a-dated-record` / LN: Dating and localising texts by language | Establishing authenticity and original form is described. Dating by language was not found. | Philology |

### What was done afterwards

- `RC-positive-matrix-growth`: the assumption now requires a primitive matrix. The biology binding is marked as meeting it only approximately, with a break for populations that breed at one age.
- `RC-replicator-dynamics`: guarantee rewritten. Every evolutionarily stable state is a stable rest point; the converse can fail.

**The figures describe the cores as drafted, before these corrections.**

## Both audits together

Every core claim has now been checked once: 58 claims. 116 of the 315 bindings have been checked.

| | Core claims (58) | Bindings checked (116) |
|---|---:|---:|
| Confirmed | 49 | 100 |
| Miss | 4 (7%, Wilson 95% 3% to 16%) | 2 (2%, 0% to 6%) |
| Not confirmed | 5 | 14 |

**What this does and does not establish.**
- All six misses found are corrected.
- 19 items remain unsettled and need a better source than the page read.
- 199 bindings have not been checked at all.
- The drafter was the auditor, and the source was an encyclopaedia. A specialist reading against textbooks would find more.
- The binding miss rate fell from 5% in audit 1 to 0% in audit 2. Audit 2 read less per binding, so part of that fall may reflect the shallower check.

## Audit 3: the 30 object cores added on 1 December

Date: 1 December 2026. Same auditor, source and rule as audits 1 and 2. **Not an independent review.**

**Scope.** All 30 cores in `rosetta/cores_object_3.json` and `rosetta/cores_object_4.json`: each core claim and two bindings drawn at random (seed `20261205`). 90 items.

**Depth.** One page and usually one passage per item, as in audit 2. After the page check found no misses, each core claim was re-read against its page for the error type the earlier audits found most often: a guarantee wider than its assumptions. That re-reading found the two misses below.

### Result

| | Core claims (30) | Bindings (60) | All (90) |
|---|---:|---:|---:|
| Confirmed | 26 | 51 | 77 |
| Miss | 2 (7%, Wilson 95% 2% to 21%) | 0 (0%, 0% to 6%) | 2 (2%, 1% to 8%) |
| Not confirmed | 2 | 9 | 11 |

### Misses

| Item | What was wrong | Page |
|---|---|---|
| `RC-dimensional-analysis` (core claim) | The count is n minus the number of independent dimensions, the rank of the dimension matrix. The guarantee said 'k base dimensions' without 'independent'. | Buckingham pi theorem |
| `RC-discrete-choice` (core claim) | The logit form needs the unobserved parts to follow the extreme-value distribution. The assumption said only that they share a distribution; with normal errors the result is probit and the fixed-ratio property fails. | Discrete choice |

### Not confirmed

| Item | What the page did not settle | Page |
|---|---|---|
| `RC-error-detecting-codes` (core claim) | The passages read define minimum distance but did not reach the detect d − 1, correct half of d − 1 rule. | Block code; Hamming distance |
| `RC-linear-allocation` (core claim) | Polynomial-time solvability is supported. An optimum at a corner of the feasible region was not found in the passages read. | Linear programming |
| `RC-counting-under-symmetry` / AR: Enumeration of chords, scales and rhythms | Set classes under transposition and inversion are described. Counting them by this lemma is not. | Set theory (music) |
| `RC-discrete-choice` / PO: Models of vote choice | No mention of vote choice. | Discrete choice |
| `RC-error-detecting-codes` / BI: Redundancy of the genetic code and proofreading | The passage read does not discuss error tolerance. The binding is marked speculative. | Genetic code |
| `RC-extreme-value` / EV: Extremes of pollution and heat | Earth sciences are listed; pollution and heat extremes are not. | Extreme value theory |
| `RC-hidden-markov` / MS: State models of brain activity and behaviour | No mention of brain or behavioural state models. | Hidden Markov model |
| `RC-latent-trait` / PO: Ideal-point estimation from roll-call votes | Roll-call scaling is described as multidimensional scaling, not as a latent-trait response model. | NOMINATE (scaling method) |
| `RC-linear-allocation` / MD: Radiotherapy treatment planning | Inverse planning by optimisation is described; linear programming is not named. | Radiation treatment planning |
| `RC-normal-error-law` / PH: Gaussian error analysis of measurements | No mention of the normal distribution in the passages read. | Observational error |
| `RC-repeated-cooperation` / ST: Tacit bargaining and arms control | The passage read does not reach arms control or tacit restraint. | The Evolution of Cooperation |

### What was done afterwards

- `RC-discrete-choice`: the assumption now requires extreme-value (Gumbel) errors.
- `RC-dimensional-analysis`: the guarantee now says independent base dimensions.

**The figures describe the cores as drafted, before these corrections.**

## All three audits together

Every one of the 88 core claims has now been checked once. 176 of the 455 bindings have been checked.

| | Core claims (88) | Bindings checked (176) |
|---|---:|---:|
| Confirmed | 75 | 151 |
| Miss | 6 (7%, Wilson 95% 3% to 14%) | 2 (1%, 0% to 4%) |
| Not confirmed | 7 | 23 |

- All eight misses found are corrected.
- `RC-negative-feedback` / EV in audit 1 was scored "not confirmed" though its tool was renamed. Scored as a miss, audit 1 has 3 of 40 binding misses.
- The core-claim miss rate has been steady at about 7% across the three audits. Each miss was a guarantee stated more broadly than its assumptions allow, or a needed assumption left out.
- The binding miss rate is probably understated. Audits 2 and 3 read one passage per binding and found none wrong; audit 1 read more and found 5%.
- 279 bindings have not been checked. 30 items remain unsettled.
- The drafter was the auditor throughout, and the source was an encyclopaedia.

## Audit 4: stricter re-read of the cores outside the independent sample

Date: 1 December 2026. Reader: claude-fable-5-2, the cores' author. **This is not an independent review.** No source was opened; the check was made from the reader's knowledge of the standard results.

**Scope.** The 49 object cores that the independent audit did not sample, and the 14 algorithm cores. All 63 were read, not a sample.

**Rule.** The independent audit's rule: does the guarantee need a condition that the core does not state, or is it stated too broadly?

**Result.**

| | Older object cores (49) | Algorithm cores (14) |
|---|---:|---:|
| No fault found | 30 | 12 |
| Changed | 19 | 2 |

Of the 19, eleven had a guarantee that is false in some case the stated conditions allow:
`RC-markov-stationary` (finite state set), `RC-convex-duality` (finite value; price reading needs a unique dual), `RC-maximum-entropy` (a maximiser may not exist),
`RC-queueing` (Poisson arrivals, one server, finite service variance), `RC-percolation-threshold` (trivial in one dimension), `RC-survival-hazard` (consistent, not unbiased),
`RC-dynamic-programming` (finite horizon or discounting), `RC-wave-propagation` (no dispersion), `RC-nash-equilibrium` (finitely many players),
`RC-latent-trait` (item-free comparison holds for the Rasch form only), `RC-error-correction-learning` (shrinking steps; a stationary point, not a minimum).

Eight were tightened: `RC-linear-gaussian-estimation`, `RC-replicator-dynamics`, `RC-network-laplacian`, `RC-bayes-update`, `RC-logistic-growth`,
`RC-principal-components`, `RC-mass-action`, `RC-synchronisation`. The two algorithm cores changed were `RC-greedy-exchange` and `RC-gradient-descent`.

**What this does and does not show.**
- The rate found here, 19 of 49 (39%), is below the independent audit's 13 of 17 (76%) for object cores. The author is likely to have missed faults a second reader would find.
- Bindings were not re-read. Where a condition was tightened, a binding's `y` code may now be too generous.
- The 30 cores with no fault found are not confirmed. They remain `draft`.
- A check against named textbooks by a second reader is still owed for every core.
