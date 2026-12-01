# The Mathematics Pyramid, reconciled (MA, v2)

Replaces both v1 versions: the four-layer MSC pyramid (K1–K4) and the five-object pyramid in the twelve volume. The object/method split of the twelve volume is kept as the primary partition, because every other pyramid uses it. The K-layers survive as the ORDER of Side A (dependency order) and as the grouping of Side C bridges. Every one of the 63 MSC2020 two-digit classes lands exactly once (checked by script).

## 1. SCQA
- Situation. Mathematics states what follows from stated assumptions. MSC2020 files it as 63 classes, 529 three-digit and 6,022 five-digit classes (6,006 in the March 2020 announcement).
- Complication. Two v1 pyramids disagree. One sorts by role in a dependency chain and calls probability applied; the other sorts by object and calls chance core. MSC numbering hides dependency, and its cross-cutting classes (00, 97, 58, 19, 37) are where MathSciNet and zbMATH disagree most (EMS Newsletter, June 2018: F1 0.83 top level, 0.72 second, 0.58 third over 78,063 articles).
- Question. What single partition places every theorem, practice and MSC class exactly once, and agrees with the other pyramids' object/method split?
- Answer. One pyramid with three sides: objects, practices, and MSC classes as bridges. The governing thought states it in full.

## 2. Governing thought
Mathematics is exhausted by two sides of one pyramid: claims about a mathematical object — the assumptions of proof, structure, space, change and the continuum, or chance — and practices that define, prove, compute, infer from data, or model a claim from another field. Every MSC class is a bridge: a community working one object cell with a characteristic subset of those practices. An application in physics or economics is that field's claim, written in this language.

## 3. Key line
Logic inductive · plural noun partitions · dimension role in the taxonomy (object / practice / community) · order structural.
1. Every theorem is about one object: the assumptions of proof, structure, space, change and the continuum, or chance.
2. Every practice is one role: define, prove, compute, infer from data, or model an outside claim.
3. Every MSC class is a bridge: an object cell worked by a subset of the roles, or mathematics as the object of another pyramid.

## 4. Face O — Objects (Side A), in dependency order
Key line: inductive · plural noun mathematical objects · dimension the dominant structure the theorem is about · order dependency (each presupposes the earlier).

### MA.O.A1 Foundations — what a proof may assume (03, 18)
- A1.1 Logic: consequence, proof, model, computability (03B, 03C, 03D, 03F, 03G, 03H). Gödel's first incompleteness theorem: a consistent, effectively axiomatised theory interpreting elementary arithmetic has a sentence it neither proves nor refutes. Model theory: compactness, Löwenheim–Skolem. Computability: halting problem undecidable; Church–Turing thesis (a thesis, not a theorem).
  - MA.O.A1.1.1 Completeness theorem. In first-order logic, a sentence true in every model of a theory is provable from that theory (Gödel 1930). (UNVERIFIED)
  - MA.O.A1.1.2 Compactness theorem. A set of first-order sentences has a model if every finite subset of it has a model. (UNVERIFIED)
  - MA.O.A1.1.3 Second incompleteness theorem. A consistent, effectively axiomatised theory that contains Peano arithmetic does not prove the sentence expressing its own consistency. (UNVERIFIED)
  - MA.O.A1.1.4 Undecidability of the halting problem. No algorithm decides, for every program and input, whether the program halts on that input (Turing 1936). (UNVERIFIED)
- A1.2 Sets and types: ZFC as default ground; choice, large cardinals, forcing and independence (CH independent of ZFC, Gödel 1940, Cohen 1963); type theory (03B38); homotopy type theory as a programme (no dedicated MSC code).
  - MA.O.A1.2.1 Cantor's theorem. No set admits a surjection onto its own power set. (UNVERIFIED)
  - MA.O.A1.2.2 Equivalents of choice. Over ZF, the axiom of choice, Zorn's lemma and the well-ordering theorem are equivalent. (UNVERIFIED)
  - MA.O.A1.2.3 Independence of the continuum hypothesis. If ZFC is consistent, it neither proves nor refutes the continuum hypothesis (Gödel 1940; Cohen 1963). (UNVERIFIED)
  - MA.O.A1.2.4 Curry–Howard correspondence. Proofs in intuitionistic propositional logic correspond to terms of the simply typed lambda calculus, and propositions to types. (UNVERIFIED)
- A1.3 Categories: category, functor, natural transformation (Eilenberg–Mac Lane 1945); adjunctions; homological algebra (18G); higher categories (18N). Topos as a correspondence to logic and geometry.
  - MA.O.A1.3.1 Yoneda lemma. For a locally small category C, a functor F from C to sets and an object A, natural transformations from Hom(A, −) to F correspond to elements of F(A). (UNVERIFIED)
  - MA.O.A1.3.2 Adjoints and limits. A right adjoint functor preserves every limit that exists. A left adjoint preserves every colimit that exists. (UNVERIFIED)
  - MA.O.A1.3.3 Long exact sequence in homology. A short exact sequence of chain complexes in an abelian category induces a long exact sequence of homology objects. (UNVERIFIED)
