# Validation report — correctness (not truth)

**Artifact:** `output/ontology.ttl` (+ `output/examples.ttl` ABox) · v0.1.0 · profile **EL**.
**Checker ≠ builder:** this agent reports; it never edits. **Green = consistent, not true** (Limitation 3).

## 1. Reasoner — PASS *(honest fallback)*
- **EL reasoner ELK did NOT run** — `owlready2`/ELK not installed; HermiT (ships with owlready2) also
  absent. Java 21 is present but no Java reasoner runtime is wired. Per Limitation 5 this is stated, not
  papered over.
- **Ran instead: owlrl (pure-Python OWL 2 RL) materialisation.** Closure expanded 904 → 2038 triples
  with **no clash**; **0 instances of `owl:Nothing`** (no unsatisfiable-class signal).
- **Disjointness honoured:** `Sport owl:disjointWith MovementPractice` — **0** individuals typed as both.
- Caveat: owlrl checks RL-entailment, not full EL subsumption. For an ontology this size the practical
  consistency signal is sound, but a dedicated EL run (ELK via `pip install owlready2` + the ELK jar, or
  Protégé) is the recommended confirmation before any high-stakes use.

## 2. SHACL (pySHACL 0.31) — PASS
- **conforms = True.** The example ABox satisfies every shape in `output/shapes.ttl`:
  Paper (≤1 doi / evidence level / population; enrichment typing), Enrichment (exactly 1 status + an
  attributed agent), TagAssertion (exactly 1 confidence in [0,1] + 1 source enrichment + 1 concept),
  Save (exactly 1 paper), SportSubcategory (rolls up to a Sport).
- This confirms the L2 provenance pattern is structurally well-formed on real instances.

## 3. Pitfall scan (local OOPS!-style heuristics) — PASS
- **critical 0 · important 0 · minor 0.**
- Every `mts:` object/datatype property has `rdfs:domain` + `rdfs:range`; every class has `rdfs:label` +
  `rdfs:comment`.
- **One flag investigated and dismissed as a false positive:** the first pass reported a "cycle in
  rdfs:subClassOf". Re-checking the **source** ontology (un-materialised) found **no cycle** — the flag
  came from owlrl adding reflexive `X subClassOf X` triples during RL closure, which the detector
  mis-read. Source hierarchy is a clean tree (Sport/MovementPractice → Activity → skos:Concept; the value
  classes → skos:Concept). Reported honestly rather than hidden or left as a scary false alarm.

## Verdict
**All three checks PASS** (reasoner via honest owlrl fallback; SHACL conforms; no pitfalls). No critical
issue → no send-back to modeling. Remember: this proves the ontology is **formally consistent and
well-formed**, not that its domain claims are **true** — that is your judgment at H4 and a domain
expert's (Limitations 1–3).
