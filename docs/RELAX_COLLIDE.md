# Relax and collide

Written 1 December 2026 on branch `v4-generative-rebuild`. Neither command calls a model.

## relax: drop a condition

    python3 taxonomy.py rosetta relax RC-diffusion --drop a2
    python3 taxonomy.py rosetta relax RC-wave-propagation --drop a1,a2

A core states a guarantee under conditions. `relax` drops one or more and reports four things:

1. the conditions that remain;
2. the guarantee that is no longer licensed (it is not shown false);
3. what is recorded to follow, from `rosetta/core_relations.json`;
4. the field uses where a dropped condition already fails or holds only roughly. In those fields the relaxed case is the live one.

A recorded result names the core that then applies, with its own conditions. Where no such core has been written, the entry says so and counts as an open hole.
If nothing is recorded for the drop, the output says that too.

`rosetta/core_relations.json` holds 30 relations. 13 point to a core and 17 are open holes.
All were written from general knowledge with no source open. Each is `generated-unverified`.
`scripts/check.py` rejects a relation that names an unknown core or condition, points a core at itself, or repeats another.

## collide: two cores side by side

    python3 taxonomy.py rosetta collide RC-topological-defects RC-reaction-diffusion-patterns

It reports the fields where both cores are used, their conditions, and the fields where only one is used.
Each one-sided field becomes a question for a person: does the other structure apply there, and under which conditions?
Where a toolkit card in that field already links to the missing core, the card's tool is listed as a hint.
Nothing is inferred. A question is not a claim.

## New mathematics cores

`rosetta/cores_mathematics.json` adds 13 object cores with 46 field uses.

| Core | MSC class | Subject |
|---|---|---|
| RC-topological-defects | 55 | defects in ordered media, by homotopy class |
| RC-vector-field-index | 57 | index sum of a direction field on a closed surface |
| RC-total-curvature | 53 | total curvature fixed by topology |
| RC-holonomy | 53 | geometric change after a closed cycle |
| RC-shock-formation | 35 | steepening and shocks in a conservation law |
| RC-soliton | 35 | solitary waves |
| RC-spectral-decomposition | 47 | modes of a self-adjoint operator |
| RC-weak-formulation | 46 | weak form of a linear boundary-value problem |
| RC-group-representation | 22 | states under a symmetry group |
| RC-noether-conservation | 70 | conserved quantities from symmetries |
| RC-lattice-fixed-point | 06 | fixed points on a complete lattice |
| RC-universal-construction | 18 | objects defined by a universal property |
| RC-linking-number | 57 | linking, twist and writhe |

Each core names one to three textbooks or papers in its `sources`. Every reference was given from memory.
No book was opened, so chapter numbers and statements are unchecked and each entry says `UNVERIFIED`.
All 13 cores are `draft`. They have had no audit, including no self-audit. They are ready for an independent one.

Two biology uses are marked speculative and say why: orientation defects on closed epithelia, and the soliton proposal for the nerve impulse.
The second states that the accepted account is the Hodgkin–Huxley model.

Totals are now 115 cores, 560 field uses, 811 card links and 863 derived edges.
Link rules for the new cores matched 57 card tools. I read every match and removed four wrong ones before saving the rules.

## Algorithm relations (2 December 2026)

`scripts/add_algorithm_relations.py` added 56 relations for the 34 algorithm cores. The file now holds 86 relations: 37 lead to another core and 49 are open holes. All are from memory and `generated-unverified`.

A relation records what follows when a stated condition is dropped. Two transitions that were asked for are not of that kind, so they are not recorded as relations:

- **Entropic (Sinkhorn) transport.** It adds a penalty to make the transport problem cheaper to solve. No condition of `RC-optimal-transport` is dropped.
- **Random features for kernel methods.** It approximates the kernel to save cost. The representer theorem's conditions still hold.

Both are approximations made for speed. Recording them would need a different kind of link from "drop a condition".