Warrant: W1 relative to a stated metatheory. Defeaters: an unstated axiom; an independence result.

### MA.O.A2 Structure — operations, order and number (05, 06, 08, 11, 12, 13, 15, 16, 17, 19, 20, 22)
- A2.1 Order and universal algebra (06, 08).
  - MA.O.A2.1.1 Knaster–Tarski fixed-point theorem. Every order-preserving map from a complete lattice to itself has a least and a greatest fixed point. (UNVERIFIED)
  - MA.O.A2.1.2 Birkhoff's variety theorem. A class of algebras of one signature is defined by equations exactly when it is closed under homomorphic images, subalgebras and products. (UNVERIFIED)
  - MA.O.A2.1.3 Stone representation theorem. Every Boolean algebra is isomorphic to the algebra of clopen subsets of a compact, totally disconnected Hausdorff space. (UNVERIFIED)
- A2.2 Groups and symmetry (20, 22). Classification of finite simple groups; Lie groups (22 flagged: algebra plus topology).
  - MA.O.A2.2.1 Lagrange's theorem. In a finite group, the order of every subgroup divides the order of the group. (UNVERIFIED)
  - MA.O.A2.2.2 Sylow theorems. Let p^k be the largest power of a prime p dividing the order of a finite group. Subgroups of order p^k exist, are all conjugate, and number one modulo p. (UNVERIFIED)
  - MA.O.A2.2.3 Classification of finite simple groups. Every finite simple group is cyclic of prime order, alternating of degree at least five, of Lie type, or one of 26 sporadic groups. The proof spans many papers. (UNVERIFIED)
  - MA.O.A2.2.4 Peter–Weyl theorem. For a compact topological group, the matrix coefficients of finite-dimensional unitary representations span a dense subspace of the square-integrable functions for Haar measure. (UNVERIFIED)
- A2.3 Rings, fields and algebras (12, 13, 16, 17). Galois theory; Noetherian rings; Lie algebras.
  - MA.O.A2.3.1 Fundamental theorem of Galois theory. For a finite Galois extension, intermediate fields correspond one to one, reversing inclusion, to subgroups of the Galois group. (UNVERIFIED)
  - MA.O.A2.3.2 Solvability by radicals. Over a field of characteristic zero, a polynomial is solvable by radicals exactly when its Galois group is solvable. The general quintic is not. (UNVERIFIED)
  - MA.O.A2.3.3 Hilbert's basis theorem. If a commutative ring R is Noetherian, the polynomial ring R[x] is Noetherian. (UNVERIFIED)
  - MA.O.A2.3.4 Wedderburn–Artin theorem. A semisimple ring is isomorphic to a finite product of matrix rings over division rings. (UNVERIFIED)
- A2.4 Linear algebra and K-theory (15, 19). Spectral theorem for normal matrices; Jordan form over algebraically closed fields.
  - MA.O.A2.4.1 Rank–nullity theorem. For a linear map on a finite-dimensional vector space V, the dimensions of its kernel and image sum to the dimension of V. (UNVERIFIED)
  - MA.O.A2.4.2 Singular value decomposition. Every real or complex matrix A factors as U Σ V*, with U and V unitary and Σ diagonal with non-negative entries. (UNVERIFIED)
  - MA.O.A2.4.3 Cayley–Hamilton theorem. Every square matrix over a commutative ring satisfies its own characteristic polynomial. (UNVERIFIED)
  - MA.O.A2.4.4 Perron–Frobenius theorem. A square matrix with all entries positive has a simple positive eigenvalue of largest modulus, with an eigenvector of positive entries. (UNVERIFIED)
- A2.5 Number and counting (11, 05). Fundamental theorem of arithmetic; prime number theorem; quadratic reciprocity; Fermat's Last Theorem (Wiles 1995, with Taylor–Wiles); enumerative, extremal and algebraic combinatorics; Ramsey's theorem.
  - MA.O.A2.5.1 Prime number theorem. The number of primes up to x is asymptotic to x / log x (Hadamard; de la Vallée Poussin, 1896). (UNVERIFIED)
  - MA.O.A2.5.2 Chinese remainder theorem. For pairwise coprime moduli, a system of simultaneous congruences has exactly one solution modulo the product of the moduli. (UNVERIFIED)
  - MA.O.A2.5.3 Dirichlet's theorem on arithmetic progressions. If a and m are coprime positive integers, infinitely many primes are congruent to a modulo m. (UNVERIFIED)
  - MA.O.A2.5.4 Szemerédi's theorem. Every set of integers of positive upper density contains arithmetic progressions of every finite length (Szemerédi 1975). (UNVERIFIED)
Warrant: W1. Defeaters: counterexample; gap in a long proof (classification of finite simple groups is the standard case of a distributed proof).

