"""Write eval/algorithms/reference_map.json and docs/ALGORITHMS_COVERAGE.md from the table below.

    python3 eval/algorithms/build_reference_map.py

Each row maps one algorithm from the owner's reference list ("A Reference List of the Main Algorithms in
Computer Science, Mathematics, Physics and the Other Sciences") to a core. The mapping is one model's
judgement, made on 2 December 2026 from the names and one-line descriptions in the list. It is unverified.

Row: name | section | field | primary core | secondary cores | object type | fit | relaxed from | conditions
  primary core   "-" where no core in the catalogue holds the algorithm's structure
  fit            instance = the algorithm is a case of the core, and the core's guarantee speaks to it
                 related  = the algorithm shares the core's structure, but the guarantee does not cover it as stated
  relaxed from   a parent algorithm or core, where the algorithm arose by dropping a condition ("-" if none)
  conditions     condition ids of the primary core the algorithm relies on; blank means all of them for an
                 instance, and none stated for a related fit
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import rosetta  # noqa: E402

TABLE = """
Metropolis algorithm for Monte Carlo | 1 Dongarra–Sullivan | PH | markov-stationary | monte-carlo | distribution | instance | RC-monte-carlo |
Simplex method for linear programming | 1 Dongarra–Sullivan | MA | linear-allocation | convex-duality | continuous_function | instance | - |
Krylov subspace iteration methods | 1 Dongarra–Sullivan | MA | krylov-subspace | | matrix | instance | - |
Decompositional approach to matrix computations | 1 Dongarra–Sullivan | MA | matrix-factorisation | | matrix | instance | - |
Fortran optimising compiler | 1 Dongarra–Sullivan | CS | - | | program | - | - |
QR algorithm for eigenvalues | 1 Dongarra–Sullivan | MA | matrix-factorisation | spectral-decomposition | matrix | related | - |
Quicksort | 1 Dongarra–Sullivan | CS | divide-and-conquer | | sequence | instance | - | a1,a3,a4
Fast Fourier transform | 1 Dongarra–Sullivan | MA | divide-and-conquer | fourier-diagonalisation | sequence | instance | - |
Integer relation detection | 1 Dongarra–Sullivan | MA | lattice-reduction | | lattice | related | - |
Fast multipole method | 1 Dongarra–Sullivan | PH | multiscale-coarsening | | dynamical_system | instance | - |
Newton and quasi-Newton methods | 1 Higham | MA | newton-linearisation | | continuous_function | instance | - |
Matrix factorisations (LU, Cholesky, QR) | 1 Higham | MA | matrix-factorisation | | matrix | instance | - |
SVD, QR and QZ algorithms | 1 Higham | MA | matrix-factorisation | spectral-decomposition,principal-components | matrix | instance | - | a1,a2,a4
Monte Carlo methods | 1 Higham | MA | monte-carlo | | distribution | instance | - |
JPEG | 1 Higham | CS | fourier-diagonalisation | entropy-coding | signal | related | - |
PageRank | 1 Higham | CS | markov-stationary | contraction-iteration | graph | instance | - |
Kalman filter | 1 Higham | EN | linear-gaussian-estimation | bayes-update | dynamical_system | instance | - |
C4.5 decision trees | 1 ICDM | CS | - | | discrete_set | - | - |
k-means | 1 ICDM | CS | clustering | | discrete_set | instance | - |
Support vector machines | 1 ICDM | CS | kernel-feature-lift | convex-duality | continuous_function | instance | - |
Apriori association rules | 1 ICDM | CS | - | | discrete_set | - | - |
EM algorithm | 1 ICDM | MA | variational-approximation | | distribution | instance | - | a1,a2,a3
AdaBoost | 1 ICDM | CS | online-regret-weights | | distribution | instance | - |
k-nearest neighbours | 1 ICDM | CS | - | | discrete_set | - | - |
Naive Bayes | 1 ICDM | CS | bayes-update | | distribution | instance | - |
CART | 1 ICDM | CS | - | | discrete_set | - | - |
Merge sort | 2.1 Sorting | CS | divide-and-conquer | | sequence | instance | - |
Heapsort | 2.1 Sorting | CS | - | | sequence | - | - |
Counting, radix and bucket sort | 2.1 Sorting | CS | - | | sequence | - | RC-search-by-halving |
Timsort | 2.1 Sorting | CS | divide-and-conquer | | sequence | related | Merge sort |
Binary search | 2.2 Searching | CS | search-by-halving | | sequence | instance | - |
Hash-table lookup | 2.2 Searching | CS | - | | discrete_set | - | - |
Quickselect | 2.2 Searching | CS | divide-and-conquer | | sequence | related | Quicksort |
Median of medians | 2.2 Searching | CS | divide-and-conquer | | sequence | related | Quickselect |
Breadth-first and depth-first search | 2.3 Graphs | CS | - | | graph | - | - |
Topological sort | 2.3 Graphs | CS | - | | graph | - | - |
Strongly connected components (Tarjan) | 2.3 Graphs | CS | - | | graph | - | - |
Union–find | 2.3 Graphs | CS | - | | discrete_set | - | - |
Dijkstra's algorithm | 2.3 Graphs | CS | shortest-path | greedy-exchange | graph | instance | - |
Bellman–Ford | 2.3 Graphs | CS | shortest-path | dynamic-programming | graph | instance | Dijkstra's algorithm |
Floyd–Warshall | 2.3 Graphs | CS | shortest-path | dynamic-programming | graph | instance | - |
A* search | 2.3 Graphs | CS | branch-and-bound | shortest-path | graph | instance | - |
Borůvka, Jarník–Prim and Kruskal minimum spanning trees | 2.3 Graphs | CS | greedy-exchange | | graph | instance | - |
Ford–Fulkerson, Dinic, Edmonds–Karp, push–relabel | 2.3 Graphs | CS | augmenting-path-flow | | graph | instance | - |
Karger's randomised min-cut | 2.3 Graphs | CS | augmenting-path-flow | monte-carlo | graph | related | - |
Hungarian algorithm | 2.3 Graphs | CS | augmenting-path-flow | optimal-transport,convex-duality | graph | instance | - |
Hopcroft–Karp and Edmonds' blossom matching | 2.3 Graphs | CS | augmenting-path-flow | | graph | instance | - | a1,a2,a4
Christofides' algorithm | 2.3 Graphs | CS | - | hardness-by-reduction | graph | - | - |
Knuth–Morris–Pratt, Boyer–Moore, Rabin–Karp | 2.4 Strings | CS | - | | sequence | - | - |
Aho–Corasick | 2.4 Strings | CS | - | formal-grammar | sequence | - | - |
Thompson's construction | 2.4 Strings | CS | formal-grammar | | sequence | related | - |
Suffix trees and suffix arrays | 2.4 Strings | CS | - | | sequence | - | - |
Burrows–Wheeler transform | 2.4 Strings | CS | - | entropy-coding | sequence | - | - |
Edit distance (Wagner–Fischer) and longest common subsequence | 2.4 Strings | CS | dynamic-programming | | sequence | instance | - |
Universal and cuckoo hashing | 2.5 Data structures | CS | - | randomised-projection | discrete_set | - | - |
Bloom filter | 2.5 Data structures | CS | randomised-projection | | discrete_set | related | - |
Balanced search trees (AVL, red–black, splay, skip list) | 2.5 Data structures | CS | search-by-halving | | discrete_set | related | - |
B-trees | 2.5 Data structures | CS | search-by-halving | | discrete_set | related | - |
Heaps, tries, Fenwick and segment trees | 2.5 Data structures | CS | - | | discrete_set | - | - |
k-d trees | 2.5 Data structures | CS | - | | geometry | - | - |
Dynamic programming | 2.6 Paradigms | CS | dynamic-programming | | discrete_set | instance | RC-divide-and-conquer |
Greedy algorithms | 2.6 Paradigms | CS | greedy-exchange | submodular-optimisation | discrete_set | instance | - |
Karatsuba and Strassen multiplication | 2.6 Paradigms | MA | divide-and-conquer | | number | instance | - |
Closest pair of points | 2.6 Paradigms | CS | divide-and-conquer | | geometry | instance | - |
Schönhage–Strassen and Harvey–van der Hoeven multiplication | 2.6 Paradigms | MA | divide-and-conquer | fourier-diagonalisation | number | related | - |
Huffman coding | 2.7 Compression | CS | entropy-coding | greedy-exchange | sequence | instance | - |
Arithmetic coding and asymmetric numeral systems | 2.7 Compression | CS | entropy-coding | | sequence | instance | - |
LZ77, LZ78 and LZW | 2.7 Compression | CS | entropy-coding | | sequence | related | Huffman coding | a2,a3,a4
DEFLATE and bzip2 | 2.7 Compression | CS | entropy-coding | | sequence | related | - |
Discrete cosine transform | 2.7 Compression | CS | fourier-diagonalisation | | signal | related | - |
One-time pad | 2.8 Cryptography | CS | - | channel-capacity | sequence | - | - |
DES, AES and ChaCha20 | 2.8 Cryptography | CS | - | | sequence | - | - |
Diffie–Hellman key exchange | 2.8 Cryptography | CS | - | | number | - | - |
RSA | 2.8 Cryptography | CS | - | hardness-by-reduction | number | - | - |
ElGamal and elliptic-curve cryptography | 2.8 Cryptography | CS | - | | number | - | - |
Shamir secret sharing | 2.8 Cryptography | CS | - | error-detecting-codes | number | - | - |
Zero-knowledge proofs | 2.8 Cryptography | CS | - | | program | - | - |
Hash functions and MACs (SHA-2, SHA-3, HMAC) | 2.8 Cryptography | CS | - | | sequence | - | - |
Lattice-based post-quantum schemes (ML-KEM, ML-DSA) | 2.8 Cryptography | CS | lattice-reduction | hardness-by-reduction | lattice | related | - |
Parity, checksums and CRC | 2.9 Codes | CS | error-detecting-codes | | sequence | instance | - |
Hamming codes | 2.9 Codes | CS | error-detecting-codes | | sequence | instance | - |
BCH and Reed–Solomon codes with Berlekamp–Massey | 2.9 Codes | CS | error-detecting-codes | | sequence | instance | - |
Convolutional codes with Viterbi decoding | 2.9 Codes | CS | message-passing | dynamic-programming,hidden-markov | sequence | instance | - |
LDPC and turbo codes | 2.9 Codes | CS | message-passing | channel-capacity | graph | related | Convolutional codes with Viterbi decoding | a1,a3
Polar codes | 2.9 Codes | CS | channel-capacity | | sequence | instance | - |
Convex hull algorithms | 2.10 Geometry | CS | - | divide-and-conquer | geometry | - | - |
Bentley–Ottmann sweep | 2.10 Geometry | CS | - | | geometry | - | - |
Voronoi diagrams and Delaunay triangulation | 2.10 Geometry | CS | - | | geometry | - | - |
Lamport and vector clocks | 2.11 Distributed | CS | - | | program | - | - |
Byzantine agreement and PBFT | 2.11 Distributed | CS | quorum-agreement | | program | instance | - |
Paxos and Raft | 2.11 Distributed | CS | quorum-agreement | | program | instance | - |
Two-phase and three-phase commit | 2.11 Distributed | CS | quorum-agreement | | program | related | - |
Consistent hashing | 2.11 Distributed | CS | - | | discrete_set | - | - |
Gossip protocols | 2.11 Distributed | CS | - | branching-threshold | graph | - | - |
MapReduce | 2.11 Distributed | CS | divide-and-conquer | | program | related | - |
Nakamoto proof-of-work consensus | 2.11 Distributed | CS | quorum-agreement | | program | related | Paxos and Raft |
CPU scheduling (round-robin, multilevel feedback, EDF) | 2.12 Operating systems | CS | queueing | | dynamical_system | related | - |
Page replacement (LRU, Clock, Bélády) | 2.12 Operating systems | CS | - | | sequence | - | - |
Mutual exclusion and the Banker's algorithm | 2.12 Operating systems | CS | - | | program | - | - |
Garbage collection | 2.12 Operating systems | CS | - | | graph | - | - |
Join algorithms and cost-based query optimisation | 2.13 Databases | CS | dynamic-programming | | discrete_set | related | - |
Two-phase locking, optimistic control and MVCC | 2.13 Databases | CS | - | | program | - | - |
ARIES recovery and the LSM-tree | 2.13 Databases | CS | - | | program | - | - |
Distance-vector and link-state routing | 2.14 Networking | CS | shortest-path | | graph | instance | - |
Spanning Tree Protocol | 2.14 Networking | CS | greedy-exchange | | graph | related | - |
ALOHA, CSMA/CD and exponential backoff | 2.14 Networking | CS | - | queueing | dynamical_system | - | - |
TCP congestion control | 2.14 Networking | CS | negative-feedback | | dynamical_system | related | - |
Subset construction and Hopcroft minimisation | 2.15 Parsing | CS | formal-grammar | | sequence | instance | - |
LR, LALR, CYK, Earley and GLR parsing | 2.15 Parsing | CS | formal-grammar | dynamic-programming | sequence | instance | - |
Dataflow analysis | 2.15 Parsing | CS | lattice-fixed-point | | program | instance | - |
SSA construction and register allocation | 2.15 Parsing | CS | - | hardness-by-reduction | program | - | - |
Hindley–Milner type inference | 2.15 Parsing | CS | - | | program | - | - |
Pseudo-random generators (LCG, Mersenne Twister) | 2.16 Randomised | CS | - | monte-carlo | sequence | - | - |
Fisher–Yates shuffle and reservoir sampling | 2.16 Randomised | CS | RM-probability-sampling | | sequence | related | - |
MinHash and locality-sensitive hashing | 2.16 Randomised | CS | randomised-projection | | discrete_set | instance | - |
Count-Min sketch and HyperLogLog | 2.16 Randomised | CS | randomised-projection | | sequence | related | - |
Greedy set cover | 2.16 Randomised | CS | submodular-optimisation | hardness-by-reduction | discrete_set | instance | - |
Goemans–Williamson MAX-CUT | 2.16 Randomised | CS | - | convex-duality,hardness-by-reduction | graph | - | - |
Simulated annealing | 2.16 Randomised | CS | local-search-annealing | markov-stationary | discrete_set | instance | - |
Genetic algorithms, ant colony and particle swarm | 2.16 Randomised | CS | - | local-search-annealing | discrete_set | - | - |
Least squares | 2.17 Machine learning | CS | least-squares-regression | matrix-factorisation | continuous_function | instance | - |
Logistic regression | 2.17 Machine learning | CS | discrete-choice | gradient-descent | distribution | instance | - |
Perceptron | 2.17 Machine learning | CS | error-correction-learning | | continuous_function | instance | - |
Random forests and gradient boosting | 2.17 Machine learning | CS | - | online-regret-weights,generalisation-bound | discrete_set | - | - |
Principal component analysis | 2.17 Machine learning | CS | principal-components | matrix-factorisation | matrix | instance | - |
Hierarchical clustering and DBSCAN | 2.17 Machine learning | CS | clustering | | discrete_set | related | - |
Spectral clustering | 2.17 Machine learning | CS | network-laplacian | clustering | graph | instance | - |
t-SNE and UMAP | 2.17 Machine learning | CS | - | | distribution | - | - |
Hidden Markov models (Baum–Welch, Viterbi) | 2.17 Machine learning | CS | hidden-markov | message-passing,variational-approximation | sequence | instance | - |
Belief propagation | 2.17 Machine learning | CS | message-passing | | graph | instance | - |
Stochastic gradient descent | 2.17 Machine learning | CS | gradient-descent | monte-carlo | continuous_function | related | RC-gradient-descent | a2,a3
Backpropagation | 2.17 Machine learning | CS | adjoint-sensitivity | | continuous_function | instance | - |
Momentum, Nesterov, Adam and related optimisers | 2.17 Machine learning | CS | gradient-descent | | continuous_function | related | Stochastic gradient descent |
Dropout and batch normalisation | 2.17 Machine learning | CS | - | | continuous_function | - | - |
Convolutional, recurrent and residual networks | 2.17 Machine learning | CS | - | | continuous_function | - | - |
Value iteration and policy iteration | 2.17 Machine learning | CS | dynamic-programming | contraction-iteration | dynamical_system | instance | - |
Temporal-difference learning, Q-learning and SARSA | 2.17 Machine learning | CS | error-correction-learning | dynamic-programming | dynamical_system | related | Value iteration and policy iteration |
Policy gradients (REINFORCE, PPO) | 2.17 Machine learning | CS | monte-carlo | gradient-descent | distribution | related | Backpropagation |
AlphaGo and AlphaZero | 2.17 Machine learning | CS | - | explore-exploit,branch-and-bound | game | - | - |
Minimax with alpha–beta pruning | 2.17 Machine learning | CS | branch-and-bound | | game | instance | - |
Monte Carlo tree search (UCT) | 2.17 Machine learning | CS | explore-exploit | monte-carlo | game | related | - |
Resolution and unification | 2.17 Machine learning | CS | boolean-logic | | program | related | - |
DPLL and CDCL satisfiability solving | 2.17 Machine learning | CS | branch-and-bound | boolean-logic,hardness-by-reduction | discrete_set | instance | - |
AC-3 and STRIPS planning | 2.17 Machine learning | CS | - | | discrete_set | - | - |
Probabilistic roadmaps and RRT | 2.17 Machine learning | CS | - | monte-carlo | geometry | - | - |
word2vec | 2.17 Machine learning | CS | - | matrix-factorisation | matrix | - | - |
Variational autoencoders | 2.17 Machine learning | CS | variational-approximation | adjoint-sensitivity | distribution | instance | - | a1,a2,a3
Attention and the Transformer | 2.17 Machine learning | CS | - | | continuous_function | - | - |
GANs | 2.17 Machine learning | CS | - | nash-equilibrium | distribution | - | - |
Diffusion models | 2.17 Machine learning | CS | diffusion | | distribution | related | - |
LoRA fine-tuning | 2.17 Machine learning | CS | tensor-compression | | matrix | related | - |
Rasterisation, clipping and the Z-buffer | 2.18 Graphics | CS | - | | geometry | - | - |
Ray tracing and path tracing | 2.18 Graphics | CS | monte-carlo | | geometry | instance | - |
Metropolis light transport | 2.18 Graphics | CS | markov-stationary | monte-carlo | geometry | instance | Ray tracing and path tracing |
Marching cubes | 2.18 Graphics | CS | - | | geometry | - | - |
Hough transform | 2.18 Graphics | CS | - | | geometry | - | - |
RANSAC | 2.18 Graphics | CS | - | monte-carlo,least-squares-regression | geometry | - | - |
Canny edge detector and SIFT | 2.18 Graphics | CS | - | signal-detection | signal | - | - |
Shor's algorithm | 2.19 Quantum | CS | - | fourier-diagonalisation | number | - | - |
Grover's algorithm | 2.19 Quantum | CS | - | search-by-halving | discrete_set | - | RC-search-by-halving |
Quantum Fourier transform and phase estimation | 2.19 Quantum | CS | fourier-diagonalisation | | dynamical_system | related | - |
Hamiltonian simulation | 2.19 Quantum | CS | operator-splitting | | dynamical_system | related | - |
VQE and QAOA | 2.19 Quantum | CS | - | variational-approximation | dynamical_system | - | - |
Quantum error correction (Shor code, surface codes) | 2.19 Quantum | CS | error-detecting-codes | | sequence | related | - |
Euclidean algorithm | 3.1 Number theory | MA | lattice-reduction | | number | related | - |
Sieve of Eratosthenes | 3.1 Number theory | MA | - | | number | - | - |
Miller–Rabin and other probabilistic primality tests | 3.1 Number theory | MA | - | monte-carlo | number | - | - |
AKS primality test | 3.1 Number theory | MA | - | | number | - | - |
Factorisation (Pollard rho, quadratic sieve, number field sieve) | 3.1 Number theory | MA | - | | number | - | - |
LLL lattice reduction | 3.1 Number theory | MA | lattice-reduction | | lattice | instance | - |
PSLQ | 3.1 Number theory | MA | lattice-reduction | | lattice | related | LLL lattice reduction |
Gaussian elimination, LU and Cholesky | 3.2 Linear algebra | MA | matrix-factorisation | | matrix | instance | - |
QR decomposition (Gram–Schmidt, Householder, Givens) | 3.2 Linear algebra | MA | matrix-factorisation | | matrix | instance | - |
Power, inverse and Rayleigh-quotient iteration | 3.2 Linear algebra | MA | krylov-subspace | spectral-decomposition | matrix | related | - |
Singular value decomposition | 3.2 Linear algebra | MA | matrix-factorisation | principal-components | matrix | instance | - |
Randomised SVD | 3.2 Linear algebra | MA | randomised-projection | matrix-factorisation | matrix | instance | Singular value decomposition |
Jacobi, Gauss–Seidel and SOR iterations | 3.2 Linear algebra | MA | contraction-iteration | | matrix | instance | - |
Conjugate gradient, Lanczos and MINRES | 3.2 Linear algebra | MA | krylov-subspace | | matrix | instance | - |
GMRES, Arnoldi and BiCGSTAB | 3.2 Linear algebra | MA | krylov-subspace | | matrix | related | Conjugate gradient, Lanczos and MINRES | a1
Multigrid | 3.2 Linear algebra | MA | multiscale-coarsening | | matrix | instance | - |
Bisection | 3.3 Root finding | MA | search-by-halving | | continuous_function | instance | - |
Newton–Raphson | 3.3 Root finding | MA | newton-linearisation | | continuous_function | instance | - |
Secant, regula falsi and Brent's method | 3.3 Root finding | MA | newton-linearisation | search-by-halving | continuous_function | related | Newton–Raphson | a1,a2,a3
Fixed-point iteration | 3.3 Root finding | MA | contraction-iteration | | continuous_function | instance | - |
Newton–Cotes, Gaussian and adaptive quadrature | 3.4 Integration | MA | - | | continuous_function | - | - |
Monte Carlo and quasi-Monte Carlo integration | 3.4 Integration | MA | monte-carlo | | distribution | instance | - |
Automatic differentiation | 3.4 Integration | MA | adjoint-sensitivity | | continuous_function | instance | - |
Euler and Runge–Kutta methods | 3.5 ODE and PDE | MA | - | conditioning-and-stability | dynamical_system | - | - |
BDF and Gear's method | 3.5 ODE and PDE | MA | - | newton-linearisation | dynamical_system | - | - |
Störmer–Verlet and symplectic integrators | 3.5 ODE and PDE | MA | symplectic-integration | | dynamical_system | instance | - |
Finite differences and the CFL condition | 3.5 ODE and PDE | MA | - | wave-propagation,conditioning-and-stability | dynamical_system | - | - |
Crank–Nicolson and ADI | 3.5 ODE and PDE | MA | operator-splitting | diffusion | dynamical_system | related | - |
Finite element method | 3.5 ODE and PDE | MA | weak-formulation | | continuous_function | instance | - |
Spectral methods | 3.5 ODE and PDE | MA | fourier-diagonalisation | weak-formulation | continuous_function | related | - |
Level-set and fast-marching methods | 3.5 ODE and PDE | MA | - | shortest-path | continuous_function | - | - |
Polynomial and spline interpolation | 3.6 Interpolation | MA | - | spatial-interpolation | continuous_function | - | - |
Remez exchange algorithm | 3.6 Interpolation | MA | - | | continuous_function | - | - |
Radial basis functions and kriging | 3.6 Interpolation | MA | kernel-feature-lift | spatial-interpolation | continuous_function | instance | - |
Ellipsoid and interior-point methods | 3.7 Optimisation | MA | linear-allocation | newton-linearisation,convex-duality | continuous_function | instance | - |
Column generation, Dantzig–Wolfe and Benders decomposition | 3.7 Optimisation | MA | convex-duality | linear-allocation | continuous_function | related | - |
Frank–Wolfe, ADMM and proximal gradient | 3.7 Optimisation | MA | operator-splitting | gradient-descent | continuous_function | instance | - | a1,a2,a4
Gradient descent | 3.7 Optimisation | MA | gradient-descent | | continuous_function | instance | - |
BFGS and L-BFGS | 3.7 Optimisation | MA | newton-linearisation | | continuous_function | related | Newton–Raphson | a1,a2,a3
Gauss–Newton and Levenberg–Marquardt | 3.7 Optimisation | MA | newton-linearisation | least-squares-regression | continuous_function | related | Newton–Raphson | a1,a2,a3
Nelder–Mead and CMA-ES | 3.7 Optimisation | MA | - | local-search-annealing | continuous_function | - | - |
Bayesian optimisation | 3.7 Optimisation | MA | - | explore-exploit,kernel-feature-lift | continuous_function | - | - |
Branch and bound, cutting planes and branch-and-cut | 3.7 Optimisation | MA | branch-and-bound | linear-allocation | discrete_set | instance | - |
2-opt and Lin–Kernighan | 3.7 Optimisation | MA | local-search-annealing | | graph | related | - |
Wavelet transforms | 3.8 Transforms | MA | - | fourier-diagonalisation,multiscale-coarsening | signal | - | - |
Radon transform and filtered back-projection | 3.8 Transforms | MA | tomographic-inversion | fourier-diagonalisation | signal | instance | - |
Gröbner bases (Buchberger) | 3.9 Computer algebra | MA | - | | number | - | - |
Risch algorithm | 3.9 Computer algebra | MA | - | | continuous_function | - | - |
Polynomial factorisation (Berlekamp, Hensel, LLL) | 3.9 Computer algebra | MA | lattice-reduction | | number | related | - |
Todd–Coxeter, Schreier–Sims and Knuth–Bendix | 3.9 Computer algebra | MA | - | symmetry-groups | discrete_set | - | - |
Algorithm X with dancing links | 3.10 Combinatorics | MA | branch-and-bound | | discrete_set | related | - |
Rejection, inverse-transform and importance sampling | 3.11 Statistics | MA | monte-carlo | | distribution | instance | - |
Metropolis–Hastings and Gibbs sampling | 3.11 Statistics | MA | markov-stationary | monte-carlo | distribution | instance | RC-monte-carlo |
Hamiltonian Monte Carlo and NUTS | 3.11 Statistics | MA | markov-stationary | symplectic-integration | distribution | instance | Metropolis–Hastings and Gibbs sampling |
Particle filters | 3.11 Statistics | MA | monte-carlo | linear-gaussian-estimation,hidden-markov | distribution | related | Kalman filter |
Variational inference | 3.11 Statistics | MA | variational-approximation | | distribution | instance | - |
Maximum likelihood and IRLS | 3.11 Statistics | MA | - | newton-linearisation,least-squares-regression | distribution | - | - |
Lasso and LARS | 3.11 Statistics | MA | sparse-recovery | convex-duality | continuous_function | instance | - |
Box–Jenkins ARIMA | 3.11 Statistics | MA | autoregression | | sequence | instance | - |
Bootstrap, jackknife and permutation tests | 3.11 Statistics | MA | - | monte-carlo,RM-probability-sampling | distribution | - | - |
Benjamini–Hochberg procedure | 3.11 Statistics | MA | - | signal-detection | distribution | - | - |
Kaplan–Meier and Cox regression | 3.11 Statistics | MA | survival-hazard | | distribution | instance | - |
Glauber dynamics and cluster algorithms (Swendsen–Wang, Wolff) | 4.1 Monte Carlo | PH | markov-stationary | percolation-threshold | distribution | instance | Metropolis algorithm for Monte Carlo |
Umbrella sampling and Wang–Landau | 4.1 Monte Carlo | PH | monte-carlo | markov-stationary | distribution | related | - |
Kinetic Monte Carlo and the Gillespie algorithm | 4.1 Monte Carlo | PH | poisson-events | monte-carlo,mass-action | dynamical_system | instance | - |
Verlet and velocity Verlet integration | 4.2 Molecular dynamics | PH | symplectic-integration | | dynamical_system | instance | - |
SHAKE, RATTLE and LINCS constraints | 4.2 Molecular dynamics | PH | - | newton-linearisation | dynamical_system | - | - |
Thermostats and barostats (Nosé–Hoover, Langevin) | 4.2 Molecular dynamics | PH | symplectic-integration | | dynamical_system | related | Verlet and velocity Verlet integration | a2,a3
Ewald summation and particle-mesh Ewald | 4.2 Molecular dynamics | PH | fourier-diagonalisation | multiscale-coarsening | dynamical_system | related | - |
Replica exchange and metadynamics | 4.2 Molecular dynamics | PH | markov-stationary | | distribution | related | - |
Car–Parrinello molecular dynamics | 4.2 Molecular dynamics | PH | - | self-consistent-field,symplectic-integration | dynamical_system | - | - |
Barnes–Hut tree code | 4.3 N-body | PH | multiscale-coarsening | | dynamical_system | instance | - |
Particle–mesh and P3M | 4.3 N-body | PH | fourier-diagonalisation | multiscale-coarsening | dynamical_system | related | - |
Wisdom–Holman map | 4.3 N-body | PH | symplectic-integration | operator-splitting | dynamical_system | instance | - |
Smoothed particle hydrodynamics | 4.3 N-body | PH | - | | dynamical_system | - | - |
Hybrid Monte Carlo | 4.4 Lattice | PH | markov-stationary | symplectic-integration | distribution | instance | - |
Krylov and multigrid solvers for the Dirac operator | 4.4 Lattice | PH | krylov-subspace | multiscale-coarsening | matrix | related | - | a1
Lattice Boltzmann method | 4.4 Lattice | PH | - | | dynamical_system | - | - |
Hartree–Fock self-consistent field | 4.5 Electronic structure | PH | self-consistent-field | | dynamical_system | instance | - |
Coupled cluster and Møller–Plesset theory | 4.5 Electronic structure | PH | - | self-consistent-field | dynamical_system | - | Hartree–Fock self-consistent field |
Kohn–Sham density functional theory | 4.5 Electronic structure | PH | self-consistent-field | | dynamical_system | instance | - |
DIIS and Davidson diagonalisation | 4.5 Electronic structure | PH | krylov-subspace | self-consistent-field | matrix | related | - |
Exact diagonalisation (Lanczos) | 4.6 Many-body | PH | krylov-subspace | spectral-decomposition | matrix | related | - |
DMRG and matrix product states | 4.6 Many-body | PH | tensor-compression | | tensor | instance | - |
PEPS, MERA and tensor renormalisation | 4.6 Many-body | PH | tensor-compression | multiscale-coarsening | tensor | related | DMRG and matrix product states | a1,a2,a4
Quantum Monte Carlo | 4.6 Many-body | PH | monte-carlo | markov-stationary | distribution | related | - |
Dynamical mean-field theory | 4.6 Many-body | PH | self-consistent-field | | dynamical_system | instance | - |
Neural-network quantum states | 4.6 Many-body | PH | variational-approximation | | distribution | related | - |
Godunov's method and Riemann solvers | 4.7 Fluid dynamics | PH | shock-formation | | dynamical_system | instance | - |
MUSCL, TVD, PPM and WENO schemes | 4.7 Fluid dynamics | PH | shock-formation | | dynamical_system | related | Godunov's method and Riemann solvers |
Chorin projection, SIMPLE and PISO | 4.7 Fluid dynamics | PH | operator-splitting | | dynamical_system | instance | - | a1,a3
Turbulence models (LES, k–ε) | 4.7 Fluid dynamics | PH | - | multiscale-coarsening | dynamical_system | - | - |
Adaptive mesh refinement | 4.7 Fluid dynamics | PH | multiscale-coarsening | | dynamical_system | related | - |
Particle-in-cell | 4.8 Plasma | PH | - | self-consistent-field | dynamical_system | - | - |
Boris pusher | 4.8 Plasma | PH | symplectic-integration | | dynamical_system | related | - | a1,a2,a3
Matched filtering | 4.9 Signal analysis | PH | signal-detection | | signal | instance | - |
Wiener filter | 4.9 Signal analysis | PH | linear-gaussian-estimation | fourier-diagonalisation | signal | related | - |
Lomb–Scargle periodogram | 4.9 Signal analysis | PH | fourier-diagonalisation | least-squares-regression | signal | related | - |
CLEAN and Richardson–Lucy deconvolution | 4.9 Signal analysis | PH | - | sparse-recovery,tomographic-inversion | signal | - | - |
Maximum-entropy image reconstruction | 4.9 Signal analysis | PH | maximum-entropy | | signal | instance | - |
Nested sampling | 4.9 Signal analysis | PH | monte-carlo | bayes-update | distribution | related | - |
Nudged elastic band and string method | 5.1 Chemistry | CH | - | newton-linearisation | continuous_function | - | - |
Thermodynamic integration, free-energy perturbation and BAR | 5.1 Chemistry | CH | monte-carlo | | distribution | related | - |
Docking (DOCK, AutoDock, Vina) | 5.1 Chemistry | CH | - | local-search-annealing | geometry | - | - |
Morgan algorithm and canonical SMILES | 5.1 Chemistry | CH | - | counting-under-symmetry | graph | - | - |
Substructure search (Ullmann, VF2) | 5.1 Chemistry | CH | branch-and-bound | hardness-by-reduction | graph | related | - |
Fingerprints with Tanimoto similarity | 5.1 Chemistry | CH | - | randomised-projection | discrete_set | - | - |
Needleman–Wunsch and Smith–Waterman alignment | 5.2 Biology | BI | dynamic-programming | | sequence | instance | - |
FASTA and BLAST | 5.2 Biology | BI | - | dynamic-programming,extreme-value | sequence | - | Needleman–Wunsch and Smith–Waterman alignment |
Profile hidden Markov models (HMMER) | 5.2 Biology | BI | hidden-markov | message-passing | sequence | instance | - |
Multiple alignment (ClustalW, MAFFT, MUSCLE) | 5.2 Biology | BI | - | dynamic-programming,hardness-by-reduction | sequence | - | - |
Read mapping with the FM-index | 5.2 Biology | BI | - | | sequence | - | - |
De Bruijn graph assembly | 5.2 Biology | BI | - | | graph | - | - |
UPGMA and neighbour joining | 5.2 Biology | BI | clustering | RM-descent-reconstruction | graph | related | - |
Felsenstein's pruning algorithm | 5.2 Biology | BI | message-passing | | graph | instance | - |
Bayesian phylogenetics (MrBayes) | 5.2 Biology | BI | markov-stationary | bayes-update | distribution | instance | - |
RNA folding (Nussinov, Zuker) | 5.2 Biology | BI | dynamic-programming | formal-grammar | sequence | instance | - |
AlphaFold | 5.2 Biology | BI | - | | geometry | - | - |
Coalescent simulation | 5.2 Biology | BI | monte-carlo | | distribution | related | - |
Spectral transform and semi-Lagrangian methods | 5.3 Earth | EA | fourier-diagonalisation | operator-splitting | dynamical_system | related | - |
Empirical orthogonal functions | 5.3 Earth | EA | principal-components | matrix-factorisation | matrix | instance | - |
Optimal interpolation and 3D-Var | 5.3 Earth | EA | linear-gaussian-estimation | spatial-interpolation | dynamical_system | instance | - |
4D-Var | 5.3 Earth | EA | adjoint-sensitivity | linear-gaussian-estimation | dynamical_system | instance | - |
Ensemble Kalman filter | 5.3 Earth | EA | linear-gaussian-estimation | monte-carlo | dynamical_system | related | Kalman filter | a3,a4
Geiger's earthquake location | 5.3 Earth | EA | newton-linearisation | least-squares-regression | continuous_function | related | - | a1,a2,a3
Seismic migration and full-waveform inversion | 5.3 Earth | EA | adjoint-sensitivity | wave-propagation,tomographic-inversion | signal | instance | - |
Kriging | 5.3 Earth | EA | spatial-interpolation | kernel-feature-lift | continuous_function | instance | - |
PID control and Ziegler–Nichols tuning | 5.4 Engineering | EN | negative-feedback | | dynamical_system | instance | - |
LQR and H-infinity control | 5.4 Engineering | EN | variational-control | dynamic-programming | dynamical_system | instance | - |
Model predictive control | 5.4 Engineering | EN | variational-control | convex-duality | dynamical_system | related | LQR and H-infinity control |
Extended and unscented Kalman filters | 5.4 Engineering | EN | linear-gaussian-estimation | | dynamical_system | related | Kalman filter | a2,a3,a4
SLAM | 5.4 Engineering | EN | - | linear-gaussian-estimation,least-squares-regression | geometry | - | - |
Levinson–Durbin recursion | 5.4 Engineering | EN | autoregression | | signal | instance | - |
LMS and RLS adaptive filters | 5.4 Engineering | EN | error-correction-learning | gradient-descent | signal | instance | - |
Parks–McClellan filter design | 5.4 Engineering | EN | - | fourier-diagonalisation | signal | - | - |
MUSIC and ESPRIT | 5.4 Engineering | EN | - | spectral-decomposition | signal | - | - |
Newton–Raphson power flow | 5.4 Engineering | EN | newton-linearisation | | continuous_function | instance | - |
Gale–Shapley deferred acceptance | 5.5 Economics | EC | stable-matching | | discrete_set | instance | - |
Top trading cycles | 5.5 Economics | EC | - | stable-matching | graph | - | - |
Vickrey auction and VCG mechanism | 5.5 Economics | EC | auction | | game | instance | - |
Bertsekas's auction algorithm | 5.5 Economics | EC | augmenting-path-flow | convex-duality,optimal-transport | graph | related | - |
Fictitious play and Lemke–Howson | 5.5 Economics | EC | nash-equilibrium | | game | instance | - |
Regret matching and counterfactual regret minimisation | 5.5 Economics | EC | online-regret-weights | nash-equilibrium | game | instance | - |
Transportation problem | 5.5 Economics | EC | optimal-transport | linear-allocation | distribution | instance | - |
PERT and the critical path method | 5.5 Economics | BU | shortest-path | | graph | related | - |
Wagner–Whitin lot sizing | 5.5 Economics | BU | dynamic-programming | | sequence | instance | - |
Clarke–Wright vehicle routing | 5.5 Economics | BU | - | local-search-annealing,hardness-by-reduction | graph | - | - |
Binomial option pricing | 5.5 Economics | BU | dynamic-programming | diffusion | dynamical_system | instance | - |
Monte Carlo option pricing | 5.5 Economics | BU | monte-carlo | | distribution | instance | - |
Longstaff–Schwartz | 5.5 Economics | BU | optimal-stopping | monte-carlo,least-squares-regression | dynamical_system | instance | - |
"""


def core_id(short):
    return short if short[:3] in ("RC-", "RM-", "RW-") else "RC-" + short


def rows():
    cores = {core["id"]: core for core in rosetta.load(ROOT)}
    out, names = [], set()
    for number, line in enumerate(TABLE.strip().splitlines(), 1):
        parts = [part.strip() for part in line.split("|")]
        assert len(parts) == 9, (number, line)
        name, section, field, primary, secondary, kind, fit, parent, conditions = parts
        assert name not in names, name
        names.add(name)
        primary = None if primary == "-" else core_id(primary)
        secondary = [core_id(s.strip()) for s in secondary.split(",") if s.strip()]
        for cid in [primary] * bool(primary) + secondary:
            assert cid in cores, (name, cid)
        assert primary not in secondary and len(set(secondary)) == len(secondary), name
        assert (fit in ("instance", "related")) == (primary is not None) and fit in ("instance", "related", "-"), name
        if conditions:
            keys = [c.strip() for c in conditions.split(",")]
        elif fit == "instance":
            keys = [a["id"] for a in cores[primary]["assumptions"]]
        else:
            keys = []
        if primary:
            assert set(keys) <= {a["id"] for a in cores[primary]["assumptions"]}, name
        if parent != "-" and parent[:3] in ("RC-", "RM-"):
            assert parent in cores, (name, parent)
        out.append({"algorithm": name, "section": section, "field": field, "primary_core": primary, "secondary_cores": secondary,
                    "object_type": kind, "fit": None if fit == "-" else fit, "key_assumptions": keys,
                    "relaxed_from": None if parent == "-" else parent})
    for row in out:
        parent = row["relaxed_from"]
        assert parent is None or parent in cores or parent in names, (row["algorithm"], parent)
    return out


def pct(k, n):
    return f"{100 * k / n:.0f}%" if n else "n/a"


def summary(table):
    n = len(table)
    mapped = [r for r in table if r["primary_core"]]
    inst = [r for r in mapped if r["fit"] == "instance"]
    top = lambda label: [r for r in table if r["section"] == label]
    lines = ["# Coverage of the reference list of algorithms by the cores", "",
             "Generated by `python3 eval/algorithms/build_reference_map.py`. Do not edit by hand. Data: `eval/algorithms/reference_map.json`.", "",
             "The reference list is the owner's \"A Reference List of the Main Algorithms in Computer Science, Mathematics, Physics and the Other Sciences\". Each row of the map takes one entry, or one group of entries the list itself puts together, and names the core that holds its structure.", "",
             "## How to read the figures", "",
             "- **The mapping is one model's judgement.** It was made on 2 December 2026 from names and one-line descriptions. Nobody has checked it.",
             "- **Older cores were matched by name.** For the cores written before this branch, the match used the core's name, not a fresh reading of its conditions. Those rows are the least certain.",
             "- **The cores were written with this list in view.** Twenty of them were added to close gaps the list showed. So the coverage figure measures how far that work got. It is not an independent test of the catalogue.",
             "- **`instance`** means the algorithm is a case of the core and the core's guarantee speaks to it. **`related`** means it shares the structure but the guarantee does not cover it as stated.",
             "- **Unmapped is a finding.** A row with no primary core is an algorithm whose structure no core holds.",
             "- **Rows are not equal.** One row may stand for one algorithm or for a family. Percentages count rows.", "",
             "## Totals", "",
             f"- Rows: {n}.",
             f"- With a primary core: {len(mapped)} ({pct(len(mapped), n)}).",
             f"- Of those, an instance of the core: {len(inst)} ({pct(len(inst), n)} of all rows); related only: {len(mapped) - len(inst)}.",
             f"- With no primary core: {n - len(mapped)} ({pct(n - len(mapped), n)}).",
             f"- Distinct cores used as a primary: {len({r['primary_core'] for r in mapped})}.",
             f"- Rows recorded as a relaxation of a parent: {sum(r['relaxed_from'] is not None for r in table)}.", "",
             "## Published top-ten lists", "",
             "| List | Entries | With a primary core | Instance | No core |", "|---|---|---|---|---|"]
    for label in ("1 Dongarra–Sullivan", "1 Higham", "1 ICDM"):
        group = top(label)
        missing = "; ".join(r["algorithm"] for r in group if not r["primary_core"]) or "none"
        lines.append(f"| {label[2:]} | {len(group)} | {sum(bool(r['primary_core']) for r in group)} | {sum(r['fit'] == 'instance' for r in group)} | {missing} |")
    lines += ["", "The lists overlap, and each algorithm has one row. Higham's FFT, Krylov and simplex entries sit under the first list, and PageRank from the data-mining list sits under Higham's, so those two row counts are below ten.", "",
              "## By field", "", "| Field | Rows | With a primary core | Instance | No core |", "|---|---|---|---|---|"]
    for field in sorted({r["field"] for r in table}):
        group = [r for r in table if r["field"] == field]
        got = sum(bool(r["primary_core"]) for r in group)
        lines.append(f"| {field} | {len(group)} | {got} ({pct(got, len(group))}) | {sum(r['fit'] == 'instance' for r in group)} | {len(group) - got} |")
    lines += ["", "## By section of the list", "", "| Section | Rows | With a primary core | No core |", "|---|---|---|---|"]
    order = []
    for r in table:
        if r["section"] not in order:
            order.append(r["section"])
    for section in order:
        group = [r for r in table if r["section"] == section]
        got = sum(bool(r["primary_core"]) for r in group)
        lines.append(f"| {section} | {len(group)} | {got} | {len(group) - got} |")
    lines += ["", "## By kind of object", "", "| Object | Rows | With a primary core |", "|---|---|---|"]
    for kind, count in Counter(r["object_type"] for r in table).most_common():
        lines.append(f"| {kind} | {count} | {sum(bool(r['primary_core']) for r in table if r['object_type'] == kind)} |")
    lines += ["", "## Cores that hold the most rows", "", "| Core | As primary | As secondary |", "|---|---|---|"]
    primary = Counter(r["primary_core"] for r in mapped)
    secondary = Counter(c for r in table for c in r["secondary_cores"])
    for cid, count in primary.most_common(15):
        lines.append(f"| `{cid}` | {count} | {secondary.get(cid, 0)} |")
    lines += ["", "## Algorithms with no core", "",
              "These are the open holes the list shows. Several are whole families: symmetric and public-key cryptography, plain data structures, graph traversal, string matching, computational geometry, compiler construction, decision-tree learning, neural-network architectures, quadrature and time-stepping for differential equations.", ""]
    for section in order:
        missing = [r["algorithm"] for r in table if r["section"] == section and not r["primary_core"]]
        if missing:
            lines.append(f"- **{section}:** " + "; ".join(missing) + ".")
    lines += ["", "## What the table can and cannot support", "",
              "- It can support counts: which structures recur across fields, which fields lean on which cores, how often an algorithm is a relaxation of another.",
              "- It cannot yet support claims about importance. Rows are unweighted, and the list itself is one curated selection.",
              "- `key_assumptions` defaults to every condition of the primary core for an instance. Only rows with a stated subset were looked at one by one.",
              "- A second coder mapping the same list independently, with agreement measured, would be the next step before any statistics are published."]
    return "\n".join(lines) + "\n"


def main():
    table = rows()
    data = {"note": "Map from the owner's reference list of algorithms to cores. One model's judgement, 2 December 2026, unverified. Built by eval/algorithms/build_reference_map.py; edit the table there.",
            "generated_by": "claude-fable-5-2", "date": "2026-12-02", "status": "generated-unverified",
            "fields": ["algorithm", "section", "field", "primary_core", "secondary_cores", "object_type", "fit", "key_assumptions", "relaxed_from"],
            "rows": table}
    (ROOT / "eval/algorithms/reference_map.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "docs/ALGORITHMS_COVERAGE.md").write_text(summary(table), encoding="utf-8")
    mapped = sum(bool(r["primary_core"]) for r in table)
    print(f"{len(table)} rows, {mapped} with a primary core ({pct(mapped, len(table))})")


if __name__ == "__main__":
    main()
