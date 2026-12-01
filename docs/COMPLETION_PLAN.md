# Plan to complete Taxonomy

Prepared 1 December 2026. Status: proposal for Chris's decision.
Figures are measured on `v4-generative` (`75b7f23`) and `v4-content` (`296e65e`) unless marked (UNVERIFIED).

## 1. Governing thought

Taxonomy is complete when every layer is drafted for all 25 fields, every layer has a measured error rate,
and the layers are joined so that one query can travel from a problem to a tool in another field.
Drafting is nearly done. Joining the layers and measuring them is the remaining work. Specialist review comes after, field by field.

## 2. What "complete" means

Three levels, applied to every layer. A layer never skips a level.

| Level | Meaning | Who can do it |
|---|---|---|
| **Drafted** | The content exists for all 25 fields and passes validation | A model, in session |
| **Audited** | A random sample is checked against cited sources and the error rate is published | A model with sources; better, a second independent model or person |
| **Reviewed** | A field specialist has checked the field's content and signed it | People only |

**Proposed definition of done for version 4.0:** every layer Drafted and Audited, with the Reviewed status shown per field.
Reviewed status then accrues release by release. Claiming more than this would not be true.

## 3. The layers today

| Layer | Drafted | Audited | Reviewed | Gap to close |
|---|---|---|---|---|
| Pyramids (25) | 23 at depth; IK and MA thin | No | No | Deepen MA; audit the 148 `UNVERIFIED` claims; IK waits for Māori-led review |
| Registry | 2,003 IDs; mathematics absent | Checks pass | n/a | Register 34 mathematics rows |
| Subfield maps | 25 fields, 307,561 nodes | n/a | n/a | Licence audit; fix 7 duplicate node ids |
| Lens cards | 149 | No | No | 24 cards have an empty "what breaks it" list |
| Toolkit cards, level 1 | 1,217 | Sampled | No | Merge PR #21 |
| Toolkit cards, level 2 | 7,078 | Mathematics in full; other fields sampled | No | Settle 148 "not confirmed" tools; audit the 607 local-model cards |
| Formal cores | 12 | No | No | **The largest gap.** About 150 object cores, plus method and warrant cores |
| Correspondence edges | 188 (432 once PR #21 lands) | No | No | Regenerate from the new cores |
| Engine | Find, translate, holes, distance, transfer | 300 tests | n/a | Cross-field Connect; link cards to cores |
| Evidence | One pre-registered experiment | n/a | n/a | Retrodiction benchmark; second experiment |

## 4. Scope decisions that bound the work

Without these the work has no end.

1. **Toolkit cards stop at level 2.** The primary maps hold 1,217 nodes at level 1 and 7,085 at level 2, then 102,675 below.
   The lower levels are index terms such as place names and species. Tools attach at level 2.
2. **Cards without tools are acceptable** where the node is a catalogue heading. 5,172 level-2 cards are of this kind.
   The gap worth closing is specialist classes where no tool could be stated with confidence.
3. **Cores are selective.** A core needs established uses in at least three fields. Most mathematics classes will not qualify.
4. **Three kinds of core, not one.** The Standard already defines seven shared method roles (M1 to M7) and thirteen warrant types (W1 to W13).
   These are the natural second and third "scripts" of the stone. Method cores hang from M1 to M7; warrant cores from W1 to W12.
   W13, tradition-internal authority, is never transferred. This serves history, law and the arts without forcing them into mathematics.
5. **Indigenous knowledge is out of scope for drafting.** It stays provisional until the Māori-led review, which is Chris's action.

## 5. Phases

Effort is given in working sessions of a few hours. These are estimates, not promises. Cowork drafted 8,232 cards in about a week.

### Phase A: land and close the small gaps (2 to 3 sessions)
- Merge PR #21 into `v4-generative` (Chris).
- Register mathematics: 34 rows, after approval.
- Deepen the mathematics pyramid to the depth of the others, with every theorem's hypotheses (R5).
- Fill the 24 empty "what breaks it" lists in the lens cards.
- Fix the duplicate map node ids and the remaining faults in the drafting script.
- **Done when** every field has a pyramid at depth, registry rows, complete lens cards and level-2 toolkit cards. IK excepted.

### Phase B: cores, the Rosetta layer proper (6 to 10 sessions)
- Extend the core schema with a `face` (object, method, warrant). Needs Chris's approval.
- **Object cores:** work through the 453 mathematics level-2 cards that carry tools. Keep those with real uses in three or more fields. Target about 150.
- **Method cores:** one family per shared method role, M1 to M7. Target about 40.
- **Warrant cores:** one family per warrant type, W1 to W12. Target about 25.
- **Link cards to cores.** Each toolkit tool that instantiates a core points to it. This join is what lets a query cross fields.
- Regenerate derived edges.
- **Done when** every field except IK has at least five bindings, and the share of tools linked to a core is reported per field.

### Phase C: the engine reads all of it (3 to 4 sessions)
- Cross-field Connect: rank tools across all 25 fields by signature, core and lineage distance.
- `relax` (drop one assumption, find what survives) and `compose` (one core specialises another).
- A single entry point: problem in, cores and cross-field tools out, with conditions checked and status shown.
- A local MCP server exposing the operations. No deployment.
- **Done when** one command takes a stated problem to ranked tools in other fields, with provenance on every item.

### Phase D: measure it (5 to 8 sessions, plus people)
- **Audit every layer** by random sample against cited sources: pyramids' `UNVERIFIED` claims, lens cards, level-1 cards, the 607 local-model cards, cores.
  The local models scored 58% on a hypothesis-checking test, close to chance, so they cannot serve as auditors.
- **Retrodiction benchmark** with the three baselines and a signature-only arm. The held-out set must be written by someone who has not seen the cards.
- **Second pre-registered FLASH study:** assumption lists taken from the cores, a nonlinear plant, and lists written by someone who has not seen the code.
- **Blind usefulness study**, if reviewers are available.
- **Done when** every layer has a published error rate, and the benchmark reports results against all baselines, including any it loses to.

### Phase E: review and release (ongoing)
- One specialist per field reviews that field's pyramid, cards and bindings. Fields are marked Reviewed one at a time.
- Māori-led review of IK.
- Licence audit of every imported scheme, and a licence file. Several maps are non-commercial or no-derivatives.
- Pinned dependency versions; the experiment in CI; versioned release with a changelog.
- Technical report, revision 3.
- **Done when** version 4.0 is tagged with a per-field status table.

## 6. Order and dependencies

A, then B. C can begin once B has about 50 cores. D's audits can run alongside B and C; D's benchmark needs C.
E's licence audit can start at once and is the item most likely to delay a release.

## 7. Risks

| Risk | Consequence | Response |
|---|---|---|
| No specialists available | Nothing reaches Reviewed | Release at Audited, with the status stated plainly |
| Cores written to fit the benchmark | Contaminated evaluation | Core authors never see bench files; the held-out set is independent |
| Volume mistaken for quality | 8,295 cards read as 8,295 verified cards | Every count is published beside its error rate |
| Licences block release | Maps cannot be distributed | Core depends only on open schemes; others are optional add-ons |
| Humanities forced into mathematical cores | False analogies | Method and warrant cores (scope decision 4) |
| Scope creep below level 2 | The work never ends | Scope decision 1 |

## 8. Decisions for Chris

1. Is "Drafted and Audited, with Reviewed shown per field" the right definition of done for 4.0?
2. Approve the 34 mathematics registry rows, and say whether `MA.M.H` gets a row.
3. Approve the `face` field so that method and warrant cores can be written.
4. Merge PR #21, or say what should change first.
5. Who writes the independent held-out benchmark set and the independent assumption lists?
6. Which fields have a reviewer in sight, so that those are scheduled first?
7. How should the licence question be handled, and by whom?
