# IOF Core, Supply Chain, Maintenance, Certification and Production Planning, simplified

A simplified view of the [IOF ontology](..) as a property graph, for readers who want to see what the Industrial
Ontologies Foundry describes before meeting BFO. **Organizations** and the **people** who work for them own
**facilities** and **equipment**. **Items** (products, components, equipment in service) are made, shipped,
certified, used and repaired in **processes**, which take place between **locations**. **Specifications** (plans,
orders, product specifications, maintenance strategies and standards) prescribe the processes and the items, and
**documents** record them: purchase orders, advance shipment notices, bills of lading, work orders and certificates.
**Shipments** carry items, and **failure events** take them out of service. That is eleven nodes and 31
relationships, where the full ontology has 289 nodes and 505 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the pump made to order, shipped, certified and repaired of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the ontologies again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Organization` | `uri` | `name`, `identifier`, `roles` | `Organization`, `BusinessOrganization` and the agents by role, e.g. `Manufacturer`, `Customer`, `Carrier`, `CertifyingBody`; their roles and `OrganizationIdentifier` |
| `Person` | `uri` | `name`, `roles` | `Person`, `Operator`, `QualifiedMaintenancePerson`, `AttestingAgent` |
| `Facility` | `uri` | `name`, `kind`, `capabilities` | `Facility`, `Factory`, `StorageFacility`, `DistributionCenter`; their production and storage capabilities |
| `Location` | `uri` | `name`, `kind`, `gln` | `GeospatialSite`, `ShipFromLocation`, `ShipToLocation`, `GlobalLocationNumber` |
| `Equipment` | `uri` | `name`, `kind` | `ProductionMachine`, `Machine`, `ProductionTool`, `Tool`, `PieceOfTransportEquipment` |
| `Item` | `uri` | `name`, `kinds`, `state` | `MaterialProduct`, `MaterialComponent`, `RawMaterial`, `Consumable`, `Assembly`, `PieceOfEquipment`, `MaintainableMaterialItem`; the operating, degraded and failed states |
| `Shipment` | `uri` | `name` | `Shipment`, `Lot` |
| `Specification` | `uri` | `name`, `kind` | `PlanSpecification`, `ProductionPlan`, `ProcessPlan`, `ProductionOrder`, `MaterialProductSpecification`, `ShipmentPlanSpecification`, `MaintenanceStrategy`, `RequirementSpecification`, `QualificationSpecification` |
| `Document` | `uri` | `number`, `kind` | `PurchaseOrder`, `AdvanceShipmentNotice`, `BillOfLading`, `PackingList`, `MaintenanceWorkOrderRecord`, `Certificate`; the `SupplyRelationship` a purchase order prescribes |
| `Process` | `uri` | `name`, `kind`, `startTime`, `endTime` | `PlannedProcess` and its kinds, e.g. `ProductProductionProcess`, `ManufacturingOperation`, `ProcessStep`, `TransportProcess`, `MaintenanceActivity`, `AttestingProcess`; departures, arrivals and the temporal regions that time them |
| `FailureEvent` | `uri` | `name`, `failureMode` | `FailureEvent`, `FailedState`, `DispositionToFail`, `FailureProcess`, `FailureModeCode` |

| Relationship | Stands for |
|---|---|
| `(Person)-[:WORKS_FOR]->(Organization)` | `HAS_MEMBER_PART_AT_SOME_TIME`, `ACTS_ON_BEHALF_OF_AT_SOME_TIME` |
| `(Organization)-[:OWNS]->(Facility\|Equipment)` | `OWNS` |
| `(Facility)-[:LOCATED_AT]->(Location)`, `(Location)-[:PART_OF]->(Location)` | `LOCATED_IN_AT_ALL_TIMES`, `HAS_CONTINUANT_PART_AT_SOME_TIME` |
| `(Item)-[:COMPONENT_OF]->(Item)`, `(Shipment)-[:CONTAINS]->(Item)` | `COMPONENT_PART_OF_AT_ALL_TIMES`, `HAS_CONTINUANT_PART_AT_SOME_TIME` |
| `(Specification)-[:PART_OF]->(Specification)` | `HAS_CONTINUANT_PART_AT_ALL_TIMES` |
| `(Specification)-[:PRESCRIBES]->(Process\|Item)` | `PRESCRIBES` |
| `(Process)-[:PART_OF]->(Process)`, `(Process)-[:PRECEDES]->(Process)` | `HAS_OCCURRENT_PART`, `PRECEDES` |
| `(Process)-[:PERFORMED_BY]->(Person\|Organization)`, `(Process)-[:USES]->(Equipment)`, `(Process)-[:INVOLVES]->(Item)` | `HAS_PARTICIPANT_AT_SOME_TIME`, by what takes part |
| `(Process)-[:HAS_INPUT]->(Item)`, `(Process)-[:HAS_OUTPUT]->(Item\|Document)` | `HAS_INPUT`, `HAS_OUTPUT`, `HAS_SPECIFIED_OUTPUT` |
| `(Process)-[:HANDLES]->(Shipment)` | a shipment preparation's output, and a transport's or receiving's participant |
| `(Process)-[:STARTS_AT]->(Location)`, `(Process)-[:ENDS_AT]->(Location)` | `STARTS_AT`, `ENDS_AT` |
| `(Document)-[:ABOUT]->(Item\|Shipment\|Process)` | `IS_ABOUT`, `DESCRIBES` |
| `(Document)-[:NAMES {role}]->(Organization)` | the supply relationship's buyer and supplier, an advance shipment notice's consignee |
| `(Document)-[:GRANTED_BY]->(Organization)` | `CERTIFICATE_GRANTED_BY` |
| `(Document\|Person)-[:SATISFIES]->(Specification)` | `SATISFIES_REQUIREMENT` |
| `(FailureEvent)-[:AFFECTS]->(Item)`, `(FailureEvent)-[:ORIGINATES_IN]->(Item)` | `INITIATES` a failed state of the item; the disposition to fail that `INHERES_IN` the component |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **No BFO.** The full ontology places every class under a BFO category: continuants and occurrents, independent
  and dependent continuants, realizable entities, temporal and spatial regions. The simplified one keeps the
  manufacturing notions only, and each node has one label.
- **Roles, functions and capabilities are properties.** In IOF, an organization is a supplier by bearing a
  supplier role, a factory makes to order by bearing a capability, and a pump pumps by bearing a function; each is
  a node of its own. Here they are values, e.g. `Organization.roles` and `Facility.capabilities`. Functions,
  including a pump's required function and its realisation in a functioning process, are left out.
- **Kinds are properties.** The many subclasses of process, specification, document, equipment and item become
  `kind`, or `kinds` for an item that is several things at once, such as a pump that is a product, a piece of
  equipment and a maintainable item.
- **Times and identifiers are values.** A process's time is a temporal region with a value expression, and an
  identifier is an information content entity that denotes its bearer. Here, a process has `startTime` and
  `endTime`, an organization an `identifier` and a location a `gln`. A transport's departure and arrival are its
  start and end.
- **The parts of a plan are left out.** Plan specifications in IOF have action and objective specifications as
  parts; here a specification is a single node, and only the specifications that are themselves plans, orders or
  requirements are kept.
- **Simpler failures and states.** The failure event, the failed state it starts and the disposition that caused it
  are one `FailureEvent`, with the failure mode code as a value; an item's current state is `Item.state`, so the
  history of its states is lost.
- **`name` and `number` are added.** IOF identifies everything by IRI and names nothing; the simplified model adds a
  name, or a document number, to make the data readable.
- **Left out.** Services and the business processes of buying and selling, supply chain systems and nodes, the
  finer logistics (logistic units, trade items, routes and freight forwarding), the material states of products in
  production, and the precedence of a process's parts at the BFO level. The full ontology has them.

## Sample data

[`sample.json`](sample.json) is the full model's story, in the simplified model: a pump made to order by Ridgeline
Pumps for Harbor Bottling, shipped by Coastline Freight, certified by Keystone Conformity, and repaired after its
bearing seizes. `cypher.py` checks it against the model before writing [`model.cypher`](model.cypher). E.g. the life
of the pump, in the processes that made, moved, tested and repaired it:

```cypher
MATCH (pump:Item {name: 'CP-200 centrifugal pump'})
MATCH (p:Process)-[r:HAS_INPUT|HAS_OUTPUT|INVOLVES]->(pump)
OPTIONAL MATCH (p)-[:PERFORMED_BY]->(who)
RETURN p.kind, p.name, type(r) AS how, collect(who.name) AS by
UNION
MATCH (pump:Item {name: 'CP-200 centrifugal pump'})<-[:CONTAINS]-(:Shipment)<-[r:HANDLES]-(p:Process)
OPTIONAL MATCH (p)-[:PERFORMED_BY]->(who)
RETURN p.kind, p.name, type(r) AS how, collect(who.name) AS by
```
