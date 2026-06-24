# Gap report — refinement cycle 1

**Source:** H4 evaluation + scope-check. **Type:** gap_report (triggers /refine).

## Gap: 5 body regions have no `comprisesMuscle` assertions

`knees`, `ankles`, `achilles`, `it_band`, `foot` are in the ontology and load/injury-prone relations
reference them, but `comprisesMuscle` is empty for all five. CQ7 ("which muscles/structures does a body
region comprise?") returns nothing for these regions.

**Root cause:** these are joint/connective-tissue regions, not muscle groups. Their relevant anatomical
structures are tendons, ligaments, fascia, cartilage — not skeletal muscles. The current range of
`comprisesMuscle` is `mts:Muscle`, which excludes these.

## Proposed fix (minimal)
- Add `mts:AnatomicalStructure` as a superclass of `mts:Muscle` (broadens the concept, keeps the muscle layer intact).
- Change `comprisesMuscle` range to `mts:AnatomicalStructure`; update its label to "comprises anatomical structure".
- Add the following as `mts:AnatomicalStructure` individuals (from glossary + domain notes):
  - knees → patellofemoral cartilage · MCL · LCL
  - ankles → anterior talofibular ligament · calcaneal tendon insertion
  - achilles → achilles tendon
  - it_band → iliotibial band · TFL (already declared as a Muscle individual — retype as AnatomicalStructure)
  - foot → plantar fascia · metatarsals
- CQ7 SPARQL variable renamed `?muscle` → `?structure`; query stays valid (same property).

## New CQ needed? NO.
CQ7 already asks "which muscles does a body region comprise?" — broadening the range to
`AnatomicalStructure` answers the spirit of the question for these regions without changing its
human-readable text. No new CQ required; scope holds.
