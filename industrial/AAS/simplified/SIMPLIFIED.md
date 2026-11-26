# Asset Administration Shell 3.2

![Asset Administration Shell 3.2 simplified ontology](model.svg)

`Industrial`

Describe one asset as a digital twin — its nameplate, technical data and files, and the meaning of every value in
them — so a question can run from a motor's serial number to the definition and unit of its rated torque in a single
walk.

## Overview

### Digital twins of industrial assets

A machine's information lives everywhere: a data sheet PDF, an ERP record, a maintenance system, a photographed
nameplate. The Asset Administration Shell (AAS), specified by the Industrial Digital Twin Association (IDTA) and
standardised as IEC 63278-1, is Industrie 4.0's answer: one digital twin per asset, made of submodels that follow
published templates, such as a Digital Nameplate or Technical Data, and exchanged as AASX files between equipment
makers, engineering contractors and plant operators.

The twin is deep, and its meaning sits elsewhere. A nameplate is a collection of properties; its markings are an
ordered list; each element's real meaning — its name, definition, unit and allowed values — lives in a concept
description, often keyed by an ECLASS identifier or an IRI. The questions that matter cross these layers: what is on
the nameplate of motor 2407-00381, what does its `RatedTorque` mean, and in what unit. Reading them as one graph
turns each into a walk rather than a search through files.

Equipment makers publish shells with their products; contractors and operators collect them at handover and add
their own; data teams load them to ask questions across a fleet. The sample data here is the twin of one servo
motor, a Halden HSM 140, with its nameplate and technical data and the concept descriptions behind them.

### What it helps with

The model helps with the questions that cross the layers of a twin.

| Problem | How the reference ontology helps |
|---|---|
| A motor's nameplate, technical data and drawings arrive as separate files | One `AssetAdministrationShell` gathers them as `Submodel`s, each tree of `HAS_ELEMENT` relationships holding its properties, files and collections |
| Two elements are both called `RatedTorque` but are not the same thing | `DEFINED_BY` links each element to a `ConceptDescription` with its preferred name, definition, `dataType`, `unit` and `allowedValues` |
| Find every technical value on the twin of the motor with serial number 2407-00381 | `DESCRIBES` finds the `Asset` by `serialNumber`, `HAS_SUBMODEL` picks the Technical Data submodel, and `HAS_ELEMENT` walks down to the values |
| Is this motor one instance of a type its maker also describes? | `DERIVED_FROM` points from an instance shell to the shell of its asset type, and the asset's `assetType` holds the type asset's identifier |
| What can a property's value be, e.g. degree of protection? | The concept description's `allowedValues` lists them, e.g. `IP54`, `IP65`, `IP67` |
| An address is a group of elements and a markings list is ordered | `HAS_ELEMENT` from a `SubmodelElement` to its members, with the `index` property giving a list's order from 0 |
| What does the unit of a value mean? | `HAS_UNIT` links a concept description to the `ConceptDescription` of its unit of measure, e.g. the newton metre |

Read the model as a schema for twins, not a fleet registry: there is no environment grouping several shells, so the
database is the environment. Values are single strings — one English text where the full model holds several
languages, and a number as the string the AAS exchanges. References to things outside the data, such as an ECLASS
IRDI, stay as identifiers in `semanticId` rather than links. Supplemental semantic IDs, qualifiers, blob contents and
operation variables are left out; the full ontology in the folder above keeps them.

## Ontology

The model has five nodes in three areas, arranged around the shell. At the top, an `AssetAdministrationShell`
`DESCRIBES` one `Asset` — a product type, or one instance of it such as a motor with a serial number — and
`DERIVED_FROM` links an instance shell to the shell of its type. Below it, `HAS_SUBMODEL` reaches the `Submodel`s,
each one aspect of the asset, and `HAS_ELEMENT` builds the tree of `SubmodelElement`s within them: the properties,
files, ranges, collections and lists.

To the side, `SubmodelElement` `DEFINED_BY` `ConceptDescription` gives each element its meaning, and one concept
description `HAS_UNIT` another — the description of its unit of measure. `REFERS_TO` links a reference element or a
relationship element to the element it points at.

Three design choices shape the model. References become relationships when they point at something in the data, and
identifiers when they don't: a shell's submodels are `HAS_SUBMODEL` relationships, while an ECLASS IRDI stays the
`semanticId` string. The fourteen kinds of submodel element are one node with a `kind` property, carrying the
properties the common kinds share — `value` and `valueType`, `min` and `max`, `contentType` — rather than fourteen
labels. And a concept description's IEC 61360 data specification is folded into it: `preferredName`, `definition`,
`dataType`, `unit` and `allowedValues` are properties of the `ConceptDescription`, not nodes of their own.

### Entities

