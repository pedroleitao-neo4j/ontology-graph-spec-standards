# ISO 23726-3 (IDO)

![ISO 23726-3 (IDO) simplified ontology](model.svg)

`Industrial`

Follow a plant from design to operation — tags, the physical objects that implement them, where they sit, what they
connect to and what happens to them over time — the story of an asset that only reads clearly as a graph.

## Overview

### Asset lifecycle data in the process industries

An oil and gas terminal or a chemicals plant lives for decades, and every stage of its life produces data about the
same equipment. The design names a tag, pump P-2001A, and says what it must do. Procurement buys a physical pump,
serial number 48213, and installs it to fulfil the tag — and years later replaces it with another, without the tag
changing. Datasheets record rated flows, tests measure actual flows, and maintenance activities — installation, seal
replacement, performance test — involve the pump, the people who did the work and the place it happened.

The Industrial Data Ontology, IDO, standardised as ISO 23726-3 and published by the POSC Caesar Association, is the
vocabulary this data is written in. It is the OWL rendering of ISO 15926-2, the data model the oil and gas industry
developed to let owner-operators, contractors and vendors exchange plant data across the whole lifecycle, and it is
the base on which reference data libraries and asset models are built.

The hard part is that the questions are always cross-stage: which physical pump currently implements the duty tag,
what did the last performance test measure, which lines is the pump connected to, what happened in process module 20
last month. Those answers live in the connections between design objects, physical objects, locations, documents and
activities, spread across datasheets and systems. The sample data is one such story: the condensate export system of
a fictional gas terminal, with duty pump P-2001A and standby P-2001B, the installed pump's parts and datasheet, and
the activities around it.

### What it helps with

| Problem | How the reference ontology helps |
|---|---|
| Which physical item currently fills each tag | `IMPLEMENTS` connects each `PhysicalObject`, with its `serialNumber`, to the `FunctionalObject`, the tag, it is installed to fulfil |
| What the design asks of each tag | A `System` `HAS_FUNCTIONAL_PART` the `FunctionalObject`s it is made of, each with its `function`, `role` (duty or standby) and `classifiedAs` |
| What is actually in the plant and how it fits together | `PhysicalObject` `HAS_PART` covers assembled parts and nozzles, `CONNECTED_TO` the lines and equipment it joins to, and `CONTAINS` the streams inside lines |
| Where everything is | `RESIDES_IN` places each physical object in a `Location`, and `HAS_SUB_LOCATION` nests sites, areas and process modules |
| What a datasheet or test actually says | `Document` `RECORDS` each `Quantity`, a value with its unit, and an `Activity` `MEASURES` the quantities it measures |
| Reconstruct the maintenance history of an item | `Activity` `INVOLVES` the physical objects that took part, `PERFORMED_BY` the parties, `TAKES_PLACE_AT` the location, with `start` and `end` times, and `BEFORE` and `HAS_PART` ordering and nesting the work |
| Prove a function was tested | `REALIZES` connects an activity, e.g. a performance test, to the `FunctionalObject` whose function it exercised |

This is a simplified view. IDO's upper ontology — its roots and the classes between them and the plant — is folded
into `kind` values and plain labels, and functions and roles are descriptive strings rather than nodes. Reference
data classes, e.g. *centrifugal pump* from PCA RDS, appear as `classifiedAs` names only, not as links to the library.
A quantity that is both rated and measured is one node per value, so comparing datasheet against test is a join on
`name`, and some IDO relations — activity profiles, spatial extents, temporal parts — are left out; the full ontology
in the folder above has them.

## Ontology

The model is organised around the `PhysicalObject`, with three areas around it. The design area holds `System`s made
of `FunctionalObject`s — the tags, specified by what they must do, that physical objects are installed to implement.
The plant area holds the `Location` hierarchy the physical objects `RESIDES_IN`. The data area holds `Quantity`s —
value and unit in one node — attached to physical objects by `HAS_QUANTITY` and to the `Document`s that record them by
`RECORDS`. The activities area holds `Activity`s and the `Party`s that perform them, tied to the physical objects they
`INVOLVE`, the quantities they `MEASURE`, the locations they `TAKES_PLACE_AT` and, through `REALIZES`, the functions
they exercise.

The first design choice is that IDO's class hierarchy is folded flat. A physical object's IDO class — artefact,
feature, stream or phase — is its `kind`; an organisation or person is a `Party` with `kind`; each node carries one
label instead of the chain up to `Object`. The second is that IDO's chain of a quality, the datum quantifying it and
its unit of measure — three classes in the upper ontology — is one `Quantity` node with `value` and `unit`. The third
is that activities carry their times directly: an activity's beginning and ending events, and the instants they happen
at, are its `start` and `end` properties, while ordering between activities stays as `BEFORE`.

The scope is the core of the plant lifecycle: design, plant, data and activities. Reference data stays a value, and
capabilities, dispositions and interests are left out. `name` and `tag` are added by this model, to make the data
readable, and every node is keyed by its `uri`.

### Entities

