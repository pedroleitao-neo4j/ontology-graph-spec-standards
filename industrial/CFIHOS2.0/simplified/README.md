# CFIHOS 2.0, simplified

A simplified view of the [CFIHOS 2.0 ontology](..) as a property graph, for readers who want to see what a CFIHOS
handover holds before they meet the whole data dictionary. A **plant** is broken down into **units**. Its **tags**
are the functional positions of the design, e.g. the pump `P-2001A`. Each tag sits in those units, is classed by a
**class** of the CFIHOS reference data and is fulfilled by an **equipment** item, a serialised instance of a
manufacturer's **model part**. A **purchase order** between two **companies** buys the model parts. **Documents**
and their **revisions** describe the tags, models and orders, and values of reference data **properties** describe
tags, equipment and models. The model has 11 nodes and 28 relationships; the full ontology has 139 nodes and 252
relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the condensate export pumps of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the data dictionary again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Plant` | `plantCode` | `name`, `site` | `Plant`, `Site` |
| `PlantUnit` | `plantCode`, `kind`, `code` | `name` | `ProcessUnit`, `Area`, `CommissioningUnit`, `MaintenanceUnit`, `ConstructionAssembly` |
| `Tag` | `plantCode`, `tagName` | `description`, `status`, `productionCritical`, `safetyCritical` | `Tag` |
| `Equipment` | `equipmentCode` | `serialNumber`, `installationDate`, `warrantyEndDate`, `price`, `currency` | `Equipment`, `IsoCurrency` |
| `ModelPart` | `manufacturerName`, `name` | `description`, `kind` | `ModelPart` and its subtypes `EquipmentModelPart`, `SparePart`, `Kit`, `SpecialTool`, `Consumable` |
| `Company` | `name` | `country`, `isManufacturer`, `isSupplier`, `email` | `Company`, `IsoCountry` |
| `PurchaseOrder` | `issuerName`, `number` | `date`, `description`, `project` | `PurchaseOrder`, `Project` |
| `Class` | `name` | `definition`, `isTagClass`, `isEquipmentClass`, `cfihosCode` | `TagOrEquipmentClass`, `TagClass`, `EquipmentClass` |
| `Property` | `name` | `definition`, `dataType`, `dimension`, `cfihosCode` | `Property`, `QuantitativeProperty`, `QualitativeProperty`, `UnitOfMeasureDimension` |
| `Document` | `documentNumber` | `title`, `documentType`, `discipline` | `DocumentMaster`, `VendorDocument`, `DisciplineDocumentType`, `DocumentType`, `Discipline` |
| `DocumentRevision` | `documentNumber`, `revisionCode` | `date`, `status`, `author`, `approver`, `fileName`, `transmittalNumber` | `DocumentRevision`, `DocumentStatus`, `Transmittal`, `AdditionalFile` |

| Relationship | Stands for |
|---|---|
| `(PlantUnit)-[:PART_OF]->(Plant)` | `IS_FUNCTIONALLY_DIVIDED_IN`, `IS_GEOGRAPHICALLY_DIVIDED_IN`, `IS_COMMISSIONED_BY`, `IS_MAINTAINED_BY`, `IS_CONSTRUCTED_BY` |
| `(Tag)-[:LOCATED_IN]->(PlantUnit)` | the tag's process unit, area, construction assembly, commissioning unit and maintenance system |
| `(Tag)-[:PART_OF]->(Tag)` | `IS_FUNCTIONALLY_DIVIDED_IN`, the parent tag |
| `(Tag)-[:CONNECTED_TO]->(Tag)` | `TagPhysicalConnection` |
| `(Tag\|Equipment\|ModelPart)-[:CLASSIFIED_AS]->(Class)` | `DEFINES_THE_FUNCTION_DELIVERED_BY`, `DEFINES_THE_PHYSICAL_COMPOSITION_OF` |
| `(Tag)-[:DESIGNED_BY]->(Company)` | `DESIGNS` |
| `(Tag)-[:FULFILLED_BY]->(Equipment)` | `IS_FULFILLED_BY` |
| `(Equipment)-[:OF_MODEL]->(ModelPart)` | `IS_THE_MODEL_OF` |
| `(Equipment)-[:SOLD_BY]->(Company)` | `SELLS` |
| `(Equipment)-[:DELIVERED_UNDER {itemNumber}]->(PurchaseOrder)` | `RESULTS_IN_THE_RECEIPT_OF`, from the order item |
| `(ModelPart)-[:MADE_BY]->(Company)` | `MAKES` |
| `(Class)-[:SPECIALISES]->(Class)` | `IS_SPECIALISED_IN` |
| `(Class)-[:HAS_PROPERTY {siUnit}]->(Property)` | `TagOrEquipmentClassProperty` |
| `(Tag\|Equipment\|ModelPart)-[:HAS_VALUE {value, unit}]->(Property)` | `TagProperty`, `EquipmentProperty`, `ModelPartProperty` |
| `(PurchaseOrder)-[:ISSUED_BY]->(Company)`, `(PurchaseOrder)-[:ISSUED_TO]->(Company)` | `ISSUES`, `RECEIVES` |
| `(PurchaseOrder)-[:ORDERS {itemNumber, description, quantity, unit, deliveryDate}]->(ModelPart)` | `PurchaseOrderItem` |
| `(Document)-[:HAS_REVISION]->(DocumentRevision)` | `IS_SUBJECT_TO` |
| `(DocumentRevision)-[:ORIGINATED_BY]->(Company)` | `GENERATES` |
| `(DocumentRevision)-[:REFERS_TO]->(Plant\|Tag\|Equipment\|ModelPart\|PurchaseOrder)` | `Plant` `HAS`, and the `DocumentRevision…Reference` entities |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Foreign keys are relationships.** The data dictionary is relational: a tag names its process unit, area and
  class in columns such as `processUnitCode` and `tagClassName`, and the full ontology keeps both the columns and a
  relationship. Here only the relationship remains, so a tag has `LOCATED_IN` and `CLASSIFIED_AS` and no code
  columns. The keys that identify a node, e.g. a tag's `plantCode` and `tagName`, stay.
- **Association entities are relationships with properties.** `TAG PROPERTY`, `EQUIPMENT PROPERTY` and `MODEL PART
  PROPERTY` become `HAS_VALUE` with the value and unit; `PURCHASE ORDER ITEM` becomes `ORDERS` with the item
  number, quantity and dates; the document reference entities become `REFERS_TO`; and a tag physical connection
  becomes `CONNECTED_TO`.
- **Subtypes are kinds.** The five plant breakdowns are one `PlantUnit` with a `kind`. The model part subtypes are
  the `kind` of a `ModelPart`. A tag class and an equipment class are one `Class` with two flags, as the reference
  data library uses one name for both.
- **Lookup tables are values.** Countries, currencies, document statuses, disciplines, document types, projects and
  transmittals are values on the nodes that use them, e.g. `Company.country` or `DocumentRevision.status`, not nodes.
  Units of measure are the names of the units on `HAS_VALUE` and `ORDERS`.
- **Left out.** The rest of the reference data library: application conditions, source standards and their document
  requirements, property groups, picklists, component roles and units of measure as nodes. Also left out: process
  design data (process activities, streams and cases); tag aliases and selectable model parts; kit components; the
  spare parts interchangeability record; purchase order item events and the tags an order item covers; and the
  hierarchies inside commissioning units and construction assemblies. Each node also keeps only the columns end
  users read first.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: the two condensate export pumps
of the fictional Kestrel Gas Processing Plant and their motors, the equipment that fulfils them, the purchase order
and the as-built data sheet. The spare parts interchangeability record has no place here and is left out.
`cypher.py` checks the data against the model before writing [`model.cypher`](model.cypher). E.g. every tag with the
equipment installed for it, its model and the order it came on:

```cypher
MATCH (tag:Tag)-[:FULFILLED_BY]->(eq:Equipment)-[:OF_MODEL]->(model:ModelPart)-[:MADE_BY]->(maker:Company)
OPTIONAL MATCH (eq)-[d:DELIVERED_UNDER]->(po:PurchaseOrder)
RETURN tag.tagName, eq.serialNumber, maker.name + ' ' + model.name AS model, po.number, d.itemNumber
ORDER BY tag.tagName
```