### MA.O.A3 Space — shape, nearness and dimension (14, 51, 52, 53, 54, 55, 57, 58)
- A3.1 Algebraic geometry (14): varieties and schemes.
  - MA.O.A3.1.1 Hilbert's Nullstellensatz. Over an algebraically closed field, the polynomials vanishing on the zero set of an ideal I form the radical of I. (UNVERIFIED)
  - MA.O.A3.1.2 Bézout's theorem. Over an algebraically closed field, two projective plane curves of degrees d and e with no common component meet in d·e points, counted with multiplicity. (UNVERIFIED)
  - MA.O.A3.1.3 Riemann–Roch theorem for curves. For a divisor D on a smooth projective curve of genus g with canonical divisor K, l(D) − l(K − D) = deg D + 1 − g. (UNVERIFIED)
- A3.2 Classical, convex and discrete geometry (51, 52): Euclid's postulates; projective geometry; Helly's theorem.
  - MA.O.A3.2.1 Helly's theorem, stated in full. Take finitely many convex sets in R^d, at least d + 1 of them. If every d + 1 of them share a point, all of them share a point. (UNVERIFIED)
  - MA.O.A3.2.2 Carathéodory's theorem. A point in the convex hull of a set in R^d is a convex combination of at most d + 1 points of that set. (UNVERIFIED)
  - MA.O.A3.2.3 Separating hyperplane theorem. Two disjoint non-empty convex sets in R^n are separated by a hyperplane. The separation is strict if both are closed and one is compact. (UNVERIFIED)
  - MA.O.A3.2.4 Euler's polyhedron formula. For a convex polyhedron with V vertices, E edges and F faces, V − E + F = 2. (UNVERIFIED)
- A3.3 Differential geometry and global analysis (53, 58): curvature; Gauss–Bonnet; Ricci flow (53E); Atiyah–Singer index theorem as a correspondence to A4 and A2.
  - MA.O.A3.3.1 Gauss–Bonnet theorem. For a compact oriented Riemannian surface without boundary, the integral of Gaussian curvature equals 2π times the Euler characteristic. (UNVERIFIED)
  - MA.O.A3.3.2 Stokes' theorem. For a compact oriented smooth n-manifold M with boundary and a smooth (n − 1)-form ω, the integral of dω over M equals the integral of ω over the boundary. (UNVERIFIED)
  - MA.O.A3.3.3 Hopf–Rinow theorem. For a connected Riemannian manifold, geodesic completeness and metric completeness are equivalent. Either implies that any two points are joined by a minimising geodesic. (UNVERIFIED)
  - MA.O.A3.3.4 Atiyah–Singer index theorem. For an elliptic differential operator on a compact manifold, the analytical index equals the topological index (Atiyah and Singer 1963). (UNVERIFIED)
- A3.4 Topology (54, 55, 57): continuity without distance; homotopy and homology; Poincaré conjecture (Perelman 2003).
  - MA.O.A3.4.1 Brouwer fixed-point theorem. Every continuous map from a closed ball in R^n to itself has a fixed point. (UNVERIFIED)
  - MA.O.A3.4.2 Tychonoff's theorem. Any product of compact topological spaces is compact. Over ZF this statement is equivalent to the axiom of choice. (UNVERIFIED)
  - MA.O.A3.4.3 Classification of compact surfaces. Every compact connected surface without boundary is homeomorphic to a sphere, a connected sum of tori, or a connected sum of projective planes. (UNVERIFIED)
  - MA.O.A3.4.4 Poincaré conjecture, stated in full. Every simply connected closed 3-manifold is homeomorphic to the 3-sphere (Perelman 2003). (UNVERIFIED)
Warrant: W1.

### MA.O.A4 Change and the continuum — limits, functions, equations (26–49 analysis classes, 19 in all)
- A4.1 Function theory and measure (26, 28, 30, 31, 32, 33, 40): real and complex functions, Lebesgue measure and integral, special functions.
  - MA.O.A4.1.1 Dominated convergence theorem. If measurable functions f_n converge almost everywhere to f and are bounded in absolute value by one integrable function, the integrals of f_n converge to the integral of f. (UNVERIFIED)
  - MA.O.A4.1.2 Fubini's theorem. For an integrable function on the product of two σ-finite measure spaces, both iterated integrals exist and equal the integral over the product. (UNVERIFIED)
  - MA.O.A4.1.3 Radon–Nikodym theorem. If ν and μ are σ-finite measures and ν is absolutely continuous with respect to μ, then ν has a non-negative measurable density with respect to μ. (UNVERIFIED)
  - MA.O.A4.1.4 Cauchy's integral theorem. If f is holomorphic on a simply connected domain, its integral along every closed rectifiable curve in the domain is zero. (UNVERIFIED)
