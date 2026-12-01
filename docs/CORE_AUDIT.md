# Core audit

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
