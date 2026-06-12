# motus-onto

A validated, versioned **ontology for Motus** — the sports-science research-discovery platform for
endurance athletes — built with the domain-agnostic **ontology-creator framework**.

## How this repo is organised
- **`input/`** — the Motus domain material (project description, DB schema, controlled vocabularies,
  domain notes). Together with `output/`, this is the **only** place Motus-specific content lives.
- **`.claude/`, `tools/`, `mcp/`, `migration/`** + the reference docs (`LIMITATIONS.md`,
  `preferences.md`, `neon-scenarios.md`, `provenance-levels.md`, `CLAUDE.md`) — a **snapshot
  instantiation of the ontology-creator framework**. Domain-agnostic; don't put domain content here.
- **`output/`** *(created on first run)* — the deliverables: `ORSD.md`, `ontology.ttl`, `docs/`,
  `evaluation_report.md`, and the git-versioned project memory (`project-memory.json` + `events.jsonl`).

## Run it
Open this folder in Claude Code and run **`/start`**. The framework ingests `input/`, then stops at four
human gates for your decision:
**H1** competency questions / scope → **H2** direction (reuse, OWL profile, provenance) →
**H3** the drawn structure → **H4** validation + evaluation. Read `LIMITATIONS.md` first — the honest
caveats apply.

## What's already known about this domain (from `input/`)
- NeOn **Scenario 2** (re-engineer a DB → ontology): the Supabase/Postgres schema is the conceptual
  signal; rich semantics currently live flattened in `text[]` arrays.
- Provenance **L2** is the natural fit: every LLM-assigned tag already carries a confidence score +
  verification status (statement-level evidence).
- Anatomy (body regions / muscles) is a real **reuse** candidate (FMA / Uberon / Z-Anatomy).

## Provenance of the framework
The ontology-creator framework's canonical home is the separate `graph-setup` repo. This is an
application snapshot; framework improvements are re-copied from there (this repo never edits the
agnostic core — domain work goes only in `input/` and `output/`).