- A4.2 Equations of change (34, 35, 37, 39, 45): ODE existence and uniqueness (Picard–Lindelöf, under a Lipschitz condition); PDE; dynamical systems and ergodic theory (37, a high-disagreement class).
  - MA.O.A4.2.1 Picard–Lindelöf theorem, stated in full. If f(t, x) is continuous in t and Lipschitz in x near (t0, x0), the problem x′ = f(t, x), x(t0) = x0 has exactly one local solution. (UNVERIFIED)
  - MA.O.A4.2.2 Lax–Milgram theorem. For a bounded, coercive bilinear form a on a Hilbert space and a bounded linear functional f, exactly one u satisfies a(u, v) = f(v) for all v. (UNVERIFIED)
  - MA.O.A4.2.3 Poincaré–Bendixson theorem. For a continuously differentiable flow in the plane, a non-empty compact limit set that contains no equilibrium is a periodic orbit. (UNVERIFIED)
  - MA.O.A4.2.4 Birkhoff's ergodic theorem. For a measure-preserving map of a probability space and an integrable f, time averages converge almost everywhere. If the map is ergodic, the limit is the space average. (UNVERIFIED)
  - MA.O.A4.2.5 Navier–Stokes regularity. OPEN. Whether smooth initial data in three dimensions always give a smooth solution for all time is not known (Clay Millennium Problem).
- A4.3 Approximation and harmonic analysis (41, 42, 43, 44): Fourier series and transforms; wavelets.
  - MA.O.A4.3.1 Weierstrass approximation theorem. Every continuous real function on a closed bounded interval is a uniform limit of polynomials. (UNVERIFIED)
  - MA.O.A4.3.2 Plancherel theorem. The Fourier transform extends to a unitary operator on the square-integrable functions on R^n. (UNVERIFIED)
  - MA.O.A4.3.3 Carleson's theorem. The Fourier series of a square-integrable function on the circle converges to it almost everywhere (Carleson 1966). (UNVERIFIED)
- A4.4 Functional analysis and operators (46, 47): Banach and Hilbert spaces; spectral theory.
  - MA.O.A4.4.1 Hahn–Banach theorem. A bounded linear functional on a subspace of a normed space extends to the whole space with the same norm. (UNVERIFIED)
  - MA.O.A4.4.2 Banach fixed-point theorem. A contraction on a non-empty complete metric space has exactly one fixed point, and iteration from any start converges to it. (UNVERIFIED)
  - MA.O.A4.4.3 Open mapping theorem. A surjective bounded linear operator between Banach spaces maps open sets to open sets. (UNVERIFIED)
  - MA.O.A4.4.4 Riesz representation theorem. Every bounded linear functional on a Hilbert space is the inner product with exactly one vector of the space. (UNVERIFIED)
  - MA.O.A4.4.5 Spectral theorem for self-adjoint operators. A bounded self-adjoint operator on a Hilbert space is unitarily equivalent to multiplication by a bounded real function on some L² space. (UNVERIFIED)
- A4.5 Extremal problems (49): calculus of variations, optimal control. Flag: optimisation overlaps 90 (bridge C4).
  - MA.O.A4.5.1 Euler–Lagrange equation. A twice continuously differentiable minimiser of an integral functional with fixed endpoints and smooth integrand satisfies the Euler–Lagrange equation. The condition is necessary, not sufficient. (UNVERIFIED)
  - MA.O.A4.5.2 Direct method. A coercive, weakly lower semicontinuous functional on a reflexive Banach space attains its minimum. (UNVERIFIED)
  - MA.O.A4.5.3 Karush–Kuhn–Tucker conditions. At a local minimum of a smooth constrained problem where a constraint qualification holds, multipliers satisfying the KKT conditions exist. For convex problems the conditions are also sufficient. (UNVERIFIED)
  - MA.O.A4.5.4 Pontryagin's maximum principle. An optimal control for a smooth system satisfies the costate equations and maximises the Hamiltonian at almost every time. The condition is necessary, not sufficient. (UNVERIFIED)
Warrant: W1. Defeaters: a hidden regularity assumption.

### MA.O.A5 Chance — measures of total mass one (60, 62)
- A5.1 Probability and stochastic processes (60): Kolmogorov axioms (1933); laws of large numbers; central limit theorem (finite variance); martingales; Brownian motion; rough analysis (60L).
  - MA.O.A5.1.1 Strong law of large numbers. For independent, identically distributed, integrable random variables, the sample mean converges almost surely to the mean. (UNVERIFIED)
  - MA.O.A5.1.2 Central limit theorem, stated in full. For independent, identically distributed variables with finite non-zero variance, the standardised sum converges in distribution to the standard normal. (UNVERIFIED)
  - MA.O.A5.1.3 Martingale convergence theorem. A martingale whose absolute values have bounded expectation converges almost surely to an integrable limit (Doob). (UNVERIFIED)
  - MA.O.A5.1.4 Convergence of Markov chains. An irreducible, aperiodic, positive recurrent Markov chain on a countable state space converges in distribution to its unique stationary distribution. (UNVERIFIED)
  - MA.O.A5.1.5 Itô's formula. For a twice continuously differentiable f and an Itô process X, f(X) is an Itô process whose drift has an added second-order term. (UNVERIFIED)
