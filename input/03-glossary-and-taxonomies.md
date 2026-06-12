# Motus — controlled vocabularies / taxonomies (glossary)

> Source: docs/data-pipeline-spec.md + apps/worker/prompts/tagger_system.txt + skills. These are the
> allowed values of the `text[]` enum columns — candidate **enumerations / classes** for the ontology.
> Where sources disagree, both are shown (decision belongs at the gates).

## Sports (endurance only)
running · cycling · rowing · skiing · hyrox · inline_skating · triathlon
*(inline_skating appears in the pipeline spec; triathlon appears in the tagger prompt — reconcile at H1.)*

### Sport subcategories (from data-pipeline-spec)
- **running:** sprint (<800m) · middle (800m–5K) · short (5K–10K) · half_marathon · marathon · ultra
- **cycling:** road · track · gravel · ultra
- **skiing:** alpine · cross_country · ski_touring · biathlon
- **rowing / hyrox / inline_skating:** no subcategories

## Movement practices (distinct from sports; never mixed into sports[])
martial_arts (capoeira, kung fu, judo, BJJ, taekwondo, karate, …) · mind_body (tai chi, qi gong,
Feldenkrais, Alexander technique) · yoga_pilates (yoga, pilates, barre)

## Body regions (17; the GLTF mesh names match these, snake_case, with left_/right_ for bilateral)
calves · quads · hamstrings · glutes · core · lower_back · hip_flexors · knees · achilles · shoulders ·
neck · grip_forearms · hip_abductors · ankles · it_band · foot · lats

### Underlying muscles named per region (anatomy hierarchy → reuse candidate: FMA / Uberon)
- calves → gastrocnemius, soleus · quads → quadriceps, rectus femoris · hamstrings → biceps femoris,
  semitendinosus · glutes → gluteus maximus/medius/minimus · hip_flexors → iliopsoas, rectus femoris ·
  hip_abductors → gluteus medius, TFL · core → transverse abdominis, obliques, rectus abdominis ·
  lower_back → lumbar spine, erector spinae · shoulders → rotator cuff, deltoids · neck → cervical,
  trapezius · grip_forearms → forearm flexors · lats → latissimus dorsi · achilles → achilles tendon ·
  it_band → iliotibial band, TFL · foot → plantar fascia, metatarsals · ankles → (stability,
  dorsiflexion) · knees → patellofemoral, MCL, LCL

## Topics (grouped under categories — candidate topic taxonomy)
- **PHYSIOLOGY:** vo2max · lactate · hrv · cardiac_output · altitude
- **PERFORMANCE:** biomechanics · pacing · heat_performance · fatigue
- **TRAINING:** periodization · intervals · strength · overtraining
- **RECOVERY:** sleep · active_recovery · passive_recovery · hrv_recovery
- **NUTRITION:** carbohydrates · protein · hydration · supplements · gut_health
- **INJURY:** tendon · stress_fracture · it_band · plantar_fascia · knee · hamstring · prevention
- **MENTAL:** psychology · pacing_strategy · pain_tolerance
- **(distance topics, in tagger):** marathon · half_marathon · ultramarathon · trail_running · 5k_10k

## Research dimensions (cross-cutting lenses, separate from topics)
female_athlete · masters_longevity · supplements · technology_wearables · ai_ml_research · para_sport

## Evidence levels
1 = HIGH (RCT, meta-analysis, systematic review of RCTs) · 2 = MODERATE (cohort, controlled non-random,
large cross-sectional) · 3 = LIMITED (case study/series, small N <20) · 4 = MECHANISTIC/DESCRIPTIVE
(mechanistic, narrative review, editorial, modeling)

## Study types
RCT · cohort · review · case_study · mechanistic · meta_analysis · cross_sectional

## Population
recreational · trained · elite · mixed · unknown

## Sources
pubmed · semantic_scholar · arxiv (alphaXiv) · rss · crossref (DOI resolution)

## Enrichment status (lifecycle)
pending → processing → auto_committed | needs_review | rejected | flagged | failed
