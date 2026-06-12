# Motus — project / database description

> Source: the `sports-science-platform` repo (README, CLAUDE.md, docs/architecture.md,
> docs/data-pipeline-spec.md, .claude/skills/*). Faithful synthesis for ontology design — **conceptual
> signal only, no data, no credentials.**

## What it is
**Motus** is a personalized **sports-science research-discovery platform for endurance athletes**
(hobby & elite). It is a *research intelligence layer*: it indexes scientific papers, enriches them with
LLM-generated structured metadata, and lets athletes discover evidence by sport, body region, and topic
— including via an interactive 3D anatomy model. Explicitly **not** an AI coach and **not** a training
app.

## Goal of the ontology
Make the currently-implicit domain structure explicit and queryable. Today the rich relationships
(which sports load which muscles, how topics are categorized, how anatomy nests, how trustworthy each
LLM-assigned tag is) live inside Postgres `text[]` arrays and pipeline code. The ontology should turn
that into a validated conceptual model that supports evidence discovery and provenance-aware querying.

## What the database holds (and deliberately does NOT)
- **Stores:** for each paper — DOI, title, abstract, authors, journal, source_url, source_id,
  source_name, published_at, citation_count — plus the LLM **enrichment** (summary, sport/body-region/
  topic/dimension/movement-practice tags, evidence level, study type, sample size, population,
  per-field confidence scores, enrichment status).
- **Never stores:** full PDFs, publisher HTML, paywalled content. References + own enrichment only.

## The 4-stage ingestion pipeline (deterministic, not agentic)
1. **Researcher** — discovers papers via PubMed, Semantic Scholar, arXiv/alphaXiv, RSS (BJSM, JAP, etc.),
   Crossref for DOI resolution.
2. **Writer** — generates a short (≤120 word), source-grounded, factual summary (Anthropic API).
3. **Tagger** — extracts structured tags: sports, movement_practices, body_regions, topics,
   research_dimensions, evidence_level, study_type, sample_size, population — **each with a confidence
   score** and a brief reasoning + multi-perspective note (athlete/researcher/clinician/physiologist).
4. **Verifier** — checks DOI validity, deduplication, valid sources, sane tags; sets enrichment_status
   (auto_committed / needs_review / rejected / flagged / failed).

## Scope constraint
Covers **endurance sports only** (no gym/bodybuilding/team sports). Papers since 2018.

## Intended uses (candidate questions — NOT frozen; the real CQs are decided at gate H1)
The platform's features hint at what the ontology may need to answer, e.g.:
- Which papers are relevant to a given **sport** / **body region** / **topic**?
- Which **muscles/regions** does a given sport primarily load, and which are its **injury-prone** zones?
- For a body region selected in the 3D anatomy view, which research topics and recent papers relate?
- What is the **evidence level** behind a claim, and how **confident/verified** is each assigned tag?
- Personalized feed: which papers match a user's primary sport, preferred distances, and interests?
- Cross-cutting lenses (research_dimensions): female-athlete / masters / wearables / para-sport, etc.

## Notable inconsistency to reconcile during design (surfaced, not silently resolved)
The **sports** enumeration differs across sources: `data-pipeline-spec.md` lists running, cycling,
rowing, hyrox, inline_skating, skiing; the tagger prompt lists running, cycling, rowing, skiing, hyrox,
**triathlon** (no inline_skating). This is exactly the kind of decision for gate H1/H2.