- A5.2 Mathematical statistics (62, theorem side): consistency and efficiency of estimators under stated models; Neyman–Pearson lemma; Bayes' theorem as a probability identity.
  - MA.O.A5.2.1 Neyman–Pearson lemma, stated in full. For testing one simple hypothesis against another, the likelihood-ratio test is most powerful among tests of its level. (UNVERIFIED)
  - MA.O.A5.2.2 Cramér–Rao bound. Under regularity conditions, the variance of any unbiased estimator is at least the inverse of the Fisher information. (UNVERIFIED)
  - MA.O.A5.2.3 Rao–Blackwell theorem. Conditioning an unbiased estimator on a sufficient statistic gives an unbiased estimator whose variance is no larger. (UNVERIFIED)
  - MA.O.A5.2.4 Asymptotics of maximum likelihood. For independent samples from a smooth, identifiable model with the true parameter in the interior, the maximum-likelihood estimator is consistent and asymptotically normal. (UNVERIFIED)
  - MA.O.A5.2.5 Glivenko–Cantelli theorem. For independent, identically distributed real samples, the empirical distribution function converges uniformly to the true one, almost surely. (UNVERIFIED)
Warrant: W1. The procedure applied to data is B4.

## 5. Face M — Methods (Side B, practices)
Key line: inductive · plural noun roles · dimension what the practice does to a claim · order structural. Heuristics register sits outside the count.
| Role | Shared role | What it does | Warrant it produces |
|---|---|---|---|
| B1 Define and axiomatise | M1 Represent | States terms and assumptions, nothing smuggled | W12 (a stipulation; fruitfulness is judged later) |
| B2 Prove | M2 Derive | Deduction, induction, contradiction, construction, computer-assisted proof | W1; formal verification (Lean, Coq, Isabelle) adds W11 |
| B3 Compute | M5 Compute | Algorithms returning a mathematical object; numerical analysis with error bounds; symbolic computation | W2 |
| B4 Infer from data | M3 Observe | Estimation, testing, Bayesian updating, model checking | W4 under the model's assumptions; causal claims owe W5 (economics) |
| B5 Model | M1 Represent | Writes another field's claim as one of these objects | Internal consequences W1; fit to the world owes the owner's warrant (W3/W4) |
Heuristics register (MA.M.H): try small cases; look for an invariant; draw a picture; work backwards; dimensional check; Pólya's "solve a simpler problem". Useful; never a proof.

## 6. Face W — Warrants
This section collects the warrant lines stated under each cell in section 4. It adds no claim.

| Cell | Warrant | Defeaters stated |
|---|---|---|
| MA.O.A1 | W1 relative to a stated metatheory | an unstated axiom; an independence result |
| MA.O.A2 | W1 | counterexample; gap in a long proof |
| MA.O.A3 | W1 | none stated |
| MA.O.A4 | W1 | a hidden regularity assumption |
| MA.O.A5 | W1 | none stated; the procedure applied to data is B4 |

The warrants produced by each practice (W12, W1, W11, W2, W4) are in the table in section 5.

## 7. Face B — Bridges (Side C, MSC classes as bridges)
Key line: inductive · plural noun bridges · dimension the object × role pairing the community takes as home · order dependency, matching Side A.
| Bridge | Pairing | MSC classes | Count |
|---|---|---|---|
| C1 Pure mathematics | A1–A4 × B1–B2 | 03, 05, 06, 08, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 26, 28, 30, 31, 32, 33, 34, 35, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 49, 51, 52, 53, 54, 55, 57, 58 | 41 |
| C2 Probability and statistics | A5 × B2, B4 | 60, 62 | 2 |
| C3 Computational mathematics | any × B3 | 65, 68 | 2 |
| C4 Mathematical modelling | outside claim × B5 | physical: 70, 74, 76, 78, 80, 81, 82, 83 · cosmos and earth: 85, 86 · decision and control: 90, 91, 93 · life: 92 · information: 94 | 15 |
| C5 Mathematics as an object of another pyramid | HI, ED, catalogue | 00, 01, 97 | 3 |
Total 63. Cell homes for C1: A1 = 03, 18; A2 = 05, 06, 08, 11, 12, 13, 15, 16, 17, 19, 20, 22; A3 = 14, 51, 52, 53, 54, 55, 57, 58; A4 = the 19 analysis classes.

### Correspondences (registry edges, not cells)
| Edge | Cells linked | Status |
|---|---|---|
| Langlands programme | A2.5 ↔ A2.2 ↔ A4.3 (43) ↔ A3.1 | Mostly conjectural; geometric Langlands claimed proved (Gaitsgory, Raskin et al., 2024, five papers) |
| Modularity theorem | 11G ↔ 11F | Proved (Wiles 1995; Breuil–Conrad–Diamond–Taylor 2001 for all elliptic curves over Q) |
| Algebraic topology | A3.4 ↔ A2 | Established |
| Arithmetic geometry | 11G ↔ 14G | Established |
| Analytic number theory | A2.5 ↔ A4.1 ↔ A4.3 | Established; Riemann hypothesis open |
| Index theory | A3.3 ↔ A4.2 ↔ A2.4 | Proved (Atiyah–Singer 1963) |
| Topos theory | A1.1 ↔ A1.3 ↔ A3 | Active programme |
| Homotopy type theory | A1.2 ↔ A3.4 ↔ A1.3 | Programme |
| Measure-theoretic probability | A5 ↔ A4.1 | Established |
| Computation ↔ everything | B3 ↔ all | Practice, not a theorem |

