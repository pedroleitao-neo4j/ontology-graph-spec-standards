# Disease Ontology (DO-KB)

![Disease Ontology (DO-KB) simplified ontology](model.svg)

`Biomedical`

Classify diseases and link each to what explains it — symptoms, phenotypes, locations, organisms, genes, chemicals
and routes of transmission — so a disease and everything recorded about it is one connected graph.

## Overview

### Classifying and explaining human disease

Clinicians, researchers and bioinformaticians work with disease names that shift between sources: cholera is an
infectious disease in one database, a bacterial infection in another, an intestinal disorder in a third. Data
annotated against one vocabulary cannot be compared with data annotated against another, and every study, registry
and hospital system picks its own. The Human Disease Ontology (DO), maintained by the Disease Ontology
Knowledgebase, exists to fix that: one hierarchy of disease concepts, from disease itself down to cholera,
influenza and asthma, each with a stable identifier and definition.

Classification alone is not explanation. What makes a disease entry useful is what surrounds it: the organism that
causes cholera, the route it is transmitted by, the symptoms it presents with, the anatomical system it occupies,
the genes behind asthma's susceptibility. Those facts come from a dozen other vocabularies — the Symptom Ontology,
the Human Phenotype Ontology, Uber-anatomy, the NCBI Taxonomy and more — each holding its own terms.

The answer is a graph. A disease is a kind of other diseases, sometimes several at once: influenza is both a
respiratory system disease and a viral infectious disease, so the hierarchy is a graph rather than a tree. And each
disease links to terms from the vocabularies that explain it. Walking from a symptom to the diseases that share it,
or from an organism to everything it causes, only works when classification and explanation are read together.

### What it helps with

The model answers the questions anyone annotating or querying disease data asks.

| Problem | How the reference ontology helps |
|---|---|
| Disease names differ between sources | Every `Disease` carries its `doid`, preferred `name`, `synonyms` and `xrefs` into other vocabularies such as MeSH and ICD-10 |
| A disease must sit in one place in a classification | `SUBCLASS_OF` places each disease under its more general diseases; the sample's cholera sits under primary bacterial infectious disease, up to disease |
| Diseases belong to more than one branch | `SUBCLASS_OF` is many-per-disease: influenza is under both respiratory system disease and viral infectious disease |
| Symptom-based search must reach the right diseases | `HAS_FEATURE` links a disease to its symptoms, phenotypes and other features, so diseases sharing a symptom are one hop apart |
| Causes and routes matter as much as symptoms | The same `HAS_FEATURE` links to organisms, genes, genotypes and chemicals a disease has a basis in, and the processes it is transmitted by |
| Anatomical context is needed, e.g. respiratory diseases | `HAS_FEATURE` links a disease to the anatomical entities and cell types it is located in |
| Data must keep the vocabulary terms distinct | Each `Feature` records the vocabulary it comes from in its `kind`, e.g. `Symptom` or `Organism`, with its own `uri` |

One relationship carries a lot of weight: `HAS_FEATURE` stands for every relation DO names, from `has symptom` to
`has material basis in`, so the model alone does not say which kind of link a feature is — the feature's `kind` and
the full ontology do. DO's links are asserted facts from the knowledge base, not a schema with cardinalities, and
the release marks about a sixth of its terms deprecated; what is here is what DO currently asserts, and a disease's
recorded features are what the community has curated, not everything known about it.

## Ontology

The model is two nodes and two relationships. `Disease` holds the DO terms themselves — each with its `doid`,
definition, synonyms and cross references — and `SUBCLASS_OF` between them builds the classification, a graph rather
than a tree because a disease can be a kind of several others. `Feature` holds everything a disease is linked to,
and `HAS_FEATURE` connects the two.

Two design choices matter. The vocabularies become one `Feature` node: where the full model gives each of DO's
twelve linked vocabularies its own node — `Symptom`, `Phenotype`, `AnatomicalEntity`, `Organism`, `Gene` and so on —
here they are one node whose `kind` says which vocabulary the feature comes from. And the relations become one
`HAS_FEATURE`: where the full model names a relationship per DO relation, here the feature's `kind` and the full
ontology carry that meaning instead.

Values stay on the nodes: a disease's definition, synonyms and cross references are properties, as are the DO
subsets and alternative identifiers of the full model. What is left out entirely is the distinction between a
disease's content and the document that bears it, and the finer structure of each linked vocabulary — the full
model, with thirteen nodes and twenty-eight relationships, keeps those.

### Entities

| Entity | What it represents |
|---|---|
| `Disease` | A disease term of the Disease Ontology, e.g. cholera, influenza or asthma, with the identifier and definition DO gives it |
| `Feature` | Something a disease has or is linked to: a symptom or phenotype it causes, an anatomical entity or cell type it is located in, an organism, genotype, gene or chemical it has a basis in, a route it is transmitted by, or a susceptibility factor or driver |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Disease` | `uri` | String | The IRI of the disease term |
| `Disease` | `doid` | String | The DO identifier of the disease, e.g. `DOID:1498` |
| `Disease` | `name` | String | The disease's preferred name |
| `Disease` | `definition` | String | What the disease is |
| `Disease` | `synonyms` | List of strings | Other names for the disease |
| `Disease` | `xrefs` | List of strings | The disease's identifiers in other vocabularies, e.g. `MESH:D002771` |
| `Feature` | `uri` | String | The IRI of the feature term |
| `Feature` | `name` | String | What the feature is |
| `Feature` | `kind` | String | The vocabulary the feature comes from: `Symptom`, `Phenotype`, `AnatomicalEntity`, `CellType`, `Organism`, `TransmissionProcess`, `Genotype`, `Gene`, `Chemical`, `Food`, `SusceptibilityFactor` or `DiseaseDriver` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `SUBCLASS_OF` | `Disease` → `Disease` | A more general disease this disease is a kind of |
| `HAS_FEATURE` | `Disease` → `Feature` | Something the disease has: its symptom, phenotype, location, cause, transmission route or susceptibility factor |
