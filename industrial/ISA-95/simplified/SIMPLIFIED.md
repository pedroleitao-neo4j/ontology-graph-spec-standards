# ISA-95 (B2MML V0700)

![ISA-95 simplified ontology](model.svg)

`Industrial`

Hold the whole exchange between business and plant — what the ERP asks for, what each step of it needs, and what the
MES reports actually ran — so plan and reality can be compared segment by segment, resource by resource, in one
graph.

## Overview

### Manufacturing operations between ERP and MES

A manufacturing company's business system, typically an ERP, decides what to make and when; its manufacturing
operations systems, typically an MES, run the plant and report back. ISA-95, known internationally as IEC 62264,
standardises what passes between them: the resources manufacturing uses, what it is asked to do, and what it did. In
practice the exchange is B2MML, MESA International's XML implementation of the standard, which is what this model is
generated from.

The exchange is layered, and that is what makes it hard. A schedule holds requests; a request holds segment
requirements, each naming a process segment and the equipment, people and material it needs, with quantities, units
and times; the answer holds responses and segment responses, each saying what actually ran, on which machine, with
which lot of material. Comparing plan with reality means matching requirement to response at every level — natural as
a walk through a graph, painful as a traverse of nested XML.

Plant engineers, production planners and data teams work with this exchange, feeding it to scheduling, traceability
and downtime analysis. The sample data here is one day at a battery cell plant: the ERP schedules a batch of anode
electrode as coating and drying segments, asking for 300 kg of slurry and an operator; the MES reports the machines,
the operator and the 296 kg drawn from lot `LOT-2026-11-07A`.

### What it helps with

The model helps with the questions that compare what was asked with what happened.

| Problem | How the reference ontology helps |
|---|---|
| The ERP's plan and the MES's report live in different systems | An `OperationsSchedule` and its `OperationsRequest`s sit opposite the `OperationsResponse`s that `RESPONDS_TO` them, each side carrying its own state and times |
| What was each segment asked to use, and what did it actually use? | The `SegmentRequirement`'s `REQUIRES` relationships against the `USED` relationships of the `SegmentResponse` that `FULFILS` it, each carrying use, quantity and unit |
| Did the batch run inside its window? | The requirement's `earliestStartTime` and `latestEndTime` against the response's `actualStartTime` and `actualEndTime` |
| Which machine and which operator ran the coating? | `USED` from the segment response to the `Equipment` and the `Person`, and `CONTAINS` and `IN_CLASS` place them in the plant and its classes |
| A request doesn't name a machine, just "any slot die coater" | `REQUIRES` points at a `ResourceClass` with a `resourceType`, whose members are found through `IN_CLASS` |
| Which steps make this product, and in what order? | An `OperationsDefinition` `INCLUDES` its `ProcessSegment`s, and `FOLLOWS`, with its `dependency`, says when one may start relative to another |
| Which lot did the slurry come from, and how much was in it? | `OF_MATERIAL` links a `MaterialLot` to its `Material`, with the lot's `quantity`, `unit` and `disposition` |

The model holds one value where B2MML allows several, e.g. a description in several languages, and turns descriptions
into `name`. Physical assets, hierarchy scopes, versions and effective dates, capability, operations events and the
whole work model of Part 4 are left out; the full ontology in the folder above has them. B2MML identifiers are unique
only among objects of a kind, so when several documents are loaded into one graph they need a prefix to stay unique.
The plant, people and lots in the sample are illustrative.

## Ontology

Thirteen nodes in three areas. The resource area holds the plant itself: an `Equipment` hierarchy from the
enterprise down to a single machine through `CONTAINS`, the `Person`s who work there, the `Material`s and the
`MaterialLot`s they come in, the `ResourceClass`es that group them and the `ResourceProperty` values that describe
them. The definition area says how things are made: a `ProcessSegment` is one step of production, `NEEDS` the
resources it uses and `FOLLOWS` the segments it depends on, and an `OperationsDefinition` strings the segments
together. The operations area is the exchange itself: an `OperationsSchedule` holds `OperationsRequest`s, each with
`SegmentRequirement`s that name their segment and `REQUIRES` their resources, answered by `OperationsResponse`s whose
`SegmentResponse`s say what ran, when, and with what.

