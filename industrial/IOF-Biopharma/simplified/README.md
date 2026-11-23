# IOF Biopharma, simplified

A simplified view of the [IOF Biopharma ontology](..) as a property graph, for readers who want to see how it
describes biopharmaceutical manufacturing before meeting BFO and the full class hierarchy. An **organization** owns
the plant's **equipment**, arranged from site down to bioreactor, and employs the **people** who run it. A **batch**
follows a **recipe** and runs as **process steps**, from seed train to capture. The steps use the equipment, consume
and produce **materials** such as cell lines, culture media and harvested fluid, and measure **attributes**. A
**plan**, e.g. the control strategy, specifies the critical process parameters and quality attributes, and a
**certificate** attests to a material's lot. That is the whole model: ten nodes and 26 relationships, where the full
ontology has 676 nodes and 736 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the monoclonal antibody batch of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without reading the IOF repository again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Organization` | `uri` | `name`, `identifier` | `Organization`, `BusinessOrganization`, `Enterprise`; `OrganizationIdentifier` |
| `Person` | `uri` | `name`, `role` | `Person`, `ManufacturingOperator`; `ManufacturingOperatorRole` |
| `Equipment` | `uri` | `name`, `level`, `equipmentType`, `workingVolumeLitres`, `capabilities` | `PhysicalSite`, `PhysicalArea`, `WorkCenter`, `ProcessCell`, `ProductionUnit`, `WorkUnit`, `PhysicalUnit`, `PieceOfEquipment`, `Bioreactor`, `ProductionBioreactor`, `BioreactorVessel`; their functions and capabilities |
| `Recipe` | `uri` | `name`, `kind` | `Recipe`, `MasterRecipe`, `ControlRecipe`, `RecipeProceduralElement`, `RecipeProcedure`, `RecipeUnitProcedure`, `RecipeOperation`, `RecipePhase` |
| `Plan` | `uri` | `name`, `kind` | `PlanSpecification`, `ControlStrategy`, `MonitoringPlan`, `MaterialSamplingPlan` |
| `Batch` | `uri` | `batchId`, `product` | `BatchRun`; `BatchRunIdentification` |
| `ProcessStep` | `uri` | `name`, `kind`, `operatingMode` | `PlannedProcess`, `SeedTrain`, `CellCultureExpansionProcess`, `ProductionCultureProcess`, `HarvestingProcess`, `CaptureStep`, the monitoring, sampling and measurement processes, `AttestingProcess`, `CertificateGrantingProcess`; the process operating modes |
| `Material` | `uri` | `name`, `kind`, `catalogNumber`, `lotNumber` | `MaterialEntity`, `MaterialProduct`, `ProductionCultureMedium`, `CellLine`, `CellBank`, `WorkingCellBank`, `CellCulture`, `ProcessIntermediateMaterial`, `ProteinAChromatographyMedium`, `ChemicalSubstanceMaterial`, `Antibody`, `MaterialSample`, `Lot`; `CatalogNumber`, `LotIdentifier` |
| `Attribute` | `uri` | `name`, `kind`, `unit`, `setpoint`, `lowerLimit`, `upperLimit` | `ProcessParameter`, `CriticalProcessParameter`, `QualityAttribute`, `CriticalQualityAttribute`, `PH`, `ViableCellDensity`; their specifications, and the setpoint, range and limit value expressions |
| `Certificate` | `uri` | `name`, `kind`, `issued` | `Certificate`, `CertificateOfAnalysis` |

| Relationship | Stands for |
|---|---|
| `(Person)-[:WORKS_FOR]->(Organization)` | an organization's `HAS_MEMBER_PART_AT_SOME_TIME` a person; `ACTS_ON_BEHALF_OF_AT_SOME_TIME` |
| `(Organization)-[:OWNS]->(Equipment)` | `OWNS` |
| `(Equipment)-[:HAS_PART]->(Equipment)` | the member parts of sites, areas, work centres and bioreactors |
| `(Recipe)-[:HAS_PART]->(Recipe)` | the continuant parts of recipes and their procedural elements |
| `(Recipe)-[:PRESCRIBES]->(Batch\|ProcessStep)`, `(Plan)-[:PRESCRIBES]->(ProcessStep)` | `PRESCRIBES` |
| `(Plan)-[:SPECIFIES]->(Attribute)` | a control strategy's parameter and attribute specifications, and what they `PRESCRIBE` |
| `(Batch\|ProcessStep)-[:HAS_STEP]->(ProcessStep)` | `HAS_OCCURRENT_PART` |
| `(ProcessStep)-[:PRECEDES]->(ProcessStep)` | `PRECEDES` |
| `(Batch\|ProcessStep)-[:PERFORMED_BY]->(Person)` | a manufacturing process's `HAS_PARTICIPANT_AT_SOME_TIME` an agent |
| `(Batch\|ProcessStep)-[:USES_EQUIPMENT]->(Equipment)` | `HAS_PARTICIPANT_AT_SOME_TIME` a piece of equipment or a bioreactor |
| `(Batch\|ProcessStep)-[:CONSUMES]->(Material)` | `HAS_INPUT` |
| `(ProcessStep)-[:PRODUCES]->(Material)` | `HAS_SPECIFIED_OUTPUT` |
| `(ProcessStep)-[:INVOLVES]->(Material)` | `HAS_PARTICIPANT_AT_SOME_TIME` a cell culture or a stationary phase |
| `(Material)-[:CONTAINS]->(Material)` | the continuant and member parts of materials, and `IS_MADE_OF_AT_ALL_TIMES` |
| `(ProcessStep)-[:HAS_PARAMETER]->(Attribute)` | `HAS_PROCESS_PARAMETER` |
| `(Material)-[:HAS_ATTRIBUTE]->(Attribute)` | `HAS_QUALITY` |
| `(ProcessStep)-[:MEASURES {value}]->(Attribute)` | `HAS_MONITORED_ATTRIBUTE`, and the value expression of the attribute |
| `(Attribute)-[:IMPACTS]->(Attribute)` | a critical process parameter specification `IS_ABOUT` a critical quality attribute specification |
| `(Material)-[:HAS_CERTIFICATE]->(Certificate)` | `HAS_CERTIFICATE` |
| `(ProcessStep)-[:ISSUES]->(Certificate)` | a certificate granting process's `HAS_SPECIFIED_OUTPUT`; `ATTESTS_TO` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **No BFO.** The full ontology places every class under the Basic Formal Ontology: continuants and occurrents,
  roles, functions, dispositions and qualities, information content entities. The simplified one keeps the things a
  process engineer names and leaves the upper categories out.
- **Kinds are properties, not labels.** The level of the plant hierarchy, the kind of recipe element, step, material,
  attribute, plan and certificate are each a property with a fixed set of values, e.g. a `ProcessStep` whose `kind`
  is `Harvest`. Each node has one label. The many subclasses of each, e.g. the dozens of culture media, buffers and
  chromatography processes, are not distinguished beyond these values; `equipmentType` names the equipment freely.
- **Identifiers and values are properties.** In IOF, a batch identifier, a lot identifier, a catalog number and an
  LEI are information entities that designate what they identify, and a setpoint or limit is a value expression of
  the attribute. Here they are `batchId`, `lotNumber`, `catalogNumber`, `identifier`, `setpoint`, `lowerLimit` and
  `upperLimit`, and a measured value is a `value` on `MEASURES`.
- **Roles, functions and capabilities are flattened.** A person's role is a `role` property, and equipment's
  functions and capabilities are the names in `capabilities`. The roles of materials, e.g. that a lot is a lot or the
  harvested fluid an intermediate, become their `kind`.
- **A material and its lot are one node.** IOF separates a material product from the lot it belongs to. Here a
  material carries its `lotNumber`, and the lot's certificate is attached to the material.
- **Specifications are folded into what they specify.** The control strategy specifies parameters and attributes
  directly, with their limits on the attribute, rather than through parameter and attribute specifications and
  acceptance criteria. A recipe's action and objective specifications, the design specifications of equipment and
  media, the time-indexed variants of the part relationships, and the molecular entities that materials are made of,
  are left out.
- **`name`, `product`, `unit`, `workingVolumeLitres` and `issued` are added**, to make the data readable; IOF leaves
  names and these values to annotations or to value expressions.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: batch AB101-24-017 of a
monoclonal antibody at Aldermoor Biologics' Kilbride site, from the working cell bank through the fed-batch
production culture in a 2,000 L bioreactor to harvest and Protein A capture, with the control strategy for culture pH
and the daily viable cell count. `cypher.py` checks it against the model before writing [`model.cypher`](model.cypher).
E.g. the steps of the batch in order, with the equipment and materials each uses and its controlled parameters:

```cypher
MATCH (:Batch {batchId: 'AB101-24-017'})-[:HAS_STEP]->(step:ProcessStep)
OPTIONAL MATCH (step)-[:USES_EQUIPMENT]->(eq:Equipment)
OPTIONAL MATCH (step)-[:CONSUMES]->(input:Material)
OPTIONAL MATCH (step)-[:HAS_PARAMETER]->(p:Attribute)
RETURN step.name, step.operatingMode, collect(DISTINCT eq.name) AS equipment,
       collect(DISTINCT input.name) AS inputs,
       collect(DISTINCT p.name + ' ' + p.lowerLimit + '–' + p.upperLimit) AS parameters
```
