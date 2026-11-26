# Disease Ontology (DO-KB) 2026-10-29

An ontology for the [Human Disease Ontology](https://disease-ontology.org) (DO), the nomenclature and
classification of human disease maintained by the Disease Ontology Knowledgebase (DO-KB). DO describes disease as a
standard the biomedical community can reuse: a single hierarchy of disease concepts, from disease (DOID:4) through
infectious disease, respiratory system disease or genetic disease down to individual diseases such as cholera,
influenza and asthma. Each term carries a definition, synonyms, identifiers in other vocabularies and membership of
the DO subsets, or slims, and is linked to the organisms, genotypes, genes, anatomical entities, symptoms,
phenotypes, chemicals and transmission routes that explain it.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The ontology, as YAML and as JSON |
| [`generate.py`](generate.py) | Generates both files from the DO 2026-10-29 release and the Relations Ontology 2026-09-04 release |
| [`model.svg`](model.svg) | A diagram of the ontology |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: cholera, influenza and asthma and their features |
| [`model.cypher`](model.cypher) | A Cypher script creating the model's constraints and loading the sample data |
| [`simplified/`](simplified) | A simplified ontology of the standard's base entities, as a property graph, with its own diagram, sample data and Cypher script |
| [`../../visualise.py`](../../visualise.py) | Generates the diagram (shared by every standard) from `model.json`, checking that `model.yaml` matches it |
| [`../../cypher.py`](../../cypher.py) | Generates `model.cypher` (shared by every standard) from `model.json` and `sample.json` |

## Source

The model is generated from the DO release of 29 October 2026,
[`doid.json`](https://github.com/DiseaseOntology/HumanDiseaseOntology/blob/v2026-10-29/src/ontology/doid.json), at
commit [`99e76f3`](https://github.com/DiseaseOntology/HumanDiseaseOntology/tree/99e76f3e562bce63ca929607b37cc175fd9951b6)
of the [`HumanDiseaseOntology`](https://github.com/DiseaseOntology/HumanDiseaseOntology) repository, the commit of
the [`v2026-10-29`](https://github.com/DiseaseOntology/HumanDiseaseOntology/releases/tag/v2026-10-29) tag. The file
is the release in [OBO Graph JSON](https://github.com/geneontology/obographs), the format OBO publishes beside its
OWL and OBO files: 12,419 active DOID disease terms, 2,520 deprecated terms, and 27,139 is_a and relation edges.

DO imports the [OBO Relations Ontology](http://obofoundry.org/ontology/ro.html) (RO) and declares only two of the
relations it uses itself, `has material basis in` (IDO:0000664) and `is_a`. The others are identified by their RO
IRIs, and their names and definitions are read from the RO release of 4 September 2026
([`ro.obo`](http://purl.obolibrary.org/obo/ro/releases/2026-09-04/ro.obo)). The three `has_origin` links are from
the Sequence Ontology, which the RO file doesn't name, so that relation is named from its identifier.

To regenerate:

```bash
python3 generate.py                                  # downloads the pinned release from GitHub and the RO release
python3 generate.py path/to/HumanDiseaseOntology     # or a checkout of the repository at v2026-10-29
python3 generate.py path/to/doid.json                # or the release file itself
```

## The model

DO is a knowledge base rather than a schema: each of its terms denotes a disease concept that data annotates, and
the terms are held as data, as the objects of MITRE ATT&CK and the classes of MITRE D3FEND are. The model therefore
describes the graph that holds them: one node label for the DO terms, `Disease`, and one for each vocabulary DO
links diseases to, with a relationship for each relation between the labels of its ends.

| Node | Vocabulary | Holds | Properties |
|---|---|---|---|
| `Disease` | DOID, the Disease Ontology | 12,419 active disease terms | `uri`, `doid`, `name`, `definition`, `synonyms`, `xrefs`, `subsets`, `altIds` |
| `Symptom` | SYMP, the Symptom Ontology | 306 terms | `uri`, `name` |
| `Phenotype` | HP, the Human Phenotype Ontology | 124 terms | `uri`, `name` |
| `AnatomicalEntity` | UBERON, the Uber-anatomy Ontology | 252 terms | `uri`, `name` |
| `CellType` | CL, the Cell Ontology | 42 terms | `uri`, `name` |
| `Organism` | NCBITaxon, the NCBI Taxonomy | 243 terms | `uri`, `name` |
| `TransmissionProcess` | TRANS, the Transmission Ontology | 12 terms | `uri`, `name` |
| `Genotype` | GENO, the Genotype Ontology | 11 terms | `uri`, `name` |
| `Gene` | SO, the Sequence Ontology | 9 terms | `uri`, `name` |
| `Chemical` | CHEBI, Chemical Entities of Biological Interest | 88 terms | `uri`, `name` |
| `Food` | FOODON, the Food Ontology | 24 terms | `uri`, `name` |
| `SusceptibilityFactor` | MIM, Online Mendelian Inheritance in Man | 267 terms | `uri`, `name` |
| `DiseaseDriver` | DISDRIV, the Disease Drivers Ontology | 2 terms | `uri`, `name` |

Every node's `uri` is its term's IRI in its vocabulary, and is the key the node is merged on. A disease's `doid` is
its DO identifier, e.g. `DOID:1498`, matching `^DOID:\d+$`; its `synonyms`, `xrefs`, `subsets` and `altIds` are the
release's annotations: alternative names, identifiers in vocabularies such as MeSH and ICD-10, DO slim membership,
and identifiers that previously denoted the term. A vocabulary node's `name` is the term's preferred name in that
vocabulary, where the graph gives one.

| Relationship | From | To | DO relation | Links |
|---|---|---|---|---|
| `SUBCLASS_OF` | `Disease` | `Disease` | `is_a` | 17,635 |
| `ADJACENT_TO` | `Disease` | `AnatomicalEntity` | RO:0002220 `adjacent to` | 2 |
| `DERIVES_FROM` | `Disease` | `AnatomicalEntity`, `CellType` | RO:0001000 `derives from` | 19, 372 |
| `DISEASE_HAS_BASIS_IN` | `Disease` | `Gene`, `Phenotype`, `Symptom` | RO:0004019 `disease has basis in` | 237, 286, 9 |
| `DISEASE_HAS_FEATURE` | `Disease` | `Disease` | RO:0004029 `disease has feature` | 146 |
| `DISEASE_HAS_LOCATION` | `Disease` | `AnatomicalEntity`, `CellType` | RO:0004026 `disease has location` | 825, 9 |
| `EXISTENCE_STARTS_DURING` | `Disease` | `Phenotype` | RO:0002488 `existence starts during` | 360 |
| `HAS_ALLERGIC_TRIGGER` | `Disease` | `Chemical`, `Food`, `Organism` | RO:0001022 `has allergic trigger` | 84, 24, 15 |
| `HAS_DISEASE_DRIVER` | `Disease` | `Chemical`, `DiseaseDriver`, `Organism` | RO:0007001 `has disease driver` | 42, 17, 1 |
| `HAS_MAJOR_SUSCEPTIBILITY_FACTOR` | `Disease` | `SusceptibilityFactor` | RO:0004005 `has major susceptibility factor` | 267 |
| `HAS_MATERIAL_BASIS_IN` | `Disease` | `CellType`, `Chemical`, `Gene`, `Genotype`, `Organism` | IDO:0000664 `has material basis in` | 46, 2, 19, 3,813, 258 |
| `HAS_ORIGIN` | `Disease` | `AnatomicalEntity` | SO `has_origin` | 3 |
| `HAS_PHENOTYPE` | `Disease` | `Phenotype` | RO:0002200 `has phenotype` | 212 |
| `HAS_SYMPTOM` | `Disease` | `Symptom` | RO:0002452 `has symptom` | 2,262 |
| `TRANSMITTED_BY` | `Disease` | `TransmissionProcess`, `Organism` | RO:0002451 `transmitted by` | 122, 52 |

A relation whose ends fall in more than one vocabulary becomes one relationship per target label, e.g.
`HAS_MATERIAL_BASIS_IN` to `Genotype` and to `Organism`. A relationship's `extensions.custom.iri` records the
relation, or relations, it comes from, and `links` its number of pairs in the release.

The is_a links are a relationship rather than the implied labels the class hierarchies of the other standards use,
because DO's terms are the data of the knowledge base: a disease's parents are values that differ from term to term
and data adds, not a fixed schema. 4,880 terms have more than one parent, e.g. influenza is both a respiratory
system disease and a viral infectious disease, so the hierarchy is a graph rather than a tree.

## What is left out

- **Deprecated terms.** The release marks 2,520 DO terms, about a sixth of them, as deprecated, e.g. terms merged
  into another or withdrawn. They are not nodes, and neither are links that point at them.
- **Class expressions.** 710 terms have an OBO logical definition (a genus and differentiators). The edges already
  state the same relations, so they add nothing to the graph.
- **Ontology metadata.** The release's title, licence (CC0 1.0), version and other annotations describe the
  ontology rather than a disease, so they are not nodes or properties.

DO asserts no cardinalities, so the model places no minimum or maximum counts at relationship ends. The counts in
the descriptions are the release's, not constraints on data.

## Queries

Every disease reachable from disease by infectious agent, e.g. cholera and influenza:

```cypher
MATCH (d:Disease)-[:SUBCLASS_OF*0..]->(:Disease {name: 'disease by infectious agent'})
RETURN d.name, d.doid
ORDER BY d.name
```

What DO records for cholera:

```cypher
MATCH (c:Disease {doid: 'DOID:1498'})-[r]->(feature)
RETURN type(r) AS relation, feature.name AS feature
ORDER BY relation, feature
```

The path from cholera up to the root of the hierarchy:

```cypher
MATCH path = (c:Disease {doid: 'DOID:1498'})-[:SUBCLASS_OF*]->(root:Disease)
WHERE NOT (root)-[:SUBCLASS_OF]->()
RETURN [n IN nodes(path) | n.name] AS classification
```
