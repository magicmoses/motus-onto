# ORSD — Ontology Requirements Specification Document

**Project:** Motus — endurance sports-science research-discovery ontology
**Status:** DRAFT — pending gate **H1** (CQ-set freeze). Nothing is modeled before acceptance.
**Date:** 2026-06-12 · revised after first H1 feedback.

---

## 1. Purpose
Make explicit and queryable the domain structure that today lives implicitly inside Postgres `text[]`
arrays and pipeline code: which sports load which muscles, how anatomy nests, how topics are
categorised, and **how trustworthy each LLM-assigned tag is**. The ontology is a conceptual model for
**evidence discovery and provenance-aware querying** over a corpus of scientific papers — not a data
store, not a coaching engine.

## 2. Scope
- **In scope:** the conceptual model — Paper and its scholarly metadata; the LLM **Enrichment**
  (annotation) with confidence + verification status; the controlled vocabularies (sports + subcategories,
  movement practices + categories, body regions + muscles, topics + categories, research dimensions,
  evidence levels, study types, population, sources); the activity↔region relations (primary load +
  injury-prone); the anatomy nesting; and the personalization relations (user →
  sport/distances/interests/saved papers).
- **Out of scope (this version):** full paper text / paywalled content (never stored); instance data
  loading (Stage-2); the running pipeline, credentials, and feed-ranking **policy** — hard-reject /
  priority-boost rules are mechanics, not domain concepts (**confirmed out at H1**).
- **Domain constraint (from input):** endurance sports only; papers since 2018.
- **Enum decision (H1):** `inline_skating` is **dropped** (not in current version). Sports: running,
  cycling, rowing, skiing, hyrox, triathlon.

## 3. Proposed language & profile *(confirmed at H2, not here)*
- **Language:** OWL 2, serialised to Turtle (`output/ontology.ttl`).
- **Profile (proposed):** **EL** default (`preferences.md`) — the model is largely taxonomic
  (subsumption, simple object properties, enumerated value classes). To be confirmed at H2; the
  provenance pattern (below) may interact with the profile choice.
- **Provenance (proposed):** **L2 — statement-level + confidence** (`provenance-policy.md`). The input's
  per-field confidence + verification lifecycle is exactly the L2 case (audit LLM assertions). Confirmed
  at H2.

## 4. Intended users & uses
| User | Use |
|---|---|
| **Athlete** (hobby/elite) | discover papers by sport / movement practice / body region / topic; personalized feed; save lists; explore from the 3D anatomy model |
| **Researcher / sports scientist** | filter by evidence level, study type, population, and cross-cutting research dimensions; judge tag trust |
| **Curator** | review the enrichment queue (needs_review / flagged); inspect per-field confidence + status |
| **Platform (downstream)** | back the discovery, anatomy-navigation, and personalization features with a validated, queryable model |

## 5. Competency Questions (22 CQs · 6 themes)

> Each CQ is testable by the SPARQL template beneath it. **Templates are the later evaluation** (`/eval`
> runs them for CQ-coverage). Property/class names in `⟨angle brackets⟩` are **placeholders the
> modeling-agent supplies**; the `mts:` namespace is provisional. Provenance-dependent templates
> (Theme D) assume the L2 annotation pattern chosen at H2 — exact syntax (RDF-star vs. annotation
> object) is finalised then.

```sparql
PREFIX mts:     <http://example.org/motus#>      # provisional; finalised by modeling-agent
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos:    <http://www.w3.org/2004/02/skos/core#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX xsd:     <http://www.w3.org/2001/XMLSchema#>
```

### Theme A — Faceted discovery  *(← S1, S6, S8)*
**CQ1 — Which papers are tagged with a given sport?**
```sparql
SELECT ?paper WHERE { ?paper a mts:Paper ; ⟨mts:taggedWithSport⟩ mts:Running . }
```
**CQ2 — Which papers concern a given body region?**
```sparql
SELECT ?paper WHERE { ?paper a mts:Paper ; ⟨mts:taggedWithRegion⟩ mts:Calves . }
```
**CQ3 — Which papers address a given topic?**
```sparql
SELECT ?paper WHERE { ?paper a mts:Paper ; ⟨mts:taggedWithTopic⟩ mts:VO2max . }
```
**CQ4 — Which papers carry a given research dimension (cross-cutting lens)?**
```sparql
SELECT ?paper WHERE { ?paper a mts:Paper ; ⟨mts:taggedWithDimension⟩ mts:FemaleAthlete . }
```
**CQ5 — Which papers are tagged with a given movement practice or its category?**
```sparql
SELECT ?paper WHERE {
  ?paper a mts:Paper ; ⟨mts:taggedWithPractice⟩ ?practice .
  ?practice skos:broader* mts:MartialArts .          # category roll-up; or bind a specific practice e.g. mts:BJJ
}
```
**CQ6 — Which papers match a combined sport + region + topic filter, published since a given year?**
```sparql
SELECT ?paper WHERE {
  ?paper a mts:Paper ;
         ⟨mts:taggedWithSport⟩  mts:Cycling ;
         ⟨mts:taggedWithRegion⟩ mts:LowerBack ;
         ⟨mts:taggedWithTopic⟩  mts:Overtraining ;
         dcterms:date ?d .
  FILTER (?d >= "2018-01-01"^^xsd:date)
}
```