| Entity | What it represents |
|---|---|
| `AssetAdministrationShell` | The digital twin of one asset: the administration shell that holds its submodels |
| `Asset` | The asset a shell describes: a product type, or one instance of it such as a motor with a serial number |
| `Submodel` | One aspect of an asset, e.g. its digital nameplate or technical data, usually following an IDTA submodel template |
| `SubmodelElement` | An element of a submodel: a property with a value, a multi-language property, a range, a file, or a collection or list of other elements, e.g. an address |
| `ConceptDescription` | The meaning of a submodel element, or of a unit, described through an IEC 61360 data specification: its name, definition, data type, unit and allowed values |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `AssetAdministrationShell` | `id` | String | The globally unique identifier of the shell |
| `AssetAdministrationShell` | `idShort` | String | The short name of the shell |
| `AssetAdministrationShell` | `description` | String | What the shell is, in English |
| `AssetAdministrationShell` | `version` | String | The version of the shell |
| `AssetAdministrationShell` | `revision` | String | The revision of the shell's version |
| `Asset` | `globalAssetId` | String | The global identifier of the asset the shell represents |
| `Asset` | `assetKind` | String | Whether the asset is a `Type`, an `Instance`, a `Role`, a `Batch` or `NotApplicable`; exactly one |
| `Asset` | `assetType` | String | The asset identifier of the type asset, when this asset is an instance of one |
| `Asset` | `serialNumber` | String | The manufacturer's serial number |
| `Asset` | `partNumber` | String | The manufacturer's part number |
| `Asset` | `thumbnail` | String | The path or URI of a picture of the asset |
| `Submodel` | `id` | String | The globally unique identifier of the submodel |
| `Submodel` | `idShort` | String | The short name of the submodel, e.g. `Nameplate` |
| `Submodel` | `kind` | String | Whether the submodel is a `Template` or an `Instance` |
| `Submodel` | `semanticId` | String | The identifier of what the submodel means, e.g. the IRI of the IDTA template it follows |
| `Submodel` | `version` | String | The version of the submodel |
| `Submodel` | `revision` | String | The revision of the submodel's version |
| `SubmodelElement` | `uid` | String | An identifier of the element, unique in the data, e.g. its submodel's id and idShort path |
| `SubmodelElement` | `idShort` | String | The short name of the element, e.g. `RatedTorque` |
| `SubmodelElement` | `kind` | String | The kind of element, i.e. the metamodel class it is: `Property`, `MultiLanguageProperty`, `Range`, `File`, `Blob`, `ReferenceElement`, `SubmodelElementCollection`, `SubmodelElementList`, `Entity`, `RelationshipElement`, `AnnotatedRelationshipElement`, `Operation`, `Capability` or `BasicEventElement`; exactly one |
| `SubmodelElement` | `value` | String | The element's value as a string: a property's value, a file's path, or a multi-language property's English text |
| `SubmodelElement` | `valueType` | String | The data type of the value, one of the XML Schema types the AAS exchanges, e.g. `xs:string`, `xs:double`, `xs:date` or `xs:boolean` |
| `SubmodelElement` | `min` | String | The minimum value of the range |
| `SubmodelElement` | `max` | String | The maximum value of the range |
| `SubmodelElement` | `contentType` | String | The content type of a file element's content |
| `SubmodelElement` | `semanticId` | String | The identifier of what the element means, e.g. an ECLASS IRDI such as `0173-1#02-AAO677#002` |
| `ConceptDescription` | `id` | String | The globally unique identifier of the concept description |
| `ConceptDescription` | `idShort` | String | The short name of the concept description, e.g. `RatedTorque` |
| `ConceptDescription` | `category` | String | What the concept is, e.g. `PROPERTY` or `UNIT` |
| `ConceptDescription` | `preferredName` | String | The concept's name, in English, e.g. rated torque |
| `ConceptDescription` | `shortName` | String | The concept's short name, or its symbol in formulas, e.g. `M_N` |
| `ConceptDescription` | `definition` | String | The concept's definition, in English |
| `ConceptDescription` | `dataType` | String | The IEC 61360 data type of the concept's values: `BLOB`, `BOOLEAN`, `DATE`, `FILE`, `HTML`, `INTEGER_COUNT`, `INTEGER_CURRENCY`, `INTEGER_MEASURE`, `IRDI`, `IRI`, `RATIONAL`, `RATIONAL_MEASURE`, `REAL_COUNT`, `REAL_CURRENCY`, `REAL_MEASURE`, `STRING`, `STRING_TRANSLATABLE`, `TIME` or `TIMESTAMP` |
| `ConceptDescription` | `unit` | String | The unit of the concept's values, e.g. N·m |
| `ConceptDescription` | `symbol` | String | The symbol of the concept, or of a unit, e.g. N·m |
| `ConceptDescription` | `sourceOfDefinition` | String | Who or what defines the concept, e.g. a standard or a manufacturer |
| `ConceptDescription` | `allowedValues` | List of strings | The values a property of this concept may take, e.g. `IP54`, `IP65`, `IP67` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `DESCRIBES` | `AssetAdministrationShell` → `Asset` | The asset the shell is the digital twin of. Exactly one per shell |
| `DERIVED_FROM` | `AssetAdministrationShell` → `AssetAdministrationShell` | The shell of the asset type this shell's asset is an instance of |
| `HAS_SUBMODEL` | `AssetAdministrationShell` → `Submodel` | A submodel of the shell |
| `HAS_ELEMENT` | `Submodel` → `SubmodelElement` | A top-level element of the submodel. An element belongs to at most one submodel |
| `HAS_ELEMENT` | `SubmodelElement` → `SubmodelElement` | An element of a collection, a list or an entity. The member has at most one owner |
| `REFERS_TO` | `SubmodelElement` → `SubmodelElement` | The element a reference element, or a relationship element, refers to |
| `DEFINED_BY` | `SubmodelElement` → `ConceptDescription` | The concept description giving the element its meaning, when the data holds it |
| `HAS_UNIT` | `ConceptDescription` → `ConceptDescription` | The concept description of the unit of measure of the concept's values |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `HAS_ELEMENT` | `index` | Integer | The position of the element in a list, from 0 |
