# CFIHOS 2.0

![CFIHOS 2.0 simplified ontology](model.svg)

`Industrial`

Follow a facility from the tag on a drawing to the equipment installed for it, the manufacturer's model it is an item
of, the order that bought it and the data sheet that describes it — a plant handover read as one graph instead of a
stack of CSV files.

## Overview

### Engineering data handover for process plants

Building an oil, gas or process facility takes an owner/operator, engineering contractors and hundreds of suppliers.
At the end, the contractor hands the engineering data and documents over: what each tag is, which equipment fulfils
it, what was bought and from whom, and the documents that describe it all. CFIHOS, the Capital Facilities Information
Handover Specification published by IOGP JIP36, standardises that handover as a data dictionary, exchanged as one CSV
file per entity, joined by codes for plants, units, tags and companies.

The hard questions cross the files. Which pump was installed for tag `P-2001A`, of whose model, bought on which
order item, and described by which revision of which data sheet? What does the reference data library mean by
centrifugal pump, and which properties should describe one? In the simplified model the dictionary's foreign keys are
relationships, so each of these is a walk: tag to equipment to model to maker to order.

Owner/operators, EPC contractors and suppliers work with the handover during the project and long after it, feeding
maintenance and asset systems from it. The sample data here is the handover of the two condensate export pumps of the
fictional Kestrel Gas Processing Plant: their motors, the equipment that fulfils them, the purchase order and the
as-built data sheet.

### What it helps with

The model helps with the questions a handover is asked once the plant is running.

| Problem | How the reference ontology helps |
|---|---|
| The handover arrives as dozens of CSV files joined by codes | The dictionary's foreign keys are relationships: a tag `LOCATED_IN` its units, `CLASSIFIED_AS` its class, `FULFILLED_BY` its equipment |
| Which physical pump was installed for tag `P-2001A`, and of whose model? | `FULFILLED_BY`, `OF_MODEL` and `MADE_BY` walk from the tag to the `Equipment`, its `ModelPart` and its maker, with the serial number and warranty dates on the equipment |
| What was bought for this, on which order item? | `DELIVERED_UNDER` carries the item number from the equipment to its `PurchaseOrder`, and `ORDERS` holds each item's quantity, unit and delivery date |
| Which documents describe this tag, and are they as-built? | `HAS_REVISION` reaches a `Document`'s revisions, whose `REFERS_TO` links them to the tags, equipment, model parts and orders they describe, with the revision's `status` and `fileName` |
| What does the plant mean by "centrifugal pump", and which properties describe one? | A `Class` from the reference data library carries a definition, and `HAS_PROPERTY` the properties that tags, equipment and model parts of the class are described by |
| Which values were designed, and which were measured as built? | `HAS_VALUE` from a `Tag` holds the value as designed; from an `Equipment` the value as built; each carries its own `unit` |
| Which tags matter most if they fail? | The tag's `productionCritical` and `safetyCritical` flags mark the loss of production and the safety critical elements |

Each node keeps only the columns end users read first, so the rest of a handover's detail is elsewhere. Countries,
currencies, document statuses and units of measure are plain strings, not controlled nodes, and picklists are left
out, so a property value is only as controlled as the data loaded into it. Process design data, the spare parts
interchangeability record and order item events are left out; the full ontology in the folder above has them. The
plant codes and company names in the sample are illustrative.

## Ontology

Eleven nodes in four areas around the tag. The plant area holds the breakdown: a `Plant` is divided into
`PlantUnit`s — process units, areas, or commissioning, maintenance and construction units — and its `Tag`s sit in
those units. The tag is a functional position of the design, e.g. the pump `P-2001A`: it may be part of a parent tag,
connected to other tags, and is fulfilled by physical `Equipment`, a serialised instance of a manufacturer's
`ModelPart`.

