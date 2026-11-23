# ISO 23726-3 (IDO), simplified

A simplified view of the [ISO 23726-3 (IDO) ontology](..) as a property graph, for readers who want to see how IDO
and ISO 15926 describe a plant before meeting the whole of the upper ontology. A **system** is made of **functional
objects**, the tags of a design such as pump `P-2001A`. **Physical objects**, e.g. the pump with serial number 48213,
implement them, reside in **locations**, have parts and are connected to each other. **Quantities** hold the values
and units of physical objects, as **documents** record them, and **activities**, performed by **parties**, involve
physical objects over a period of time. That is the whole model: eight nodes and seventeen relationships, where the
full ontology has 50 nodes and 68 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: condensate export pump P-2001A at a gas terminal, as in the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the IDO file again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Location` | `uri` | `name` | `Location`, `Site`, `SpatialLocation` |
| `System` | `uri` | `name`, `function` | `System`, and its `Function` |
| `FunctionalObject` | `uri` | `tag`, `function`, `role`, `classifiedAs` | `FunctionalObject` as `Specified`, its `Function` and `Role` |
| `PhysicalObject` | `uri` | `name`, `kind`, `classifiedAs`, `serialNumber`, `material`, `phase` | `PhysicalObject` as `Actual`, and its subclasses `PhysicalArtefact`, `Feature`, `Stream`, `Phase`; `MateriallyClassifiedObject` and `MaterialCompositionQuality`; `PhaseQuality` |
| `Quantity` | `uri` | `name`, `value`, `unit` | `PhysicalQuantity`, the `ScalarQuantityDatum` quantifying it and its `UnitOfMeasure` |
| `Document` | `uri` | `name` | `InformationObject` |
| `Activity` | `uri` | `name`, `classifiedAs`, `start`, `end` | `Activity`; its beginning and ending `Event`s, their `Instant`s and `TemporalDatum`s; `Interval`; `ActivityProfile` |
| `Party` | `uri` | `name`, `kind` | `Organization`, `Person` |

| Relationship | Stands for |
|---|---|
| `(Location)-[:HAS_SUB_LOCATION]->(Location)` | `HAS_SUB_LOCATION` |
| `(System)-[:HAS_FUNCTIONAL_PART]->(FunctionalObject)` | `HAS_FUNCTIONAL_PART` |
| `(PhysicalObject)-[:IMPLEMENTS]->(FunctionalObject)` | `Actual` `IMPLEMENTS` `Specified` |
| `(PhysicalObject)-[:RESIDES_IN]->(Location)` | `RESIDES_IN` |
| `(PhysicalObject)-[:HAS_PART]->(PhysicalObject)` | `HAS_ASSEMBLED_PART`, `HAS_ARRANGED_PART`, `HAS_FEATURE` |
| `(PhysicalObject)-[:CONNECTED_TO]->(PhysicalObject)` | `CONNECTED_TO`, `DIRECTLY_CONNECTED_TO` |
| `(PhysicalObject)-[:CONTAINS]->(PhysicalObject)` | `CONTAINS` |
| `(PhysicalObject)-[:HAS_QUANTITY]->(Quantity)` | `HAS_PHYSICAL_QUANTITY`, with `QUALITY_QUANTIFIED_AS` |
| `(Document)-[:RECORDS]->(Quantity)` | `HAS_CONTENT_PART` |
| `(Activity)-[:INVOLVES]->(PhysicalObject)` | `HAS_PARTICIPANT`, `HAS_PASSIVE_PARTICIPANT` |
| `(Activity)-[:CONSUMES]->(PhysicalObject)` | `CONSUMES` |
| `(Activity)-[:PERFORMED_BY]->(Party)` | `HAS_ACTIVE_PARTICIPANT` |
| `(Activity)-[:TAKES_PLACE_AT]->(Location)` | `SITE_OF`, the other way round |
| `(Activity)-[:HAS_PART]->(Activity)` | `HAS_ACTIVITY_PART` |
| `(Activity)-[:BEFORE]->(Activity)` | `BEFORE` |
| `(Activity)-[:REALIZES]->(FunctionalObject)` | `REALIZED_IN` from the functional object's `Function`, the other way round |
| `(Activity)-[:MEASURES]->(Quantity)` | `HAS_PARTICIPANT_QUALITY_QUANTIFIED_AS`, and the `ActivityProfile`'s `PROFILE_QUANTITY_DATUM` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **The upper ontology is left out.** IDO's roots, `Object`, `Temporal`, `Dependent`, `Actual` and `Specified`, and
  the classes between them and the plant, e.g. `InanimatePhysicalObject`, `Potential` and `Disposition`, aren't
  nodes. Each node has one label, and a physical object's IDO class is its `kind`.
- **Quantities are one node.** IDO separates a quality of an object, e.g. its rated flow, from the quality datum that
  quantifies it, with a value, and from the datum's unit of measure. Here, a `Quantity` holds its `value` and `unit`.
  A quantity that's both rated and measured, or measured more than once, is one node per value.
- **Functions and roles are properties.** A functional object's `Function` and `Role`, and a system's `Function`, are
  descriptive values rather than nodes. A function realised in an activity becomes `REALIZES` to the functional
  object. Capabilities, dispositions and interests are left out.
- **Times are properties.** An activity's beginning and ending events, the instants they happen at and the temporal
  data quantifying those instants are the activity's `start` and `end`. `BEFORE` between instants and events is left
  out; between activities it remains.
- **Materials and phases are properties.** A part's material, a materially classified object with a material
  composition quality in IDO, is its `material`, and a stream's phase, a `Phase` with a `PhaseQuality`, is its
  `phase`.
- **Reference data is a value.** IDO classifies objects with reference data library classes, e.g. *centrifugal pump*
  from [PCA RDS](https://rds.posccaesar.org/). Here, `classifiedAs` holds the class's name. The full model leaves
  reference data out entirely.
- **Some relations are left out.** Activity profiles, spatial and spatio-temporal extents, temporal parts, locations
  relative to other objects, the general `HAS_PARTICIPANT` from activity to any object, `CREATES`, and
  `CONCRETIZES` from a printed document to its content aren't in the simplified model. `name` and `tag` are added,
  to make the data readable.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: condensate export pump P-2001A
at the fictional Nordvik gas terminal, the physical pump that implements it, its parts and quantities, and its
installation, seal replacement and performance test. `cypher.py` checks it against the model before writing
[`model.cypher`](model.cypher). E.g. the rated and measured values of the pump installed as each tag:

```cypher
MATCH (tag:FunctionalObject)<-[:IMPLEMENTS]-(pump:PhysicalObject)-[:HAS_QUANTITY]->(q:Quantity)
RETURN tag.tag, tag.role, pump.serialNumber, q.name, q.value, q.unit
ORDER BY tag.tag, q.name
```
