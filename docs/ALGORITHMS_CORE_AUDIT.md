# Audit of the 14 algorithm cores

Done on 2 December 2026 on branch `v4-algorithms-audit`, by the model that wrote the cores. It is a second reading, not an independent audit.

Each condition was read against the hypotheses its guarantee needs. Nothing was checked against an open textbook. The references added are from memory and are marked UNVERIFIED in the cores file. Every core stays `draft`.

## Summary

- 22 edits to conditions, guarantees and uses, listed below.
- 57 uses pinned to a pyramid cell. Before this, every use named a field only.
- Two uses removed as forced analogies and two added (all in `RC-quorum-agreement`). The added uses are assembly quorum rules (PO) and payment approval by m of n signers (BU). Both are new text.
- References added to all 14 cores, each marked UNVERIFIED.

## What each fix answers

| Core | Hypothesis that was missing or loose |
|---|---|
| `RC-divide-and-conquer` | Equal parts and a bounded base case; combining work limited to the forms the master theorem covers without its regularity condition; the balanced case gains a logarithm only for a non-negative log power. |
| `RC-greedy-exchange` | The empty collection must be allowed. The converse holds for hereditary families. |
| `RC-gradient-descent` | Differentiable on the whole space (no constraint set); a fixed step. |
| `RC-monte-carlo` | The rate is free of dimension; the standard deviation is not. Theorems named. |
| `RC-explore-exploit` | The lower bound is for rules that do well on every instance, and the constant depends on the gaps. |
| `RC-contraction-iteration` | The space must be non-empty. |
| `RC-generalisation-bound` | Bounded error; the class fixed before the sample is seen; the logarithmic factor. |
| `RC-conditioning-and-stability` | A relative error needs a non-zero answer. |
| `RC-quorum-agreement` | Quorum size stated. Independence of failures supports the bound on faults and is not a hypothesis. The impossibility result without a delay bound is named. |
| `RC-local-search-annealing` | Weak reversibility of the moves; the schedule condition is necessary and sufficient. |

No wording fault was found in `RC-hardness-by-reduction`, `RC-search-by-halving`, `RM-benchmark-on-held-out-cases` or `RM-disparity-audit`.

## Every edit

### `RC-divide-and-conquer`

- a2: "The whole splits into a fixed number of parts, each a fixed fraction of its size." → "The whole splits into a fixed number of parts, each the same fixed fraction of its size, down to a base case of bounded cost."
- a4: "The combining work is a polynomial in the size, with or without a power of its logarithm." → "The combining work is a power of the size, alone or times a non-negative power of its logarithm."
- guarantee: "Total work is fixed by comparing the combining work with the number of base cases (master theorem). Whichever grows faster dominates. When they grow alike, the total gains one logarithmic factor." → "Total work is fixed by comparing the combining work with the number of base cases (master theorem). Whichever grows faster by a power of the size dominates. When they grow alike, the total gains one logarithmic factor. Combining work of another form must also meet the regularity condition of the theorem. Parts of unequal fractions need the Akra–Bazzi form."
- CS "Merge sort and quicksort analysis": a2 y → ~. Quicksort's parts are not a fixed fraction; only merge sort meets a2.

### `RC-greedy-exchange`

- a1: "Every part of an allowed collection is allowed." → "The empty collection is allowed, and every part of an allowed collection is allowed."
- guarantee: "The greedy collection has the greatest total value among allowed collections. If the exchange property fails, some set of weights makes greedy choice fall short (Rado, Edmonds)." → "The greedy collection has the greatest total value among allowed collections (Rado; Edmonds). Conversely, given a1, if the exchange property fails then some non-negative weights make the greedy choice fall short."

### `RC-gradient-descent`

- a2: "Its gradient changes at a bounded rate (L-smooth)." → "It is differentiable on the whole space and its gradient changes at a bounded rate (L-smooth)."
- a3: "The step is no longer than the reciprocal of that bound." → "The step is fixed and no longer than the reciprocal of that bound."

### `RC-monte-carlo`

- guarantee: "The estimate is unbiased, and its standard error is the standard deviation divided by the square root of the number of draws, whatever the number of dimensions." → "The estimate is unbiased and converges to the true average (law of large numbers). Its standard error is the standard deviation divided by the square root of the number of draws; its distribution tends to normal (central limit theorem). The rate does not depend on the number of dimensions, though the standard deviation may."

### `RC-explore-exploit`

- guarantee: "A rule that favours options with high upper confidence limits loses an amount growing only with the logarithm of the rounds. No rule can do better in order (Lai and Robbins)." → "A rule that favours options with high upper confidence limits loses an amount growing with the logarithm of the rounds, with a constant set by the gaps between the options (Auer, Cesa-Bianchi and Fischer). No rule that does well on every such problem can do better in order on any of them (Lai and Robbins)."

