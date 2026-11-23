# IEC CIM (CGMES 3.0), simplified

A simplified view of the [CGMES 3.0 ontology](..) as a property graph, for readers who want to see how the CIM
describes a transmission grid before meeting its 435 classes. It is the bus-branch view a power flow works on.
**Substations**, in **regions**, hold **voltage levels**. **Equipment** (line segments, transformers, generators,
loads, switches and busbars) sits in a voltage level, a substation or a **line**, and connects through its
**terminals** to **buses**. The power flow solution is on the buses and the terminals, and **limits** on equipment are
monitored at a terminal. That is the whole model: eight nodes and thirteen relationships, where the full ontology has
435 nodes and 221 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: the generator, line, transformer and load of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the vocabularies again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Region` | `mRID` | `name`, `kind` | `GeographicalRegion`, `SubGeographicalRegion` |
| `Substation` | `mRID` | `name`, `shortName`, `description`, `address`, `latitude`, `longitude` | `Substation`, its `Location` and `PositionPoint` |
| `VoltageLevel` | `mRID` | `name`, `nominalVoltage`, `lowVoltageLimit`, `highVoltageLimit` | `VoltageLevel` and its `BaseVoltage` |
| `Line` | `mRID` | `name`, `eic` | `Line` |
| `Equipment` | `mRID` | `name`, `kind`, `nominalVoltage`, `inService`; for switches `open`, `normalOpen`, `ratedCurrent`; for line segments `length`, `r`, `x`; for machines and transformers `ratedS`, `ratedU`; for machines and loads `p`, `q`; for generators `generationType`, `maxP`, `minP`; for transformers `tapStep`, `targetVoltage` | `ConductingEquipment` and its subclasses, e.g. `ACLineSegment`, `PowerTransformer`, `SynchronousMachine`, `ConformLoad`, `Breaker`; `PowerTransformerEnd`, `GeneratingUnit`, `TapChanger`, `TapChangerControl` |
| `Terminal` | `mRID` | `name`, `sequenceNumber`, `connected`, `phases`, `ratedU`, `p`, `q` | `Terminal`, its `SvPowerFlow`, and the `PowerTransformerEnd` behind it |
| `Bus` | `mRID` | `name`, `nominalVoltage`, `v`, `angle`, `island` | `TopologicalNode`, `ConnectivityNode`, `SvVoltage`, `TopologicalIsland` |
| `Limit` | `mRID` | `name`, `quantity`, `value`, `kind`, `acceptableDuration`, `direction` | `OperationalLimit` and its subclasses, e.g. `CurrentLimit`; `OperationalLimitSet`, `OperationalLimitType` |

| Relationship | Stands for |
|---|---|
| `(Region)-[:PART_OF]->(Region)` | `SubGeographicalRegion` `HAS_REGION` |
| `(Substation\|Line)-[:IN_REGION]->(Region)` | `HAS_REGION` |
| `(VoltageLevel)-[:IN_SUBSTATION]->(Substation)` | `HAS_SUBSTATION` |
| `(Equipment)-[:LOCATED_IN]->(VoltageLevel\|Substation\|Line)` | `HAS_EQUIPMENT_CONTAINER` |
| `(Terminal)-[:OF_EQUIPMENT]->(Equipment)` | `HAS_CONDUCTING_EQUIPMENT` |
| `(Terminal)-[:CONNECTED_TO]->(Bus)` | `HAS_TOPOLOGICAL_NODE`, and `HAS_CONNECTIVITY_NODE` through the connectivity node's topological node |
| `(Bus)-[:IN_VOLTAGE_LEVEL]->(VoltageLevel)` | `HAS_CONNECTIVITY_NODE_CONTAINER` |
| `(Limit)-[:LIMITS]->(Equipment)` | `HAS_OPERATIONAL_LIMIT_SET` and the set's `HAS_EQUIPMENT` |
| `(Limit)-[:MONITORED_AT]->(Terminal)` | the limit set's `HAS_TERMINAL` |
| `(Equipment)-[:REGULATES_AT]->(Terminal)` | a tap changer's control's `HAS_TERMINAL` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Equipment classes are a kind, not labels.** In the full model, a breaker carries `Breaker`, `ProtectedSwitch`,
  `Switch`, `ConductingEquipment`, `Equipment`, `PowerSystemResource` and `IdentifiedObject`. Here it is an
  `Equipment` whose `kind` is `Breaker`. One node holds the most used properties of every kind, so most are empty on
  any one piece of equipment.
- **Bus-branch, not node-breaker.** Terminals connect straight to buses, the CIM's topological nodes. The connectivity
  nodes of the detailed node-breaker model, which buses are computed from, are left out, and so are the switches'
  places in it.
- **Results and set points are properties.** The power flow's state variables, `SvVoltage` and `SvPowerFlow`, are the
  bus's `v` and `angle` and the terminal's `p` and `q`. A generator's set points and its generating unit's limits are
  properties of the generator.
- **Transformers are one node.** A transformer's ends become the `ratedS` of the transformer and the `ratedU` of the
  terminal each end is at. Its tap changer and the tap changer's control become `tapStep` and `targetVoltage`, and a
  `REGULATES_AT` relationship to the regulated terminal. The ends' impedances and the tap changer's range are left
  out.
- **Limits stand alone.** Each limit carries its type's kind, duration and direction, and points at the equipment and
  terminal of its limit set, which is left out.
- **Base voltages are values.** The nominal voltage of a voltage level, bus or piece of equipment is a property, in kV.
- **Single location.** A substation's location is its address and one latitude and longitude. Lines' routes,
  coordinate systems and diagram layouts are left out.
- **Left out**: the dynamics profile; DC equipment and HVDC converters; load areas, load groups and load response
  characteristics; schedules and curves; equivalents; measurements; the short circuit parameters; and the
  `rdfId` that identifies an object in a CGMES file, as the `mRID` does the same job here.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: an 85 km 400 kV line from
Brookfield power station, with its 650 MVA generator and step-up transformer, to Ashby substation, where a 400/220 kV
transformer supplies a 220 kV load. `cypher.py` checks it against the model before writing
[`model.cypher`](model.cypher). E.g. the loading of each line terminal against its limits:

```cypher
MATCH (limit:Limit)-[:MONITORED_AT]->(t:Terminal)-[:OF_EQUIPMENT]->(seg:Equipment {kind: 'ACLineSegment'}),
      (t)-[:CONNECTED_TO]->(bus:Bus)
WITH seg, t, bus, limit, sqrt(t.p ^ 2 + t.q ^ 2) / (sqrt(3) * bus.v) * 1000 AS amps
RETURN seg.name, t.name, round(amps) AS current, limit.kind, limit.value,
       round(100 * amps / limit.value) AS percent
```
