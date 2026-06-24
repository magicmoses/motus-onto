# Evaluation report — fitness for purpose

**Artifact:** `output/ontology.ttl` (+ `output/examples.ttl`) · v0.1.0 · profile EL · provenance L2
**Discipline:** scores are reported, never optimised toward (Goodhart). Qualitative dimensions are
model-judged — **not ground truth** (Limitation 1). Pairs with `validation_report.md` for gate **H4**.

---

## 1. CQ coverage — **22/22 · 100%**

Every frozen CQ returns ≥1 result against the ontology + example ABox.

| CQ | Theme | Result rows | Status |
|---|---|---|---|
| CQ1 | A — Discovery | 1 | ✓ |
| CQ2 | A — Discovery | 1 | ✓ |
| CQ3 | A — Discovery | 1 | ✓ |
| CQ4 | A — Discovery | 1 | ✓ |
| CQ5 | A — Discovery | 1 | ✓ |
| CQ6 | A — Discovery | 1 | ✓ |
| CQ7 | B — Anatomy | 2 | ✓ |
| CQ8 | B — Anatomy | 6 | ✓ |
| CQ9 | B — Anatomy | 3 | ✓ |
| CQ10 | B — Anatomy | 5 | ✓ |
| CQ11 | B — Anatomy | 1 | ✓ |
| CQ12 | C — Evidence | 1 | ✓ |
| CQ13 | C — Evidence | 1 | ✓ |
| CQ14 | D — Provenance | 3 | ✓ |
| CQ15 | D — Provenance | 1 | ✓ |
| CQ16 | D — Provenance | 1 | ✓ |
| CQ17 | D — Provenance | 1 | ✓ |
| CQ18 | E — Personalization | 1 | ✓ |
| CQ19 | E — Personalization | 1 | ✓ |
| CQ20 | F — Taxonomy | 1 | ✓ |
| CQ21 | F — Taxonomy | 6 | ✓ |
| CQ22 | F — Taxonomy | 5 | ✓ |

**Caveat (Limitation 1):** 100% coverage against the example ABox confirms the ontology *answers its
own questions*. It cannot confirm those were the right questions, nor that the model matches reality.
External correctness remains a human/domain-expert judgment.

---

## 2. Structural metrics

| Metric | Value | Note |
|---|---|---|
| Classes (TBox) | 18 | All CQ-motivated; no orphans (scope-check confirmed) |
| Object properties | 20 | All with domain + range declared |
| Datatype properties | 3 | `confidence`, `listName`, `doi` |
| Class : property ratio | 18 : 23 (0.78) | Typical for a vocabulary-heavy ontology with a slim TBox |
| Max subclass depth (under skos:Concept) | 2 | Activity → Sport/MovementPractice; keeps EL tractable |
| Avg children per parent (breadth) | 4.67 | Wide, shallow — correct for a faceted-discovery model |
| Named individuals (controlled vocabulary) | 139 | 6 sports, 14 subcategories, 13 practices, 17 regions, 20 muscles, 31 topics + 7 categories, 6 dimensions, 4 evidence levels, 7 study types, 5 populations, 7 statuses, 1 agent |
| Relations (obj props with domain+range) | 20 / 20 | 100% — no property left unanchored |

**Shape assessment:** the wide-shallow profile is structurally correct for this use case — it is a
faceted discovery and provenance model, not a deep taxonomy. Depth-2 keeps EL reasoning tractable.

---

## 3. Quality dimensions *(model-judged heuristic — not ground truth)*

**Accuracy** — *HIGH (with caveat).* All concepts trace to the input pack and the 22 frozen CQs; no
domain knowledge was invented. The sport↔region mappings and anatomy hierarchy come directly from
`04-domain-notes.md` and `03-glossary-and-taxonomies.md`. The one known gap — muscles for joint/
structure regions (knees, ankles, achilles, it_band, foot) — is an honest absence, not a wrong
assertion. Uberon alignment for 7 muscles was verified against EBI OLS.

**Completeness** — *MEDIUM-HIGH.* All 22 CQs are answerable. Known missing: (a) the remaining ~13
muscle Uberon alignments (not needed to answer CQ7, but refinement would improve the anatomy layer);
(b) no inverse properties declared (`Sport` → "which papers tagged with this sport?" is answered by
CQ1 from the Paper side; no inverse needed for the CQs). No CQ is blocked.