### `RC-contraction-iteration`

- a1: "Every Cauchy sequence of states has a limit in the space (completeness)." → "The states form a non-empty metric space in which every Cauchy sequence has a limit (completeness)."

### `RC-generalisation-bound`

- a3: "The class of rules has finite capacity." → "The class of rules has finite capacity (VC dimension), and the error of a rule on a case is bounded."
- a4: "The rule is chosen using the sample only." → "The class of rules is fixed before the sample is seen."
- guarantee: "With high probability the gap between true and training error is at most of order the square root of capacity over sample size, for every rule in the class at once." → "With high probability the gap between true and training error is at most of order the square root of capacity over sample size, up to a logarithmic factor, for every rule in the class at once (Vapnik and Chervonenkis)."

### `RC-conditioning-and-stability`

- a1: "The answer depends smoothly on the data." → "The answer depends differentiably on the data and is not zero."

### `RC-quorum-agreement`

- a3: "Copies fail independently of one another." → "Copies fail independently enough for the bound f to hold. This supports a1; the theorem itself needs only a1."
- guarantee: "No two conflicting results are both accepted. A result is eventually accepted once messages arrive within a bounded time." → "With quorums of n − f copies, any two quorums share a sound copy, so no two conflicting results are both accepted. A result is eventually accepted once messages arrive within a bounded time (Dwork, Lynch and Stockmeyer). With no bound on delay, no deterministic rule guarantees a result if even one copy may stop (Fischer, Lynch and Paterson)."
- removed the MD use "Double reading of screening images": a forced analogy. Two readers who may share an error are not replicas with a bound on faults.
- removed the LA use "Decision by a multi-member bench or jury": a forced analogy. A bench or jury deliberates together; the fitting structure is a jury theorem, not quorum overlap.
- added the PO use "Quorum and majority rules of assemblies" (PO.O.A2.4), where majorities overlap in the literal sense. New text, unaudited.

### `RC-local-search-annealing`

- a1: "Any candidate can be reached from any other by small changes." → "Any candidate can be reached from any other by small changes, and a path that can be climbed one way can be climbed back at the same height."
- guarantee: "The search reaches a best solution with probability tending to one (Hajek). The schedule required is too slow to use, so practical schedules carry no guarantee." → "The search reaches a best solution with probability tending to one if, and only if, a3 and a4 hold (Hajek). The schedule required is too slow to use, so practical schedules carry no guarantee."

## Cells assigned

The pyramids have few cells for algorithms outside computer science. Where no cell names the use, the nearest second-level cell was taken. These are judgements and should be reviewed.

