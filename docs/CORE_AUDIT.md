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
