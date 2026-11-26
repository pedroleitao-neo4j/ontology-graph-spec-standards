# IEC CIM (CGMES 3.0)

![IEC CIM (CGMES 3.0) simplified ontology](model.svg)

`Industrial`

Follow the grid from region to substation to equipment to bus, with the power flow's results and the operational
limits where they belong — the bus-branch view of a transmission grid, which only makes sense as a connected network.

## Overview

### Grid models at a transmission system operator

A transmission system operator keeps a model of its grid: the substations, the lines between them, and every breaker,
transformer, generator, load and busbar in them. European operators exchange these models with each other, and with
planners and market parties, in CGMES, the Common Grid Model Exchange Standard (IEC 61970-600), a profile of the IEC
Common Information Model (CIM) for power systems.

The people who work with such a model are the operators' own engineers, planners and software vendors. A power flow
study computes the voltage at every bus and the flow at every terminal; operators check loadings against limits, some
permanently admissible and some for a few minutes only. What makes it hard is that a grid is defined by its
connectivity, and the connectivity changes with every switching operation: which terminals end up on the same bus
depends on which switches are closed.

A CGMES exchange also splits the model across profiles: the equipment in one, the topology in another, the
steady-state inputs and the solved results in others, the limits in another still. The answers lie in joining them —
which terminal lands on which bus, and which limit watches which terminal of which line.

### What it helps with

The problems a grid engineer brings to the model, and what in it answers them:

| Problem | How the reference ontology helps |
|---|---|
| A line's loading against its limits, after a power flow | Each `Limit` `LIMITS` the `Equipment` and is `MONITORED_AT` a `Terminal` whose `p` and `q` give the current to compare with `value` |
| Where a generator feeds the grid, and what it can produce | An `Equipment` of kind `SynchronousMachine`, with `generationType`, `maxP` and `minP`, whose `Terminal` is `CONNECTED_TO` a `Bus` |
| Which buses and equipment a substation holds, at which voltage | `VoltageLevel` `IN_SUBSTATION` `Substation`; equipment sits in the level through `LOCATED_IN`, buses through `IN_VOLTAGE_LEVEL` |
| What a transformer does between two voltage levels | One `Equipment` of kind `PowerTransformer`, `LOCATED_IN` the `Substation`, with `tapStep` and `targetVoltage`, `REGULATES_AT` the terminal it regulates; the windings' rated voltages are on its `Terminal`s |
| Which region a substation or line belongs to | `IN_REGION` from `Substation` and `Line` to `Region`, and a region can be `PART_OF` a larger one |
| The grid as the power flow sees it, after switching | `Terminal` `CONNECTED_TO` `Bus`, with the solved `v` and `angle` on the bus and `p` and `q` on the terminal |
| Equipment out of service or disconnected | `Equipment.inService`, a switch's `open` and `normalOpen`, and `Terminal.connected` |

This is the bus-branch view, which a topology processor computes from a more detailed node-breaker model. The
connectivity nodes and the switches' places in it are left out, so anything that depends on the switching inside a
substation has to come from the full ontology. It is a simplified view besides: the dynamics, short-circuit, HVDC,
measurement, schedule and diagram-layout profiles of CGMES are not in it, and one `Equipment` node stands for every
class of conducting equipment, so most of its properties are empty on any one piece. The `p` and `q` on a terminal are
a study's result, not a meter reading; what the grid was doing at any moment comes from the exchange that was loaded.

## Ontology

The model is organised around the grid's containment. Regions hold substations and lines; substations hold voltage
levels; voltage levels hold equipment and buses. Equipment connects to the grid through its terminals, and each
terminal lands on one bus — the electrical node the topology processor computes, and the thing a power flow solves.
Limits sit beside the equipment they bound and the terminal they are checked at, so a loading is one query.

Three design choices matter. Equipment classes are a kind, not labels: a breaker is an `Equipment` whose `kind` is
`Breaker`, and one node carries the most-used properties of every class of equipment, so most are empty on any one
piece. Terminals connect straight to buses rather than to the connectivity nodes of the detailed model. And things
CGMES exchanges as objects in their own right — a transformer's ends and tap changer, a generator's unit, the power
flow's state variables, a substation's location, a limit's set and type — are properties of the node they describe.

The result is eight nodes and thirteen relationships, against the full ontology's 435 classes and 221 relationships.
Every node, property and relationship records the parts of the full ontology it stands for. The sample data follows one
exchange: an 85 km 400 kV line from Brookfield power station, with its 650 MVA generator and step-up transformer, to
Ashby substation and the 220 kV load it supplies.

