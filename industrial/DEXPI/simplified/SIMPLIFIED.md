# DEXPI 2.0.1

![DEXPI 2.0.1 simplified ontology](model.svg)

`Industrial`

Read a piping and instrumentation diagram as the network it describes — equipment, piping and instruments tied
together by flow, plant structure and signals — so a whole P&ID exchange becomes one graph that can be walked from
any nozzle to any valve, loop or plant area.

## Overview

### P&ID exchange in the process industry

A piping and instrumentation diagram, the P&ID, is the central document of process plant design. Process engineers,
piping designers, instrumentation engineers and the owner-operator's maintenance teams all read it, and each of their
tools wants the data in its own format. DEXPI, the Data Exchange in the Process Industry standard, defines a neutral
exchange format so a P&ID can pass from a plant design tool to a simulation tool or an asset register without being
redrawn. Its data model is large: several hundred classes, one for every kind of pump, valve, fitting and instrument.

The difficulty is that a P&ID is drawn as symbols on a sheet, but the plant it stands for is a network. Condensate
leaves a drum through a nozzle, runs through a line of valves and fittings, and arrives at the next vessel. A flow
element in that line feeds a controller, which signals an actuator, which closes a valve. Each of those chains crosses
the boundaries between equipment, piping and instrumentation, which on the drawing are separate symbol sets.

Those questions — what does the flow pass through, which instruments act on which valves, where does this equipment
sit — are questions about connections, and a graph answers them directly. This model holds a P&ID exchange as nodes
and relationships: the drawing, the plant breakdown it sits in, tagged equipment with its nozzles, piping lines with
their segments and components, and instrument functions grouped in loops, with flow and signal connections between
them. The sample data is one line of a fictional gas plant: condensate line 20-113 from feed drum PV-2010 through
export pump P-2001A to an off-page connector, with flow control loop L20.001 around it.

### What it helps with

| Problem | How the reference ontology helps |
|---|---|
| Trace the path a fluid takes through a line | `FLOWS_TO` relationships run from `Nozzle` to `PipingComponent` to `Nozzle`, in the direction of flow, so a path query follows the run of the pipe |
| Find every valve and fitting between two points | Each `PipingSegment` `CONTAINS` its `PipingComponent` items, and `kind` says which is a `GateValve`, `GlobeValve` or off-page connector |
| A line continues on another drawing | An off-page connector is a `PipingComponent` whose `toDrawing` names the sheet the piping continues on |
| Which instruments act on a line or a valve | `LOCATED_ON`, `MEASURES_WITH` and `OPERATES` connect an `InstrumentFunction` to the `PipingSegment` it senses and the `PipingComponent` it measures with or operates |
| Reconstruct a control loop | `IN_LOOP` groups an `InstrumentLoop`'s functions, `HAS_PART` attaches its sensing and actuating functions, and `SIGNALS` carries the signals between them, with `signalType` |
| Where a piece of equipment sits in the plant | `LOCATED_IN` places an `Equipment` in the `PlantBreakdown`, whose `PART_OF` chain runs from the enterprise down to plant sections, areas, systems and trains |
| Work with DEXPI's hundreds of classes | The class of each item is a `kind` property on `Equipment`, `PipingComponent` and `InstrumentFunction`, so one node stands for all centrifugal pumps, all gate valves |
| Which revision of a drawing is current | The `Drawing` node carries `drawingNumber`, `sheetNumber`, `revisionNumber` and `lastModified` |

This is a simplified view. Data specific to a class of equipment — a pump's design flow rate, a motor's nominal power
— is left out; the full ontology in the folder above has it. Flow through a piece of equipment itself, from suction
nozzle to discharge nozzle, is not modelled, only the piping between items. Identifiers are unique within one exchange
file, so loading several files into one graph needs a prefix or other scheme to keep them apart.

## Ontology

The model is organised around a `Drawing` — the P&ID as exchanged, plant model and drawing metadata in one node —
with three areas around it. The plant structure is the `PlantBreakdown`, a hierarchy of levels from the enterprise and
its sites down to the plant sections, areas, systems and trains that equipment and instrument functions are `LOCATED_IN`.
The equipment and piping area holds tagged `Equipment` with its `HAS_PART` components and `HAS_NOZZLE` connection
points, and `PipingLine`s divided into `PipingSegment`s that `CONTAIN` `PipingComponent`s such as valves, flow elements
and off-page connectors. The instrumentation area holds `InstrumentLoop`s and the `InstrumentFunction`s that make them
up: controllers, sensing functions and actuating functions.

Two design choices carry most of the simplification. First, DEXPI's hundreds of classes become `kind` values on a few
nodes, so a gate valve and a globe valve are both `PipingComponent`s distinguished by `kind`, and each node keeps only
the properties most kinds share. Second, the exchange format's helper objects become relationships: a pipe with its
source and target items is one `FLOWS_TO` relationship, a signal conveying function is one `SIGNALS` relationship, and
the measuring and actuating systems that link a function to the element or valve it uses are `MEASURES_WITH` and
`OPERATES`. A path query can then follow flow and signal chains without stepping through connector objects.

