# Disease Ontology (DO-KB) 2026-10-29, simplified

A simplified view of the [Disease Ontology (DO-KB) 2026-10-29](..) as a property graph, for readers who want to see
what DO describes without meeting its thirteen vocabularies. A **disease** is a kind of other diseases, and has
**features**: its symptoms and phenotypes, the anatomical entities and cell types it is located in, the organisms,
genotypes, genes and chemicals it has a basis in, the routes it is transmitted by, and its susceptibility factors
and drivers. That is the whole model: two nodes and two relationships, where the full ontology has thirteen nodes
and twenty-eight relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: cholera, influenza and asthma of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the DO release again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Disease` | `uri` | `doid`, `name`, `definition`, `synonyms`, `xrefs` | `Disease`, and the DO terms it holds |
| `Feature` | `uri` | `name`, `kind` | `Symptom`, `Phenotype`, `AnatomicalEntity`, `CellType`, `Organism`, `TransmissionProcess`, `Genotype`, `Gene`, `Chemical`, `Food`, `SusceptibilityFactor`, `DiseaseDriver` |

| Relationship | Stands for |
|---|---|
| `(Disease)-[:SUBCLASS_OF]->(Disease)` | `SUBCLASS_OF`, from DO's is_a links |
| `(Disease)-[:HAS_FEATURE]->(Feature)` | `HAS_SYMPTOM`, `HAS_PHENOTYPE`, `DISEASE_HAS_LOCATION`, `DISEASE_HAS_BASIS_IN`, `DERIVES_FROM`, `EXISTENCE_STARTS_DURING`, `HAS_MAJOR_SUSCEPTIBILITY_FACTOR`, `HAS_MATERIAL_BASIS_IN`, `TRANSMITTED_BY`, `HAS_ALLERGIC_TRIGGER`, `HAS_DISEASE_DRIVER`, `HAS_ORIGIN`, `ADJACENT_TO`, `DISEASE_HAS_FEATURE` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **The vocabularies become one `Feature` node.** DO links diseases to terms in twelve other vocabularies, each
  with its own node in the full model. Here they are one node, and its `kind` says which vocabulary the feature is
  from, e.g. Symptom or Genotype.
- **The relations become one `HAS_FEATURE`.** The full model names a relationship for each DO relation, e.g.
  `HAS_SYMPTOM` for `has symptom` and `HAS_MATERIAL_BASIS_IN` for `has material basis in`. The simplified model
  keeps one relationship for all of them; the feature's `kind` and the full ontology say what the link means.
- **Values stay on the nodes.** A disease's definition, synonyms and cross references are properties rather than
  nodes of their own, as are the DO subsets and alternative identifiers of the full model.
- **Only the disease hierarchy is kept.** The full model's `DISEASE_HAS_FEATURE` links between diseases stand for
  the simplified `HAS_FEATURE`, but the simplified sample doesn't use them.
