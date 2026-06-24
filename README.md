# motus-onto

> **Experiment:** can Claude Code assist in initial ontology design following established methodology?
> This repo is the concrete output of running the
> [`ontology-creator`](https://github.com/magicmoses/ontology-creator) framework on a real domain.

---

## What this is

A domain ontology for **Motus** — a sports-science research-discovery platform for endurance athletes.
Motus indexes scientific papers and enriches them with LLM-generated structured metadata (sport / body
region / topic tags, each with a confidence score). The ontology makes the currently-implicit domain
structure explicit and queryable.

Built entirely through the `ontology-creator` Claude Code framework in one session, with human
decisions at four methodology gates (H1–H4).

---

## The artefacts

| File | What it is |
|---|---|
| `output/ontology.ttl` | OWL 2 EL ontology v0.2.0 — Turtle |
| `output/examples.ttl` | Illustrative ABox (3 papers, 1 user) |
| `output/cq-queries.rq` | 22 SPARQL queries — one per competency question |
| `output/ORSD.md` | Ontology Requirements Specification Document |
| `output/scenarios.md` | 8 motivating scenarios (the derivation chain top) |
| `output/H2-direction.md` | Direction decisions: NeOn scenarios, OWL profile, provenance, reuse |
| `output/scope-check.md` | Scope check — every element traced to a CQ |
| `output/validation_report.md` | Reasoner + SHACL + pitfall results |
| `output/evaluation_report.md` | CQ coverage, structural metrics, OntoClean |
| `output/docs/index.html` | Mermaid class + pipeline diagrams (open in browser) |
| `output/project-memory.json` | Entity memory — all gate decisions |
| `output/events.jsonl` | Episodic log — append-only timeline of every gate and run |
| `tools/migrate_neo4j.py` | One-way migration to Neo4j (credentials via `.env`, git-ignored) |

---

## The ontology at a glance

**18 classes · 23 properties · 139 controlled-vocab individuals · 22/22 CQs passing**

```
Paper ──TAGGED_WITH_SPORT──► Sport (running/cycling/rowing/skiing/hyrox/triathlon)
     ──TAGGED_WITH_REGION──► BodyRegion (17 regions)
     ──TAGGED_WITH_TOPIC───► Topic (31 topics in 7 categories)
     ──HAS_ENRICHMENT──────► Enrichment
                                 ──ENRICHMENT_STATUS──► auto_committed | needs_review | flagged | …
                                 ──ATTRIBUTED_TO──────► Tagger (LLM agent)
TagAssertion ──FROM_ENRICHMENT──► Enrichment   (L2 provenance: per-tag confidence 0–1)
             ──ASSERTED_CONCEPT──► skos:Concept

Sport/MovementPractice ──PRIMARILY_LOADS────► BodyRegion
Sport                  ──INJURY_PRONE_REGION──► BodyRegion
BodyRegion             ──COMPRISES_STRUCTURE──► Muscle / AnatomicalStructure

User ──PRIMARY_SPORT────► Sport
     ──INTERESTED_IN_TOPIC──► Topic
     ──SAVED──► Save ──SAVED_PAPER──► Paper
```

**Reused standards:** SKOS (topic/sport/practice hierarchies) · Dublin Core Terms (paper metadata) ·
PROV-O subset (asserting agent) · Uberon (7 muscle IRIs verified via EBI OLS)

**OWL profile:** EL · **Provenance:** L2 statement-level (n-ary TagAssertion pattern)

---

## Gate decisions (the human-in-the-loop trail)

| Gate | Decision |
|---|---|
| **H1** | 22 CQs in 6 themes frozen; `inline_skating` dropped; pipeline-policy rules out of scope; `MovementPractice` added with CQ5 + CQ22 |
| **H2** | NeOn S1/S2/S3/S4/S7; OWL EL; provenance L2; reuse dcterms/skos/prov as-is, Uberon adapt; no new build libraries |
| **H3** | n-ary TagAssertion pattern confirmed (not RDF-star); `hasTag` super-property kept; minimal Paper identification kept |
| **H4** | 22/22 CQs passing; SHACL conforms; OntoClean no violations; `Save` anti-rigidity noted |
| **Refine v0.2.0** | `AnatomicalStructure` superclass added; 5 joint regions populated (knees/ankles/achilles/it_band/foot) |

---

## Neo4j

The ontology is loaded into a Neo4j Aura instance (163 nodes, 195 relationships).
To migrate yourself:

```bash
pip install neo4j
# create .env with NEO4J_URI / NEO4J_USER / NEO4J_PASSWORD / NEO4J_DATABASE
python tools/migrate_neo4j.py --wipe
```

Example queries in Neo4j Browser:

```cypher
// Sport × body-region load map
MATCH (s:Sport)-[r:PRIMARILY_LOADS|INJURY_PRONE_REGION]->(region:BodyRegion)
RETURN s, r, region

// Full L2 provenance for a paper
MATCH (p:Paper)-[r1:HAS_ENRICHMENT]->(e)-[r2:ENRICHMENT_STATUS]->(st)
MATCH (ta:TagAssertion)-[r3:FROM_ENRICHMENT]->(e)-[r4:ATTRIBUTED_TO]->(agent)
MATCH (ta)-[r5:ASSERTED_CONCEPT]->(concept)
RETURN p, r1, e, r2, st, r3, ta, r4, agent, r5, concept
```

---

## What the experiment showed

The framework followed NeOn methodology faithfully — CQs before classes, reuse before build,
scope checked continuously. It caught its own limitations honestly (owlrl fallback when ELK wasn't
wired, partial Uberon alignment). The human gates were where domain judgment actually happened: the
sports enum conflict, whether pipeline-policy rules belong in scope, the provenance pattern choice.

**Conclusion:** Claude Code accelerates the scaffolding and enforces methodology; it doesn't replace
domain judgment. Useful for a first draft. The four gate decisions are where the real design work sits.

---

## Limitations

See `LIMITATIONS.md`. Short version: the evaluation is internal-only (CQs test themselves), the
example ABox is illustrative (3 demo papers, not real data), and 13 of ~20 Uberon muscle alignments
are pending.