The purchasing area holds the commercial trail: `Company`s that design, make, sell and buy, and the `PurchaseOrder`s
between them. The reference data area holds the CFIHOS reference data library: `Class`es, which may be tag classes,
equipment classes or both, in a `SPECIALISES` hierarchy, and the `Property`s they are described by. The document area
holds the `Document`s handed over, each through its `DocumentRevision`s.

Two design choices shape the model. The dictionary's association entities — `TAG PROPERTY`, `PURCHASE ORDER ITEM`,
the document reference entities, a tag physical connection — become relationships that carry their columns as
properties, so `(Equipment)-[:DELIVERED_UNDER {itemNumber}]->(PurchaseOrder)` is one hop instead of a join through an
order item row. And subtypes become kinds: the five plant breakdowns are one `PlantUnit` with a `kind`, the model part
subtypes the `kind` of a `ModelPart`, and a tag class and an equipment class are one `Class` with two flags, as the
reference data library uses one name for both.

### Entities

| Entity | What it represents |
|---|---|
| `Plant` | An assembly of equipment performing a physical or chemical process, including production, transportation and storage |
| `PlantUnit` | A part of a plant's breakdown: a process unit dividing it by function, an area dividing it by geography, or a unit for its commissioning, maintenance or construction |
| `Tag` | An object designed for performing functional requirements and serving as a specification for equipment, e.g. the pump `P-2001A` |
| `Equipment` | A physical device designed to perform a function: the item installed to fulfil a tag |
| `ModelPart` | A type of equipment a manufacturer makes, from its catalogue: a complete equipment item, a spare part, a kit, a special tool or a consumable |
| `Company` | A legal entity engaged in business: owner, contractor, manufacturer or supplier |
| `PurchaseOrder` | A commercial document requesting a third party to supply goods or services in return for payment |
| `Class` | A class of the CFIHOS reference data library, e.g. centrifugal pump: a tag class for the function a tag delivers, an equipment class for the physical make-up of equipment and model parts, or both |
| `Property` | A type of feature used to distinguish and describe tags, equipment, models or their class, e.g. normal operating pressure |
| `Document` | A document handed over with the facility, e.g. a vendor data sheet, across its revisions |
| `DocumentRevision` | One revision of a document: its code, date, status, author, approver and file |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Plant` | `plantCode` | String | A code that uniquely identifies the plant, e.g. `6000` |
| `Plant` | `name` | String | The full name of the plant, e.g. Onshore Processing Facility (OPF) |
| `Plant` | `site` | String | The name of the site the plant is on |
| `PlantUnit` | `plantCode` | String | The plant the unit is part of; part of the unit's key |
| `PlantUnit` | `kind` | String | Which breakdown of the plant the unit belongs to: `ProcessUnit`, `Area`, `CommissioningUnit`, `MaintenanceUnit` or `ConstructionAssembly` |
| `PlantUnit` | `code` | String | The code of the unit within its plant, e.g. `20` or `A20` |
| `PlantUnit` | `name` | String | The name of the unit |
| `Tag` | `plantCode` | String | The plant where the tag is located; part of the tag's key |
| `Tag` | `tagName` | String | The full name of the tag, e.g. `036FV001`, unique within a plant |
| `Tag` | `description` | String | A functional description of the tag, e.g. Hot Oil Circulation Pump; required |
| `Tag` | `status` | String | The engineering status of the tag, e.g. `AFC` or `ASB`, as built |
| `Tag` | `productionCritical` | Boolean | Whether losing the tag's function has an immediate cost impact, e.g. a loss of production |
| `Tag` | `safetyCritical` | Boolean | Whether the tag is a safety critical element, whose failure could lead to or fail to mitigate a major accident |
| `Equipment` | `equipmentCode` | String | A code that uniquely identifies the equipment, sometimes generated by the maintenance management system |
| `Equipment` | `serialNumber` | String | The manufacturer's serial number; may be absent during the project, before the equipment is received |
| `Equipment` | `installationDate` | Date | The date the equipment was actually installed |
| `Equipment` | `warrantyEndDate` | Date | The date the warranty on the equipment ends, usually supplied by the manufacturer |
| `Equipment` | `price` | Float | The price of the equipment for accounting, excluding freight, shipping and insurance |
| `Equipment` | `currency` | String | The ISO 4217 code of the price, e.g. `EUR` |
| `ModelPart` | `manufacturerName` | String | The company that manufactures the model part; part of the model part's key |
| `ModelPart` | `name` | String | A name that identifies the model part of its manufacturer, e.g. `A4 V726 PN 40` |
| `ModelPart` | `description` | String | The main function of the model part, e.g. Control valve (Fieldbus) |
| `ModelPart` | `kind` | String | The type of model part: `EQUIPMENT`, `SPARE PART`, `KIT`, `SPECIAL TOOL` or `CONSUMABLE`; required |
| `Company` | `name` | String | A name that uniquely identifies the company, e.g. `Flowserve` |
| `Company` | `country` | String | The ISO 3166 code of the company's country, e.g. `NO` |
| `Company` | `isManufacturer` | Boolean | Whether the company is a manufacturer |
| `Company` | `isSupplier` | Boolean | Whether the company is a supplier |
| `Company` | `email` | String | The official email address of the company |
| `PurchaseOrder` | `issuerName` | String | The company issuing the order; part of the order's key |
| `PurchaseOrder` | `number` | String | The order's number, unique within its issuer, e.g. `00058` |
| `PurchaseOrder` | `date` | Date | The date the order is issued |
| `PurchaseOrder` | `description` | String | What is being purchased, e.g. Spare parts and materials for Fire Water Pump overhaul |
| `PurchaseOrder` | `project` | String | The code of the project the order is placed for |
| `Class` | `name` | String | The full name of the tag or equipment class, e.g. control panel |
| `Class` | `definition` | String | A definition of what the class is |
| `Class` | `isTagClass` | Boolean | Whether the class is a tag class, describing the function a tag delivers |
| `Class` | `isEquipmentClass` | Boolean | Whether the class is an equipment class, describing the physical make-up of equipment and model parts |
| `Class` | `cfihosCode` | String | The class's unique identifier in the CFIHOS reference data library, e.g. `CFIHOS-30000562` |
| `Property` | `name` | String | A name that uniquely identifies the property, e.g. normal operating pressure |
| `Property` | `definition` | String | A definition of what the property represents |
| `Property` | `dataType` | String | The type of values the property can take, e.g. `Text` or `NUM` |
| `Property` | `dimension` | String | The dimension a quantitative property is measured in, e.g. `L3T-1` |
| `Property` | `cfihosCode` | String | The property's unique identifier in CFIHOS |
| `Document` | `documentNumber` | String | The document's identifier in the owner/operator's numbering scheme, e.g. `KC01-71-990-KW-T-YP-0002-000` |
| `Document` | `title` | String | A short description of the document's content |
| `Document` | `documentType` | String | The type of document, e.g. Data sheet |
| `Document` | `discipline` | String | The engineering discipline of the document, e.g. Mechanical |
| `DocumentRevision` | `documentNumber` | String | The document this is a revision of; part of the revision's key |
| `DocumentRevision` | `revisionCode` | String | The revision's code, e.g. `001`, marking content frozen at a point in its lifecycle |
| `DocumentRevision` | `date` | Date | The date the document was revised; required |
| `DocumentRevision` | `status` | String | The status of the revision, e.g. `ASB`, as built |
| `DocumentRevision` | `author` | String | The person who created the revision, an individual name, e.g. John Stephen |
| `DocumentRevision` | `approver` | String | The person who approved the revision |
| `DocumentRevision` | `fileName` | String | The electronic file of the revision, including its extension and full path |
| `DocumentRevision` | `transmittalNumber` | String | The transmittal that delivered the revision |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `PART_OF` | `PlantUnit` → `Plant` | The plant the unit divides. Exactly one per unit |
| `LOCATED_IN` | `Tag` → `PlantUnit` | A unit of the plant the tag belongs to: its process unit, its area, and the units that commission, maintain and construct it |
| `PART_OF` | `Tag` → `Tag` | The parent tag, e.g. the pump of a pump's motor. At most one per tag |
| `CONNECTED_TO` | `Tag` → `Tag` | A physical connection from one tag to another, e.g. a motor driving a pump |
| `CLASSIFIED_AS` | `Tag` → `Class` | The tag class that defines the function the tag delivers. Exactly one per tag |
| `DESIGNED_BY` | `Tag` → `Company` | The company that designed the tag |
| `FULFILLED_BY` | `Tag` → `Equipment` | The equipment installed to fulfil the tag's function. Each equipment item fulfils at most one tag |
| `CLASSIFIED_AS` | `Equipment` → `Class` | The equipment class of the equipment. Exactly one per equipment item |
| `OF_MODEL` | `Equipment` → `ModelPart` | The manufacturer's model the equipment is an item of. At most one per equipment item |
| `SOLD_BY` | `Equipment` → `Company` | The vendor that sold the equipment. At most one per equipment item |
| `DELIVERED_UNDER` | `Equipment` → `PurchaseOrder` | The purchase order, and its item, under which the equipment was received. At most one per equipment item |
| `CLASSIFIED_AS` | `ModelPart` → `Class` | The equipment class of the model part. Exactly one per model part |
| `MADE_BY` | `ModelPart` → `Company` | The manufacturer of the model part. Exactly one per model part |
| `SPECIALISES` | `Class` → `Class` | The parent class in the reference data hierarchy. At most one per class |
| `HAS_PROPERTY` | `Class` → `Property` | A property that tags, equipment or model parts of the class are described by |
| `HAS_VALUE` | `Tag` → `Property` | The value of a property for the tag, as designed |
| `HAS_VALUE` | `Equipment` → `Property` | The value of a property for the equipment item, as built |
| `HAS_VALUE` | `ModelPart` → `Property` | The value of a property for the model, as the manufacturer gives it |
| `ISSUED_BY` | `PurchaseOrder` → `Company` | The company that issued the order. Exactly one per order |
| `ISSUED_TO` | `PurchaseOrder` → `Company` | The company the order was placed with. Exactly one per order |
| `ORDERS` | `PurchaseOrder` → `ModelPart` | An item of the order, for a model part |
| `HAS_REVISION` | `Document` → `DocumentRevision` | A revision of the document. Each revision belongs to exactly one document |
| `ORIGINATED_BY` | `DocumentRevision` → `Company` | The company that produced the revision. Exactly one per revision |
| `REFERS_TO` | `DocumentRevision` → `Plant` | The plant the revision belongs to. Exactly one per revision |
| `REFERS_TO` | `DocumentRevision` → `Tag` | A tag the revision describes |
| `REFERS_TO` | `DocumentRevision` → `Equipment` | An equipment item the revision describes |
| `REFERS_TO` | `DocumentRevision` → `ModelPart` | A model part the revision describes |
| `REFERS_TO` | `DocumentRevision` → `PurchaseOrder` | A purchase order the revision relates to |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `DELIVERED_UNDER` | `itemNumber` | Integer | The number of the order item the equipment was received on |
| `HAS_PROPERTY` | `siUnit` | String | The SI unit the property is given in, e.g. cubic metre per hour |
| `HAS_VALUE` | `value` | String | The value of the property, e.g. `220`; required on every `HAS_VALUE` |
| `HAS_VALUE` | `unit` | String | The unit of measure of the value, e.g. second |
| `ORDERS` | `itemNumber` | Integer | A code that identifies the item within the order, e.g. `0012`; required |
| `ORDERS` | `description` | String | What is being purchased through this item, e.g. pipeline elbows |
| `ORDERS` | `quantity` | Float | The quantity purchased in this order item, e.g. `100` |
| `ORDERS` | `unit` | String | The unit of measure of the quantity, e.g. metre |
| `ORDERS` | `deliveryDate` | Date | The latest revised date for the delivery of the order item |
