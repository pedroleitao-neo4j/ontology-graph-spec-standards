# IOF Biopharma

![IOF Biopharma simplified ontology](model.svg)

`Industrial`

Follow one batch from cell bank to capture — the recipe that runs it, the equipment it runs in, the materials it
consumes and the parameters held within limits — a run that only reads as one connected story.

## Overview

### Biopharmaceutical manufacturing

Biologics such as monoclonal antibodies are made in batch runs: cells thawed from a working cell bank, expanded
through a seed train, grown in a production bioreactor, then harvested and purified through capture steps. The people
who work with the record of a run are process engineers, manufacturing operators, and quality and regulatory staff: a
batch cannot be released until what happened to it has been shown to be in control.

The evidence sits in different systems. The recipe the batch ran by is in the manufacturing system, the bioreactor's
readings in a historian, the sample results in a laboratory system, and the medium's certificate of analysis in a
procurement record. Each describes one part of the run in its own terms, and none of them holds the whole.

The questions are joins across them. Which bioreactor ran this culture, and at what working volume? Which lot of
medium fed it, and what certificate covers that lot? Which parameters were critical, within what limits, and which
quality attribute does each one protect? Those answers need the run, its equipment, its materials and its control
strategy read together.

### What it helps with

The questions this model is built to answer, and what in it answers them:

| Problem | How the reference ontology helps |
|---|---|
| Reconstruct a batch's steps, in order | `Batch` `HAS_STEP` its `ProcessStep`s, which `PRECEDES` one another and can have `HAS_STEP` parts of their own |
| Show what a batch ran to, and what it ran by | The `Recipe` `PRESCRIBES` the `Batch` and its steps; `Recipe` `HAS_PART` its procedure, unit procedures, operations and phases |
| Which equipment each step ran in | `USES_EQUIPMENT` from the `Batch` and each step, down the plant's `HAS_PART` hierarchy from site to bioreactor |
| Which materials went in, and what came out | `CONSUMES` from the batch and its steps; `PRODUCES` the harvested fluid or product; `INVOLVES` the culture in the vessel; `Material` `CONTAINS` what it is made of |
| Prove where a lot came from | A `Material`'s `catalogNumber` and `lotNumber`, and the `Certificate` its quality control step `ISSUES` |
| Check a run against its control strategy | The `Plan` `SPECIFIES` each `Attribute` with its `setpoint`, `lowerLimit` and `upperLimit`; steps `HAS_PARAMETER` and `MEASURES` them; `IMPACTS` ties a parameter to the quality attribute it protects |
| Who took part in the run | `Batch` and `ProcessStep` `PERFORMED_BY` the `Person` |

The model is deliberately coarse. Kinds are fixed lists — dozens of culture media, buffers and chromatography
processes share one label — and an equipment's type is free text, so two sites need not name a bioreactor the same
way. A material and its lot are one node, and the molecular entities materials are made of, the design specifications
of equipment and media, and the time-indexed part relationships of the full ontology are left out. A measured value
appears only where a step recorded one, and a `setpoint` on an `Attribute` is the plan, not a promise that the run
held it.

## Ontology

The model is organised around the batch run. A `Batch` is one execution of a control recipe; its `ProcessStep`s, in
order, are the seed train, the expansion and production culture, the harvest and the capture, with monitoring,
sampling and measurement steps beside them. Each step uses equipment, consumes and produces materials, holds
parameters and measures attributes; the batch and the plant's people perform it.

Around the run stand three hierarchies. The plant's `Equipment`, from site through area, process cell and unit down to
the bioreactor and its probes, is one `HAS_PART` tree. The recipe, from master and control recipe through procedure,
unit procedure, operation and phase, is another. And the plans — the control strategy, the monitoring and sampling
plans — prescribe steps and specify the attributes they control, with the setpoints and limits on the attribute
itself.

The design choices come from the simplification. Kinds are properties with fixed values rather than classes;
identifiers, setpoints and limits are properties rather than the information entities and value expressions IOF
models; a person's role and an equipment's capabilities are names in a list; and a material carries its lot, with the
lot's certificate attached to it. Ten nodes and 26 relationships stand for the full ontology's 676 nodes and 736,
which sit on the Basic Formal Ontology. The sample follows batch AB101-24-017 of a monoclonal antibody, from a working
cell bank through the fed-batch production culture in a 2,000 L bioreactor to harvest and Protein A capture.