| Entity | What it represents |
|---|---|
| `Location` | A place in a plant, e.g. a site, an area or a process module, which can hold others |
| `System` | A functional system of the plant, e.g. a condensate export system, made of functional objects |
| `FunctionalObject` | A tag of the design, e.g. pump `P-2001A`, specified by what it must do rather than by what it is. A physical object implements it, and can be replaced without changing it |
| `PhysicalObject` | A physical thing in the plant: an artefact such as a pump, its parts and the lines between them, a feature of an artefact such as a nozzle, or a stream of fluid |
| `Quantity` | A physical quantity of a physical object, e.g. its rated flow, with the value and unit it is quantified as |
| `Document` | A document, e.g. a datasheet, whose content records quantities |
| `Activity` | Something that happens to physical objects over a period of time, e.g. installing a pump or testing it, performed by organisations and people |
| `Party` | An organisation or person that takes an active part in activities |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Location` | `uri` | String | The IRI of the location |
| `Location` | `name` | String | What the location is called, e.g. `Process module 20` |
| `System` | `uri` | String | The IRI of the system |
| `System` | `name` | String | What the system is called |
| `System` | `function` | String | What the system is for, e.g. condensate export |
| `FunctionalObject` | `uri` | String | The IRI of the functional object |
| `FunctionalObject` | `tag` | String | The tag number of the functional object, e.g. `P-2001A` |
| `FunctionalObject` | `function` | String | What the functional object must do, e.g. pump condensate |
| `FunctionalObject` | `role` | String | The role it plays, e.g. duty or standby |
| `FunctionalObject` | `classifiedAs` | String | The reference data library class it is, e.g. centrifugal pump in PCA RDS |
| `PhysicalObject` | `uri` | String | The IRI of the physical object |
| `PhysicalObject` | `name` | String | What the physical object is called, e.g. `Impeller` |
| `PhysicalObject` | `kind` | String | The kind of physical object: `PhysicalArtefact`, something made by people; `Feature`, a part of an artefact such as a nozzle; `Stream`, a stream of fluid; or `Phase`, a phase of a stream |
| `PhysicalObject` | `classifiedAs` | String | The reference data library class it is, e.g. centrifugal pump in PCA RDS |
| `PhysicalObject` | `serialNumber` | String | The manufacturer's serial number of an artefact |
| `PhysicalObject` | `material` | String | What the object is made of, e.g. duplex stainless steel |
| `PhysicalObject` | `phase` | String | The phase of a stream, e.g. liquid |
| `Quantity` | `uri` | String | The IRI of the quantity |
| `Quantity` | `name` | String | What the quantity is, e.g. rated flow or measured flow |
| `Quantity` | `value` | Float | The value the quantity is quantified as, in its unit, e.g. 120 |
| `Quantity` | `unit` | String | The unit of measure of the value, e.g. m3/h |
| `Document` | `uri` | String | The IRI of the document |
| `Document` | `name` | String | What the document is called, e.g. `Datasheet P-2001A` |
| `Activity` | `uri` | String | The IRI of the activity |
| `Activity` | `name` | String | What the activity is, e.g. installing pump 48213 |
| `Activity` | `classifiedAs` | String | The reference data library class it is, e.g. installing in PCA RDS |
| `Activity` | `start` | Zoned datetime | When the activity begins: the time of its beginning event |
| `Activity` | `end` | Zoned datetime | When the activity ends: the time of its ending event |
| `Party` | `uri` | String | The IRI of the party |
| `Party` | `name` | String | What the party is called |
| `Party` | `kind` | String | Whether the party is an organisation or a person: `Organization` or `Person` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `HAS_SUB_LOCATION` | `Location` → `Location` | A location within the location, e.g. a process module of a site |
| `HAS_FUNCTIONAL_PART` | `System` → `FunctionalObject` | A functional object the system is made of |
| `IMPLEMENTS` | `PhysicalObject` → `FunctionalObject` | The functional object, the tag, the physical object is installed to fulfil |
| `RESIDES_IN` | `PhysicalObject` → `Location` | The location the physical object is in |
| `HAS_PART` | `PhysicalObject` → `PhysicalObject` | A part of the physical object: an assembled part such as an impeller, or a feature such as a nozzle |
| `CONNECTED_TO` | `PhysicalObject` → `PhysicalObject` | A physical object this one is connected to, e.g. the line a pump discharges into |
| `CONTAINS` | `PhysicalObject` → `PhysicalObject` | A physical object inside this one, e.g. the stream in a line |
| `HAS_QUANTITY` | `PhysicalObject` → `Quantity` | A physical quantity of the physical object, e.g. its rated flow |
| `RECORDS` | `Document` → `Quantity` | A quantity the document records, e.g. a rated value on a datasheet |
| `INVOLVES` | `Activity` → `PhysicalObject` | A physical object that takes part in the activity, e.g. the pump being installed |
| `CONSUMES` | `Activity` → `PhysicalObject` | A physical object the activity uses up or removes, e.g. a worn seal |
| `PERFORMED_BY` | `Activity` → `Party` | An organisation or person that performs the activity |
| `TAKES_PLACE_AT` | `Activity` → `Location` | The location where the activity happens |
| `HAS_PART` | `Activity` → `Activity` | An activity that is part of this one, e.g. the test at the end of a repair |
| `BEFORE` | `Activity` → `Activity` | An activity that happens after this one |
| `REALIZES` | `Activity` → `FunctionalObject` | The functional object whose function the activity realises, e.g. a test run of a pump |
| `MEASURES` | `Activity` → `Quantity` | A quantity measured during the activity, e.g. the flow in a performance test |
