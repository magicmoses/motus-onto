# Scope check (cardinal rule) — pre-H3

Every class/property in `output/ontology.ttl` traced against the **frozen CQ-set** (entity memory).
Posture: **aggressive** (`preferences.md`). Checker ≠ builder — this flags; the modeling-agent removes.

## Classes (18) — all trace ✓
| Class | Serving CQ |
|---|---|
| Paper | CQ1–6, 11–19 |
| Activity | CQ8, CQ10 (domain of `primarilyLoads`, queried generically) |
| Sport | CQ1, 8, 9, 18, 21 |
| SportSubcategory | CQ21 |
| MovementPractice | CQ5, CQ22 |
| BodyRegion | CQ2, 6, 7, 8, 9, 10, 11 |
| Muscle | CQ7 |
| Topic | CQ3, 6, 10, 11, 13, 18, 20 |
| TopicCategory | CQ20 |
| ResearchDimension | CQ4 |
| EvidenceLevel | CQ12, CQ13 |
| StudyType | CQ12 |
| Population | CQ12 |
| Enrichment | CQ14–17 |
| TagAssertion | CQ14, CQ17 |
| EnrichmentStatus | CQ15, CQ16 |
| User | CQ18, CQ19 |
| Save | CQ19 |

## Object properties (20) — 19 trace ✓, 1 borderline
| Property | Serving CQ |
|---|---|
| taggedWithSport / Region / Topic / Dimension / Practice | CQ1 / CQ2 / CQ3 / CQ4 / CQ5 (+ CQ6, 11, 13, 18) |
| comprisesMuscle | CQ7 |
| primarilyLoads | CQ8, CQ10 |
| injuryProneRegion | CQ9 |
| hasEvidenceLevel / hasStudyType / hasPopulation | CQ12 (+CQ13) |
| hasEnrichment | CQ14–17 |
| enrichmentStatus | CQ15, CQ16 |
| fromEnrichment / assertedConcept | CQ14, CQ17 |
| primarySport / interestedInTopic | CQ18 |
| saved / savedPaper | CQ19 |
| **hasTag** | **⚠ borderline** — super-property of the 5 `taggedWith*`. No CQ *query* uses it (they use the specific sub-properties); it only groups them semantically. Aggressive posture → candidate to **cut**. Keep only if you want generic "any-tag" queries later. |

## Datatype properties (3) — 2 trace ✓, 1 retained-by-decision
| Property | Serving CQ |
|---|---|
| confidence | CQ14, CQ17 |
| listName | CQ19 |
| **doi** | **no CQ** — but **kept deliberately at H2** as the minimal identification id (a Paper needs a stable identifier). Not an accidental orphan. Same applies to `dcterms:title` / `rdfs:label` (identification). |

## Verdict
- **No accidental orphans.** The model is tight: 17/18 classes and all relations are CQ-driven.
- **One borderline:** `hasTag` (organizing super-property, no query). Recommend **cut** under the
  aggressive posture, unless you want it for future generic tag queries — **your call at H3**.
- **One deliberate retention:** `doi` (+ title/label) — identification, approved at H2. Confirm at H3.
- Reused-term references (`skos:*`, `dcterms:date/title`, `prov:Agent/wasAttributedTo`,
  `obo:UBERON_*`) all serve CQs (CQ5/20/21/22 taxonomy; CQ6 date; CQ14 agent; CQ7 muscle alignment).