### Entities

| Entity | What it represents |
|---|---|
| `Organization` | The company that owns the plant and employs its people |
| `Person` | A person who works for the organization, e.g. a manufacturing operator |
| `Equipment` | A level of the plant's physical hierarchy: a site, an area, a process cell, a unit, or a piece of equipment such as a bioreactor, its vessel or a probe |
| `Recipe` | An ISA-88 recipe, or a procedural element of one: the master recipe for a product, the control recipe a batch runs by, and its procedure, unit procedures, operations and phases |
| `Plan` | A plan the process follows other than a recipe: a control strategy, a monitoring or sampling plan, or a quality control plan |
| `Batch` | One execution of a control recipe, making one batch of product |
| `ProcessStep` | A step of the process, upstream or downstream: the seed train, the production culture, the harvest or the capture; or a monitoring, sampling, measurement or quality control step |
| `Material` | A material of the process: a cell line or cell bank, a culture medium, a cell culture, an intermediate such as harvested fluid, a chromatography resin, the product, or a sample; a material bought in carries its catalog and lot numbers |
| `Attribute` | Something of the process or a material that is controlled or measured: a process parameter such as culture pH, a quality attribute such as aggregate content, or a monitored attribute such as viable cell density |
| `Certificate` | A certificate attesting to a material, e.g. a supplier's certificate of analysis for a lot |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Organization` | `uri` | String | The organization's IRI |
| `Organization` | `name` | String | What the organization is called |
| `Organization` | `identifier` | String | An identifier of the organization, e.g. its LEI |
| `Person` | `uri` | String | The person's IRI |
| `Person` | `name` | String | The person's name |
| `Person` | `role` | String | The part the person plays in manufacturing, e.g. manufacturing operator |
| `Equipment` | `uri` | String | The equipment's IRI |
| `Equipment` | `name` | String | What the equipment is called, e.g. its tag |
| `Equipment` | `level` | String | The level of the plant hierarchy it sits at: `Site`, `Area`, `ProcessCell`, `Unit` or `Equipment` |
| `Equipment` | `equipmentType` | String | What kind of equipment it is, e.g. production bioreactor or pH probe |
| `Equipment` | `workingVolumeLitres` | Float | The working volume of a vessel or bioreactor, in litres |
| `Equipment` | `capabilities` | List of strings | What the equipment is designed or able to do, e.g. cell culture holding or cultivation environment, by name |
| `Recipe` | `uri` | String | The recipe or element's IRI |
| `Recipe` | `name` | String | What the recipe or element is called |
| `Recipe` | `kind` | String | `MasterRecipe` or `ControlRecipe`, or a procedural element: `Procedure`, `UnitProcedure`, `Operation` or `Phase` |
| `Plan` | `uri` | String | The plan's IRI |
| `Plan` | `name` | String | What the plan is called |
| `Plan` | `kind` | String | The kind of plan: `ControlStrategy`, `MonitoringPlan`, `SamplingPlan` or `QualityControlPlan` |
| `Batch` | `uri` | String | The batch run's IRI |
| `Batch` | `batchId` | String | The batch's identifier, e.g. AB101-24-017 |
| `Batch` | `product` | String | The product the batch makes, e.g. a monoclonal antibody |
| `ProcessStep` | `uri` | String | The step's IRI |
| `ProcessStep` | `name` | String | What the step is called |
| `ProcessStep` | `kind` | String | The kind of step: `SeedTrain`, `CellCultureExpansion`, `ProductionCulture`, `Harvest`, `Capture`, `Monitoring`, `Sampling`, `Measurement`, `Attesting` or `CertificateGranting` |
| `ProcessStep` | `operatingMode` | String | How a culture step is operated: `Batch`, `FedBatch`, `Perfusion` or `Continuous` |
| `Material` | `uri` | String | The material's IRI |
| `Material` | `name` | String | What the material is called |
| `Material` | `kind` | String | The kind of material: `CellLine`, `CellBank`, `CultureMedium`, `ChemicalSubstance`, `CellCulture`, `IntermediateMaterial`, `ChromatographyMedium`, `Product` or `Sample` |
| `Material` | `catalogNumber` | String | The supplier's catalog number of a material bought in |
| `Material` | `lotNumber` | String | The number of the lot the material comes from |
| `Attribute` | `uri` | String | The attribute's IRI |
| `Attribute` | `name` | String | What the attribute is, e.g. culture pH |
| `Attribute` | `kind` | String | `CriticalProcessParameter` or `ProcessParameter`, `CriticalQualityAttribute` or `QualityAttribute`, or `MonitoredAttribute` |
| `Attribute` | `unit` | String | The unit its values are in, e.g. % or cells/mL |
| `Attribute` | `setpoint` | Float | The value the process is controlled to |
| `Attribute` | `lowerLimit` | Float | The lowest acceptable value: the bottom of the normal operating range, or a specification limit |
| `Attribute` | `upperLimit` | Float | The highest acceptable value: the top of the normal operating range, or a specification limit |
| `Certificate` | `uri` | String | The certificate's IRI |
| `Certificate` | `name` | String | What the certificate is called, e.g. its number |
| `Certificate` | `kind` | String | `CertificateOfAnalysis` or `CertificateOfConformance` |
| `Certificate` | `issued` | Date | When the certificate was issued |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `WORKS_FOR` | `Person` → `Organization` | The organization the person works for, and acts on behalf of |
| `OWNS` | `Organization` → `Equipment` | A site, or other equipment, the organization owns |
| `HAS_PART` | `Equipment` → `Equipment` | The next level down the plant hierarchy, e.g. an area of a site, or the vessel of a bioreactor |
| `HAS_PART` | `Recipe` → `Recipe` | A procedural element of the recipe, e.g. a unit procedure of a procedure |
| `PRESCRIBES` | `Recipe` → `Batch` | The batch run the recipe prescribes |
| `PRESCRIBES` | `Recipe` → `ProcessStep` | A step the recipe, or one of its elements, prescribes |
| `PRESCRIBES` | `Plan` → `ProcessStep` | A step the plan prescribes, e.g. the monitoring a monitoring plan calls for |
| `SPECIFIES` | `Plan` → `Attribute` | A parameter or quality attribute the control strategy specifies, with its setpoint and limits |
| `HAS_STEP` | `Batch` → `ProcessStep` | A step of the batch run |
| `HAS_STEP` | `ProcessStep` → `ProcessStep` | A part of the step, e.g. the expansion of a seed train, or the daily monitoring of a culture |
| `PRECEDES` | `ProcessStep` → `ProcessStep` | The step that follows this one |
| `PERFORMED_BY` | `Batch` → `Person` | A person who takes part in the batch run |
| `PERFORMED_BY` | `ProcessStep` → `Person` | A person who carries out the step |
| `USES_EQUIPMENT` | `Batch` → `Equipment` | Equipment the batch run uses |
| `USES_EQUIPMENT` | `ProcessStep` → `Equipment` | Equipment the step uses, e.g. the bioreactor of a production culture |
| `CONSUMES` | `Batch` → `Material` | A material that goes into the batch run |
| `CONSUMES` | `ProcessStep` → `Material` | A material that goes into the step |
| `PRODUCES` | `ProcessStep` → `Material` | A material the step is meant to produce |
| `INVOLVES` | `ProcessStep` → `Material` | A material that takes part without being the input or output, e.g. the culture in a bioreactor or a chromatography resin |
| `CONTAINS` | `Material` → `Material` | A material the other is made of or holds, e.g. the cells and medium of a culture, or the product in harvested fluid |
| `HAS_PARAMETER` | `ProcessStep` → `Attribute` | A process parameter of the step |
| `HAS_ATTRIBUTE` | `Material` → `Attribute` | A quality of the material, e.g. the pH or viable cell density of a culture |
| `MEASURES` | `ProcessStep` → `Attribute` | An attribute the step monitors or measures, with the value it found, if one is recorded |
| `IMPACTS` | `Attribute` → `Attribute` | The critical quality attribute a critical process parameter is controlled to protect |
| `HAS_CERTIFICATE` | `Material` → `Certificate` | A certificate for the material's lot |
| `ISSUES` | `ProcessStep` → `Certificate` | A certificate the step grants, or attests to |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `MEASURES` | `value` | Float | The value measured, in the attribute's unit |
