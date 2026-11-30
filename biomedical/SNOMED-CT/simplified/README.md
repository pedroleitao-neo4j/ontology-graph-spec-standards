# SNOMED CT International Edition 2026-07-01, simplified

A simplified view of [SNOMED CT International Edition 2026-07-01](..) as a property graph, for readers who want to
see what SNOMED CT describes without meeting its twenty-nine labels and hundred-odd attributes. A clinical record
codes **findings**, **procedures** and **products**, each a kind of more general ones. A finding is at a **body
structure**, has a morphology there, and is caused by an **organism** or a **substance**. A procedure acts on a body
structure by a method. A product contains substances at a strength, in a dose form. Methods, processes and dose
forms are **qualifiers**. That is the whole model: seven nodes and fourteen relationships, where the full ontology
has twenty-nine nodes and 169 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: cholera, an appendectomy and irbesartan 300 mg oral tablet of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without querying the terminology server again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Finding` | `uri` | `sctid`, `name`, `fsn`, `kind` | `ClinicalFinding`, `Disease` |
| `Procedure` | `uri` | `sctid`, `name`, `fsn`, `kind` | `Procedure`, `EvaluationProcedure` |
| `Product` | `uri` | `sctid`, `name`, `fsn`, `kind`, `unitOfPresentation` | `PharmaceuticalBiologicProduct`, and its `HAS_UNIT_OF_PRESENTATION` |
| `Substance` | `uri` | `sctid`, `name`, `fsn`, `kind` | `Substance` |
| `BodyStructure` | `uri` | `sctid`, `name`, `fsn`, `kind` | `BodyStructure`, `AnatomicalStructure`, `LateralizableBodyStructure` |
| `Organism` | `uri` | `sctid`, `name`, `fsn`, `kind` | `Organism` |
| `Qualifier` | `uri` | `sctid`, `name`, `fsn`, `kind` | `QualifierValue`, `PharmaceuticalDoseForm`, `BasicDoseForm` |

| Relationship | Stands for |
|---|---|
| `(Finding)-[:IS_A]->(Finding)`, `(Procedure)-[:IS_A]->(Procedure)`, `(Product)-[:IS_A]->(Product)` | `IS_A` |
| `(Finding)-[:FINDING_SITE]->(BodyStructure)` | `FINDING_SITE` |
| `(Finding)-[:MORPHOLOGY]->(BodyStructure)` | `ASSOCIATED_MORPHOLOGY` |
| `(Finding)-[:CAUSED_BY]->(Organism)`, `(Finding)-[:CAUSED_BY]->(Substance)` | `CAUSATIVE_AGENT` |
| `(Finding)-[:DUE_TO]->(Finding)` | `DUE_TO` |
| `(Finding)-[:PROCESS]->(Qualifier)` | `PATHOLOGICAL_PROCESS` |
| `(Procedure)-[:SITE]->(BodyStructure)` | `PROCEDURE_SITE_DIRECT`, `PROCEDURE_SITE_INDIRECT`, `PROCEDURE_SITE` |
| `(Procedure)-[:METHOD]->(Qualifier)` | `METHOD` |
| `(Procedure)-[:SUBSTANCE]->(Substance)` | `DIRECT_SUBSTANCE`, `USING_SUBSTANCE` |
| `(Product)-[:HAS_INGREDIENT {strength, strengthUnit}]->(Substance)` | `HAS_ACTIVE_INGREDIENT`, `HAS_PRECISE_ACTIVE_INGREDIENT` and its strength values, and the strength unit relationships |
| `(Product)-[:DOSE_FORM]->(Qualifier)` | `HAS_MANUFACTURED_DOSE_FORM` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Seven hierarchies become nodes.** The full model labels every concept by its top-level hierarchy and by the
  concept model's domains below it. Here the hierarchies a clinical record meets first are nodes, and a
  sub-hierarchy such as Disease or Evaluation procedure is the `kind`, the semantic tag, e.g. `disorder` or
  `procedure`.
- **Fourteen relationships stand for the main attributes.** Of the concept model's hundred-odd attributes, the
  simplified model keeps those that define most findings, procedures and products, and names some for what they
  mean, e.g. `CAUSED_BY` for `CAUSATIVE_AGENT`. The direct and indirect procedure sites become one `SITE`.
- **Strengths are values.** A clinical drug's strength is a number on its `HAS_INGREDIENT` link, per unit, with a
  `strengthUnit` such as `mg/tablet`, rather than a value in a role group with unit concepts of their own. The unit
  of presentation is likewise a value on the product.
- **No role groups.** The full model's `group` property, which keeps a finding site with the morphology at it, is
  left out; a finding with two sites and two morphologies doesn't say which goes with which.
- **Left out entirely.** Situations with explicit context, events, observable entities, specimens, physical objects
  and forces, and the remaining hierarchies, with the attributes that only they use, as well as the root concept.
