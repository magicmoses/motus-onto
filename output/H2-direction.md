# H2 — Direction decisions (DRAFT, pending gate H2)

Recommendations from the scoping / researcher / library-scout agents. **You confirm at H2.** Nothing
here overrides your decision; defaults come from `preferences.md`.

---

## 1. NeOn scenario classification

Classified from the candidate resources in the input pack (`neon-scenarios.md`). Always includes
Scenario 1. Only classified paths are implemented; an untested needed path → **stop and escalate**
(Limitation 5).

| Scenario | Status | Why it applies (from input) |
|---|---|---|
| **S1 — Build from scratch (core)** | **active (firm)** | The Motus ontology has no single pre-existing source; the endurance sport + topic + provenance model is built here. Every other scenario feeds into this. |
| **S2 — Re-engineer non-ontological resources** | **active (firm)** | The Motus **DB schema** (papers, enrichments, users, saves) and the **glossary/taxonomies** (sports, body regions, topics, evidence levels, …) are non-ontology assets reverse-engineered into ontology fragments. This is the bulk of the build. |
| **S3 — Reuse ontologies as-is** | **active (pending `/find-reuse`)** | Standard vocabularies likely reused unchanged for bibliographic + taxonomy + provenance scaffolding: **Dublin Core Terms** (paper metadata), **SKOS** (topic/sport/practice hierarchies), and a provenance vocabulary. Confirmed by the researcher-agent below. |
| **S4 — Reuse + adapt ontologies** | **candidate (pending `/find-reuse`)** | The **anatomy layer** (body regions → muscles) is a strong reuse target (FMA / Uberon), but we'd extract/align a **small relevant subset**, not import wholesale — that is adaptation, not as-is reuse. Decided at `/find-reuse`. |
| **S7 — Reuse design patterns** | **active (firm)** | The **provenance/annotation pattern** for L2 (statement-level assertion + confidence + status) is a known ODP (RDF-star annotation / PROV-O-style), applied rather than invented. SKOS concept-scheme is also a reuse-pattern. |

**Explicitly NOT taken this run** (would require escalation if the build later needs them):
- **S5 / S6 — merge (+ adapt) multiple overlapping ontologies.** No plan to merge several competing
  ontologies; reuse is scaffolding-level, not a multi-ontology alignment. If `/find-reuse` finds two
  overlapping anatomy ontologies we must *merge*, that is an untested path → stop and escalate.
- **S8 — Restructure.** This is a fresh build, not a reorganisation of an existing ontology. (Future
  `/refine` cycles operate here.)
- **S9 — Localize.** English labels only; no multilingual requirement in the input.

**Headline:** S1 + S2 carry the build; S3 + S7 supply reused scaffolding; S4 is the anatomy adaptation,
confirmed at `/find-reuse`. All are exercised paths — no silent walk down an untested scenario.

---

## 2. OWL profile — recommend **EL**

Chosen from what the CQs require (`owl-profile-tradeoff.md`), not habit. Matches the `preferences.md`
default; you confirm at H2.

**What the CQs actually need:**
- **Subsumption / taxonomy** (CQ5, CQ20–22): SportSubcategory ⊂ Sport, Topic ⊂ TopicCategory, and
  Sport / MovementPractice ⊂ **Activity**. EL handles class hierarchies natively.
- **Simple existential relations** (CQ1–11): `taggedWithSport`, `comprisesMuscle`, `primarilyLoads`,
  `injuryProneRegion` — object properties with `rdfs:domain`/`range`. EL covers these.
- **Property characteristics** EL supports and we may use: transitive `skos:broaderTransitive`
  (CQ5 roll-up), property chains, `owl:DisjointClasses` (Sport ⟂ MovementPractice; enumerated value
  classes pairwise disjoint).
- **Numeric / date filters** (CQ6 date, CQ13 evidence level, CQ16–17 confidence): these are **SPARQL
  FILTERs on data**, executed by the query engine — they need **no** reasoning expressivity at all.

**Why not the others:**
- **DL** — would add universal restrictions, cardinality, disjunction, inverses. **No CQ requires them.**
  CQ9/CQ10 query the same property from either side (SPARQL handles direction; no `owl:inverseOf`
  needed). Avoiding DL avoids exponential blow-up risk for zero benefit here.
- **QL** — aimed at OBDA / query rewriting over large external data sources. The build is in-memory,
  not OBDA. Not our shape.