**Conciseness** — *HIGH.* Aggressive scoping held: 18 classes and 23 properties, all CQ-motivated.
`hasTag` was retained as a grouping super-property and `doi`/`rdfs:label` as minimal identification —
both deliberate H2/H3 decisions, not accidental bloat. Pipeline-policy rules are excluded.

**Consistency** — *HIGH.* Confirmed by owlrl: no clash, 0 `owl:Nothing` instances, disjointness
Sport ∩ MovementPractice = 0. SHACL conforms. No contradictory domain/range declarations found.

**Clarity** — *HIGH.* Every class and property has `rdfs:label` + `rdfs:comment` (one-sentence
definition). Naming follows conventions: `UpperCamelCase` classes, `lowerCamelCase` properties.
SKOS `prefLabel` on all individuals. The TagAssertion pattern is documented (why n-ary, not RDF-star).

---

## 4. OntoClean *(the one non-circular signal)*

OntoClean meta-properties for the main class hierarchy. Rigidity (R/A/+R), identity (~I/+I), unity (+U/~U).

| Class | Rigidity | Identity | Unity | Issues |
|---|---|---|---|---|
| **Paper** | +R (rigid) | +I (DOI identifies) | +U | — |
| **Activity** | +R | ~I (abstract grouper) | ~U | Abstract superclass only; no direct instances. |
| **Sport** | +R | +I (name identifies) | +U | — |
| **MovementPractice** | +R | +I | +U | — |
| **SportSubcategory** | +R | +I (name + parent) | +U | — |
| **BodyRegion** | +R | +I (mesh name) | +U | — |
| **Muscle** | +R | +I (anatomical name) | +U | — |
| **Topic** | +R | +I | +U | — |
| **TopicCategory** | +R | +I | +U | — |
| **ResearchDimension** | +R | +I | +U | — |
| **EvidenceLevel** | +R | +I (ordinal grade) | +U | — |
| **StudyType** | +R | +I | +U | — |
| **Population** | +R | +I | +U | — |
| **Enrichment** | +R | +I (paper + timestamp) | +U | Dependent identity — exists only relative to a Paper. Not modelled as a formal part (correct: it is an annotation, not a component). |
| **TagAssertion** | +R | ~I | +U | Identity is compositionally relative to Enrichment + assertedConcept. Acceptable for a reification node. |
| **EnrichmentStatus** | +R | +I (name) | +U | — |
| **User** | +R | +I (account) | +U | — |
| **Save** | AR (anti-rigid) | ~I | ~U | **One flag:** Save is anti-rigid — an entity ceases to be a Save if the user removes it. This is correct (it represents a transient action/relation), but worth noting: it could also be modelled as an n-ary relation rather than a class. No CQ requires the reified form to disappear, so keeping it as a class is justified. |

**Taxonomy structural check:**
- Sport and MovementPractice both subclass Activity — correct: they share the `primarilyLoads` property
  domain, but are disjoint kinds. No rigidity violation.
- All value classes (EvidenceLevel, StudyType, etc.) are rigid; their individuals are enumerated
  constants — correct.
- No rigid class subclasses an anti-rigid one (the one classic OntoClean error). ✓

**One genuine note:** `Save` is anti-rigid but the class itself is retained for CQ19 (`listName` must
attach somewhere). No structural fix needed; worth flagging for a future refinement if Save semantics
are tightened.

---

## 5. Downstream-task evaluation *(named slot — not filled here)*

```
DOWNSTREAM_TASK_EVAL_SLOT
Purpose: attach a domain/application-layer evaluation here at Stage-2.
Examples: precision/recall of paper retrieval for a test user profile (CQ17/18);
          accuracy of anatomy navigation (CQ7/CQ8 vs. ground-truth region clicks);
          curator productivity on the enrichment review queue (CQ15/16).
This slot is intentionally empty in the framework core (domain-agnostic invariant).
```

---

## Summary

| Dimension | Result |
|---|---|
| CQ coverage | **22/22 · 100%** |
| Reasoner (owlrl fallback) | **PASS** (ELK not run — see validation report) |
| SHACL | **PASS** (conforms=True) |
| Structural shape | Wide-shallow, correct for faceted discovery |
| Quality (model-judged) | High accuracy · medium-high completeness · high conciseness/consistency/clarity |
| OntoClean | No rigid-under-anti-rigid violations; `Save` anti-rigidity noted (acceptable) |
| Known gaps | ~13 muscle Uberon alignments pending; joint/structure regions have no `comprisesMuscle` assertions |