### Entities

| Entity | What it represents |
|---|---|
| `Region` | A geographical area of the grid, such as a transmission system operator's control area, or a part of one |
| `Substation` | A site where equipment is switched and transformed, holding voltage levels |
| `VoltageLevel` | A substation's equipment at one common nominal voltage: its breakers, busbars and protection devices, forming one switchyard |
| `Line` | A transmission line between substations, holding the line segments that make it up |
| `Equipment` | A piece of the grid's conducting equipment, told apart by its `kind`: a line segment, transformer, generator, load, switch, busbar or compensator; a generator carries its unit's data, and a transformer its tap changer |
| `Terminal` | A point where equipment connects to the network: a line segment or transformer has two, a load or generator one |
| `Bus` | The electrical node that terminals joined by closed switches make up, as the topology processor computes it; the power flow solves its voltage |
| `Limit` | An operational limit on equipment, such as the current a line may carry permanently, or for 20 minutes |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Region` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Region` | `name` | String | A free human-readable name, not necessarily unique |
| `Region` | `kind` | String | `GeographicalRegion` for a region, `SubGeographicalRegion` for a part of one |
| `Substation` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Substation` | `name` | String | A free human-readable name, not necessarily unique |
| `Substation` | `shortName` | String | A short human-readable name, at most 12 characters |
| `Substation` | `description` | String | Free text describing or naming the substation |
| `Substation` | `address` | String | The substation's address |
| `Substation` | `latitude` | Float | The substation's latitude, in WGS 84 degrees |
| `Substation` | `longitude` | Float | The substation's longitude, in WGS 84 degrees |
| `VoltageLevel` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `VoltageLevel` | `name` | String | A free human-readable name, not necessarily unique |
| `VoltageLevel` | `nominalVoltage` | Float | The level's nominal voltage, in kV |
| `VoltageLevel` | `lowVoltageLimit` | Float | The lowest voltage the level may run at, in kV; an operational voltage limit prevails if one is present |
| `VoltageLevel` | `highVoltageLimit` | Float | The highest voltage the level may run at, in kV; an operational voltage limit prevails if one is present |
| `Line` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Line` | `name` | String | A free human-readable name, not necessarily unique |
| `Line` | `eic` | String | The line's Energy Identification Code |
| `Equipment` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Equipment` | `name` | String | A free human-readable name, not necessarily unique |
| `Equipment` | `kind` | String | The CIM class of the equipment: `ACLineSegment`, `PowerTransformer`, `SynchronousMachine`, `AsynchronousMachine`, `ConformLoad`, `NonConformLoad`, `EnergyConsumer`, `Breaker`, `Disconnector`, `LoadBreakSwitch`, `BusbarSection`, `LinearShuntCompensator`, `NonlinearShuntCompensator`, `StaticVarCompensator`, `SeriesCompensator`, `ExternalNetworkInjection`, `EquivalentInjection` or `PowerElectronicsConnection` |
| `Equipment` | `nominalVoltage` | Float | The equipment's nominal voltage, in kV; a transformer has one per terminal instead |
| `Equipment` | `inService` | Boolean | Whether the equipment is available to network applications; false means it is treated as if not in the model. Exactly one per object |
| `Equipment` | `open` | Boolean | Whether a switch is open |
| `Equipment` | `normalOpen` | Boolean | Whether a switch is normally open |
| `Equipment` | `ratedCurrent` | Float | A switch's rated current, in A |
| `Equipment` | `length` | Float | A line segment's length, in km |
| `Equipment` | `r` | Float | A line segment's positive-sequence series resistance, in ohms |
| `Equipment` | `x` | Float | A line segment's positive-sequence series reactance, in ohms |
| `Equipment` | `ratedS` | Float | The rated apparent power of a machine or transformer, in MVA |
| `Equipment` | `ratedU` | Float | A machine's rated voltage, in kV |
| `Equipment` | `p` | Float | The active power set point of a machine or load, in MW, as a load sees it: negative for generation |
| `Equipment` | `q` | Float | The reactive power set point of a machine or load, in Mvar, as a load sees it |
| `Equipment` | `generationType` | String | What a generator's unit runs on: `thermal`, `hydro`, `nuclear`, `wind`, `solar` or `other` |
| `Equipment` | `maxP` | Float | The most active power a generator's unit can produce, in MW |
| `Equipment` | `minP` | Float | The least active power a generator's unit can run at, in MW |
| `Equipment` | `tapStep` | Float | The position of a transformer's tap changer |
| `Equipment` | `targetVoltage` | Float | The voltage, in kV, a transformer's tap changer regulates to, at the terminal it regulates |
| `Terminal` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Terminal` | `name` | String | A free human-readable name, not necessarily unique |
| `Terminal` | `sequenceNumber` | Integer | The terminal's place among its equipment's terminals, numbered from 1; the first is the starting point of a two-terminal branch. Exactly one per terminal |
| `Terminal` | `connected` | Boolean | Whether the terminal is connected to its bus, so equipment can be disconnected at one end without changing the topology. Exactly one per terminal |
| `Terminal` | `phases` | String | The terminal's phasing: `ABCN`, `ABC`, `ABN`, `ACN`, `BCN`, `AB`, `AC`, `BC`, `AN`, `BN`, `CN`, `A`, `B`, `C`, `N`, `s1N`, `s2N`, `s12N`, `s1`, `s2`, `s12`, `none`, `X`, `XY`, `XN` or `XYN`; `ABC` is assumed when absent |
| `Terminal` | `ratedU` | Float | For a transformer's terminal, the rated voltage of the winding behind it, in kV |
| `Terminal` | `p` | Float | The active power flowing into the equipment at this terminal, in MW, from the power flow |
| `Terminal` | `q` | Float | The reactive power flowing into the equipment at this terminal, in Mvar, from the power flow |
| `Bus` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Bus` | `name` | String | A free human-readable name, not necessarily unique |
| `Bus` | `nominalVoltage` | Float | The bus's nominal voltage, in kV |
| `Bus` | `v` | Float | The voltage at the bus, in kV, from the power flow |
| `Bus` | `angle` | Float | The voltage angle at the bus, in degrees, from the power flow |
| `Bus` | `island` | String | The name of the electrically connected island the bus is in |
| `Limit` | `mRID` | String | Master resource identifier, unique within the exchange; a UUID is recommended. Exactly one per object |
| `Limit` | `name` | String | A free human-readable name, not necessarily unique |
| `Limit` | `quantity` | String | What the limit is on: `current` in A, `activePower` in MW, `apparentPower` in MVA or `voltage` in kV |
| `Limit` | `value` | Float | The limit's value, positive or zero, in the quantity's unit. Exactly one per limit |
| `Limit` | `kind` | String | The kind of limit, e.g. `patl`, permanently admissible, or `tatl`, temporarily admissible: one of `patl`, `patlt`, `tatl`, `tc`, `tct`, `highVoltage`, `lowVoltage`, `operationalVoltageLimit`, `alarmVoltage`, `warningVoltage` or `stability` |
| `Limit` | `acceptableDuration` | Float | How long a temporary limit may be reached, in seconds |
| `Limit` | `direction` | String | The direction the limit applies in: `high`, `low` or `absoluteValue`. Exactly one per limit |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `PART_OF` | `Region` → `Region` | The region a subregion is part of |
| `IN_REGION` | `Substation` → `Region` | The region the substation is in. Exactly one per substation |
| `IN_REGION` | `Line` → `Region` | The region the line is in. At most one |
| `IN_SUBSTATION` | `VoltageLevel` → `Substation` | The substation the voltage level is in. Exactly one per voltage level |
| `LOCATED_IN` | `Equipment` → `VoltageLevel` | The voltage level the equipment sits in, e.g. a breaker, busbar, generator or load |
| `LOCATED_IN` | `Equipment` → `Substation` | The substation the equipment sits in, e.g. a transformer between its voltage levels |
| `LOCATED_IN` | `Equipment` → `Line` | The line a line segment belongs to |
| `OF_EQUIPMENT` | `Terminal` → `Equipment` | The equipment the terminal belongs to. Exactly one per terminal |
| `CONNECTED_TO` | `Terminal` → `Bus` | The bus the terminal connects to. At most one |
| `IN_VOLTAGE_LEVEL` | `Bus` → `VoltageLevel` | The voltage level the bus is in. Exactly one per bus |
| `LIMITS` | `Limit` → `Equipment` | The equipment the limit applies to. Exactly one per limit |
| `MONITORED_AT` | `Limit` → `Terminal` | The terminal where the limit is checked, e.g. one end of a line. At most one |
| `REGULATES_AT` | `Equipment` → `Terminal` | The terminal whose voltage the equipment regulates, e.g. by a transformer's tap changer |
