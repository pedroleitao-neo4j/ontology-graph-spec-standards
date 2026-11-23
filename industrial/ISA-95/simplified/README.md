# ISA-95 (B2MML V0700), simplified

A simplified view of the [ISA-95 ontology](..) as a property graph, for readers who want to see how ISA-95 works
before meeting all of B2MML. A plant's **resources** are its equipment hierarchy, its people, its materials and the
lots they come in, grouped into **classes** and described by **properties**. **Process segments** are the steps of
production that use them, and an **operations definition** strings them together. The business system, typically an
ERP, sends manufacturing an **operations schedule** of **requests**, each broken into **segment requirements** that
name the resources they need. The manufacturing system, typically an MES, answers with **operations responses**,
whose **segment responses** say what actually ran, when, and with what. That is thirteen nodes and 26 relationships,
where the full ontology has 157 nodes and 640 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the day of production at a battery cell plant of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the schemas again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Equipment` | `id` | `name`, `level` | `Equipment` |
| `Person` | `id` | `name` | `Person` |
| `Material` | `id` | `name` | `MaterialDefinition` |
| `MaterialLot` | `id` | `status`, `disposition`, `quantity`, `unit` | `MaterialLot`, `MaterialSubLot` |
| `ResourceClass` | `id` | `name`, `resourceType` | `EquipmentClass`, `PersonnelClass`, `MaterialClass`, `PhysicalAssetClass` |
| `ResourceProperty` | `id` | `name`, `value`, `dataType`, `unit` | `EquipmentProperty`, `EquipmentClassProperty`, `PersonProperty`, `PersonnelClassProperty`, `MaterialDefinitionProperty`, `MaterialClassProperty`, `MaterialLotProperty` |
| `ProcessSegment` | `id` | `name`, `operationsType` | `ProcessSegment` |
| `OperationsDefinition` | `id` | `name`, `operationsType`, `duration` | `OperationsDefinition`, `OperationsSegment` |
| `OperationsSchedule` | `id` | `name`, `state`, `publishedDate`, `startTime`, `endTime` | `OperationsSchedule` |
| `OperationsRequest` | `id` | `name`, `state`, `priority`, `startTime`, `endTime` | `OperationsRequest` |
| `SegmentRequirement` | `id` | `state`, `earliestStartTime`, `latestEndTime`, `duration` | `OpSegmentRequirement` |
| `OperationsResponse` | `id` | `state`, `startTime`, `endTime` | `OperationsResponse`, `OperationsPerformance` |
| `SegmentResponse` | `id` | `state`, `actualStartTime`, `actualEndTime` | `OpSegmentResponse` |

| Relationship | Stands for |
|---|---|
| `(Equipment)-[:CONTAINS]->(Equipment)` | `HAS_EQUIPMENT_CHILD` |
| `(Equipment\|Person\|Material)-[:IN_CLASS]->(ResourceClass)` | `HAS_EQUIPMENT_CLASS`, `HAS_PERSONNEL_CLASS`, `HAS_MATERIAL_CLASS` |
| `(Equipment\|Material\|ResourceClass)-[:HAS_PROPERTY]->(ResourceProperty)` | `HAS_EQUIPMENT_PROPERTY`, `HAS_MATERIAL_DEFINITION_PROPERTY`, `HAS_EQUIPMENT_CLASS_PROPERTY` |
| `(MaterialLot)-[:OF_MATERIAL]->(Material)` | `HAS_MATERIAL_DEFINITION` |
| `(ProcessSegment)-[:NEEDS {use, quantity, unit}]->(Equipment\|Material)` | an `EquipmentSegmentSpecification` or `MaterialSegmentSpecification` and what it names |
| `(ProcessSegment)-[:FOLLOWS {dependency}]->(ProcessSegment)` | a `SegmentDependency` |
| `(OperationsDefinition)-[:INCLUDES]->(ProcessSegment)` | `HAS_OPERATIONS_SEGMENT`, then the operations segment's `HAS_PROCESS_SEGMENT` |
| `(OperationsSchedule)-[:HAS_REQUEST]->(OperationsRequest)` | `HAS_OPERATIONS_REQUEST` |
| `(OperationsRequest)-[:FOR_DEFINITION]->(OperationsDefinition)` | `HAS_OPERATIONS_DEFINITION` |
| `(OperationsRequest)-[:HAS_SEGMENT]->(SegmentRequirement)` | `HAS_SEGMENT_REQUIREMENT` |
| `(SegmentRequirement)-[:FOR_SEGMENT]->(ProcessSegment)` | `HAS_PROCESS_SEGMENT` |
| `(SegmentRequirement)-[:REQUIRES {use, quantity, unit}]->(Equipment\|Person\|Material\|ResourceClass)` | an `OpEquipmentRequirement`, `OpPersonnelRequirement` or `OpMaterialRequirement` and what it names |
| `(OperationsResponse)-[:RESPONDS_TO]->(OperationsRequest)` | `HAS_OPERATIONS_REQUEST` |
| `(OperationsResponse)-[:HAS_SEGMENT]->(SegmentResponse)` | `HAS_SEGMENT_RESPONSE` |
| `(SegmentResponse)-[:FULFILS]->(SegmentRequirement)` | `HAS_SEGMENT_REQUIREMENT` |
| `(SegmentResponse)-[:USED {use, quantity, unit}]->(Equipment\|Person\|MaterialLot)` | an `OpEquipmentActual`, `OpPersonnelActual` or `OpMaterialActual` and what it names |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Requirements and actuals are relationships.** In B2MML, a segment requirement holds an equipment, material or
  personnel requirement object, which in turn names the resource and says how it is used and how much. Here the
  requirement points at the resource directly, and the use, quantity and unit sit on the relationship. The same goes
  for the specifications of a process segment and the actuals of a segment response.
- **One class node, one property node.** ISA-95 has a class and a property type for each kind of resource, and a
  property type for each class too. Here, `ResourceClass` says which kind of resource it groups in `resourceType`,
  and `ResourceProperty` holds any named value. Hierarchies of classes and of properties are left out.
- **Operations segments are folded into the operations definition.** A definition's operations segments, which
  group process segments for a product, become `INCLUDES` from the definition to the process segments. Operations
  performance, which groups the responses to a schedule, is folded into `OperationsResponse`.
- **Single values.** B2MML lets descriptions, quantities and values repeat, e.g. in several languages or units, so
  the full model holds them as lists. Here each holds one value, and quantities are numbers. Descriptions become
  `name`.
- **Left out.** Physical assets and operational locations; hierarchy scope, which places most objects in the
  equipment hierarchy; versions and effective dates; capability, the capacity of resources over time; operations
  events, tests and the records of manufacturing; and the whole of the work model of Part 4 (work masters, job
  orders, work schedules, alerts and calendars). The full ontology has them.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: one day of coating and drying
anode electrode at a fictional battery cell plant, scheduled by the ERP and reported by the MES. `cypher.py` checks it
against the model before writing [`model.cypher`](model.cypher). E.g. what each segment was asked for and what it
actually used:

```cypher
MATCH (sr:SegmentRequirement)-[:FOR_SEGMENT]->(ps:ProcessSegment)
MATCH (resp:SegmentResponse)-[:FULFILS]->(sr)
OPTIONAL MATCH (sr)-[req:REQUIRES]->(needed)
OPTIONAL MATCH (resp)-[used:USED]->(actual)
RETURN ps.name, resp.actualStartTime, resp.actualEndTime,
       collect(DISTINCT coalesce(needed.name, needed.id) + ': ' + req.quantity + ' ' + req.unit) AS requested,
       collect(DISTINCT coalesce(actual.name, actual.id) + ': ' + used.quantity + ' ' + used.unit) AS used
```