- **RL** — rule materialisation; doesn't give the existential-subsumption reasoning the taxonomy wants.
  (It remains the pure-Python **validation fallback** — see below — but is not the modelling target.)

**Reasoner reality (honest):** EL's reasoner is **ELK (Java)**. This environment **has Java 21**, so the
ELK path is available — not just designed. `rdflib 7.6` + `owlrl 7.1.4` are also installed, so if a Java
reasoner is ever unavailable, the validation-agent falls back to **owlrl (RL)** for a consistency check
and **says so honestly** (Limitation 5). Modelling stays within the **EL** profile regardless.

**Recommendation: EL.** Modelling-agent must not use constructs outside EL.

---

## 3. Provenance level — recommend **L2 (statement-level + confidence)**

Selection rule (`provenance-levels.md`): *LLM extraction, OR scientific/citation, OR CQs about
source/conflict/trust → **L2**.* Motus hits all three.

**Why L2:**
- The structured tags are **LLM-asserted by the Tagger**, each with a **per-field confidence** and a
  **verification status** — the input's own domain-notes §3 says this "points at L2."
- **Theme D CQs require it:** CQ14 (which agent asserted, with what confidence), CQ15/CQ16 (verification
  status), CQ17 (tags below a confidence threshold). None of these are answerable at L1.

**Why not L1 / L3:**
- **L1 (source-level)** records only origin/source — too coarse; it cannot carry per-tag confidence or
  the verification lifecycle the CQs ask about. Fails CQ14–17.
- **L3 (full PROV-O activity chain)** records which extraction run / model / prompt / derivation chain.
  **No CQ asks for that** — there's no audit/compliance requirement in the input. L3 would add extraction
  cost and properties no CQ justifies (scope-discipline). A light **PROV-O subset** for property naming
  (e.g. `prov:wasAttributedTo` for the asserting agent) is enough.

**Properties to declare (only these):** per-assertion `confidence` (0–1), asserting `Agent`
(the Tagger), and the `EnrichmentStatus` lifecycle (auto_committed / needs_review / rejected / flagged /
failed). No L3 activity/run/prompt properties.

**Implementation note (finalised in modelling / H3):** `provenance-policy.md` defaults L2 to **RDF-star**
in the in-memory rdflib store (per-tag confidence annotates each tag triple). The source data also has a
per-paper `Enrichment` carrying the overall **status** — so the natural shape is an explicit
**`Enrichment` annotation class** for status + summary, with **RDF-star** (or reified assertions) for
per-tag confidence. The ORSD Theme-D templates assume this `hasEnrichment`/`asserts` object shape; the
modeling-agent reconciles RDF-star vs. annotation-object then. Either stays **build-time credential-free**
(RDF-star → Neo4j edge properties only *after* the optional `/migrate-neo4j`, never in the loop).

**Recommendation: L2.**

---

## 4. Ontology reuse (`/find-reuse`) — *reuse before build*, but only what passes the CQ-fit test

Searched key-free registries — **EBI OLS** (anatomy, evidence) and well-known W3C/SPAR standards (LOV's
general vocabs). `reuse_aggressiveness: high`, but nothing reused that fails the CQ test. Per
concept-cluster:

| Concept cluster | Decision | Vocabulary (prefix / IRI) | NeOn | Why |
|---|---|---|---|---|
| **Paper metadata** (date, and labels/identifiers) | **reuse as-is** | **Dublin Core Terms** — `dcterms:` `http://purl.org/dc/terms/` | S3 | `dcterms:date` answers CQ6's "since year"; `dcterms:title`/`creator`/`source` give identification. Universal consensus, permissive (DCMI). |
| **Taxonomic backbone** (broader/narrower hierarchies) | **reuse as-is** | **SKOS** — `skos:` `http://www.w3.org/2004/02/skos/core#` | S3 | CQ5/CQ20/CQ21/CQ22 are literally `skos:broader(*)` queries. W3C standard, EL-compatible. |
| **Provenance — asserting agent** | **reuse as-is (subset)** | **PROV-O** — `prov:` `http://www.w3.org/ns/prov#` (`prov:Agent`, `prov:wasAttributedTo`) | S3 / S7 | CQ14 needs "which agent asserted". A 2-term PROV subset, not full L3 chains. W3C standard. |
| **Muscle layer** (region's named muscles) | **reuse + adapt (subset)** | **Uberon** — `obo:` `http://purl.obolibrary.org/obo/UBERON_*` (e.g. gastrocnemius = `UBERON_0001388`, **confirmed in OLS**) | **S4** | CQ7 needs region→muscle. Align our ~30 named muscles to Uberon classes; extract only the relevant subset (adaptation). OBO-Foundry, CC-BY, OLS-resolvable, actively maintained. |
| **BodyRegion** (17 functional groups: calves, core, it_band…) | **build new**, aligned to Uberon | `mts:` | S1 | These are **Motus functional groupings + GLTF mesh names**, not standard anatomy terms — no vocabulary has them. Build them, link to Uberon muscles via `comprisesMuscle`. |
| **EvidenceLevel / StudyType / Population** (closed enums) | **build new** | `mts:` | S1 | **ECO exists but is wrong-axis** — it classifies *experimental techniques* (microarray, western blot), not study-design quality (RCT→HIGH). Motus's 1–4 levels are a clean closed list. SEPIO/OBI are heavyweight for 7 study types → note for Stage-2, fail the precision test here. |
| **Sport / MovementPractice / Activity / Topic / ResearchDimension** | **build new** | `mts:` | S1 | Endurance-sport + research-topic taxonomies are Motus-specific; schema.org SportsActivity is too generic and doesn't match. No close fit → build (re-engineered from the glossary, S2). |
| **Enrichment / confidence / status / User / Save** | **build new** | `mts:` | S1 | Domain/app-specific annotation + personalization model; confidence is a plain `xsd:decimal` datatype property; status is an enumerated class. |

**Standards to import (`owl:imports` / alignment):** `dcterms`, `skos`, `prov` (subset). **Uberon**:
import only the aligned muscle subset (don't pull the whole ontology). All licences permissive
(DCMI / W3C / CC-BY).

**Scope-discipline flag for H3 (honest):** of Paper's metadata, **only `dcterms:date` is required by a
CQ** (CQ6). Title / DOI / authors / journal / citation_count are **identification** metadata that no CQ
currently queries. Recommendation: keep a **minimal identification set** (title as `rdfs:label`, DOI as a
stable id) since a Paper without an identifier is unusable — but the scoping-agent will flag these at
`/check-scope` and **you decide at H3**. Aggressive posture would otherwise cut them.

**Stage-2 (not this build):** FaBiO/BIBO (richer scholarly typing), CiTO (citation relations), SEPIO/OBI
(study-design alignment), FMA (alternative to Uberon). None needed for the frozen CQs.

---

## 5. Libraries + MCP (`/scout-libs`) — baseline suffices; nothing new on the build path

Started from the fixed baseline (`requirements.txt`, §8) — not re-proposed. Checked GitHub/PyPI for a
domain/task gap, and the MCP ecosystem (discover-before-wrap).

**New build-path libraries: none.** The baseline already covers this build, honestly:
- **rdflib 7.6** — in-memory store **and native RDF-star** → L2 needs no extra library.
- **owlready2 (HermiT)** + **owlrl** + Java 21 → EL consistency check covered (HermiT handles EL; owlrl
  is the pure-Python fallback). No separate ELK jar required for an ontology this size.
- **pySHACL** (constraints), **pyLODE** (H3 docs), **markitdown/pypdf/pandas** (input — not exercised
  this run: all inputs are `.md`/`.sql`, no document conversion needed).
- **Uberon reuse** needs only a handful of muscle **IRIs referenced** for alignment — no extractor
  library; if we ever want to pull term metadata, the **OLS API is key-free over plain HTTP** (no client
  lib). `prov` library is **not** pulled (L3-only; we're L2). `pyoxigraph` not needed (build is in-memory).

**MCP servers — build path: none.** The build is credential-free and in-memory; no live server belongs in
the loop. Registry lookups during `/find-reuse` used plain HTTP (OLS), not an MCP server.

**MCP — Stage-2 only (optional `/migrate-neo4j`):** *discover before wrap, satisfied* — **reuse the
ready-made official Neo4j MCP server** ([`neo4j/mcp`](https://github.com/neo4j/mcp),
[`neo4j-contrib/mcp-neo4j`](https://github.com/neo4j-contrib/mcp-neo4j),
[`mcp-neo4j-cypher`](https://pypi.org/project/mcp-neo4j-cypher/)) rather than wrapping our own. It is
**credentialed (DB) → outside the build path**, used only if you later run the migration. We wrap nothing.

**Net:** `input/dependencies.md` stays empty for the build; one ready-made MCP server noted for the
optional Stage-2 migration. KISS — no tooling added that no requirement justifies.
