#!/usr/bin/env python3
"""Generates the Disease Ontology Knowledgebase (DO-KB) ontology from the official DO release.

Usage: python3 generate.py [path/to/doid.json]

The Disease Ontology (DO) is the nomenclature and classification of human disease maintained by the Disease
Ontology Knowledgebase (https://disease-ontology.org). Its release of 29 October 2026 is published in the
HumanDiseaseOntology repository as an OBO Graph JSON file, doid.json, at the v2026-10-29 tag. Its 12,419 active
terms are the content of a knowledge base rather than a schema: each is a disease concept, classified by is_a
links into a hierarchy with a single root, disease (DOID:4), and described by definitions, synonyms, cross
references and subsets. This generator therefore describes the graph that holds that knowledge base, as the MITRE
D3FEND and ATT&CK generators do: each kind of thing a term stands for is a node label, e.g. Disease, Symptom or
Genotype, and each relation a relationship between the labels of its ends.

The relations DO asserts are mostly from the OBO Relations Ontology, which DO imports, so the release names only
the two it declares itself. Their names and definitions are read from the Relations Ontology release of 4 September
2026, and a relation it doesn't declare, e.g. Sequence Ontology has_origin, is named from its identifier.

Writes model.json and model.yaml next to this script. Uses only the Python standard library.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

DO_VERSION = "2026-10-29"
DO_TAG = f"v{DO_VERSION}"
DO_COMMIT = "99e76f3e562bce63ca929607b37cc175fd9951b6"  # the v2026-10-29 tag
DO_RAW = f"https://raw.githubusercontent.com/DiseaseOntology/HumanDiseaseOntology/{DO_COMMIT}/src/ontology/doid.json"
DO_SITE = "https://disease-ontology.org/"
RO_VERSION = "2026-09-04"
RO_RAW = f"http://purl.obolibrary.org/obo/ro/releases/{RO_VERSION}/ro.obo"
SCHEMA = "https://neo4j.com/docs/ontology-graph-spec/1.1.0/schema.json"
OBO = "http://purl.obolibrary.org/obo/"
MAX_DESCRIPTION = 1024

OWL = "http://www.w3.org/2002/07/owl#"
OIO = "http://www.geneontology.org/formats/oboInOwl#"

# The vocabularies DO links its diseases to beyond DO itself, by the namespace of their identifiers, with the node
# label each becomes, the area of the diagram it is drawn in, and the vocabulary's name and page. `noun` is how the
# vocabulary's terms read in prose, e.g. 'a symptom term from the Symptom Ontology'.
VOCABULARIES = {
    "SYMP": {
        "label": "Symptom",
        "area": "Manifestations",
        "name": "Symptom Ontology",
        "noun": "a symptom term from the Symptom Ontology (SYMP)",
        "reference": "https://www.ebi.ac.uk/ols4/ontologies/symp",
    },
    "HP": {
        "label": "Phenotype",
        "area": "Manifestations",
        "name": "Human Phenotype Ontology",
        "noun": "a phenotype term from the Human Phenotype Ontology (HP)",
        "reference": "https://hpo.jax.org/",
    },
    "UBERON": {
        "label": "AnatomicalEntity",
        "area": "Anatomy and organisms",
        "name": "Uber-anatomy Ontology",
        "noun": "an anatomical entity from the Uber-anatomy Ontology (UBERON)",
        "reference": "https://uberon.github.io/",
    },
    "CL": {
        "label": "CellType",
        "area": "Anatomy and organisms",
        "name": "Cell Ontology",
        "noun": "a cell type from the Cell Ontology (CL)",
        "reference": "https://cellontology.org/",
    },
    "NCBITaxon": {
        "label": "Organism",
        "area": "Anatomy and organisms",
        "name": "NCBI Taxonomy",
        "noun": "an organism from the NCBI Taxonomy (NCBITaxon)",
        "reference": "https://www.ncbi.nlm.nih.gov/taxonomy",
    },
    "TRANS": {
        "label": "TransmissionProcess",
        "area": "Anatomy and organisms",
        "name": "Transmission Ontology",
        "noun": "a transmission process from the Transmission Ontology (TRANS)",
        "reference": "https://www.ebi.ac.uk/ols4/ontologies/trans",
    },
    "GENO": {
        "label": "Genotype",
        "area": "Causes and triggers",
        "name": "Genotype Ontology",
        "noun": "a genotype from the Genotype Ontology (GENO)",
        "reference": "https://www.ebi.ac.uk/ols4/ontologies/geno",
    },
    "SO": {
        "label": "Gene",
        "area": "Causes and triggers",
        "name": "Sequence Ontology",
        "noun": "a gene or sequence feature from the Sequence Ontology (SO)",
        "reference": "http://www.sequenceontology.org/",
    },
    "CHEBI": {
        "label": "Chemical",
        "area": "Causes and triggers",
        "name": "Chemical Entities of Biological Interest",
        "noun": "a chemical entity from Chemical Entities of Biological Interest (CHEBI)",
        "reference": "https://www.ebi.ac.uk/chebi/",
    },
    "FOODON": {
        "label": "Food",
        "area": "Causes and triggers",
        "name": "Food Ontology",
        "noun": "a food from the Food Ontology (FOODON)",
        "reference": "https://foodon.org/",
    },
    "MIM": {
        "label": "SusceptibilityFactor",
        "area": "Causes and triggers",
        "name": "Online Mendelian Inheritance in Man",
        "noun": "a phenotype or locus OMIM records as a susceptibility factor (MIM)",
        "reference": "https://www.omim.org/",
    },
    "DISDRIV": {
        "label": "DiseaseDriver",
        "area": "Causes and triggers",
        "name": "Disease Drivers Ontology",
        "noun": "a disease driver from the Disease Drivers Ontology (DISDRIV)",
        "reference": "https://www.ebi.ac.uk/ols4/ontologies/disdriv",
    },
}

# The areas of the diagram, in its order.
AREAS = ["Diseases", "Manifestations", "Anatomy and organisms", "Causes and triggers"]


def words(text):
    """The words of a snake_case or CamelCase name, e.g. has_origin → has, origin."""
    return re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z\d]*|[a-z\d]+", text) or re.findall(r"[A-Za-z0-9]+", text)


def rel_type(name):
    return "_".join(w.upper() for w in words(name))


def local(iri):
    return re.split(r"[/#]", iri)[-1]


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


def sentence(text):
    text = tidy(text)
    if text and text[0].islower():
        text = text[0].upper() + text[1:]
    return text if not text or text[-1] in ".:!?" else text + "."


def describe(*parts):
    """Joins the parts that fit within the description limit, keeping the first one even when it must be cut."""
    out = ""
    for i, part in enumerate(p for p in parts if p):
        candidate = f"{out} {part}".strip()
        if len(candidate) <= MAX_DESCRIPTION:
            out = candidate
        elif i == 0:
            out = part[: MAX_DESCRIPTION - 1].rsplit(" ", 1)[0] + "…"
    return out


#----------------------------------
#   Reading the sources
#----------------------------------


def download(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})) as response:
            return response.read()
    except Exception as error:
        sys.exit(f"could not download {url}: {error}")


def read_relations():
    """The relations of the OBO Relations Ontology release: identifier → its name and definition."""
    text = download(RO_RAW).decode("utf-8", errors="replace")
    relations, current = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            if current and "id" in current:
                relations[current["id"]] = current
            current = {}
        elif current is not None and ": " in line:
            key, _, value = line.partition(": ")
            if key in ("id", "name"):
                current.setdefault(key, value)
            elif key == "def":
                current["def"] = tidy(re.sub(r'^"|"\s*\[.*\]$', "", value))
    if current and "id" in current:
        relations[current["id"]] = current
    # OBO writes OBO identifiers with a colon, e.g. RO:0002452, and the release's IRIs use an underscore,
    # RO_0002452; the release's identifiers are the keys here.
    return {
        re.sub(r"^([A-Za-z]+):(\d+)$", r"\1_\2", iri): {"name": value.get("name", ""), "definition": value.get("def", "")}
        for iri, value in relations.items()
        if value.get("name")
    }


def read_doid(source):
    """The graph of the DO release's OBO Graph JSON, from the pinned release or a local copy of it."""
    if source:
        path = Path(source)
        if path.is_dir():
            path = path / "src" / "ontology" / "doid.json"
        data = json.loads(path.read_text())
    else:
        data = json.loads(download(DO_RAW).decode("utf-8"))
    return data["graphs"][0]


