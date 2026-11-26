# IOF Core, Supply Chain, Maintenance, Certification and Production Planning

![IOF simplified ontology](model.svg)

`Industrial`

Follow one product from the plan that ordered it through the processes that made, moved, certified and repaired it —
a story that only appears when organizations, people, items, shipments and documents are read as one network.

## Overview

### Manufacturing and its supply chains

A manufactured product has a long life before it reaches a customer, and a longer one in service. The Industrial
Ontologies Foundry (IOF), an effort under the Open Applications Group, builds shared ontologies for manufacturing:
the core notions every domain uses, and reference ontologies for supply chains, maintenance, certification and
production planning. The people who work with them plan production, ship goods, certify products and repair them:
manufacturers, suppliers, carriers, distributors, certifying bodies and their engineers and operators.

What is hard is that the story of one product is scattered. The plan that ordered a pump lives in one system, the
machines that made it and the people who ran them in another, the purchase order, shipment notice and bill of lading
in a third, the certificate in a fourth, and the repair record in a fifth. Each names the same pump its own way, and
none of them holds the whole.

The questions that matter are joins across all of it. Who certified this pump, and against what standard? Which
shipment carried it, from which dock to which? What failed, and which component did it fail in? Those answers only
appear when the plans, processes, items, shipments and documents are read as one connected record.

### What it helps with

The questions this model is built to answer, and what in it answers them:

| Problem | How the reference ontology helps |
|---|---|
| Trace a product's life through every process that touched it | `Process` nodes joined by `HAS_INPUT`, `HAS_OUTPUT`, `INVOLVES`, `PRECEDES` and `PART_OF`, each with `startTime` and `endTime` |
| Who made, bought, carried and certified an item | A `Document` `NAMES` each `Organization` with a `role`, is `GRANTED_BY` the certifying body, and is `ABOUT` the item |
| Which people and machines carried out a process | `PERFORMED_BY` to the `Person` and the `Organization`, and `USES` the `Equipment` |
| What a shipment carried, and where it went | `Shipment` `CONTAINS` its items; the transport `Process` `HANDLES` it, `STARTS_AT` and `ENDS_AT` its `Location`s |
| What a plan asked for, and what was made or done to it | `Specification` `PRESCRIBES` the `Process` and the `Item`; documents and people `SATISFIES` the requirement |
| Whether an item is in service, and what failed on it | `Item.state`; a `FailureEvent` `AFFECTS` the item and `ORIGINATES_IN` the component that failed |
| Who owns what, and where it stands | `Organization` `OWNS` `Facility` and `Equipment`; a `Facility` is `LOCATED_AT` a `Location`, which can be `PART_OF` a larger one; items are `COMPONENT_OF` the things they go into |

This is the manufacturing story with the formal dress removed. The Basic Formal Ontology that everything in IOF sits
on is left out, and with it the precision it buys: roles, functions and capabilities are lists of values, so a
facility that makes to order cannot be asked what else it could do, and an item's `state` is one value, so how it got
there is lost. The services and the business processes of buying and selling, logistic units, trade items, routes and
freight forwarding are in the full ontology and not here. A `NAMES` role on a purchase order says what the document
calls an organization, not what was agreed between them.

## Ontology

The model is organised around the process. A process is performed by people and organizations, uses equipment,
consumes items and produces items and documents, starts and ends at locations, and handles shipments. Specifications
prescribe the processes and the items before they happen; documents record them after; and a failure event closes the
story by taking an item out of service. Around the processes stand the organizations that own the facilities and
equipment, and the locations everything happens at.

The design choices come from what was simplified. Kinds and roles are values, not classes: what an organization,
facility, document or process is, is a `kind` or `roles` property with a fixed set of values, and an item can be
several things at once in `kinds`. Times and identifiers are values too: a process has `startTime` and `endTime`, an
organization an `identifier`, a location a `gln`. A failure event, the failed state it starts and the disposition that
caused it are one node, with the failure mode as a value and the item's current condition as its `state`. Names and
document numbers are added, because IOF identifies everything by IRI and names nothing.

