-- Motus — consolidated Postgres (Supabase) schema, current state after all migrations.
-- Source: sports-science-platform/supabase/migrations/* and .claude/skills/data-model/SKILL.md.
-- This is the SCHEMA (conceptual signal, NeOn Scenario 2) — no data, no credentials.
-- The text[] enum columns (sports, body_regions, topics, ...) are controlled vocabularies whose
-- allowed values are listed in 03-glossary-and-taxonomies.md.

CREATE TABLE papers (
  id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  doi            text UNIQUE,
  title          text NOT NULL,
  abstract       text,
  authors        text[],
  journal        text,
  source_url     text,
  source_id      text,                 -- PubMed PMID or Semantic Scholar ID
  source_name    text,                 -- 'pubmed' | 'semantic_scholar' | 'arxiv' | 'rss'
  published_at   date,
  citation_count int,                  -- from Semantic Scholar (null for PubMed/arXiv)
  created_at     timestamptz DEFAULT now()
);

CREATE TABLE enrichments (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  paper_id            uuid NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
  summary             text,            -- max 120 words, source-grounded
  tags                text[],
  sports              text[],          -- controlled vocab
  movement_practices  text[] DEFAULT '{}',  -- martial_arts | mind_body | yoga_pilates (never mixed with sports[])
  body_regions        text[],          -- controlled vocab
  topics              text[],          -- controlled vocab
  research_dimensions text[] DEFAULT '{}',  -- cross-cutting lenses
  evidence_level      int CHECK (evidence_level BETWEEN 1 AND 4),
  study_type          text,            -- RCT | cohort | review | case_study | mechanistic | meta_analysis | cross_sectional
  sample_size         int,
  population          text,            -- recreational | trained | elite | mixed | unknown
  practical_relevance boolean DEFAULT true,
  -- per-field extraction confidence (LLM tagger) — strong signal for provenance level L2
  confidence_sports   float CHECK (confidence_sports   BETWEEN 0 AND 1),
  confidence_regions  float CHECK (confidence_regions  BETWEEN 0 AND 1),
  confidence_topics   float CHECK (confidence_topics   BETWEEN 0 AND 1),
  confidence_evidence float CHECK (confidence_evidence BETWEEN 0 AND 1),
  enrichment_status   text DEFAULT 'pending'
                        CHECK (enrichment_status IN (
                          'pending','processing','auto_committed',
                          'needs_review','rejected','flagged','failed')),
  created_at          timestamptz DEFAULT now()
);

CREATE TABLE users (
  id                  uuid PRIMARY KEY REFERENCES auth.users(id),
  email               text,
  primary_sport       text,
  sport_subcategory   text,
  preferred_distances text[],
  interests           text[],          -- topics the user follows
  onboarded_at        timestamptz
);

CREATE TABLE saves (
  id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id   uuid REFERENCES users(id) ON DELETE CASCADE,
  paper_id  uuid REFERENCES papers(id) ON DELETE CASCADE,
  list_name text DEFAULT 'default',    -- user-named research lists
  saved_at  timestamptz DEFAULT now(),
  UNIQUE(user_id, paper_id)
);

CREATE TABLE ingestion_queue (
  id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  raw        jsonb NOT NULL,           -- raw source record before normalization
  source     text,
  status     text DEFAULT 'pending',   -- pending | processing | done | failed
  error      text,
  created_at timestamptz DEFAULT now()
);

-- Read model: most-recent committed enrichment joined onto each paper.
CREATE VIEW enriched_papers AS
SELECT DISTINCT ON (p.id)
  p.*, e.id AS enrichment_id, e.sports, e.movement_practices, e.body_regions, e.topics,
  e.research_dimensions, e.evidence_level, e.study_type, e.summary, e.enrichment_status,
  e.confidence_sports, e.confidence_topics, e.confidence_regions, e.confidence_evidence,
  e.sample_size, e.population, e.practical_relevance, e.tags
FROM papers p
INNER JOIN enrichments e ON e.paper_id = p.id
  AND e.enrichment_status IN ('auto_committed','needs_review')
ORDER BY p.id, e.created_at DESC;

-- Relationships (FK summary):
--   enrichments.paper_id -> papers.id        (a paper has 1..n enrichment runs; latest committed wins)
--   saves.user_id        -> users.id
--   saves.paper_id       -> papers.id
--   users.id             -> auth.users.id    (Supabase auth; out of ontology scope)
-- The sport/body-region/topic "relations" are NOT FKs — they are text[] tags whose semantics
-- (e.g. sport -> primary body regions) live in pipeline logic; see 04-domain-notes.md.