def namespace(iri):
    """The vocabulary a term's identifier belongs to, e.g. NCBITaxon for .../obo/NCBITaxon_666."""
    name = local(iri)
    if name.startswith("DOID_"):
        return "DOID"
    return name.split("_")[0]


#----------------------------------
#   The ontology as data
#----------------------------------


class Release:
    """The active terms, vocabulary terms and relations of the DO release, read out of its OBO Graph JSON."""

    def __init__(self, graph, relations):
        self.version = next(
            (v["val"] for v in graph.get("meta", {}).get("basicPropertyValues", []) if v["pred"] == OWL + "versionInfo"),
            DO_VERSION,
        )
        self.nodes = {}
        self.deprecated = {}
        for node in graph.get("nodes", []):
            if node.get("type") != "CLASS" or namespace(node["id"]) != "DOID":
                continue
            if (node.get("meta") or {}).get("deprecated"):
                self.deprecated[node["id"]] = node
            else:
                self.nodes[node["id"]] = node
        self.properties = {
            node["id"]: node
            for node in graph.get("nodes", [])
            if node.get("type") == "PROPERTY"
        }
        self.relations = relations
        self.edges = graph.get("edges", [])

        self.parents, self.links = {}, []
        self.dropped = {}  # what the release asserts that the model can't, by reason
        for edge in self.edges:
            if edge["sub"] not in self.nodes:
                continue
            if edge["pred"] == "is_a":
                if edge["obj"] in self.nodes:
                    self.parents.setdefault(edge["sub"], []).append(edge["obj"])
                else:
                    self.dropped.setdefault("is_a links to terms the release deprecates", []).append(local(edge["obj"]))
            elif edge["obj"] in self.nodes:
                self.links.append(edge)
            elif namespace(edge["obj"]) in VOCABULARIES:
                self.links.append(edge)
            else:
                self.dropped.setdefault("links to a vocabulary this generator doesn't know", []).append(
                    local(edge["obj"])
                )

        self.relation_name = {}
        for iri in {edge["pred"] for edge in self.edges}:
            declared = self.properties.get(iri)
            known = self.relations.get(local(iri))
            name = (declared or {}).get("lbl") or (known or {}).get("name") or " ".join(words(local(iri)))
            self.relation_name[iri] = tidy(name)

        self.external = {}  # vocabulary → {term IRI → the links that name it}
        for edge in self.links:
            if edge["obj"] in self.nodes:
                continue
            self.external.setdefault(namespace(edge["obj"]), {}).setdefault(edge["obj"], []).append(edge)

    def relation_definition(self, iri):
        declared = self.properties.get(iri)
        if declared:
            return tidy(((declared.get("meta") or {}).get("definition") or {}).get("val", ""))
        return tidy((self.relations.get(local(iri)) or {}).get("definition", ""))

    def label(self, iri):
        return tidy((self.nodes.get(iri) or {}).get("lbl", "")) or local(iri)


