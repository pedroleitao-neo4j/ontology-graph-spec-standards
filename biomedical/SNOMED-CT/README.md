# SNOMED CT International Edition 2026-07-01

An ontology for [SNOMED CT](https://www.snomed.org/), the clinical terminology maintained by SNOMED International and
used to record health data in electronic health records across more than eighty countries. SNOMED CT gives every
clinical idea a concept with a permanent identifier: the disorders and findings a clinician records, the procedures
performed, the body structures, organisms and substances involved, the medicinal products prescribed and the
qualifiers that refine them. Concepts are arranged by is-a links into nineteen top-level hierarchies, and are defined
by attribute relationships to one another: cholera is a disorder with finding site the intestinal structure and
causative agent Vibrio cholerae, and an appendectomy is a procedure whose method is excision and whose direct site is
the appendix. The Machine Readable Concept Model (MRCM) says which attributes each kind of concept may have, and what
kinds of concept their values may be.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The ontology, as YAML and as JSON |
| [`generate.py`](generate.py) | Generates both files from the International Edition 2026-07-01, as the FHIR terminology server tx.fhir.org serves it |
| [`model.svg`](model.svg) | A diagram of the ontology |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: cholera, an appendectomy and irbesartan 300 mg oral tablet, with their ancestors and definitions |
| [`model.cypher`](model.cypher) | A Cypher script creating the model's constraints and loading the sample data |
| [`simplified/`](simplified) | A simplified ontology of the standard's base entities, as a property graph, with its own diagram, sample data and Cypher script |
| [`../../visualise.py`](../../visualise.py) | Generates the diagram (shared by every standard) from `model.json`, checking that `model.yaml` matches it |
| [`../../cypher.py`](../../cypher.py) | Generates `model.cypher` (shared by every standard) from `model.json` and `sample.json` |

## Source

SNOMED CT is distributed as release files in the RF2 format, which SNOMED International licenses to its member
countries and their affiliates through the [Member Licensing and Distribution Service](https://mlds.ihtsdotools.org/),
the NHS [TRUD](https://isd.digital.nhs.uk/trud) or the NLM's [UMLS](https://www.nlm.nih.gov/healthit/snomedct/).
Unlike every other standard in this library, its sources can't be downloaded freely, so the model is generated from
the public FHIR terminology server [tx.fhir.org](https://tx.fhir.org), which HL7 runs and which serves the
International Edition of 1 July 2026, `http://snomed.info/sct/900000000000207008/version/20260701`. Every query names
that edition.

The generator asks the server two kinds of question. It expands
[ECL](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-expression-constraint-language) expressions, the
SNOMED CT query language, for the concepts they match and how many there are, e.g. `<< 404684003` for every clinical
finding, or `<< 404684003 : 246075003 = *` for every finding with a causative agent. It looks up single concepts
for their names, semantic tags and attributes. From those it reads:

- the nineteen top-level hierarchies, the children of SNOMED CT Concept (138875005);
- the members of the MRCM domain reference set (723560006), the kinds of concept the concept model constrains, and
  of the MRCM attribute domain reference set (723561005), the attributes it allows;
- for each attribute, which hierarchies and domains the concepts using it fall in, and which its values fall in,
  from the concepts' inferred relationships;
- for each attribute whose values are numbers, the concrete domain attributes, whether it is held alone or in a role
  group with a precise active ingredient.

The MRCM's reference sets also record each attribute's range and cardinality, but the server lists only the members
of a reference set, not the fields of each member. The domains and ranges here are therefore what the edition's
concepts actually use, which is narrower than what the MRCM permits, and the model has no cardinalities. To
regenerate:

```bash
python3 generate.py                      # queries tx.fhir.org, about half an hour
python3 generate.py path/to/cache        # and keeps its responses there, so a second run takes a minute
```

## The model

SNOMED CT is a knowledge base rather than a schema: its concepts are the data that records annotate, as the objects
of MITRE ATT&CK and the terms of DO-KB are. The model therefore describes the graph that holds them. Every concept is
a `Concept` node; it also carries the label of its top-level hierarchy, and of any MRCM domain below that hierarchy
it falls in, e.g. cholera is `Disease`, `ClinicalFinding` and `Concept`. `IS_A` holds the hierarchy, and each
attribute of the concept model is a relationship from the labels of the concepts that use it to the labels of its
values.

| Node | SNOMED CT concept | Implies | Concepts |
|---|---|---|---|
| `Concept` | 138875005 SNOMED CT Concept | — | 383,345 |
| `ClinicalFinding` | 404684003 Clinical finding | `Concept` | 129,013 |
| `Disease` | 64572001 Disease | `ClinicalFinding` | 92,447 |
| `Procedure` | 71388002 Procedure | `Concept` | 60,698 |
| `EvaluationProcedure` | 386053000 Evaluation procedure | `Procedure` | 22,811 |
| `SituationWithExplicitContext` | 243796009 Situation with explicit context | `Concept` | 5,129 |
| `FindingWithExplicitContext` | 413350009 Finding with explicit context | `SituationWithExplicitContext` | 2,434 |
| `ProcedureWithExplicitContext` | 129125009 Procedure with explicit context | `SituationWithExplicitContext` | 2,541 |
| `Event` | 272379006 Event | `Concept` | 3,316 |
| `ObservableEntity` | 363787002 Observable entity | `Concept` | 11,052 |
| `BodyStructure` | 123037004 Body structure | `Concept` | 45,089 |
| `AnatomicalStructure` | 91723000 Anatomical structure | `BodyStructure` | 39,899 |
| `LateralizableBodyStructure` | 723264001 Lateralizable body structure reference set | `BodyStructure` | 21,431 |
| `Organism` | 410607006 Organism | `Concept` | 34,764 |
| `Specimen` | 123038009 Specimen | `Concept` | 1,844 |
| `Substance` | 105590001 Substance | `Concept` | 29,285 |
| `PharmaceuticalBiologicProduct` | 373873005 Pharmaceutical / biologic product | `Concept` | 26,231 |
| `MedicinalProductPackage` | 781405001 Medicinal product package | `PharmaceuticalBiologicProduct` | 1 |
| `PhysicalObject` | 260787004 Physical object | `Concept` | 14,130 |
| `PhysicalForce` | 78621006 Physical force | `Concept` | 172 |
| `QualifierValue` | 362981000 Qualifier value | `Concept` | 12,469 |
| `PharmaceuticalDoseForm` | 736542009 Pharmaceutical dose form | `QualifierValue` | 449 |
| `BasicDoseForm` | 736478001 Basic dose form | `QualifierValue` | 70 |
| `StagingAndScales` | 254291000 Staging and scales | `Concept` | 1,670 |
| `SocialContext` | 48176007 Social context | `Concept` | 4,180 |
| `EnvironmentOrGeographicalLocation` | 308916002 Environment or geographical location | `Concept` | 1,876 |
| `RecordArtifact` | 419891008 Record artifact | `Concept` | 522 |
| `SpecialConcept` | 370115009 Special concept | `Concept` | 2 |
| `SNOMEDCTModelComponent` | 900000000000441003 SNOMED CT Model Component | `Concept` | 1,919 |

A concept's `uri` is its SNOMED CT URI, `http://snomed.info/id/` and its identifier, and is the key it is merged on.
Its `sctid` is the identifier itself, e.g. `63650001`; `fsn` its fully specified name, e.g. `Cholera (disorder)`;
`preferredTerm` the term the US English language reference set prefers, e.g. `Cholera`; `synonyms` its other active
terms; `semanticTag` the tag in brackets at the end of its fully specified name, e.g. `disorder`; `fullyDefined`
whether its definition is sufficient rather than only necessary; and `effectiveTime` the date its current state took
effect. A product's `countOfBaseOfActiveIngredient` and `countOfActiveIngredient` are the concrete values the
edition gives clinical drugs, e.g. 2 for a two-ingredient tablet.

A domain the MRCM defines by a reference set rather than a sub-hierarchy holds the reference set's members, so
`LateralizableBodyStructure` is the body structures that can be left or right. An MRCM domain that is itself a
top-level hierarchy, e.g. Procedure, carries `extensions.custom.domain` like the domains below one.

`IS_A` links each concept to each of its parents, from the edition's inferred relationships. Many concepts have more
than one parent, e.g. an appendectomy is both an operation on the appendix and a partial excision of the large
intestine, so each hierarchy is a graph rather than a tree.

Every other relationship is an attribute of the MRCM, with a property `group`: SNOMED CT gathers the attributes of a
definition into role groups, so that a finding site and the morphology at that site, or an ingredient and its
strength, stay together. `group` is 0 for an attribute that stands alone, and otherwise a number the attributes of
one group share. A relationship's `extensions.custom.sctid` is its attribute's identifier, `concepts` the number of
concepts of its domain that use it, and `values` the number of distinct values it has in its range.

| Relationship | SNOMED CT attribute | From, with the concepts that use it | To |
|---|---|---|---|
| `ACCESS` | 260507000 | `Procedure` (2,307) | `QualifierValue` |
| `AFTER` | 255234002 | `ClinicalFinding` (3,673) | `ClinicalFinding`, `Event`, `Procedure` |
| `ASSOCIATED_FINDING` | 246090004 | `SituationWithExplicitContext` (2,489) | `ClinicalFinding`, `Event` |
| `ASSOCIATED_MORPHOLOGY` | 116676008 | `ClinicalFinding` (66,905) | `BodyStructure` |
| `ASSOCIATED_PROCEDURE` | 363589002 | `ProcedureWithExplicitContext` (2,541) | `Procedure` |
| `ASSOCIATED_WITH` | 47429007 | `ClinicalFinding` (1,568), `Event` (76) | `ClinicalFinding`, `Event`, `Organism`, `PharmaceuticalBiologicProduct`, `PhysicalObject`, `Procedure`, `Substance` |
| `BEFORE` | 288556008 | `Disease` (1) | `Procedure` |
| `CAUSATIVE_AGENT` | 246075003 | `ClinicalFinding` (17,627), `Event` (89) | `Organism`, `PharmaceuticalBiologicProduct`, `PhysicalForce`, `PhysicalObject`, `Substance` |
| `CHARACTERIZES` | 704321009 | `ObservableEntity` (1,366) | `Procedure`, `QualifierValue` |
| `CLINICAL_COURSE` | 263502005 | `ClinicalFinding` (6,409) | `QualifierValue` |
| `COMPONENT` | 246093002 | `EvaluationProcedure` (7,676), `ObservableEntity` (484) | `AnatomicalStructure`, `BodyStructure`, `Organism`, `PhysicalObject`, `Substance` |
| `DIRECT_DEVICE` | 363699004 | `Procedure` (4,812) | `PharmaceuticalBiologicProduct`, `PhysicalObject` |
| `DIRECT_MORPHOLOGY` | 363700003 | `Procedure` (8,254) | `BodyStructure` |
| `DIRECT_SITE` | 704327008 | `ObservableEntity` (624) | `AnatomicalStructure`, `Specimen`, `Substance` |
| `DIRECT_SUBSTANCE` | 363701004 | `Procedure` (4,105) | `PharmaceuticalBiologicProduct`, `Substance` |
| `DUE_TO` | 42752001 | `ClinicalFinding` (19,869), `Event` (27) | `ClinicalFinding`, `Event`, `Procedure` |
| `DURING` | 371881003 | `ClinicalFinding` (416), `Event` (1) | `Procedure` |
| `FINDING_CONTEXT` | 408729009 | `SituationWithExplicitContext` (2,503) | `QualifierValue` |
| `FINDING_INFORMER` | 419066007 | `ClinicalFinding` (130) | `SocialContext` |
| `FINDING_METHOD` | 418775008 | `ClinicalFinding` (2,385) | `Procedure` |
| `FINDING_SITE` | 363698007 | `ClinicalFinding` (89,563) | `BodyStructure` |
| `HAS_ABSORBABILITY` | 1148969005 | `PhysicalObject` (175) | `QualifierValue` |
| `HAS_ACTIVE_INGREDIENT` | 127489000 | `PharmaceuticalBiologicProduct` (17,419), `PhysicalObject` (8) | `Substance` |
| `HAS_BASIC_DOSE_FORM` | 736476002 | `PharmaceuticalDoseForm` (403) | `BasicDoseForm` |
| `HAS_BOSS` | 732943007 | `PharmaceuticalBiologicProduct` (8,374) | `Substance` |
| `HAS_COATING_MATERIAL` | 1148967007 | `PhysicalObject` (35) | `Substance` |
| `HAS_COMPOSITIONAL_MATERIAL` | 840560000 | `PhysicalObject` (345) | `Substance` |
| `HAS_CONCENTRATION_STRENGTH_DENOMINATOR_UNIT` | 733722007 | `PharmaceuticalBiologicProduct` (2,760) | `QualifierValue` |
| `HAS_CONCENTRATION_STRENGTH_NUMERATOR_UNIT` | 733725009 | `PharmaceuticalBiologicProduct` (2,760) | `QualifierValue` |
| `HAS_DEVICE_INTENDED_SITE` | 836358009 | `PhysicalObject` (919), `PharmaceuticalBiologicProduct` (3) | `AnatomicalStructure` |
| `HAS_DISPOSITION` | 726542003 | `Substance` (9,232) | `QualifierValue` |
| `HAS_DOSE_FORM_ADMINISTRATION_METHOD` | 736472000 | `PharmaceuticalDoseForm` (404) | `QualifierValue` |
| `HAS_DOSE_FORM_INTENDED_SITE` | 736474004 | `PharmaceuticalDoseForm` (441) | `QualifierValue` |
| `HAS_DOSE_FORM_RELEASE_CHARACTERISTIC` | 736475003 | `PharmaceuticalDoseForm` (421) | `QualifierValue` |
| `HAS_DOSE_FORM_TRANSFORMATION` | 736473005 | `PharmaceuticalDoseForm` (400) | `QualifierValue` |
| `HAS_FILLING` | 827081001 | `PhysicalObject` (7) | `Substance` |
| `HAS_FOCUS` | 363702006 | `Procedure` (5,005) | `ClinicalFinding`, `Procedure` |
| `HAS_INGREDIENT_QUALITATIVE_STRENGTH` | 1149366004 | `PharmaceuticalBiologicProduct` (6) | `QualifierValue` |
| `HAS_INTENT` | 363703001 | `Procedure` (3,825) | `QualifierValue` |
| `HAS_INTERPRETATION` | 363713009 | `ClinicalFinding` (17,886) | `QualifierValue` |
| `HAS_MANUFACTURED_DOSE_FORM` | 411116001 | `PharmaceuticalBiologicProduct` (15,929) | `PharmaceuticalDoseForm` |
| `HAS_PRECISE_ACTIVE_INGREDIENT` | 762949000 | `PharmaceuticalBiologicProduct` (8,374) | `Substance` |
| `HAS_PRESENTATION_STRENGTH_DENOMINATOR_UNIT` | 732947008 | `PharmaceuticalBiologicProduct` (5,614) | `QualifierValue` |
| `HAS_PRESENTATION_STRENGTH_NUMERATOR_UNIT` | 732945000 | `PharmaceuticalBiologicProduct` (5,614) | `QualifierValue` |
| `HAS_REALIZATION` | 719722006 | `ClinicalFinding` (1,686) | `ClinicalFinding`, `Event`, `Procedure`, `QualifierValue` |
| `HAS_SPECIMEN` | 116686009 | `EvaluationProcedure` (3,054) | `Specimen` |
| `HAS_STATE_OF_MATTER` | 736518005 | `BasicDoseForm` (69) | `QualifierValue` |
| `HAS_SURFACE_TEXTURE` | 1148968002 | `PhysicalObject` (4) | `QualifierValue` |
| `HAS_TARGET_POPULATION` | 1149367008 | `PharmaceuticalBiologicProduct` (19) | `QualifierValue` |
| `HAS_UNIT_OF_PRESENTATION` | 763032000 | `PharmaceuticalBiologicProduct` (5,615) | `QualifierValue` |
| `INDIRECT_DEVICE` | 363710007 | `Procedure` (114) | `PhysicalObject` |
| `INDIRECT_MORPHOLOGY` | 363709002 | `Procedure` (623) | `BodyStructure` |
| `INHERENT_LOCATION` | 718497002 | `ObservableEntity` (820) | `BodyStructure`, `Specimen`, `Substance` |
| `INHERES_IN` | 704319004 | `ObservableEntity` (1,607) | `BodyStructure`, `Organism`, `SocialContext`, `Specimen`, `Substance` |
| `INTERPRETS` | 363714003 | `ClinicalFinding` (34,752) | `ObservableEntity`, `Procedure` |
| `IS_MODIFICATION_OF` | 738774007 | `Substance` (2,483) | `Substance` |
| `IS_STERILE` | 1148965004 | `PhysicalObject` (254) | `QualifierValue` |
| `LATERALITY` | 272741003 | `AnatomicalStructure` (25,980) | `QualifierValue` |
| `MEASUREMENT_METHOD` | 370129005 | `EvaluationProcedure` (16) | `Procedure` |
| `METHOD` | 260686004 | `Procedure` (54,662) | `QualifierValue` |
| `OCCURRENCE` | 246454002 | `ClinicalFinding` (16,966), `Procedure` (564), `Event` (36) | `QualifierValue` |
| `PATHOLOGICAL_PROCESS` | 370135005 | `ClinicalFinding` (23,254) | `QualifierValue` |
| `PLAYS_ROLE` | 766939001 | `PharmaceuticalBiologicProduct` (242) | `QualifierValue` |
| `PRECONDITION` | 704326004 | `ObservableEntity` (58) | `ClinicalFinding`, `Procedure`, `QualifierValue` |
| `PRIORITY` | 260870009 | `Procedure` (266) | `QualifierValue` |
| `PROCEDURE_APPROACH` | 116688005 | `Procedure` (1,889) | `QualifierValue` |
| `PROCEDURE_CONTEXT` | 408730004 | `SituationWithExplicitContext` (2,444) | `QualifierValue` |
| `PROCEDURE_DEVICE` | 405815000 | `Procedure` (235) | `PhysicalObject` |
| `PROCEDURE_MORPHOLOGY` | 405816004 | `Procedure` (163) | `BodyStructure` |
| `PROCEDURE_SITE` | 363704007 | `Procedure` (2,962) | `BodyStructure` |
| `PROCEDURE_SITE_DIRECT` | 405813007 | `Procedure` (30,328) | `BodyStructure` |
| `PROCEDURE_SITE_INDIRECT` | 405814001 | `Procedure` (8,247) | `BodyStructure` |
| `PROCESS_ACTS_ON` | 1003735000 | `ObservableEntity` (483) | `PharmaceuticalBiologicProduct`, `Substance` |
| `PROCESS_DURATION` | 704323007 | `ObservableEntity` (345) | `QualifierValue` |
| `PROCESS_EXTENDS_TO` | 1003703000 | `ObservableEntity` (135) | `AnatomicalStructure` |
| `PROCESS_OUTPUT` | 704324001 | `ObservableEntity` (21) | `QualifierValue`, `Substance` |
| `PROPERTY` | 370130000 | `ObservableEntity` (1,887), `EvaluationProcedure` (256) | `QualifierValue` |
| `RECIPIENT_CATEGORY` | 370131001 | `Procedure` (104) | `SocialContext` |
| `REGIONAL_PART_OF` | 733930001 | `AnatomicalStructure` (53) | `AnatomicalStructure` |
| `RELATIVE_TO` | 704325000 | `ObservableEntity` (185) | `BodyStructure`, `Specimen`, `Substance` |
| `RELATIVE_TO_PART_OF` | 719715003 | `ObservableEntity` (2) | `LateralizableBodyStructure` |
| `REVISION_STATUS` | 246513007 | `Procedure` (959) | `QualifierValue` |
| `ROUTE_OF_ADMINISTRATION` | 410675002 | `Procedure` (294) | `QualifierValue` |
| `SCALE_TYPE` | 370132008 | `ObservableEntity` (1,251), `EvaluationProcedure` (224) | `QualifierValue` |
| `SEVERITY` | 246112005 | `ClinicalFinding` (12) | `QualifierValue` |
| `SPECIMEN_PROCEDURE` | 118171006 | `Specimen` (991) | `Procedure` |
| `SPECIMEN_SOURCE_IDENTITY` | 118170007 | `Specimen` (52) | `EnvironmentOrGeographicalLocation`, `PhysicalObject`, `SocialContext` |
| `SPECIMEN_SOURCE_MORPHOLOGY` | 118168003 | `Specimen` (173) | `BodyStructure` |
| `SPECIMEN_SOURCE_TOPOGRAPHY` | 118169006 | `Specimen` (1,406) | `BodyStructure` |
| `SPECIMEN_SUBSTANCE` | 370133003 | `Specimen` (1,036) | `PhysicalObject`, `Substance` |
| `SUBJECT_RELATIONSHIP_CONTEXT` | 408732007 | `SituationWithExplicitContext` (4,976) | `SocialContext` |
| `TECHNIQUE` | 246501002 | `ObservableEntity` (669) | `QualifierValue`, `StagingAndScales` |
| `TEMPORALLY_RELATED_TO` | 726633004 | `ClinicalFinding` (77), `Event` (3) | `ClinicalFinding`, `Procedure` |
| `TEMPORAL_CONTEXT` | 408731000 | `SituationWithExplicitContext` (4,952) | `QualifierValue` |
| `TIME_ASPECT` | 370134009 | `ObservableEntity` (1,141), `EvaluationProcedure` (1) | `QualifierValue` |
| `TOWARDS` | 704320005 | `ObservableEntity` (2) | `Substance` |
| `UNITS` | 246514001 | `ObservableEntity` (51) | `QualifierValue` |
| `USING_ACCESS_DEVICE` | 425391005 | `Procedure` (1,232) | `PhysicalObject` |
| `USING_DEVICE` | 424226004 | `Procedure` (6,810), `ObservableEntity` (3) | `PhysicalObject` |
| `USING_ENERGY` | 424244007 | `Procedure` (945) | `PhysicalForce` |
| `USING_SUBSTANCE` | 424361007 | `Procedure` (3,770) | `Substance` |

An attribute used by concepts of more than one top-level hierarchy, or whose values fall in more than one, becomes
one relationship per pair of labels, e.g. `CAUSATIVE_AGENT` from `ClinicalFinding` to `Organism`, to `Substance` and
to `PhysicalForce`. Within a hierarchy the relationship starts or ends at the narrowest label that holds every
concept involved: `HAS_SPECIMEN` starts at `EvaluationProcedure` because only evaluation procedures have a specimen,
and `FINDING_SITE` at `ClinicalFinding` because findings that aren't disorders have one too.

The attributes whose values are numbers, the concrete domain attributes, are values rather than relationships. A
clinical drug's presentation and concentration strengths, e.g. 300 mg per tablet, share a role group with its
precise active ingredient, so they are properties of that ingredient's `HAS_PRECISE_ACTIVE_INGREDIENT` relationship:
`presentationStrengthNumeratorValue` and `presentationStrengthDenominatorValue`, and their concentration
counterparts. Their units are the `HAS_PRESENTATION_STRENGTH_NUMERATOR_UNIT` and similar relationships of the same
group. The counts of ingredients stand alone, so they are properties of the product.

## Differences from SNOMED CT

- **Domains and ranges come from usage, not the MRCM.** The server doesn't give the MRCM's range constraints, so the
  model has a relationship only where the edition's concepts use an attribute, and its ends are the labels those
  concepts and values fall in. The MRCM permits more, e.g. a finding site for any clinical finding but values only
  in anatomical or acquired body structures, which the model can't distinguish from the rest of `BodyStructure`.
  `LATERALITY` starts at `AnatomicalStructure`, not at `LateralizableBodyStructure` as in the MRCM: all 21,431
  members of the reference set use it, but so do some 4,500 other anatomical structures.
- **No cardinalities.** The MRCM's cardinalities, e.g. at most one finding site per role group, aren't available,
  so the model places no counts at relationship ends. The counts in the descriptions are the edition's, not
  constraints on data.
- **Inferred, not stated.** The server gives each concept's inferred relationships, the classifier's normal form,
  rather than the stated OWL axioms authors write. The model and the sample describe the inferred view, which is
  what most implementations query.
- **Repeated values in several role groups.** SNOMED CT can repeat an attribute and value in more than one role
  group, e.g. mg as the strength unit of both ingredients of a combination tablet. `model.cypher` merges a
  relationship by its type and ends, so data with such repeats needs a relationship per group, created rather than
  merged. The sample's clinical drug has a single ingredient, so it doesn't meet this.

## What is left out

- **Inactive concepts and descriptions.** The edition holds many inactive concepts, replaced or withdrawn, and the
  associations from them to their replacements. The server's expansions hold active concepts only.
- **MRCM attributes no concept uses.** 26 attributes of the MRCM attribute domain reference set have no concept in
  the International Edition's inferred relationships using them, e.g. `All or part of` and `Proper part of`, and
  `Has pack size` and `Contains clinical drug`, which national extensions use for packaged
  products. They have no relationships, and `MedicinalProductPackage` holds only its own concept.
- **Reference sets and language variants.** Simple, map and language reference sets, e.g. maps to ICD-10 or the UK
  English preferred terms, are not modelled. `preferredTerm` is the US English one.
- **Description identifiers and modules.** Each term of SNOMED CT is a description with an identifier of its own,
  case significance and acceptability, and each component belongs to a module. The model keeps the terms as values
  on the concept.

## Licence

SNOMED CT is owned by SNOMED International and licensed to its members and affiliates. The model names concepts of
the concept model and its sample holds a handful of concepts, as the published SNOMED CT documentation does.
Loading the full terminology into a graph from these labels needs the release files, under a licence from SNOMED
International or a member's national release centre.

## Queries

Every disorder caused by an organism, with the organism:

```cypher
MATCH (d:Disease)-[:CAUSATIVE_AGENT]->(o:Organism)
RETURN d.preferredTerm, o.preferredTerm
ORDER BY d.preferredTerm
```

What SNOMED CT's definition of cholera says, by role group:

```cypher
MATCH (:Concept {sctid: '63650001'})-[r]->(value)
WHERE type(r) <> 'IS_A'
RETURN r.group AS group, type(r) AS attribute, value.preferredTerm AS value
ORDER BY group, attribute
```

The strength of each ingredient of a clinical drug:

```cypher
MATCH (drug:PharmaceuticalBiologicProduct {sctid: '318970006'})-[i:HAS_PRECISE_ACTIVE_INGREDIENT]->(s:Substance)
MATCH (drug)-[n:HAS_PRESENTATION_STRENGTH_NUMERATOR_UNIT {group: i.group}]->(unit)
MATCH (drug)-[d:HAS_PRESENTATION_STRENGTH_DENOMINATOR_UNIT {group: i.group}]->(per)
RETURN s.preferredTerm, i.presentationStrengthNumeratorValue, unit.preferredTerm,
       i.presentationStrengthDenominatorValue, per.preferredTerm
```

The path from appendectomy up to its top-level hierarchy, along every parent:

```cypher
MATCH path = (:Concept {sctid: '80146002'})-[:IS_A*]->(top:Procedure)-[:IS_A]->(:Concept {sctid: '138875005'})
RETURN [n IN nodes(path) | n.preferredTerm] AS classification
```
