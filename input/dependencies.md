# Domain-specific dependencies

Approved per-project picks from `/scout-libs` (library-scout-agent, §9). The fixed baseline (§8) lives in
`requirements.txt` and is **not** repeated here. Nothing here enters the framework core — these are
isolated project dependencies, confirmed by the human at gate **H2**.

| Package | Version | Purpose | Why (gap it fills) | Integrated via |
|---|---|---|---|---|
| _(none)_ | | | Baseline (§8) covers the build: rdflib 7.6 has native RDF-star for L2; owlready2+owlrl+Java cover EL reasoning; pySHACL/pyLODE/markitdown already present. No domain library earns a place. | — |

## Ready-made MCP servers reused (discover before wrap, §9)
| Server | Source (awesome-mcp-servers / MCP registry) | Capability | Reuse vs. wrap |
|---|---|---|---|
| _(none on build path)_ | — | Build is credential-free + in-memory; no live server in the loop. | — |
| `mcp-neo4j-cypher` / `neo4j/mcp` | Official Neo4j (github.com/neo4j/mcp, neo4j-contrib/mcp-neo4j, PyPI) | Cypher access to a Neo4j graph | **Reuse** ready-made — **Stage-2 only** (`/migrate-neo4j`), credentialed, never on the build path |

> Reminder: check the **awesome-mcp-servers catalog** + the **MCP registry** for a ready-made server
> before wrapping our own. No credentialed tool on the build path — that is Stage-2 / migration only.