def term_uri_property(singular):
    return {
        "type": "STRING",
        "name": "uri",
        "description": f"The identifier of the {singular} individual: its IRI in the source vocabulary. Unique "
        "within a data set.",
        "reference": "https://www.w3.org/TR/rdf11-concepts/#section-IRIs",
    }


def name_property(text):
    return {"type": "STRING", "name": "name", "description": text, "reference": DO_SITE}


def uri_key(label):
    return {f"key_{label}": {"type": "KEY", "properties": ["uri"], "name": f"uri_{label}_key"}}


def name_exists(label):
    return {f"exists_{label}_name": {"type": "EXISTS", "properties": ["name"], "name": f"name_{label}_exists"}}


def build(release):
    # The properties of a Disease node, from the release's annotations.
    disease_properties = {
        "uri": term_uri_property("disease"),
        "doid": {
            "type": "STRING",
            "name": "doid",
            "description": "The DO identifier of the term, e.g. `DOID:1498`, matching `^DOID:\\d+$`.",
            "reference": DO_SITE,
            "pattern": r"^DOID:\d+$",
        },
        "name": name_property("The preferred name of the disease, e.g. `cholera`."),
        "definition": {
            "type": "STRING",
            "name": "definition",
            "description": "The definition the release gives the term, e.g. what the disease is and how it "
            "manifests.",
            "reference": DO_SITE,
        },
        "synonyms": {
            "type": "LIST<STRING>",
            "name": "synonyms",
            "description": "The exact, broad, narrow and related synonyms the release gives the term, e.g. `flu` "
            "for influenza.",
            "reference": OIO + "hasExactSynonym",
        },
        "xrefs": {
            "type": "LIST<STRING>",
            "name": "xrefs",
            "description": "The identifiers the term has in other vocabularies, e.g. `MESH:D002771` and "
            "`ICD10CM:A00` for cholera.",
            "reference": DO_SITE,
        },
        "subsets": {
            "type": "LIST<STRING>",
            "name": "subsets",
            "description": "The DO subsets, or slims, the term belongs to, e.g. `DO_infectious_disease_slim`.",
            "reference": DO_SITE,
        },
        "altIds": {
            "type": "LIST<STRING>",
            "name": "altIds",
            "description": "The alternative identifiers that previously denoted the term, e.g. `DOID:1234`.",
            "reference": DO_SITE,
        },
    }

    nodes = {
        "Disease": {
            "labels": {"identifier": "Disease"},
            "description": describe(
                "A disease term of the Disease Ontology: a kind of disease, e.g. cholera, influenza or asthma, as "
                "DO defines and classifies it.",
                f"Holds the {len(release.nodes):,} active DO terms of the {release.version} release. The is_a links "
                f"between them form the hierarchy whose single root is disease (DOID:4); {sum(1 for p in release.parents.values() if len(p) > 1):,} "
                "terms have more than one parent, so a disease can be classified several ways.",
            ),
            "reference": DO_SITE,
            "properties": disease_properties,
            "constraints": {
                **uri_key("Disease"),
                **name_exists("Disease"),
                "exists_Disease_doid": {"type": "EXISTS", "properties": ["doid"], "name": "doid_Disease_exists"},
            },
            "extensions": {
                "custom": {
                    "vocabulary": "DOID",
                    "area": "Diseases",
                    "count": len(release.nodes),
                    "terms": len(release.nodes),
                }
            },
        }
    }

    for code in AREAS[1:]:
        for vocabulary, meta in VOCABULARIES.items():
            if meta["area"] != code:
                continue
            terms = release.external.get(vocabulary, {})
            if not terms:
                continue
            used = sorted({release.relation_name[edge["pred"]] for links in terms.values() for edge in links})
            nodes[meta["label"]] = {
                "labels": {"identifier": meta["label"]},
                "description": describe(
                    sentence(f"{meta['noun'][0].upper() + meta['noun'][1:]} in the DO knowledge base."),
                    f"Holds the {len(terms):,} distinct {meta['name']} terms that DO links a disease to, through "
                    + ", ".join(f"'{name}'" for name in used)
                    + ".",
                ),
                "reference": meta["reference"],
                "properties": {
                    "uri": term_uri_property(meta["label"]),
                    "name": name_property(f"The preferred name of the {meta['label']} term, e.g. the name the "
                                          "source vocabulary gives it."),
                },
                "constraints": {**uri_key(meta["label"]), **name_exists(meta["label"])},
                "extensions": {
                    "custom": {
                        "vocabulary": vocabulary,
                        "area": meta["area"],
                        "count": len(terms),
                    }
                },
            }

    relationships = {}
    # The is_a hierarchy is one relationship, SUBCLASS_OF, from a term to each of its parents.
    parents = sum(len(p) for p in release.parents.values())
    relationships["Disease_SUBCLASS_OF_Disease"] = {
        "type": "SUBCLASS_OF",
        "from": {"node": "Disease"},
        "to": {"node": "Disease"},
        "description": describe(
            "The more general disease term the term is a kind of, from the release's is_a links.",
            f"Links {parents:,} pairs: every active term but disease has at least one parent, and "
            f"{sum(1 for p in release.parents.values() if len(p) > 1):,} have more than one, e.g. influenza is both "
            "a respiratory system disease and a viral infectious disease.",
        ),
        "reference": DO_SITE,
        "extensions": {
            "custom": {
                "iri": OBO + "RO#_is_a",
                "links": parents,
                "hierarchy": True,
                "derived": True,
            }
        },
    }

    gathered = {}  # (type, target label) → the links, their predicates and the diseases that start them
    for edge in release.links:
        target = "Disease" if edge["obj"] in release.nodes else VOCABULARIES[namespace(edge["obj"])]["label"]
        kind = rel_type(release.relation_name[edge["pred"]])
        entry = gathered.setdefault((kind, target), {"edges": [], "predicates": set()})
        entry["edges"].append(edge)
        entry["predicates"].add(edge["pred"])

    for (kind, target), entry in sorted(gathered.items()):
        edges = entry["edges"]
        examples, seen = [], set()
        for edge in sorted(edges, key=lambda e: (release.label(e["sub"]), local(e["obj"]))):
            if edge["sub"] not in seen:
                examples.append(f"{release.label(edge['sub'])} → {local(edge['obj'])}")
                seen.add(edge["sub"])
            if len(examples) == 3:
                break
        definition = next(
            (d for d in (release.relation_definition(p) for p in sorted(entry["predicates"])) if d), ""
        )
        sources = sorted({local(edge["sub"]) for edge in edges})
        relationships[f"Disease_{kind}_{target}"] = {
            "type": kind,
            "from": {"node": "Disease"},
            "to": {"node": target},
            "description": describe(
                sentence(definition),
                f"Links {len(edges):,} disease/term pairs from {len(sources):,} diseases, to {target} nodes, "
                f"e.g. {'; '.join(examples)}.",
            ),
            "reference": sorted(entry["predicates"])[0],
            "extensions": {
                "custom": {
                    "iri": sorted(entry["predicates"])[0],
                    "links": len(edges),
                    "derived": True,
                }
            },
        }

    return {
        "schema": SCHEMA,
        "version": release.version,
        "id": "disease-ontology",
        "name": f"Disease Ontology (DO-KB) {release.version}",
        "description": (
            "The Human Disease Ontology (DO), the nomenclature and classification of human disease maintained by "
            f"the Disease Ontology Knowledgebase (https://disease-ontology.org), from its {release.version} release. "
            f"Its {len(release.nodes):,} active terms describe disease concepts: disease (DOID:4) and its subtypes, "
            "classified by is_a links and described by definitions, synonyms, cross references and subsets. As each "
            "term is a concept in a knowledge base rather than a schema, the model describes the graph that holds "
            "them: a Disease node for the DO terms, and a node for each vocabulary DO links diseases to, e.g. "
            "Symptom, Phenotype, AnatomicalEntity, Genotype or Organism. SUBCLASS_OF holds the is_a hierarchy; each "
            "other relation of DO, such as has symptom or disease has location, is a relationship from Disease to "
            "the label of its target vocabulary. Generated from the release's OBO Graph JSON, doid.json, at the "
            f"{DO_TAG} tag, with the relations' names and definitions read from the Relations Ontology "
            f"{RO_VERSION} release. Deprecated terms are left out."
        ),
        "nodes": nodes,
        "relationships": relationships,
    }


