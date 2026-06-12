# Motus — domain notes: relations, provenance, reuse candidates

> Source: tagger_system.txt, anatomy-mapping/ + research-knowledge/ + data-model/ skills,
> data-pipeline-spec.md. These are the **relationships and rules currently implicit** in arrays +
> pipeline code that the ontology should make explicit. Expert-notes input — not frozen decisions.

## 1. Implicit relations the ontology likely needs to make explicit
- **Paper → Enrichment** (1..n; latest committed wins). An Enrichment is an *LLM-asserted annotation*
  of a Paper, carrying confidence + status (see §3).
- **Paper/Enrichment → Sport · BodyRegion · Topic · ResearchDimension · MovementPractice** (the tags).
- **Paper → EvidenceLevel · StudyType · Population** (study descriptors).
- **Sport → primary BodyRegion** (which muscles a sport mainly loads) and **Sport → injury-prone
  BodyRegion** (alternate "high-stress" view). Two distinct relations over the same Sport×BodyRegion.
- **BodyRegion → Muscle** (region nests specific muscles; see glossary anatomy hierarchy).
- **Topic → TopicCategory** (vo2max ⊂ Physiology, etc.) — a subsumption/skos hierarchy.
- **User → primary Sport · preferred distances · interest Topics**, and **User → saved Paper**
  (into named lists). Personalization relations.

## 2. Sport → body-region mappings (from tagger + anatomy-mapping; note the two views)
Primary load:
- running → calves, quads, hamstrings, glutes, core, achilles, knees, foot, it_band
- cycling → quads, hip_flexors, lower_back, knees, neck
- rowing → lats, core, quads, lower_back, grip_forearms, shoulders
- skiing → quads, glutes, core, hip_abductors, lower_back, ankles
- hyrox → quads, core, shoulders, grip_forearms
- inline_skating → quads, glutes, hip_abductors, core, ankles
- martial_arts → core, shoulders, hip_flexors, grip_forearms · yoga_pilates → core, lower_back,
  hip_flexors, hamstrings
Injury-prone (alternate view):
- running → achilles, knees, calves, it_band · cycling → knees, lower_back, hip_flexors, neck ·
  rowing → lower_back, knees, grip_forearms · hyrox → shoulders, lower_back, knees, grip_forearms ·
  skiing → knees, ankles, lower_back

## 3. Provenance / evidence model (points at provenance level L2 — statement-level + confidence)
Every tag is **LLM-extracted** by the Tagger and carries:
- a **confidence score** per field (confidence_sports/regions/topics/evidence, 0–1);
- an **enrichment_status** from a verification lifecycle (auto_committed ≥ 0.85 all-fields; needs_review
  0.60–0.84; rejected < 0.60; flagged if no sport tag);
- a brief **reasoning** + four **perspectives** (athlete / researcher / clinician / physiologist).
This is exactly the case L2 is meant for (audit LLM hallucination; facts individually verifiable).
The build should be able to represent *who asserted what, with what confidence, and whether verified* —
without storing credentials or running the pipeline. Source-faithfulness (grounding to the abstract/DOI)
matters more than coaching utility (the platform is deliberately evidence-only, not advice).

## 4. Quality / feed signals (rules, useful for CQ scoping — likely out of core ontology scope)
Hard reject: no abstract / abstract <80 words / no DOI+URL / before 2018 / duplicate DOI or title-hash.
Priority boost: evidence_level ∈ {1,2}; sample_size > 20; population ∈ {trained, elite}; source = pubmed.
These are *pipeline policy*, not domain concepts — flag at H1 whether any belong in the ontology.

## 5. Candidate vocabularies to INVESTIGATE for reuse (for the researcher-agent at /find-reuse — not decisions)
- **Anatomy** (body regions / muscles): FMA (Foundational Model of Anatomy), Uberon, or the Z-Anatomy
  source already referenced by `convert_z_anatomy.py`. Strong reuse candidate for the muscle hierarchy.
- **Bibliographic / papers**: Dublin Core Terms, BIBO, FaBiO/SPAR family, schema.org/ScholarlyArticle.
- **Evidence / study design**: SEPIO or an evidence-level vocabulary; CiTO for citation relations.
- **Sport / activity**: check LOV for a sport or exercise vocabulary; likely **build-new** for the
  endurance-specific sport+topic taxonomy (no close fit expected).
Reuse aggressiveness is set high in preferences.md — but only reuse what passes the CQ-fit test.

## 6. Explicitly excluded from this input (per the framework's rules)
- No `.env*` / API keys / Supabase credentials (the pipeline reads `$PUBMED_API_KEY`,
  `$SEMANTIC_SCHOLAR_KEY` etc. via env vars — names only, never values, and irrelevant to design).
- No data dump / paper contents — only the schema + vocabularies (instance loading is Stage-2).
- The 161 MB `myology.glb` 3D model is binary, not conceptual signal; its mesh names already equal the
  body_regions vocabulary (see glossary).