The central design choice is that B2MML's specification, requirement and actual objects — the equipment requirement
inside a segment requirement, the material actual inside a segment response — become relationships that carry the
use, quantity and unit as properties and point straight at the resource, instead of intermediate objects to be
joined through. One `ResourceClass` and one `ResourceProperty` stand for the class and property types of every
resource kind, told apart by `resourceType`. An operations definition's operations segments are folded into the
definition, so `INCLUDES` reaches the process segments directly.

### Entities

| Entity | What it represents |
|---|---|
| `Equipment` | A piece of the role-based equipment hierarchy: an enterprise, site, area, production line, work cell or unit, down to a single machine |
| `Person` | A specifically identified individual who works in the plant |
| `Material` | A kind of material, e.g. a grade of slurry or a part number: what lots are lots of |
| `MaterialLot` | An amount of a material, identified and tracked as a whole, e.g. a batch of slurry |
| `ResourceClass` | A class of resources with the same capabilities or use, e.g. slot die coaters, coating line operators or electrode slurries; requirements can name a class rather than a particular resource |
| `ResourceProperty` | A named value describing a resource or a class of them, e.g. a coater's maximum web speed or a slurry's viscosity |
| `ProcessSegment` | A step of production, at the level of detail the business plans at, e.g. coating or drying, with the equipment and material it needs |
| `OperationsDefinition` | How a product is made, or a maintenance, quality or inventory job done: the process segments it runs through |
| `OperationsSchedule` | What the business system asks manufacturing to do over a period: a set of requests |
| `OperationsRequest` | A request to make something, or do a job, in a period: an order to manufacturing |
| `SegmentRequirement` | A process segment a request needs run, when, and with which resources |
| `OperationsResponse` | What manufacturing reports back for a request: whether it was done, and the segments it ran |
| `SegmentResponse` | A process segment as it actually ran: when, and with which resources |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Equipment` | `id` | String | The identifier of the equipment |
| `Equipment` | `name` | String | What the equipment is |
| `Equipment` | `level` | String | The equipment's level in the role-based hierarchy: `Enterprise`, `Site`, `Area`, `ProcessCell`, `Unit`, `ProductionLine`, `WorkCell`, `ProductionUnit`, `StorageZone`, `StorageUnit`, `WorkCenter`, `WorkUnit`, `EquipmentModule`, `ControlModule` or `Other`; required |
| `Person` | `id` | String | The identifier of the person |
| `Person` | `name` | String | The person's name |
| `Material` | `id` | String | The identifier of the material |
| `Material` | `name` | String | What the material is |
| `MaterialLot` | `id` | String | The identifier of the lot |
| `MaterialLot` | `status` | String | The status of the lot, e.g. `Available` |
| `MaterialLot` | `disposition` | String | The planning and logistics disposition of the lot: `Planned`, `In-Process`, `Restricted`, `UnRestricted`, `Closed` or `Other` |
| `MaterialLot` | `quantity` | Float | How much material the lot holds, in the unit given |
| `MaterialLot` | `unit` | String | The unit of the quantity, e.g. `kg` |
| `ResourceClass` | `id` | String | The identifier of the class |
| `ResourceClass` | `name` | String | What the class is |
| `ResourceClass` | `resourceType` | String | The kind of resource the class groups: `Equipment`, `Personnel`, `Material` or `PhysicalAsset`; required |
| `ResourceProperty` | `id` | String | The identifier of the property |
| `ResourceProperty` | `name` | String | What the value is of, e.g. `MaxWebSpeed`; required |
| `ResourceProperty` | `value` | String | The value |
| `ResourceProperty` | `dataType` | String | The type of the value, e.g. `Numeric`, `Measure`, `Code`, `DateTime`, or one of the XML Schema types |
| `ResourceProperty` | `unit` | String | The unit of the value, e.g. `m/min` |
| `ProcessSegment` | `id` | String | The identifier of the segment |
| `ProcessSegment` | `name` | String | What the step does |
| `ProcessSegment` | `operationsType` | String | The category of the activity: `Production`, `Maintenance`, `Quality`, `Inventory`, `Mixed` or `Other` |
| `OperationsDefinition` | `id` | String | The identifier of the definition |
| `OperationsDefinition` | `name` | String | What the definition makes or does |
| `OperationsDefinition` | `operationsType` | String | The category of the activity: `Production`, `Maintenance`, `Quality`, `Inventory`, `Mixed` or `Other` |
| `OperationsDefinition` | `duration` | Duration | How long a run takes |
| `OperationsSchedule` | `id` | String | The identifier of the schedule |
| `OperationsSchedule` | `name` | String | What the schedule covers |
| `OperationsSchedule` | `state` | String | The state of the schedule: `Forecast`, `Released`, `Waiting`, `Cancelled`, `Ready`, `Running`, `Completed`, `Aborted`, `Held`, `Suspended`, `Closed` or `Other` |
| `OperationsSchedule` | `publishedDate` | Zoned datetime | When the schedule was published |
| `OperationsSchedule` | `startTime` | Zoned datetime | The start time of the schedule |
| `OperationsSchedule` | `endTime` | Zoned datetime | The end time of the schedule |
| `OperationsRequest` | `id` | String | The identifier of the request |
| `OperationsRequest` | `name` | String | What is requested |
| `OperationsRequest` | `state` | String | The state of the request: `Forecast`, `Released`, `Waiting`, `Cancelled`, `Ready`, `Running`, `Completed`, `Aborted`, `Held`, `Suspended`, `Closed` or `Other` |
| `OperationsRequest` | `priority` | Float | The priority of the request |
| `OperationsRequest` | `startTime` | Zoned datetime | The start time of the request |
| `OperationsRequest` | `endTime` | Zoned datetime | The end time of the request |
| `SegmentRequirement` | `id` | String | The identifier of the requirement |
| `SegmentRequirement` | `state` | String | The state of the requirement: `Forecast`, `Released`, `Waiting`, `Cancelled`, `Ready`, `Running`, `Completed`, `Aborted`, `Held`, `Suspended`, `Closed` or `Other` |
| `SegmentRequirement` | `earliestStartTime` | Zoned datetime | The earliest time the segment may start |
| `SegmentRequirement` | `latestEndTime` | Zoned datetime | The latest time the segment may end |
| `SegmentRequirement` | `duration` | Duration | How long the segment is expected to take |
| `OperationsResponse` | `id` | String | The identifier of the response |
| `OperationsResponse` | `state` | String | The state of the response: `Waiting`, `Ready`, `Running`, `Completed`, `Aborted`, `Held`, `Suspended`, `Closed` or `Other` |
| `OperationsResponse` | `startTime` | Zoned datetime | The start time of the response |
| `OperationsResponse` | `endTime` | Zoned datetime | The end time of the response |
| `SegmentResponse` | `id` | String | The identifier of the response |
| `SegmentResponse` | `state` | String | The state of the segment as it ran: `Waiting`, `Ready`, `Running`, `Completed`, `Aborted`, `Held`, `Suspended`, `Closed` or `Other` |
| `SegmentResponse` | `actualStartTime` | Zoned datetime | When the segment actually started |
| `SegmentResponse` | `actualEndTime` | Zoned datetime | When the segment actually ended |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `CONTAINS` | `Equipment` → `Equipment` | The equipment one level down the hierarchy, e.g. the areas of a site or the units of a line. Each piece has at most one parent |
| `IN_CLASS` | `Equipment` → `ResourceClass` | An equipment class the equipment belongs to |
| `IN_CLASS` | `Person` → `ResourceClass` | A personnel class the person belongs to, e.g. a role or qualification |
| `IN_CLASS` | `Material` → `ResourceClass` | A material class the material belongs to |
| `HAS_PROPERTY` | `Equipment` → `ResourceProperty` | A property of the equipment |
| `HAS_PROPERTY` | `Material` → `ResourceProperty` | A property of the material |
| `HAS_PROPERTY` | `ResourceClass` → `ResourceProperty` | A property every member of the class has |
| `OF_MATERIAL` | `MaterialLot` → `Material` | The material the lot is a lot of. At most one per lot |
| `NEEDS` | `ProcessSegment` → `Equipment` | Equipment the segment runs on |
| `NEEDS` | `ProcessSegment` → `Material` | Material the segment consumes or produces |
| `FOLLOWS` | `ProcessSegment` → `ProcessSegment` | A segment this one depends on, e.g. drying can start only once coating has ended |
| `INCLUDES` | `OperationsDefinition` → `ProcessSegment` | A process segment the definition runs through |
| `HAS_REQUEST` | `OperationsSchedule` → `OperationsRequest` | A request the schedule is made of. A schedule has at least one; each request belongs to at most one schedule |
| `FOR_DEFINITION` | `OperationsRequest` → `OperationsDefinition` | How the request is to be carried out. At most one per request |
| `HAS_SEGMENT` | `OperationsRequest` → `SegmentRequirement` | A segment the request needs run. A request has at least one; each requirement belongs to at most one request |
| `FOR_SEGMENT` | `SegmentRequirement` → `ProcessSegment` | The process segment to run. Exactly one per requirement |
| `REQUIRES` | `SegmentRequirement` → `Equipment` | Equipment the segment is to run on |
| `REQUIRES` | `SegmentRequirement` → `Person` | A person the segment needs |
| `REQUIRES` | `SegmentRequirement` → `Material` | Material the segment needs |
| `REQUIRES` | `SegmentRequirement` → `ResourceClass` | Any resource of a class, where the request doesn't name a particular one |
| `RESPONDS_TO` | `OperationsResponse` → `OperationsRequest` | The request the response reports on |
| `HAS_SEGMENT` | `OperationsResponse` → `SegmentResponse` | A segment that ran. A response has at least one; each segment response belongs to at most one response |
| `FULFILS` | `SegmentResponse` → `SegmentRequirement` | The requirement the segment ran to meet |
| `USED` | `SegmentResponse` → `Equipment` | Equipment the segment actually ran on |
| `USED` | `SegmentResponse` → `Person` | A person who worked on the segment |
| `USED` | `SegmentResponse` → `MaterialLot` | A lot of material the segment actually consumed or produced |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `NEEDS` | `use` | String | What the resource is used for, e.g. `Primary` or `Consumed`; for material, one of `Consumable`, `Consumed`, `Produced`, `By-product Produced`, `Co-product Produced`, `Yield Produced`, `Material Consumed`, `Material Produced`, `Destructive Sample`, `Returned Sample`, `Retained Sample`, `Inventoried` or `Other` |
| `NEEDS` | `quantity` | Float | How much of the resource, in the unit given |
| `NEEDS` | `unit` | String | The unit of the quantity, e.g. `kg`, or `EA` for a count |
| `FOLLOWS` | `dependency` | String | How the two segments depend on each other: `NotFollow`, `PossibleParallel`, `NotInParallel`, `AtStart`, `AfterStart`, `AfterEnd`, `NoLaterAfterStart`, `NoEarlierAfterStart`, `NoLaterAfterEnd`, `NoEarlierAfterEnd` or `Other` |
| `REQUIRES` | `use` | String | What the resource is used for, e.g. `Primary` or `Consumed`; for material, one of `Consumable`, `Consumed`, `Produced`, `By-product Produced`, `Co-product Produced`, `Yield Produced`, `Material Consumed`, `Material Produced`, `Destructive Sample`, `Returned Sample`, `Retained Sample`, `Inventoried` or `Other` |
| `REQUIRES` | `quantity` | Float | How much of the resource, in the unit given |
| `REQUIRES` | `unit` | String | The unit of the quantity, e.g. `kg`, or `EA` for a count |
| `USED` | `use` | String | What the resource was used for, e.g. `Primary` or `Consumed`; for material, one of `Consumable`, `Consumed`, `Produced`, `By-product Produced`, `Co-product Produced`, `Yield Produced`, `Material Consumed`, `Material Produced`, `Destructive Sample`, `Returned Sample`, `Retained Sample`, `Inventoried` or `Other` |
| `USED` | `quantity` | Float | How much of the resource, in the unit given |
| `USED` | `unit` | String | The unit of the quantity, e.g. `kg`, or `EA` for a count |
