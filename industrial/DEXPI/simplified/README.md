# DEXPI 2.0.1, simplified

A simplified view of the [DEXPI 2.0.1 ontology](..) as a property graph, for readers who want to see what a P&ID
holds before they meet DEXPI's hundreds of classes. A **drawing** shows tagged **equipment**, which is located in the
plant's **breakdown** and has **nozzles** that piping connects to. A **piping line** is divided into **segments**,
which hold **piping components** such as valves and flow elements. `FLOWS_TO` relationships trace the flow from
nozzle to component to nozzle. **Instrument functions**, grouped in **loops**, sense the piping, signal one another
and operate valves. The model has 9 nodes and 21 relationships; the full ontology has 494 nodes and 392
relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the condensate line and flow control loop of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the specification sources again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Drawing` | `id` | `drawingNumber`, `drawingName`, `sheetNumber`, `revisionNumber`, `projectName`, `creatorName`, `approverName`, `lastModified` | `PlantModel`, `PlantMetaData`, `MetaData` |
| `PlantBreakdown` | `id` | `kind`, `code`, `name` | `PlantStructureItem` and its subclasses `Enterprise`, `Site`, `IndustrialComplex`, `ProcessPlant`, `PlantSection`, `PlantArea`, `PlantSystem`, `PlantTrain` |
| `Equipment` | `id` | `kind`, `tagName`, `subTagName`, `description` | `TaggedPlantItem`, `ProcessEquipment` and its subclasses, and the components `MotorAsComponent` and `Impeller` |
| `Nozzle` | `id` | `subTagName`, `nominalPressure` | `Nozzle` |
| `PipingLine` | `id` | `lineNumber`, `fluidCode`, `pipingClass`, `nominalDiameter` | `PipingNetworkSystem` |
| `PipingSegment` | `id` | `segmentNumber`, `flowDirection`, `nominalDiameter`, `operatingTemperature` | `PipingNetworkSegment` |
| `PipingComponent` | `id` | `kind`, `number`, `name`, `fluidCode`, `toDrawing` | `PipingComponent` and its subclasses, `PipeOffPageConnector` and its reference |
| `InstrumentLoop` | `id` | `number` | `InstrumentationLoopFunction` |
| `InstrumentFunction` | `id` | `kind`, `number`, `functions`, `category`, `location`, `vendor`, `sensorType`, `deviceType`, `failAction` | `ProcessInstrumentationFunction`, `ProcessSignalGeneratingFunction`, `ActuatingFunction`, `Transmitter`, `ControlledActuator` |

| Relationship | Stands for |
|---|---|
| `(Drawing)-[:SHOWS]->(Equipment\|PipingLine\|InstrumentLoop\|InstrumentFunction)` | `PlantModel`'s `HAS_TAGGED_PLANT_ITEMS`, `HAS_PIPING_NETWORK_SYSTEMS`, `HAS_INSTRUMENTATION_LOOP_FUNCTIONS`, `HAS_PROCESS_INSTRUMENTATION_FUNCTIONS` |
| `(PlantBreakdown)-[:PART_OF]->(PlantBreakdown)` | `HAS_PARENT_STRUCTURE` between structure items |
| `(Equipment\|InstrumentFunction)-[:LOCATED_IN]->(PlantBreakdown)` | `HAS_PARENT_STRUCTURE`, `HAS_PLANT_AREA`, `HAS_PLANT_SYSTEM`, `HAS_PLANT_TRAIN` |
| `(Equipment)-[:HAS_PART]->(Equipment)` | `HAS_MOTORS`, `HAS_IMPELLERS` |
| `(Equipment)-[:HAS_NOZZLE]->(Nozzle)` | `HAS_NOZZLES` |
| `(PipingLine)-[:HAS_SEGMENT]->(PipingSegment)` | `HAS_SEGMENTS` |
| `(PipingSegment)-[:CONTAINS]->(PipingComponent)` | `HAS_ITEMS` |
| `(Nozzle\|PipingComponent)-[:FLOWS_TO {kind}]->(Nozzle\|PipingComponent)` | a `Pipe` or `DirectPipingConnection` with its `HAS_SOURCE_ITEM` and `HAS_TARGET_ITEM` |
| `(InstrumentFunction)-[:IN_LOOP]->(InstrumentLoop)` | `HAS_PROCESS_INSTRUMENTATION_FUNCTIONS` of a loop |
| `(InstrumentFunction)-[:HAS_PART]->(InstrumentFunction)` | `HAS_PROCESS_SIGNAL_GENERATING_FUNCTIONS`, `HAS_ACTUATING_FUNCTIONS` |
| `(InstrumentFunction)-[:SIGNALS {signalType, signalPointNumber}]->(InstrumentFunction)` | `SignalConveyingFunction` with its `HAS_SOURCE` and `HAS_TARGET` |
| `(InstrumentFunction)-[:LOCATED_ON]->(PipingSegment)` | `HAS_SENSING_LOCATION`, `HAS_ACTUATING_LOCATION` |
| `(InstrumentFunction)-[:MEASURES_WITH]->(PipingComponent)` | `MeasuringSystem` and `InlineMeasuringElementReference`, through to the inline measuring element |
| `(InstrumentFunction)-[:OPERATES]->(PipingComponent)` | `ActuatingSystem` and `OperatedValveReference`, through to the valve |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Classes are kinds.** DEXPI has a class for each kind of equipment, valve, fitting and instrument, e.g.
  `CentrifugalPump`, `GateValve` or `VolumeFlowMeasuringElement`, each with its own properties. Here they are the
  `kind` of an `Equipment`, a `PipingComponent` or an `InstrumentFunction`, and each node keeps only the properties
  most kinds share. Class-specific data, such as a pump's design flow rate or a motor's nominal power, is left out;
  the full model has it.
- **Piping topology is one relationship.** In the exchange format, a pipe is an object with a source item, a target
  item and the piping nodes at each end. Here, each pipe or direct connection is a `FLOWS_TO` relationship from one
  item to the next, so a path query follows the flow. The piping nodes, and a segment's own source and target, are
  left out.
- **Helper objects are relationships.** Measuring and actuating systems, operated valve references and inline
  measuring element references link a function to the valve or element it uses. Here they are `MEASURES_WITH` and
  `OPERATES`, and the transmitter and actuator devices are properties of the function. A signal conveying function
  is a `SIGNALS` relationship.
- **Components are equipment.** A pump's motor and impeller are `Equipment` with `HAS_PART`, identified by a sub-tag
  rather than a tag.
- **The drawing is the model.** The plant model and its metadata are one `Drawing`. Its plant breakdown names are on
  the `PlantBreakdown` nodes.
- **Left out.** The graphical part of DEXPI (shapes, positions, labels and connector lines), chambers, process
  connections and ports, the `Process` package of process steps and streams, signal off-page connectors, electrical
  instrumentation, and structured values: physical quantities stay strings with their unit, e.g. `40
  DegreeCelsius`, as in the full model.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: condensate line 20-113 of the
fictional Kestrel Gas Processing Plant, from the feed drum through the export pump and its valves to an off-page
connector, and the flow control loop around it. `cypher.py` checks the data against the model before writing
[`model.cypher`](model.cypher). E.g. the flow path from the export pump's discharge nozzle, and the instruments that
act on each item along it (flow through the equipment itself, from suction to discharge, is not modelled):

```cypher
MATCH path = (:Equipment {tagName: 'P-2001A'})-[:HAS_NOZZLE]->(:Nozzle {subTagName: 'D'})-[:FLOWS_TO*]->(end)
WHERE NOT (end)-[:FLOWS_TO]->()
UNWIND nodes(path)[1..] AS item
OPTIONAL MATCH (item)<-[:MEASURES_WITH|OPERATES]-(f:InstrumentFunction)
RETURN coalesce(item.name, item.subTagName) AS item, item.kind AS kind, collect(f.number) AS instruments
```