Eleven nodes and 31 relationships stand for the full ontology's 289 nodes and 505 relationships. The sample data
follows one pump from order to repair: made to order by Ridgeline Pumps for Harbor Bottling, shipped by Coastline
Freight, certified by Keystone Conformity, and repaired after its bearing seizes.

### Entities

| Entity | What it represents |
|---|---|
| `Organization` | A company or other body, with the roles it plays in the supply chain, e.g. manufacturer, customer, carrier or certifying body |
| `Person` | A person, in the part they play at work: operator, maintenance technician or attesting agent |
| `Facility` | A building or plant built for a purpose, e.g. a factory or a warehouse |
| `Location` | A place goods are made, stored, shipped from or delivered to, e.g. a site or a dock |
| `Equipment` | A machine, tool or vehicle used to make or move things, e.g. a press or a truck |
| `Item` | A material thing made, supplied, used or maintained: a product, a component, a raw material, or a piece of equipment in service |
| `Shipment` | Goods sent together from a consignor to a consignee |
| `Specification` | A plan, order or requirement: what is to be done or made, e.g. a production plan, a production order, a shipment plan, a maintenance strategy or a standard to meet |
| `Document` | A business record: a purchase order, an advance shipment notice, a bill of lading, a packing list, a work order or a certificate |
| `Process` | Something done: making a product, an operation or step on the shop floor, preparing, transporting or receiving a shipment, a repair, an inspection or a certification |
| `FailureEvent` | The moment an item stops performing its required function, putting it into a failed state |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Organization` | `uri` | String | The organization's IRI |
| `Organization` | `name` | String | What the organization is called |
| `Organization` | `identifier` | String | An identifier of the organization, e.g. its LEI |
| `Organization` | `roles` | List of strings | The roles the organization plays: `Manufacturer`, `Supplier`, `Customer`, `Buyer`, `Consignor`, `Consignee`, `Carrier`, `Distributor`, `Retailer`, `Wholesaler`, `FreightForwarder` or `CertifyingBody` |
| `Person` | `uri` | String | The person's IRI |
| `Person` | `name` | String | The person's name |
| `Person` | `roles` | List of strings | The parts the person plays at work: `Operator`, `MaintenanceTechnician` or `AttestingAgent` |
| `Facility` | `uri` | String | The facility's IRI |
| `Facility` | `name` | String | What the facility is called |
| `Facility` | `kind` | String | The kind of facility: `Factory`, `StorageFacility`, `DistributionCenter` or `Other` |
| `Facility` | `capabilities` | List of strings | What the facility can do: `MakeToOrder`, `MakeToStock` or `Storage` |
| `Location` | `uri` | String | The location's IRI |
| `Location` | `name` | String | What the location is called |
| `Location` | `kind` | String | The kind of place: `Site`, `ShipFrom` or `ShipTo` |
| `Location` | `gln` | String | The location's GS1 Global Location Number |
| `Equipment` | `uri` | String | The equipment's IRI |
| `Equipment` | `name` | String | What the equipment is |
| `Equipment` | `kind` | String | The kind of equipment: `ProductionMachine`, `Machine`, `ProductionTool`, `Tool` or `TransportEquipment` |
| `Item` | `uri` | String | The item's IRI |
| `Item` | `name` | String | What the item is |
| `Item` | `kinds` | List of strings | What the item is, several at once where that holds, e.g. a pump that is both a `MaterialProduct` and a `PieceOfEquipment`: `MaterialProduct`, `MaterialComponent`, `RawMaterial`, `Consumable`, `Assembly`, `PieceOfEquipment` or `MaintainableMaterialItem` |
| `Item` | `state` | String | The item's current state in service, if it is in service: `Operating`, `Degraded` or `Failed` |
| `Shipment` | `uri` | String | The shipment's IRI |
| `Shipment` | `name` | String | What the shipment is |
| `Specification` | `uri` | String | The specification's IRI |
| `Specification` | `name` | String | What the specification is |
| `Specification` | `kind` | String | The kind of specification: `ProductionPlan`, `ProcessPlan`, `ProductionOrder`, `ProductSpecification`, `ShipmentPlan`, `MaintenanceStrategy`, `Plan`, `Requirement` or `Qualification` |
| `Document` | `uri` | String | The document's IRI |
| `Document` | `number` | String | The number the document is known by, e.g. a purchase order number |
| `Document` | `kind` | String | The kind of document: `PurchaseOrder`, `AdvanceShipmentNotice`, `BillOfLading`, `PackingList`, `WorkOrder` or `Certificate` |
| `Process` | `uri` | String | The process's IRI |
| `Process` | `name` | String | What the process does |
| `Process` | `kind` | String | The kind of process: `Production`, `ManufacturingOperation`, `ProcessStep`, `Manufacturing`, `Assembly`, `ShipmentPreparation`, `Transport`, `Receiving`, `Storage`, `Maintenance`, `Attesting`, `Measurement` or `CertificateGranting` |
| `Process` | `startTime` | Zoned datetime | When the process started, e.g. when a transport departed |
| `Process` | `endTime` | Zoned datetime | When the process ended, e.g. when a transport arrived |
| `FailureEvent` | `uri` | String | The failure's IRI |
| `FailureEvent` | `name` | String | What happened |
| `FailureEvent` | `failureMode` | String | The code of the failure mode, e.g. a bearing failure |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `WORKS_FOR` | `Person` → `Organization` | The organization the person is a member of and acts for |
| `OWNS` | `Organization` → `Facility` | A facility the organization owns |
| `OWNS` | `Organization` → `Equipment` | Equipment the organization owns |
| `LOCATED_AT` | `Facility` → `Location` | The site the facility stands on |
| `PART_OF` | `Location` → `Location` | The larger location this one is part of, e.g. the site of a dock |
| `COMPONENT_OF` | `Item` → `Item` | The item this one is a component of, e.g. the bearing of a pump |
| `CONTAINS` | `Shipment` → `Item` | An item the shipment carries |
| `PART_OF` | `Specification` → `Specification` | The larger plan this one is part of, e.g. the production plan of a production order |
| `PRESCRIBES` | `Specification` → `Process` | A process the plan says how to carry out |
| `PRESCRIBES` | `Specification` → `Item` | An item made to the specification |
| `PART_OF` | `Process` → `Process` | The larger process this one is part of, e.g. the production of an assembly operation |
| `PRECEDES` | `Process` → `Process` | A process that follows this one, e.g. granting a certificate after attesting |
| `PERFORMED_BY` | `Process` → `Person` | A person who carries out the process |
| `PERFORMED_BY` | `Process` → `Organization` | An organization that carries out the process |
| `USES` | `Process` → `Equipment` | Equipment the process runs on, e.g. a press or a truck |
| `HAS_INPUT` | `Process` → `Item` | An item that goes into the process, e.g. a component assembled or a part fitted |
| `HAS_OUTPUT` | `Process` → `Item` | An item the process makes |
| `HAS_OUTPUT` | `Process` → `Document` | A document the process issues, e.g. an advance shipment notice or a certificate |
| `INVOLVES` | `Process` → `Item` | An item the process acts on without consuming or making it, e.g. a pump under test |
| `HANDLES` | `Process` → `Shipment` | The shipment the process prepares, moves or receives |
| `STARTS_AT` | `Process` → `Location` | Where the process starts, e.g. where a transport sets off |
| `ENDS_AT` | `Process` → `Location` | Where the process ends, e.g. where a transport delivers |
| `ABOUT` | `Document` → `Item` | The item the document is about, e.g. the pump ordered or certified |
| `ABOUT` | `Document` → `Shipment` | The shipment the document announces or describes |
| `ABOUT` | `Document` → `Process` | The process the document records, e.g. the repair a work order describes |
| `NAMES` | `Document` → `Organization` | An organization the document names in a role, e.g. the customer and supplier of an order |
| `GRANTED_BY` | `Document` → `Organization` | The certifying body that granted the certificate |
| `SATISFIES` | `Document` → `Specification` | The requirement, e.g. a standard, the certificate attests is met |
| `SATISFIES` | `Person` → `Specification` | A qualification the person holds |
| `AFFECTS` | `FailureEvent` → `Item` | The item that failed |
| `ORIGINATES_IN` | `FailureEvent` → `Item` | The item, often a component, the failure came from |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `NAMES` | `role` | String | The role the organization has in the document: `Customer`, `Supplier`, `Consignee`, `Consignor` or `Carrier` |