## 8. Assignment rules
- An MSC class's home is the cell that owns its typical theorem. Applied classes 70–94 are modelling bridges: the equation as a law is physics, chemistry, economics; existence, uniqueness and regularity of its solutions are MA.O.A4 (e.g. 35Q30 Navier–Stokes).
- Probability (60) is an object, MA.O.A5 (measure of total mass one). Statistics (62): a theorem about an estimator is A5; a procedure applied to data is role B4. Causal identification designs belong to economics (EC.B2) and are cited.
- Category theory (18) sits in A1 as the language of structure-preserving maps. Contested: if foundations means logic plus ZFC only, 18 moves to A2. Moving it changes no other placement.
- Computability (03D) is owned here. Complexity theory's theorems are W1 claims; the class 68 home is bridge C3, and CS cites MA for computability and owns cost models of machines (CS.O.A2).
- Information and coding theorems (94A) are owned at bridge C4 "information"; engineering (EN.O.A4) and CS (CS.O.A1) cite.
- Game theory (91A): the solution concept and its existence theorem are MA (C4, W1); equilibrium as allocation is economics (EC.O.A2); choosing or changing the game against an adaptive opponent is strategy (ST).
- History of mathematics (01) and mathematics education (97) are bridge C5: mathematics as the OBJECT of another pyramid's claim. Dated claims about mathematicians are owned by history (HI); claims about learning under an educational arrangement are owned by education (ED.B.C1); the general mechanism of learning is MS.O.A1.5. (Owner pointer amended in Phase 2.1; no MA cell or number changed.) 00 is a catalogue class (collections, general), not a cell.
- "Bridges" in the K-document (Langlands, algebraic topology, index theory, topos theory, HoTT) are renamed CORRESPONDENCES: registry edges that state two cells are linked by a theorem or programme. They are not communities and not cells. Status (proved / programme) is recorded on the edge.

## 9. Scope boundary
This table collects the refusals stated in section 8. It adds no claim.

| Refused | Owner |
|---|---|
| an equation taken as a law of nature or of an economy | physics, chemistry, economics |
| causal identification designs | EC (EC.B2) |
| cost models of machines | CS.O.A2 |
| equilibrium as an allocation | EC.O.A2 |
| choosing or changing the game against an adaptive opponent | ST |
| dated claims about mathematicians | HI |
| claims about learning under an educational arrangement | ED.B.C1 |
| the general mechanism of learning | MS.O.A1.5 |

## 10. External crosswalk
**MSC2020.** All 63 two-digit classes are placed once. The table and the cell homes are in section 7.
**ANZSRC 2020 and LCC.** Their mathematics nodes are placed under MA cells in `maps/MA/`. No table is given here.

### What changed from v1
| Issue | v1 (K-doc) | v1 (twelve) | v2 |
|---|---|---|---|
| Primary partition | Role in dependency chain | Object + method | Object + method; dependency kept as order |
| Probability | Applied (K3.1) | Core object A4 | Object A5 |
| Statistics | Applied | Split A4/B | Theorem A5; procedure B4; one MSC home C2 |
| Category theory | Foundations | Absent | A1.3, flagged |
| History, education | Reflective layer K4 | Absent | Bridge C5, owned by HI and ED |
| MSC mapping | All 63 | None | All 63 |
| "Bridges" | Cross-links | Ownership lines | Renamed correspondences |
| Gödel | Correct | Missing "effectively axiomatised" | Fixed |

## 11. Validation
- Counts: Side A 5, Side B 5 (+ register), Side C 5. Sub-groups: A1 3, A2 5, A3 4, A4 5, A5 2. C4 split into 5. All within 2–5.
- MSC: 63/63, each once (script check). Contested: 18, 22, 58, 37, 60, 62, 49/90, 68.
- Open items: verify every named theorem's hypotheses against a standard text (R5); expert review by a logician, an algebraist, an analyst, a probabilist.
- Third-level cells: 76 named results under the 19 sub-cells, 3 to 5 each. Drafted 1 December 2026 from memory by claude-fable-5-2.
  Each carries its hypotheses (R5) and is marked UNVERIFIED until checked against a standard text. No existing cell was changed (R12).
- Key line, word for word: Every theorem is about one object: the assumptions of proof, structure, space, change and the continuum, or chance. Every practice is one role: define, prove, compute, infer from data, or model an outside claim. Every MSC class is a bridge: an object cell worked by a subset of the roles, or mathematics as the object of another pyramid.

## 12. Registry rows