| Core | Field | Cell | Use |
|---|---|---|---|
| `RC-divide-and-conquer` | CS | `CS.O.A2.1` | Merge sort and quicksort analysis |
| `RC-divide-and-conquer` | MA | `MA.O.A2.5` | Fast multiplication of integers and matrices |
| `RC-divide-and-conquer` | EN | `EN.O.A4.1` | Fast Fourier transform |
| `RC-divide-and-conquer` | BU | `BU.O.A3.1` | Work breakdown structure |
| `RC-greedy-exchange` | CS | `CS.O.A2.1` | Minimum spanning tree algorithms |
| `RC-greedy-exchange` | EN | `EN.O.A2.1` | Least-cost layout of cable and pipe networks |
| `RC-greedy-exchange` | BU | `BU.O.A2.1` | Ranking projects by return and funding down the list |
| `RC-greedy-exchange` | BI | `BI.O.A4.2` | Stepwise selection of variables or features |
| `RC-gradient-descent` | CS | `CS.O.A4.2` | Training of neural networks |
| `RC-gradient-descent` | EN | `EN.O.A4.1` | Least-mean-squares adaptive filter |
| `RC-gradient-descent` | CH | `CH.O.A2.2` | Geometry optimisation of molecules |
| `RC-gradient-descent` | EC | `EC.O.A2.1` | Price adjustment by excess demand (tâtonnement) |
| `RC-monte-carlo` | PH | `PH.O.A4.2` | Monte Carlo simulation of particle transport and lattice models |
| `RC-monte-carlo` | BU | `BU.O.A2.4` | Simulation of portfolio loss and option value |
| `RC-monte-carlo` | EN | `EN.O.A1.3` | Simulation of failure probability |
| `RC-monte-carlo` | CS | `CS.O.A2.1.3` | Path tracing in rendering |
| `RC-monte-carlo` | EV | `EV.O.A5.3.3` | Uncertainty propagation in environmental models |
| `RC-explore-exploit` | MD | `MD.O.A4.5` | Response-adaptive clinical trial |
| `RC-explore-exploit` | BU | `BU.O.A4.3` | Adaptive experiments in advertising and pricing |
| `RC-explore-exploit` | CS | `CS.O.A4.3` | Recommender systems and search in game trees |
| `RC-explore-exploit` | BI | `BI.O.A3.4` | Foraging among food patches |
| `RC-hardness-by-reduction` | CS | `CS.O.A2.3` | NP-completeness proofs |
| `RC-hardness-by-reduction` | BU | `BU.O.A3.1` | Scheduling, routing and timetabling |
| `RC-hardness-by-reduction` | BI | `BI.O.A4.4` | Tree search in phylogenetics and structure prediction |
| `RC-hardness-by-reduction` | EC | `EC.O.A3.1` | Winner determination in combinatorial auctions |
| `RC-contraction-iteration` | CS | `CS.O.A2.1` | Value iteration and PageRank power iteration |
| `RC-contraction-iteration` | EC | `EC.O.A1.4` | Solving dynamic models by iterating the Bellman equation |
| `RC-contraction-iteration` | EN | `EN.O.A4.1` | Iterative solution of linear systems |
| `RC-contraction-iteration` | CH | `CH.O.A2.1` | Self-consistent field calculation |
| `RC-generalisation-bound` | CS | `CS.O.A4.1` | Supervised machine learning |
| `RC-generalisation-bound` | MD | `MD.O.A3.3` | Validation of clinical prediction models |
| `RC-generalisation-bound` | BU | `BU.O.A2.3` | Credit scoring |
| `RC-generalisation-bound` | EC | `EC.O.A4.2` | Out-of-sample forecast evaluation |
| `RC-conditioning-and-stability` | EN | `EN.O.A1.3` | Solution of structural and circuit equations |
| `RC-conditioning-and-stability` | EA | `EA.O.A4.3` | Sensitivity of weather forecasts to initial conditions |
| `RC-conditioning-and-stability` | EC | `EC.O.A1.1` | Estimation with nearly collinear regressors |
| `RC-conditioning-and-stability` | CS | `CS.O.A2.4` | Floating-point error analysis |
| `RC-quorum-agreement` | CS | `CS.O.A3.2` | Replicated databases and consensus protocols |
| `RC-quorum-agreement` | EN | `EN.O.A4.2` | Voting among redundant flight-control channels |
| `RC-quorum-agreement` | PO | `PO.O.A2.4` | Quorum and majority rules of assemblies |
| `RC-quorum-agreement` | BU | `BU.O.A1.4` | Approval of payments by m of n authorised signers |
| `RC-search-by-halving` | CS | `CS.O.A2.1` | Binary search and the lower bound for sorting by comparison |
| `RC-search-by-halving` | BI | `BI.O.A4.4` | Dichotomous identification keys |
| `RC-search-by-halving` | EN | `EN.O.A4.1` | Half-split fault finding |
| `RC-search-by-halving` | MD | `MD.O.A3.4` | Pooled testing of samples |
| `RC-local-search-annealing` | EN | `EN.O.A4.4` | Placement and routing in chip design |
| `RC-local-search-annealing` | PH | `PH.O.A4.4` | Annealing of spin glasses and crystals |
| `RC-local-search-annealing` | BI | `BI.O.A1.2` | Protein folding by energy minimisation |
| `RC-local-search-annealing` | BU | `BU.O.A3.2` | Vehicle routing and rostering heuristics |
| `RM-benchmark-on-held-out-cases` | CS | `CS.O.A4.5` | Machine-learning benchmarks |
| `RM-benchmark-on-held-out-cases` | MD | `MD.O.A3.2` | Diagnostic accuracy study |
| `RM-benchmark-on-held-out-cases` | EN | `EN.O.A5.3` | Round-robin and interlaboratory tests |
| `RM-benchmark-on-held-out-cases` | AG | `AG.O.A1.1` | Cultivar evaluation trials |
| `RM-benchmark-on-held-out-cases` | ED | `ED.O.A4.4` | Standardised examination of taught programmes |
| `RM-disparity-audit` | CS | `CS.O.A4.5` | Fairness evaluation of machine-learning models |
| `RM-disparity-audit` | LA | `LA.O.A4.3` | Indirect discrimination and disparate impact analysis |
| `RM-disparity-audit` | MD | `MD.O.A3.3` | Subgroup validation of clinical risk scores |
| `RM-disparity-audit` | BU | `BU.O.A2.3` | Fair-lending review of credit models |
| `RM-disparity-audit` | PO | `PO.O.A4.2` | Review of automated decisions in public administration |

## Not done

- No condition was checked against a book.
- The codes `y`, `~`, `n` on each use were read for sense. One was changed. They remain one model's judgement.
- `RC-conditioning-and-stability` keeps its weather use, which stretches a first-order bound to a chaotic system; it is marked as failing a2.