def yaml(value, indent=0):
    """Emits YAML in block style, with every string JSON-quoted so it is read back unchanged."""
    pad = "  " * indent
    lines = []
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}{json.dumps(k)}:")
                lines.append(yaml(v, indent + 1))
            else:
                lines.append(f"{pad}{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}")
    else:
        for v in value:
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}-")
                lines.append(yaml(v, indent + 1))
            else:
                lines.append(f"{pad}- {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(lines)


# The simplified ontology, which ../../simplify.py builds into simplified/: a disease is a kind of other diseases
# and has features, such as its symptoms, phenotypes, locations, causes and triggers. The vocabularies DO links to
# become one Feature node whose kind says what the feature is.
SIMPLIFIED = {
    "name": "Disease Ontology (DO-KB), simplified",
    "description": (
        "A simplified view of the Human Disease Ontology as a property graph: diseases are classified by being a "
        "kind of other diseases, and each has features, which are its symptoms, phenotypes, locations, the "
        "organisms, genotypes, genes and chemicals it has a basis in, the routes it is transmitted by, and its "
        "susceptibility factors and drivers. The vocabularies DO refers to become one Feature node, whose kind "
        "says which vocabulary the feature is from, and names, identifiers, definitions and synonyms are values on "
        "the nodes rather than nodes of their own. Derived from the full DO-KB ontology in the folder above, which "
        "every node, property and relationship cites."
    ),
    "nodes": {
        "Disease": {
            "source": "Disease",
            "description": (
                "A disease term of the Disease Ontology, e.g. cholera, influenza or asthma, with the identifier and "
                "definition DO gives it."
            ),
            "area": "Diseases",
            "properties": {
                "uri": {"source": "Disease.uri", "key": True, "description": "The IRI of the disease term."},
                "doid": {
                    "source": "Disease.doid",
                    "required": True,
                    "description": "The DO identifier of the disease, e.g. DOID:1498.",
                },
                "name": {"source": "Disease.name", "required": True, "description": "The disease's preferred name."},
                "definition": {"source": "Disease.definition", "description": "What the disease is."},
                "synonyms": {"source": "Disease.synonyms", "description": "Other names for the disease."},
                "xrefs": {
                    "source": "Disease.xrefs",
                    "description": "The disease's identifiers in other vocabularies, e.g. MESH:D002771.",
                },
            },
        },
        "Feature": {
            "source": [
                "Symptom", "Phenotype", "AnatomicalEntity", "CellType", "Organism", "TransmissionProcess",
                "Genotype", "Gene", "Chemical", "Food", "SusceptibilityFactor", "DiseaseDriver",
            ],
            "description": (
                "Something a disease has or is linked to: a symptom or phenotype it causes, an anatomical entity "
                "or cell type it is located in, an organism, genotype, gene or chemical it has a basis in, a route "
                "it is transmitted by, or a susceptibility factor or driver."
            ),
            "area": "Manifestations and causes",
            "properties": {
                "uri": {"source": "Symptom.uri", "key": True, "description": "The IRI of the feature term."},
                "name": {"source": "Symptom.name", "required": True, "description": "What the feature is."},
                "kind": {
                    "source": [
                        "Symptom", "Phenotype", "AnatomicalEntity", "CellType", "Organism", "TransmissionProcess",
                        "Genotype", "Gene", "Chemical", "Food", "SusceptibilityFactor", "DiseaseDriver",
                    ],
                    "one_of": [
                        "Symptom", "Phenotype", "AnatomicalEntity", "CellType", "Organism", "TransmissionProcess",
                        "Genotype", "Gene", "Chemical", "Food", "SusceptibilityFactor", "DiseaseDriver",
                    ],
                    "required": True,
                    "description": "The vocabulary the feature comes from, e.g. Symptom or Genotype.",
                },
            },
        },
    },
    "relationships": [
        {
            "type": "SUBCLASS_OF",
            "from": "Disease",
            "to": "Disease",
            "source": "Disease_SUBCLASS_OF_Disease",
            "description": "A more general disease this disease is a kind of.",
        },
        {
            "type": "HAS_FEATURE",
            "from": "Disease",
            "to": "Feature",
            "source": [
                "Disease_HAS_SYMPTOM_Symptom",
                "Disease_HAS_PHENOTYPE_Phenotype",
                "Disease_DISEASE_HAS_LOCATION_AnatomicalEntity",
                "Disease_DISEASE_HAS_LOCATION_CellType",
                "Disease_HAS_MATERIAL_BASIS_IN_Genotype",
                "Disease_HAS_MATERIAL_BASIS_IN_Organism",
                "Disease_HAS_MATERIAL_BASIS_IN_CellType",
                "Disease_HAS_MATERIAL_BASIS_IN_Gene",
                "Disease_HAS_MATERIAL_BASIS_IN_Chemical",
                "Disease_DISEASE_HAS_BASIS_IN_Phenotype",
                "Disease_DISEASE_HAS_BASIS_IN_Gene",
                "Disease_DISEASE_HAS_BASIS_IN_Symptom",
                "Disease_DERIVES_FROM_CellType",
                "Disease_DERIVES_FROM_AnatomicalEntity",
                "Disease_EXISTENCE_STARTS_DURING_Phenotype",
                "Disease_HAS_MAJOR_SUSCEPTIBILITY_FACTOR_SusceptibilityFactor",
                "Disease_TRANSMITTED_BY_TransmissionProcess",
                "Disease_TRANSMITTED_BY_Organism",
                "Disease_HAS_ALLERGIC_TRIGGER_Chemical",
                "Disease_HAS_ALLERGIC_TRIGGER_Food",
                "Disease_HAS_ALLERGIC_TRIGGER_Organism",
                "Disease_HAS_DISEASE_DRIVER_Chemical",
                "Disease_HAS_DISEASE_DRIVER_DiseaseDriver",
                "Disease_HAS_DISEASE_DRIVER_Organism",
                "Disease_HAS_ORIGIN_AnatomicalEntity",
                "Disease_ADJACENT_TO_AnatomicalEntity",
                "Disease_DISEASE_HAS_FEATURE_Disease",
            ],
            "description": (
                "Something the disease has: its symptom, phenotype, location, cause, transmission route or "
                "susceptibility factor."
            ),
        },
    ],
}


def main():
    release = Release(read_doid(sys.argv[1] if len(sys.argv) > 1 else None), read_relations())
    model = build(release)
    out = Path(__file__).parent
    (out / "model.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    (out / "model.yaml").write_text(yaml(model) + "\n")
    print(f"DO {release.version}: {len(release.nodes):,} active disease terms, {len(release.deprecated):,} deprecated")
    print(f"{len(model['nodes'])} nodes, {len(model['relationships'])} relationships")
    sys.path.insert(0, str(out.resolve().parents[1]))  # simplify.py, shared by every standard
    import simplify

    simplify.write(model, SIMPLIFIED, out)
    for reason, terms in sorted(release.dropped.items()):
        print(f"not kept, {reason}: {len(terms):,} ({', '.join(sorted(set(terms))[:8])}…)")


if __name__ == "__main__":
    main()
