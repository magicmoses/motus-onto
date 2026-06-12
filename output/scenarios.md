# Motus — Motivating Scenarios

> Top of the derivation chain (`derivation-chain.md`): these narratives justify the ontology. The
> competency questions (`/elicit-cqs`) are extracted from them next, then frozen at gate **H1**.
> Grounded in the input pack (`01-motus-description.md`, `02-motus-schema.sql`,
> `03-glossary-and-taxonomies.md`, `04-domain-notes.md`). Stories, not class lists.

The input is rich enough to support these directly — no `/interview` needed. Each scenario implies
several CQs and traces to a concrete feature or rule in the input.

---

## S1 — Discover evidence by sport, region, and topic
A masters cyclist opens Motus and wants recent evidence on **cycling** that concerns the **lower back**
and the topic **overtraining**. The platform must return papers tagged to that sport, that body region,
and that topic, and let her narrow or widen each facet independently (all cycling papers; or everything
about the lower back across sports). This is the core discovery feature — indexing papers and surfacing
them by the sport / body-region / topic tags the Tagger assigned.

*Grounds:* description ("discover evidence by sport, body region, and topic"); glossary sports, body
regions, topic taxonomy; domain-notes §1 (Paper/Enrichment → Sport · BodyRegion · Topic).

## S2 — Explore from the 3D anatomy model
A runner clicks the **calves** in the interactive 3D anatomy view. The platform must resolve that mesh
region to its underlying muscles (gastrocnemius, soleus), then show which research **topics** and which
recent **papers** relate to that region — and, conversely, which **sports** load it. The body region is
the entry point, so the ontology must connect a selectable region to the muscles it nests, the sports
that load it, and the papers/topics about it.

*Grounds:* description (3D anatomy model; "for a body region selected in the 3D view, which topics and
recent papers relate?"); glossary anatomy hierarchy (17 regions → named muscles, GLTF mesh names);
domain-notes §1 (BodyRegion → Muscle).

## S3 — Which muscles a sport loads, and where it gets injured
A coach-curious athlete new to **rowing** wants to know which body regions the sport **primarily loads**
(lats, core, quads, lower back, grip/forearms, shoulders) versus which are its **injury-prone** zones
(lower back, knees, grip/forearms). These are two distinct relations over the same sport×region pairs,
and the platform must keep them separate — "what this sport trains" is not "what this sport hurts."

*Grounds:* description ("which muscles/regions does a sport primarily load, and which are injury-prone");
domain-notes §1–§2 (Sport → primary BodyRegion and Sport → injury-prone BodyRegion, two views,
explicit mappings).

## S4 — Trust the tag: evidence level and provenance
A researcher reads a paper surfaced as "high evidence for VO2max in runners" and needs to judge how much
to trust it. The platform must expose, for that paper, its **evidence level** (1=HIGH … 4=mechanistic),
its **study type** and **population**, and — separately — how the structured tags were produced: that
the sport / region / topic tags are **LLM-asserted by the Tagger**, each with a **confidence score** and
a **verification status** (auto_committed / needs_review / rejected / flagged). The user must be able to
tell a verified high-confidence tag from a low-confidence one awaiting review.

*Grounds:* description ("what is the evidence level, and how confident/verified is each tag?"); glossary
(evidence levels, study types, population, enrichment status lifecycle); domain-notes §3 (L2
statement-level provenance: who asserted what, with what confidence, whether verified).

## S5 — A personalized research feed
A user whose profile says primary sport **running**, preferred distances **half_marathon** and
**marathon**, and interests **intervals** and **sleep**, opens her feed. The platform must select papers
matching her sport, her distance subcategories, and her interest topics, and let her **save** chosen
papers into named lists for later. Personalization is a first-class use: the ontology must relate a user
to a sport, to distance subcategories, to topics of interest, and to saved papers.

*Grounds:* schema (users: sport_subcategory, preferred_distances, interests; saves: list_name);
glossary (running subcategories); domain-notes §1 (User → primary Sport · distances · interest Topics;
User → saved Paper).

## S6 — Cross-cutting research lenses
A sports scientist studying **female-athlete** physiology wants every paper carrying that lens,
regardless of sport or body region — and likewise for **masters/longevity**, **wearables/technology**,
or **para-sport**. These research **dimensions** cut across the sport/region/topic facets and must be a
separate axis the platform can filter on independently.

*Grounds:* description ("cross-cutting lenses: female-athlete / masters / wearables / para-sport");
glossary (research dimensions, explicitly separate from topics); domain-notes §1.

## S7 — Curating the enrichment queue
A curator reviews the **needs_review** queue: papers whose LLM enrichment scored 0.60–0.84 on some
field, or were **flagged** for having no sport tag. They need to see each paper's asserted tags, the
per-field confidence, the Verifier's status, and the reasoning, to decide whether to accept or reject.
The ontology must represent the enrichment as an annotation with its own status and confidence — so the
review state is queryable, not buried in pipeline code.

*Grounds:* description (Verifier stage; enrichment_status); domain-notes §3 (confidence thresholds →
status: auto_committed ≥0.85, needs_review 0.60–0.84, rejected <0.60, flagged if no sport); schema
(enrichment_status enum).

## S8 — Research for movement practices, not just sports
A practitioner of **Brazilian jiu-jitsu** — or someone doing **yoga** — wants research relevant to their
practice. Motus tags some papers with **movement practices**, which the glossary keeps strictly separate
from sports and groups into categories (martial_arts, mind_body, yoga_pilates), each with specific
practices (BJJ, judo, taekwondo, capoeira; tai chi, qi gong; yoga, pilates, barre). Like sports,
movement practices also load particular body regions (e.g. martial_arts → core, shoulders, hip_flexors,
grip_forearms). The platform must let a user discover papers by a movement practice or its category, and
treat practice→region loading the same way as sport→region — so the underlying "loads" relation is over
**activities** (sports *and* movement practices), not sports alone.

*Grounds:* glossary (movement practices + their three categories + example practices, explicitly distinct
from sports); domain-notes §1 (Paper → MovementPractice tag), §2 (movement practice → body region
primary load).

---

### Notes carried forward to the gates (status after H1 feedback)
- **Sports enum** — RESOLVED at H1: `inline_skating` dropped (not in current version); sports are
  running, cycling, rowing, skiing, hyrox, triathlon.
- **Pipeline policy** — RESOLVED at H1: hard-reject / priority-boost rules (domain-notes §4) stay **out**
  of the ontology (feed mechanics, not domain concepts). They still motivate S7's review queue.
- **MovementPractice** — RESOLVED at H1: kept in scope with its own CQs (S8). The exact category of
  borderline practices (e.g. tai chi — mind_body per glossary) is a modeling/H3 detail.
- **Topic ⊂ TopicCategory** (e.g. vo2max ⊂ PHYSIOLOGY) is a subsumption hierarchy implied by S1/S2;
  noted for modeling, not drawn here.