### Theme B — Anatomy & activity↔region mapping  *(← S2, S3, S8)*
> The "loads" relations range over **Activity = Sport ∪ MovementPractice** (S8), so CQ8/CQ10 cover both;
> examples below use a sport.

**CQ7 — Which muscles does a given body region comprise?**
```sparql
SELECT ?muscle WHERE { mts:Calves ⟨mts:comprisesMuscle⟩ ?muscle . }
```
**CQ8 — Which body regions does a given activity (sport or movement practice) primarily load?**
```sparql
SELECT ?region WHERE { mts:Rowing ⟨mts:primarilyLoads⟩ ?region . }
```
**CQ9 — Which body regions are injury-prone for a given sport?**
```sparql
SELECT ?region WHERE { mts:Rowing ⟨mts:injuryProneRegion⟩ ?region . }
```
**CQ10 — Which activities primarily load a given body region?**
```sparql
SELECT ?activity WHERE { ?activity ⟨mts:primarilyLoads⟩ mts:Quads . }
```
**CQ11 — Which research topics are associated with papers about a given body region?**
```sparql
SELECT DISTINCT ?topic WHERE {
  ?paper ⟨mts:taggedWithRegion⟩ mts:Knees ; ⟨mts:taggedWithTopic⟩ ?topic .
}
```

### Theme C — Evidence & study descriptors  *(← S4)*
**CQ12 — What is the evidence level, study type, and population of a given paper?**
```sparql
SELECT ?level ?studyType ?population WHERE {
  mts:paper123 ⟨mts:hasEvidenceLevel⟩ ?level ;
               ⟨mts:hasStudyType⟩     ?studyType ;
               ⟨mts:hasPopulation⟩    ?population .
}
```
**CQ13 — Which papers about a given topic have high evidence level (1 or 2)?**
```sparql
SELECT ?paper WHERE {
  ?paper ⟨mts:taggedWithTopic⟩ mts:Intervals ; ⟨mts:hasEvidenceLevel⟩ ?lvl .
  FILTER (?lvl IN (mts:EvidenceLevel1, mts:EvidenceLevel2))
}
```

### Theme D — Provenance & trust  *(← S4, S7; assumes L2 annotation pattern from H2)*
**CQ14 — For a given paper, which agent asserted its tags and with what per-field confidence?**
```sparql
SELECT ?tag ?agent ?confidence WHERE {
  mts:paper123 ⟨mts:hasEnrichment⟩ ?e .
  ?e ⟨mts:asserts⟩ ?tag ; ⟨mts:assertedBy⟩ ?agent ; ⟨mts:confidence⟩ ?confidence .
}
```
**CQ15 — What is the verification status of a given paper's enrichment?**
```sparql
SELECT ?status WHERE { mts:paper123 ⟨mts:hasEnrichment⟩ ?e . ?e ⟨mts:enrichmentStatus⟩ ?status . }
```
**CQ16 — Which papers' enrichments are in a given status (e.g. needs_review, flagged)?**
```sparql
SELECT ?paper WHERE {
  ?paper ⟨mts:hasEnrichment⟩ ?e . ?e ⟨mts:enrichmentStatus⟩ mts:NeedsReview .
}
```
**CQ17 — For a given paper, which asserted tags fall below a confidence threshold?**
```sparql
SELECT ?tag ?confidence WHERE {
  mts:paper123 ⟨mts:hasEnrichment⟩ ?e .
  ?e ⟨mts:asserts⟩ ?tag ; ⟨mts:confidence⟩ ?confidence .
  FILTER (?confidence < 0.60)
}
```

### Theme E — Personalization  *(← S5)*
**CQ18 — Which papers match a given user's primary sport and interest topics?**
```sparql
SELECT DISTINCT ?paper WHERE {
  mts:user42 ⟨mts:primarySport⟩ ?sport ; ⟨mts:interestedInTopic⟩ ?topic .
  ?paper ⟨mts:taggedWithSport⟩ ?sport ; ⟨mts:taggedWithTopic⟩ ?topic .
}
```
**CQ19 — Which papers has a given user saved, and into which named list?**
```sparql
SELECT ?paper ?list WHERE {
  mts:user42 ⟨mts:saved⟩ ?save . ?save ⟨mts:savedPaper⟩ ?paper ; ⟨mts:listName⟩ ?list .
}
```