| ID | Label | Home | Uses |
|---|---|---|---|
| MA.B.C1 | Pure mathematics | B/C1 | — |
| MA.B.C2 | Probability and statistics | B/C2 | — |
| MA.B.C3 | Computational mathematics | B/C3 | — |
| MA.B.C4 | Mathematical modelling | B/C4 | — |
| MA.B.C5 | Mathematics as an object of another pyramid | B/C5 | — |
| MA.M.B1 | Define and axiomatise | M/B1 | — |
| MA.M.B2 | Prove | M/B2 | — |
| MA.M.B3 | Compute | M/B3 | — |
| MA.M.B4 | Infer from data | M/B4 | — |
| MA.M.B5 | Model | M/B5 | — |
| MA.O.A1 | Foundations | O/A1 | — |
| MA.O.A1.1 | Logic | O/A1 | — |
| MA.O.A1.1.1 | Completeness theorem | O/A1 | — |
| MA.O.A1.1.2 | Compactness theorem | O/A1 | — |
| MA.O.A1.1.3 | Second incompleteness theorem | O/A1 | — |
| MA.O.A1.1.4 | Undecidability of the halting problem | O/A1 | — |
| MA.O.A1.2 | Sets and types | O/A1 | — |
| MA.O.A1.2.1 | Cantor's theorem | O/A1 | — |
| MA.O.A1.2.2 | Equivalents of choice | O/A1 | — |
| MA.O.A1.2.3 | Independence of the continuum hypothesis | O/A1 | — |
| MA.O.A1.2.4 | Curry–Howard correspondence | O/A1 | — |
| MA.O.A1.3 | Categories | O/A1 | — |
| MA.O.A1.3.1 | Yoneda lemma | O/A1 | — |
| MA.O.A1.3.2 | Adjoints and limits | O/A1 | — |
| MA.O.A1.3.3 | Long exact sequence in homology | O/A1 | — |
| MA.O.A2 | Structure | O/A2 | — |
| MA.O.A2.1 | Order and universal algebra | O/A2 | — |
| MA.O.A2.1.1 | Knaster–Tarski fixed-point theorem | O/A2 | — |
| MA.O.A2.1.2 | Birkhoff's variety theorem | O/A2 | — |
| MA.O.A2.1.3 | Stone representation theorem | O/A2 | — |
| MA.O.A2.2 | Groups and symmetry | O/A2 | — |
| MA.O.A2.2.1 | Lagrange's theorem | O/A2 | — |
| MA.O.A2.2.2 | Sylow theorems | O/A2 | — |
| MA.O.A2.2.3 | Classification of finite simple groups | O/A2 | — |
| MA.O.A2.2.4 | Peter–Weyl theorem | O/A2 | — |
| MA.O.A2.3 | Rings, fields and algebras | O/A2 | — |
| MA.O.A2.3.1 | Fundamental theorem of Galois theory | O/A2 | — |
| MA.O.A2.3.2 | Solvability by radicals | O/A2 | — |
| MA.O.A2.3.3 | Hilbert's basis theorem | O/A2 | — |
| MA.O.A2.3.4 | Wedderburn–Artin theorem | O/A2 | — |
| MA.O.A2.4 | Linear algebra and K-theory | O/A2 | — |
| MA.O.A2.4.1 | Rank–nullity theorem | O/A2 | — |
| MA.O.A2.4.2 | Singular value decomposition | O/A2 | — |
| MA.O.A2.4.3 | Cayley–Hamilton theorem | O/A2 | — |
| MA.O.A2.4.4 | Perron–Frobenius theorem | O/A2 | — |
| MA.O.A2.5 | Number and counting | O/A2 | — |
| MA.O.A2.5.1 | Prime number theorem | O/A2 | — |
| MA.O.A2.5.2 | Chinese remainder theorem | O/A2 | — |
| MA.O.A2.5.3 | Dirichlet's theorem on arithmetic progressions | O/A2 | — |
| MA.O.A2.5.4 | Szemerédi's theorem | O/A2 | — |
| MA.O.A3 | Space | O/A3 | — |
| MA.O.A3.1 | Algebraic geometry | O/A3 | — |
| MA.O.A3.1.1 | Hilbert's Nullstellensatz | O/A3 | — |
| MA.O.A3.1.2 | Bézout's theorem | O/A3 | — |
| MA.O.A3.1.3 | Riemann–Roch theorem for curves | O/A3 | — |
| MA.O.A3.2 | Classical, convex and discrete geometry | O/A3 | — |
| MA.O.A3.2.1 | Helly's theorem, stated in full | O/A3 | — |
| MA.O.A3.2.2 | Carathéodory's theorem | O/A3 | — |
| MA.O.A3.2.3 | Separating hyperplane theorem | O/A3 | — |
| MA.O.A3.2.4 | Euler's polyhedron formula | O/A3 | — |
| MA.O.A3.3 | Differential geometry and global analysis | O/A3 | — |
| MA.O.A3.3.1 | Gauss–Bonnet theorem | O/A3 | — |
| MA.O.A3.3.2 | Stokes' theorem | O/A3 | — |
| MA.O.A3.3.3 | Hopf–Rinow theorem | O/A3 | — |
| MA.O.A3.3.4 | Atiyah–Singer index theorem | O/A3 | — |
| MA.O.A3.4 | Topology | O/A3 | — |
| MA.O.A3.4.1 | Brouwer fixed-point theorem | O/A3 | — |
| MA.O.A3.4.2 | Tychonoff's theorem | O/A3 | — |
| MA.O.A3.4.3 | Classification of compact surfaces | O/A3 | — |
| MA.O.A3.4.4 | Poincaré conjecture, stated in full | O/A3 | — |
| MA.O.A4 | Change and the continuum | O/A4 | — |
| MA.O.A4.1 | Function theory and measure | O/A4 | — |
| MA.O.A4.1.1 | Dominated convergence theorem | O/A4 | — |
| MA.O.A4.1.2 | Fubini's theorem | O/A4 | — |
| MA.O.A4.1.3 | Radon–Nikodym theorem | O/A4 | — |
| MA.O.A4.1.4 | Cauchy's integral theorem | O/A4 | — |
| MA.O.A4.2 | Equations of change | O/A4 | — |
| MA.O.A4.2.1 | Picard–Lindelöf theorem, stated in full | O/A4 | — |
| MA.O.A4.2.2 | Lax–Milgram theorem | O/A4 | — |
| MA.O.A4.2.3 | Poincaré–Bendixson theorem | O/A4 | — |
| MA.O.A4.2.4 | Birkhoff's ergodic theorem | O/A4 | — |
| MA.O.A4.2.5 | Navier–Stokes regularity | O/A4 | — |
| MA.O.A4.3 | Approximation and harmonic analysis | O/A4 | — |
| MA.O.A4.3.1 | Weierstrass approximation theorem | O/A4 | — |
| MA.O.A4.3.2 | Plancherel theorem | O/A4 | — |
| MA.O.A4.3.3 | Carleson's theorem | O/A4 | — |
| MA.O.A4.4 | Functional analysis and operators | O/A4 | — |
| MA.O.A4.4.1 | Hahn–Banach theorem | O/A4 | — |
| MA.O.A4.4.2 | Banach fixed-point theorem | O/A4 | — |
| MA.O.A4.4.3 | Open mapping theorem | O/A4 | — |
| MA.O.A4.4.4 | Riesz representation theorem | O/A4 | — |
| MA.O.A4.4.5 | Spectral theorem for self-adjoint operators | O/A4 | — |
| MA.O.A4.5 | Extremal problems | O/A4 | — |
| MA.O.A4.5.1 | Euler–Lagrange equation | O/A4 | — |
| MA.O.A4.5.2 | Direct method | O/A4 | — |
| MA.O.A4.5.3 | Karush–Kuhn–Tucker conditions | O/A4 | — |
| MA.O.A4.5.4 | Pontryagin's maximum principle | O/A4 | — |
| MA.O.A5 | Chance | O/A5 | — |
| MA.O.A5.1 | Probability and stochastic processes | O/A5 | — |
| MA.O.A5.1.1 | Strong law of large numbers | O/A5 | — |
| MA.O.A5.1.2 | Central limit theorem, stated in full | O/A5 | — |
| MA.O.A5.1.3 | Martingale convergence theorem | O/A5 | — |
| MA.O.A5.1.4 | Convergence of Markov chains | O/A5 | — |
| MA.O.A5.1.5 | Itô's formula | O/A5 | — |
| MA.O.A5.2 | Mathematical statistics | O/A5 | — |
| MA.O.A5.2.1 | Neyman–Pearson lemma, stated in full | O/A5 | — |
| MA.O.A5.2.2 | Cramér–Rao bound | O/A5 | — |
| MA.O.A5.2.3 | Rao–Blackwell theorem | O/A5 | — |
| MA.O.A5.2.4 | Asymptotics of maximum likelihood | O/A5 | — |
| MA.O.A5.2.5 | Glivenko–Cantelli theorem | O/A5 | — |

## 13. Self-check against R1–R12
Added when the file was brought into the 13-section layout. Each result points to where it can be checked.

| Rule | Result | Note |
|---|---|---|
| R1 | PASS | Owners outside MA are named in sections 8 and 9. |
| R2 | PASS | Counts are stated in section 11. `scripts/check.py` reports no problem. |
| R3 | PASS | The heuristics register (MA.M.H) sits outside the count of five roles. |
| R4 | PASS | MSC2020, 63 of 63 two-digit classes, each placed once (section 7). |
| R5 | NOT CHECKED | 76 named results carry hypotheses and are marked UNVERIFIED. None is checked against a standard text. |
| R6 | PASS | Open and contested items are listed in section 11. |
| R7 | PASS | The three key-line members are repeated word for word in section 11. |
| R8 | PASS | Section 9. |
| R9 | PARTIAL | Each object cell has sub-cells and named results. The object cells have no SCQA of their own. |
| R10 | NOT CHECKED | Not reviewed for register in this pass. |
| R11 | NOT CHECKED | Dates and attributions are not cited to sources in this file. |
| R12 | PASS | No cell ID or MSC placement changed in the move to this layout. |