The scope is one drawing as one exchange file. Everything in the graphical part of DEXPI — shapes, positions, label
placement — is left out, as are chambers, process connections and ports, and the `Process` package of process steps
and streams. Physical quantities stay strings with their unit, e.g. `100 DegreeCelsius`, as in the full model.

### Entities

| Entity | What it represents |
|---|---|
| `Drawing` | A P&ID as exchanged between engineering tools: the plant model with its drawing metadata |
| `PlantBreakdown` | A level of the plant's breakdown, from the enterprise and its sites down to the areas, systems and trains equipment sits in |
| `Equipment` | A tagged item of process equipment, e.g. a pump or pressure vessel, or a component of one such as its motor or impeller |
| `Nozzle` | A short piece of pipe attached to a piece of equipment, where piping connects to it |
| `PipingLine` | A network of piping with one line number, fluid and piping class |
| `PipingSegment` | One segment of a piping line, with its own flow direction, nominal diameter and operating temperature |
| `PipingComponent` | An item in a piping segment: a valve, a flow element, a fitting, or an off-page connector to where the piping continues on another drawing |
| `InstrumentLoop` | An identified collection of instrument functions that interact for a known purpose, e.g. a flow control loop |
| `InstrumentFunction` | An instrumentation function — a controller, a sensing function or an actuating function — with the device that carries it out |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Drawing` | `id` | String | The identifier of the plant model, as in a DEXPI XML exchange file. Unique within that file |
| `Drawing` | `drawingNumber` | String | The drawing number, e.g. `123/A93` |
| `Drawing` | `drawingName` | String | The drawing name, e.g. `DEXPI example PID` |
| `Drawing` | `sheetNumber` | String | The sheet number of the drawing, e.g. `2a` |
| `Drawing` | `revisionNumber` | String | The revision number of the drawing, e.g. `R2.2` |
| `Drawing` | `projectName` | String | The name of the related project |
| `Drawing` | `creatorName` | String | The name of the creator of the drawing |
| `Drawing` | `approverName` | String | The name of the approver of the drawing |
| `Drawing` | `lastModified` | String | The last modification date of the drawing as a string; the format is not prescribed |
| `PlantBreakdown` | `id` | String | The identifier of the structure item, as in a DEXPI XML exchange file. Unique within that file |
| `PlantBreakdown` | `kind` | String | The level of the breakdown: `Enterprise`, `Site`, `IndustrialComplex`, `ProcessPlant`, `PlantSection`, `PlantArea`, `PlantSystem` or `PlantTrain` |
| `PlantBreakdown` | `code` | String | The identification code of the item, e.g. 20 for a plant section |
| `PlantBreakdown` | `name` | String | The name of the item |
| `Equipment` | `id` | String | The identifier of the tagged item, as in a DEXPI XML exchange file. Unique within that file |
| `Equipment` | `kind` | String | The DEXPI class of the item, e.g. `CentrifugalPump`, `PressureVessel` or `Impeller` |
| `Equipment` | `tagName` | String | The tag of the item, e.g. `P-2001A` |
| `Equipment` | `subTagName` | String | The sub-tag of a component within its equipment |
| `Equipment` | `description` | String | A short description of the equipment in natural language |
| `Nozzle` | `id` | String | The identifier of the nozzle, as in a DEXPI XML exchange file. Unique within that file |
| `Nozzle` | `subTagName` | String | The name of the nozzle on its equipment, e.g. `N1`, or `S` and `D` for suction and discharge |
| `Nozzle` | `nominalPressure` | String | The nominal pressure of the nozzle as a readable string, e.g. `PN 40` |
| `PipingLine` | `id` | String | The identifier of the piping network system, as in a DEXPI XML exchange file. Unique within that file |
| `PipingLine` | `lineNumber` | String | The line number, e.g. `47126` |
| `PipingLine` | `fluidCode` | String | The identification code of the fluid the line carries, e.g. `MNb`; DEXPI defines no valid values |
| `PipingLine` | `pipingClass` | String | The identification code of the piping class, e.g. `75HB13`; DEXPI defines no valid values |
| `PipingLine` | `nominalDiameter` | String | The nominal diameter as a readable string, e.g. `DN 25` |
| `PipingSegment` | `id` | String | The identifier of the segment, as in a DEXPI XML exchange file. Unique within that file |
| `PipingSegment` | `segmentNumber` | String | The segment number, e.g. `S3` |
| `PipingSegment` | `flowDirection` | String | Whether the segment enables dual flow: `dualFlowPipingNetworkSegment` or `singleFlowPipingNetworkSegment` |
| `PipingSegment` | `nominalDiameter` | String | The nominal diameter as a readable string, e.g. `DN 25` |
| `PipingSegment` | `operatingTemperature` | String | The operating temperature, e.g. `100 DegreeCelsius` |
| `PipingComponent` | `id` | String | The identifier of the item, as in a DEXPI XML exchange file. Unique within that file |
| `PipingComponent` | `kind` | String | The DEXPI class of the item, e.g. `GateValve`, `GlobeValve` or `FlowOutPipeOffPageConnector` |
| `PipingComponent` | `number` | String | An identifier of the item, e.g. `C2`; DEXPI does not prescribe its scope |
| `PipingComponent` | `name` | String | A string classifying the item, typically from a company or site standard, e.g. `73KH12` |
| `PipingComponent` | `fluidCode` | String | The identification code of the fluid related to the component, e.g. `MNb` |
| `PipingComponent` | `toDrawing` | String | For an off-page connector, the drawing the piping continues on |
| `InstrumentLoop` | `id` | String | The identifier of the loop, as in a DEXPI XML exchange file. Unique within that file |
| `InstrumentLoop` | `number` | String | The identification number of the loop, e.g. `4750.01` |
| `InstrumentFunction` | `id` | String | The identifier of the function, as in a DEXPI XML exchange file. Unique within that file |
| `InstrumentFunction` | `kind` | String | Whether the function controls, senses or actuates: `ProcessInstrumentationFunction`, `ProcessSignalGeneratingFunction` or `ActuatingFunction` |
| `InstrumentFunction` | `number` | String | The number of the function, e.g. `F20.001` |
| `InstrumentFunction` | `functions` | String | Additional functions of the function, beyond its category, e.g. `HS` |
| `InstrumentFunction` | `category` | String | The function category, typically one or two letters, e.g. `H` |
| `InstrumentFunction` | `location` | String | Where the function sits: `centralLocation`, `controlPanel` or `field` |
| `InstrumentFunction` | `vendor` | String | The vendor company name, e.g. `Emerson` |
| `InstrumentFunction` | `sensorType` | String | The sensor type of a signal generating function, e.g. `MDM` |
| `InstrumentFunction` | `deviceType` | String | The device that carries out the function, e.g. flow transmitter or pneumatic diaphragm actuator |
| `InstrumentFunction` | `failAction` | String | What a controlled actuator does on failure: `failClose`, `failOpen` or `failRetainPosition` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `SHOWS` | `Drawing` → `Equipment` | A tagged item on the drawing |
| `SHOWS` | `Drawing` → `PipingLine` | A piping line on the drawing |
| `SHOWS` | `Drawing` → `InstrumentLoop` | An instrumentation loop on the drawing |
| `SHOWS` | `Drawing` → `InstrumentFunction` | An instrument function on the drawing |
| `PART_OF` | `PlantBreakdown` → `PlantBreakdown` | The level above in the plant's breakdown, e.g. the process plant of a plant section. At most one per item |
| `LOCATED_IN` | `Equipment` → `PlantBreakdown` | Where the item sits in the plant's breakdown: its plant section, area, system and train |
| `LOCATED_IN` | `InstrumentFunction` → `PlantBreakdown` | Where the function sits in the plant's breakdown |
| `HAS_PART` | `Equipment` → `Equipment` | A component of the equipment, e.g. a pump's motor or impeller. A component belongs to one equipment |
| `HAS_NOZZLE` | `Equipment` → `Nozzle` | A nozzle of the equipment, where piping connects to it. Each nozzle is on one equipment |
| `HAS_SEGMENT` | `PipingLine` → `PipingSegment` | A segment of the piping line. Each segment is in one line |
| `CONTAINS` | `PipingSegment` → `PipingComponent` | A component in the segment. Each component is in one segment |
| `FLOWS_TO` | `Nozzle` → `PipingComponent` | A piping connection from one item to the next, in the direction of flow: a pipe or a direct connection |
| `FLOWS_TO` | `PipingComponent` → `PipingComponent` | A piping connection from one item to the next, in the direction of flow: a pipe or a direct connection |
| `FLOWS_TO` | `PipingComponent` → `Nozzle` | A piping connection from one item to the next, in the direction of flow: a pipe or a direct connection |
| `FLOWS_TO` | `Nozzle` → `Nozzle` | A piping connection from one item to the next, in the direction of flow: a pipe or a direct connection |
| `IN_LOOP` | `InstrumentFunction` → `InstrumentLoop` | The instrumentation loop the function belongs to |
| `HAS_PART` | `InstrumentFunction` → `InstrumentFunction` | A signal generating or actuating function of a process instrumentation function. Each belongs to one function |
| `SIGNALS` | `InstrumentFunction` → `InstrumentFunction` | A signal from one function to another, e.g. from a sensor to its controller |
| `LOCATED_ON` | `InstrumentFunction` → `PipingSegment` | The piping segment a function senses or acts on |
| `MEASURES_WITH` | `InstrumentFunction` → `PipingComponent` | The inline measuring element, e.g. an orifice plate, that a signal generating function measures with |
| `OPERATES` | `InstrumentFunction` → `PipingComponent` | The valve an actuating function operates |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `FLOWS_TO` | `kind` | String | On every `FLOWS_TO`: whether the connection is a pipe or a direct connection, `Pipe` or `DirectPipingConnection` |
| `SIGNALS` | `signalType` | String | How the signal is conveyed: `capillarySignalConveying`, `conductedRadiationSignalConveying`, `electricalSignalConveying`, `hydraulicSignalConveying` or `pneumaticSignalConveying` |
| `SIGNALS` | `signalPointNumber` | String | The signal point number of the signal conveying function, typically 1 to 6 |
