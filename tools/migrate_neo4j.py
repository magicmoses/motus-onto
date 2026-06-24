#!/usr/bin/env python3
"""
Motus ontology → Neo4j Aura migration (one-way, read-only from the TTL).

Reads credentials from .env (never hardcoded).
Loads output/ontology.ttl + output/examples.ttl via rdflib, then
pushes nodes + relationships into Neo4j.

Usage:
    python tools/migrate_neo4j.py [--wipe]   # --wipe clears the DB first
"""
import os, sys, argparse
from pathlib import Path

# ── credentials from .env ───────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
env_path = ROOT / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

URI      = os.environ["NEO4J_URI"]
USER     = os.environ["NEO4J_USER"]
PASSWORD = os.environ["NEO4J_PASSWORD"]
DATABASE = os.environ["NEO4J_DATABASE"]

# ── rdflib + graph load ─────────────────────────────────────────────────────
import rdflib
from rdflib import RDF, RDFS, OWL, URIRef, Literal
from rdflib.namespace import SKOS, DCTERMS, XSD

MTS  = rdflib.Namespace("https://example.org/motus/onto#")
PROV = rdflib.Namespace("http://www.w3.org/ns/prov#")
OBO  = rdflib.Namespace("http://purl.obolibrary.org/obo/")

g = rdflib.Graph()
g.parse(str(ROOT / "output" / "ontology.ttl"), format="turtle")
g.parse(str(ROOT / "output" / "examples.ttl"), format="turtle")
print(f"Loaded {len(g)} triples from ontology.ttl + examples.ttl")

# ── helpers ──────────────────────────────────────────────────────────────────
def local(uri):
    """Short name from an IRI."""
    u = str(uri)
    for prefix in ("https://example.org/motus/onto#",
                   "http://www.w3.org/2004/02/skos/core#",
                   "http://purl.org/dc/terms/",
                   "http://www.w3.org/ns/prov#",
                   "http://purl.obolibrary.org/obo/"):
        if u.startswith(prefix):
            return u[len(prefix):]
    return u.split("/")[-1].split("#")[-1]

MTS_CLASSES = set()
for c in g.subjects(RDF.type, OWL.Class):
    if str(c).startswith(str(MTS)):
        MTS_CLASSES.add(c)

def neo4j_label(type_uri):
    """Map an mts: class IRI to a Neo4j node label."""
    return local(type_uri)

def node_labels(individual):
    """Return all Neo4j labels for an individual (its mts: types)."""
    labels = []
    for t in g.objects(individual, RDF.type):
        if t in MTS_CLASSES:
            labels.append(neo4j_label(t))
        elif t == PROV.Agent or t == PROV.SoftwareAgent:
            labels.append("Agent")
    return list(set(labels)) or ["Resource"]

# Collect all named individuals AND ABox instances typed with an mts: class
_seeds = set(g.subjects(RDF.type, OWL.NamedIndividual))
for cls in MTS_CLASSES:
    for ind in g.subjects(RDF.type, cls):
        _seeds.add(ind)
# also pick up prov:Agent instances in the mts namespace
for ind in g.subjects(RDF.type, PROV.SoftwareAgent):
    _seeds.add(ind)

INDIVIDUALS = {}
for ind in _seeds:
    if not str(ind).startswith(str(MTS)):
        continue
    props = {}
    props["iri"] = str(ind)
    props["id"]  = local(ind)
    # prefLabel / rdfs:label / dcterms:title
    pl = g.value(ind, SKOS.prefLabel)
    if pl: props["prefLabel"] = str(pl)
    lbl = g.value(ind, RDFS.label)
    if lbl: props["name"] = str(lbl)
    title = g.value(ind, DCTERMS.title)
    if title: props["title"] = str(title)
    doi = g.value(ind, MTS.doi)
    if doi: props["doi"] = str(doi)
    date = g.value(ind, DCTERMS.date)
    if date: props["date"] = str(date)
    ln = g.value(ind, MTS.listName)
    if ln: props["listName"] = str(ln)
    conf = g.value(ind, MTS.confidence)
    if conf: props["confidence"] = float(conf)
    # Uberon exactMatch
    em = g.value(ind, SKOS.exactMatch)
    if em: props["uberonIRI"] = str(em)
    INDIVIDUALS[ind] = {"labels": node_labels(ind), "props": props}

