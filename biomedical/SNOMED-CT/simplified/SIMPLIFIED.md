# SNOMED CT

![SNOMED CT simplified ontology](model.svg)

`Biomedical`

Code findings, procedures and medicines once, and keep what defines each — where a disorder is, what causes it, what
a procedure acts on, what a drug contains and at what strength — so every coded entry in a record is one connected
graph.

## Overview

### One meaning for every clinical idea

Health records are written in many words for the same thing. One clinician writes cholera, another Vibrio cholerae
infection; one system says appendicectomy, another excision of appendix. Data recorded in free text, or in each
system's own codes, can't be counted, compared or acted on across a hospital, let alone across a country. SNOMED CT,
maintained by SNOMED International, exists to fix that: one concept, with a permanent identifier, for every clinical
idea, and many terms that all point to it.

A code alone is not enough. What makes SNOMED CT more than a code list is that its concepts are defined: cholera is
a disorder of the intestine caused by Vibrio cholerae; an appendectomy is an excision whose site is the appendix; a
tablet contains 300 mg of irbesartan. Those definitions are what let a system find every infection of the intestine,
every procedure on the appendix, or every product containing an angiotensin receptor blocker, without listing them
by hand.

The answer is a graph. A concept is a kind of more general ones, often several at once: an appendectomy is both an
operation on the appendix and a partial excision of the large intestine. And each concept links to the concepts that
define it. Walking from a body structure to every disorder found there, or from a substance to every product
containing it, only works when the hierarchy and the definitions are read together.

### What it helps with

The model answers the questions anyone coding or analysing clinical data asks.

| Problem | How the reference ontology helps |
|---|---|
| The same idea is written in many words | Every node carries one `sctid` and `uri`, a preferred `name` and its fully specified name, `fsn` |
| Data must be grouped at the right level, e.g. all infections | `IS_A` places each finding, procedure and product under the more general ones, up to its hierarchy |
| A concept belongs to more than one group | `IS_A` is many-per-concept: an appendectomy is under both operation on the appendix and partial excision of the large intestine |
| Disorders must be found by where they are | `FINDING_SITE` and `MORPHOLOGY` link a finding to the body structure it is at and the change found there |
| Disorders must be found by their cause | `CAUSED_BY` links a finding to the organism or substance that causes it, e.g. Vibrio cholerae |
| Procedures must be found by site and action | `SITE` and `METHOD` link a procedure to the body structure it acts on and the action it performs, e.g. excision |
| Medicines must be compared by ingredient and strength | `HAS_INGREDIENT` links a product to its substances, with the `strength` and `strengthUnit` of a clinical drug |
| The kind of concept matters, e.g. disorder or finding | Each node's `kind` is its semantic tag, e.g. `disorder`, `procedure` or `clinical drug` |

Some caution is due. The relationships are SNOMED CT's inferred definitions, so a concept has the attributes the
classifier gives it, not necessarily everything clinically true of it. The simplified model drops role groups, so a
finding with two sites and two morphologies doesn't say which goes with which; the full model keeps them. And
SNOMED CT is licensed: the model can be used freely, but loading the terminology itself needs a licence from SNOMED
International or a national release centre.

## Ontology

The model is seven nodes and fourteen relationships. `Finding`, `Procedure` and `Product` hold what a clinical
record codes, each with `IS_A` between them building its hierarchy. `BodyStructure`, `Organism`, `Substance` and
`Qualifier` hold what defines them, and the relationships between the two groups carry SNOMED CT's definitions.

Two design choices matter. Hierarchies become a `kind`: where the full model labels every concept by its top-level
hierarchy and the concept model's domains below it — `Disease` within `ClinicalFinding`, `EvaluationProcedure` within
`Procedure` — here each node is one hierarchy, and its semantic tag says what kind of concept it is. And strengths
become values: where the full model keeps an ingredient, its strength and its units together in a role group, here
the strength and its unit are properties of the `HAS_INGREDIENT` link.

What is left out entirely are role groups, situations with explicit context, events, observable entities,
specimens, physical objects and forces, and the attributes only they use — the full model, with twenty-nine nodes
and 169 relationships, keeps those.

### Entities

| Entity | What it represents |
|---|---|
| `Finding` | A clinical finding or disorder, e.g. cholera, fever or a fracture of the femur |
| `Procedure` | An activity performed in providing health care, e.g. an appendectomy or a blood test |
| `Product` | A medicinal or other pharmaceutical product, from what it contains, e.g. irbesartan-containing product, to a clinical drug of a precise strength and dose form, e.g. irbesartan 300 mg oral tablet |
| `Substance` | A chemical or biological substance, e.g. irbesartan, a toxin or an allergen |
| `BodyStructure` | A normal or abnormal structure of the body, e.g. the appendix, the intestine, or a morphologic abnormality such as an ulcer or a transudate |
| `Organism` | An organism, e.g. Vibrio cholerae, a virus or a parasite |
| `Qualifier` | A value that refines a definition, e.g. an action such as excision, a process such as an infectious process, or a dose form such as oral tablet |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| All | `uri` | String | The URI of the concept, e.g. `http://snomed.info/id/63650001` |
| All | `sctid` | String | The SNOMED CT identifier, e.g. `63650001` for cholera |
| All | `name` | String | The preferred term, e.g. `Cholera` |
| All | `fsn` | String | The fully specified name, ending in its semantic tag, e.g. `Cholera (disorder)` |
| All | `kind` | String | The semantic tag, e.g. `disorder`, `procedure` or `clinical drug` |
| `Product` | `unitOfPresentation` | String | The unit the product is presented in, e.g. `tablet` |
| `HAS_INGREDIENT` | `strength` | Float | The amount of the ingredient per unit, e.g. `300` |
| `HAS_INGREDIENT` | `strengthUnit` | String | The unit of the strength, e.g. `mg/tablet` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `IS_A` | `Finding` → `Finding`, `Procedure` → `Procedure`, `Product` → `Product` | A more general concept this one is a kind of |
| `FINDING_SITE` | `Finding` → `BodyStructure` | The body structure the finding is at |
| `MORPHOLOGY` | `Finding` → `BodyStructure` | The structural change that characterises the finding |
| `CAUSED_BY` | `Finding` → `Organism`, `Finding` → `Substance` | The organism or substance that causes the finding |
| `DUE_TO` | `Finding` → `Finding` | Another finding this finding is a consequence of |
| `PROCESS` | `Finding` → `Qualifier` | The pathological process underlying the finding |
| `SITE` | `Procedure` → `BodyStructure` | The body structure the procedure acts on |
| `METHOD` | `Procedure` → `Qualifier` | The action the procedure performs |
| `SUBSTANCE` | `Procedure` → `Substance` | A substance the procedure acts on or uses |
| `HAS_INGREDIENT` | `Product` → `Substance` | An active ingredient of the product, with its strength |
| `DOSE_FORM` | `Product` → `Qualifier` | The dose form the product is manufactured in |