### Theme F — Taxonomy structure  *(← S1, S2, S5, S8)*
**CQ20 — Which topic category does a given topic belong to?**
```sparql
SELECT ?category WHERE { mts:VO2max skos:broader ?category . }
```
**CQ21 — Which subcategories does a given sport have?**
```sparql
SELECT ?sub WHERE { ?sub skos:broader mts:Running . }   # e.g. Marathon, HalfMarathon, Ultra
```
**CQ22 — Which specific practices belong to a given movement-practice category?**
```sparql
SELECT ?practice WHERE { ?practice skos:broader mts:MartialArts . }  # e.g. BJJ, Judo, Taekwondo, Karate, Capoeira
```

### CQ → scenario trace (every CQ is motivated)
| CQ | Scenario | CQ | Scenario |
|---|---|---|---|
| CQ1–CQ4 | S1, S6 | CQ12 | S4 |
| CQ5 | S8 | CQ13 | S1, S4 |
| CQ6 | S1 | CQ14–CQ17 | S4, S7 |
| CQ7 | S2 | CQ18 | S5 |
| CQ8 | S3, S8 | CQ19 | S5 |
| CQ9 | S3 | CQ20 | S1, S2 |
| CQ10 | S2, S3, S8 | CQ21 | S5 |
| CQ11 | S2 | CQ22 | S8 |

## 6. Starter glossary *(terms lifted from input — the candidate vocabulary, not yet modeled)*
- **Paper** — a scientific publication referenced by DOI/title/abstract/authors/journal/source/date;
  Motus stores references + its own enrichment, never full text.
- **Enrichment** — an LLM-asserted annotation of a Paper (summary + structured tags), carrying per-field
  **confidence** and a **verification status**.
- **Sport** (endurance): running, cycling, rowing, skiing, hyrox, triathlon. *(inline_skating dropped at
  H1.)* **SportSubcategory:** running → sprint/middle/short/half_marathon/marathon/ultra; cycling →
  road/track/gravel/ultra; skiing → alpine/cross_country/ski_touring/biathlon.
- **MovementPractice** — distinct from sport; grouped into three **categories**: **martial_arts** (BJJ,
  judo, taekwondo, karate, capoeira, …), **mind_body** (tai chi, qi gong, Feldenkrais, Alexander
  technique), **yoga_pilates** (yoga, pilates, barre). Never mixed into sports. Like sports, a movement
  practice **loads** body regions. *(Placement of borderline practices, e.g. tai chi → mind_body per
  glossary, finalised at modeling/H3.)*
- **Activity** — the union of Sport and MovementPractice; the common domain of the "loads" relations.
- **BodyRegion** (17) — calves, quads, hamstrings, glutes, core, lower_back, hip_flexors, knees,
  achilles, shoulders, neck, grip_forearms, hip_abductors, ankles, it_band, foot, lats. GLTF mesh names.
- **Muscle** — anatomical structures a region comprises (e.g. calves → gastrocnemius, soleus). **Reuse
  candidate:** FMA / Uberon.
- **Topic** + **TopicCategory** — physiology, performance, training, recovery, nutrition, injury, mental
  (e.g. vo2max ⊂ PHYSIOLOGY).
- **ResearchDimension** — cross-cutting lenses: female_athlete, masters_longevity, supplements,
  technology_wearables, ai_ml_research, para_sport.
- **EvidenceLevel** (1 HIGH … 4 mechanistic) · **StudyType** (RCT, cohort, review, …) · **Population**
  (recreational, trained, elite, mixed, unknown).
- **EnrichmentStatus** — pending → processing → auto_committed | needs_review | rejected | flagged |
  failed.
- **Source** — pubmed, semantic_scholar, arxiv, rss, crossref.
- **User** — has primary sport, preferred distances, interest topics, and saved papers (in named lists).
- **Agent** (provenance) — the Tagger (LLM) that asserted the enrichment.

## 7. Open decisions for the gates *(status after first H1 feedback)*
1. **Sports enum** — RESOLVED (H1): `inline_skating` dropped; triathlon kept.
2. **Pipeline policy** (hard-reject / priority-boost rules): RESOLVED (H1) — **out** of the ontology.
3. **MovementPractice** — RESOLVED (H1): in scope with CQ5 + CQ22; loads relation generalised to Activity.
4. **Profile & provenance:** EL + L2 proposed; confirm **H2** (L2's annotation pattern may interact with
   the EL choice).
5. **Anatomy reuse:** FMA vs. Uberon vs. build-new for the muscle layer — **H2** (`/find-reuse`).