# Object-property relations between individuals
REL_PROPS = {
    MTS.taggedWithSport:      "TAGGED_WITH_SPORT",
    MTS.taggedWithRegion:     "TAGGED_WITH_REGION",
    MTS.taggedWithTopic:      "TAGGED_WITH_TOPIC",
    MTS.taggedWithDimension:  "TAGGED_WITH_DIMENSION",
    MTS.taggedWithPractice:   "TAGGED_WITH_PRACTICE",
    MTS.hasTag:               "HAS_TAG",
    MTS.comprisesMuscle:      "COMPRISES_STRUCTURE",
    MTS.primarilyLoads:       "PRIMARILY_LOADS",
    MTS.injuryProneRegion:    "INJURY_PRONE_REGION",
    MTS.hasEvidenceLevel:     "HAS_EVIDENCE_LEVEL",
    MTS.hasStudyType:         "HAS_STUDY_TYPE",
    MTS.hasPopulation:        "HAS_POPULATION",
    MTS.hasEnrichment:        "HAS_ENRICHMENT",
    MTS.enrichmentStatus:     "ENRICHMENT_STATUS",
    MTS.fromEnrichment:       "FROM_ENRICHMENT",
    MTS.assertedConcept:      "ASSERTED_CONCEPT",
    MTS.primarySport:         "PRIMARY_SPORT",
    MTS.interestedInTopic:    "INTERESTED_IN_TOPIC",
    MTS.saved:                "SAVED",
    MTS.savedPaper:           "SAVED_PAPER",
    PROV.wasAttributedTo:     "ATTRIBUTED_TO",
    SKOS.broader:             "BROADER",
}

EDGES = []
for prop, rel_type in REL_PROPS.items():
    for s, o in g.subject_objects(prop):
        if s in INDIVIDUALS and o in INDIVIDUALS:
            EDGES.append((s, rel_type, o))

print(f"Individuals: {len(INDIVIDUALS)}  Edges: {len(EDGES)}")

# ── Neo4j push ───────────────────────────────────────────────────────────────
from neo4j import GraphDatabase

def push(wipe=False):
    with GraphDatabase.driver(URI, auth=(USER, PASSWORD)) as driver:
        driver.verify_connectivity()
        print(f"Connected to {URI}")

        with driver.session(database=DATABASE) as session:
            if wipe:
                session.run("MATCH (n) DETACH DELETE n")
                print("  Wiped existing data.")

            # Create a uniqueness constraint on iri (idempotent)
            try:
                session.run("CREATE CONSTRAINT motus_iri IF NOT EXISTS FOR (n:Resource) REQUIRE n.iri IS UNIQUE")
            except Exception:
                pass  # constraint may already exist or syntax differs by version

            # Nodes — batched
            node_batch = [
                {"iri": str(ind), "labels": data["labels"], "props": data["props"]}
                for ind, data in INDIVIDUALS.items()
            ]
            # Neo4j doesn't allow dynamic labels in UNWIND easily, so push per-label-set
            from collections import defaultdict
            by_labels = defaultdict(list)
            for nb in node_batch:
                key = tuple(sorted(nb["labels"]))
                by_labels[key].append(nb["props"])

            node_count = 0
            for label_tuple, props_list in by_labels.items():
                label_str = ":".join(label_tuple)
                cypher = f"""
                    UNWIND $batch AS row
                    MERGE (n:{label_str} {{iri: row.iri}})
                    SET n += row
                """
                session.run(cypher, batch=props_list)
                node_count += len(props_list)
            print(f"  Merged {node_count} nodes.")

            # Edges — batched by type
            by_rel = defaultdict(list)
            for s, rel, o in EDGES:
                by_rel[rel].append({"src": str(s), "tgt": str(o)})

            edge_count = 0
            for rel_type, pairs in by_rel.items():
                cypher = f"""
                    UNWIND $batch AS row
                    MATCH (a {{iri: row.src}}), (b {{iri: row.tgt}})
                    MERGE (a)-[:{rel_type}]->(b)
                """
                session.run(cypher, batch=pairs)
                edge_count += len(pairs)
            print(f"  Merged {edge_count} relationships.")

            # Quick verification
            result = session.run("MATCH (n) RETURN count(n) AS nodes")
            print(f"  Total nodes in DB: {result.single()['nodes']}")
            result = session.run("MATCH ()-[r]->() RETURN count(r) AS rels")
            print(f"  Total relationships in DB: {result.single()['rels']}")

    print("Migration complete.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--wipe", action="store_true", help="Delete all nodes first (clean slate)")
    args = parser.parse_args()
    push(wipe=args.wipe)
