# Links from toolkit cards to cores

Built 1 December 2026 by `scripts/build_card_links.py` from `rosetta/link_rules.json`. No model was used.

## What a link is
A link says that a tool on a toolkit card is an instance or a direct application of a formal core.
Links are made by explicit rules: each core has a list of patterns tested against the tool's name.
Every link records the rule that made it and is marked `generated-unverified`.

## Counts
- 574 links, covering 570 of 4023 tool entries (14%).
- 57 of 58 cores have at least one linked tool. 42 cores have linked tools in three or more fields.
- Most tools link to no core. That is expected: there are 58 cores and about 3,000 distinct tools.

| Field | Tool entries | Linked | Share |
|---|---:|---:|---:|
| RE | 8 | 5 | 62% |
| HI | 39 | 18 | 46% |
| LN | 10 | 4 | 40% |
| MD | 53 | 14 | 26% |
| LA | 19 | 5 | 26% |
| AG | 80 | 20 | 25% |
| EN | 453 | 110 | 24% |
| PL | 72 | 16 | 22% |
| EV | 105 | 23 | 22% |
| AR | 30 | 6 | 20% |
| BI | 213 | 39 | 18% |
| CS | 140 | 25 | 18% |
| ED | 122 | 21 | 17% |
| BU | 183 | 25 | 14% |
| PO | 22 | 3 | 14% |
| EA | 153 | 20 | 13% |
| EC | 259 | 29 | 11% |
| MS | 178 | 19 | 11% |
| PH | 506 | 54 | 11% |
| IS | 75 | 7 | 9% |
| CH | 141 | 12 | 9% |
| MA | 1045 | 87 | 8% |
| ST | 27 | 2 | 7% |
| DE | 90 | 6 | 7% |

Indigenous knowledge cards carry no tools, so they have no links.

## Precision (are the links right?)
80 links were drawn at random (seed `20261203`) from the 566 links of the second rule draft and judged by reading each tool name against its core.

- Right: 76 of 80 (95%, Wilson 95% 88% to 98%).
- Wrong: 4. "Kalman rank condition" (twice) is a controllability test, not filtering. "Fourier's law of heat conduction" is diffusion, not Fourier analysis. "Phylogenetically independent contrasts" uses a tree and does not reconstruct one.

All four were then fixed in the rules. The figure describes the links before those fixes.
An earlier first draft had many more false matches, such as "quadratic" matching the field-sampling word "quadrat". Those were removed before the sample was drawn.

## Recall (what do the rules miss?)
70 unlinked tools were drawn at random (seed `20261204`) and judged for whether an existing core plainly applies.

- 4 of 70 should have been linked (6%, Wilson 95% 2% to 14%): tidal harmonic analysis, the sampling theorem, watermark dating and an accounting standard.
- Scaled to the unlinked tools, that suggests roughly 200 missing links against 574 found, so recall is perhaps 70% to 75%. The interval on that estimate is wide.

Rules for those four were added afterwards.

## Limits
- **The judge was the rule writer.** Both samples were judged by the model that wrote the rules, by reading tool names only. Nobody checked a source.
- **Names only.** A rule sees the tool's name, not what it does. A tool with an unusual name is missed; a name shared by two different ideas can mislink.
- **A link is not a full binding.** It does not say what fills each role or which assumptions hold. Those live in the core's bindings.
- **Cards are drafts.** A link inherits any error in the card it points to.

## Use
```
python3 taxonomy.py rosetta links RC-diffusion           # tools linked to a core, by field
python3 taxonomy.py rosetta bridge <card id>             # from a card's tools to the same structure elsewhere
python3 scripts/build_card_links.py --report             # rebuild and list what each core matched
```
