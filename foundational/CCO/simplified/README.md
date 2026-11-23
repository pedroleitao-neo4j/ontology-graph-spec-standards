# Common Core Ontologies 2.2, simplified

A simplified view of the [Common Core Ontologies (CCO) 2.2](..) as a property graph, for readers who want to see what
CCO describes before meeting BFO and its 1,437 classes. CCO is about who did what, with what, where and when, and
what was written about it. **People** are members of **organizations**. **Acts** are performed by people and
organizations, involve **artifacts**, happen at **places**, and produce **documents** about them. **Facilities**
stand at places. That is the whole model: seven nodes and sixteen relationships, where the full ontology has 1,437
nodes and 311 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the container vessel's arrival at a port of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the CCO modules again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Organization` | `uri` | `name`, `kind`, `capabilities` | `Organization`, `CommercialOrganization`, `GovernmentOrganization`, `Government`, `CivilOrganization`, `GroupOfPersons`, `Crew`; `LegalName`, `OrganizationCapability` |
| `Person` | `uri` | `name`, `occupation`, `capabilities` | `Person`, `Agent`, `OrganizationMember`; `ProperName`, `OccupationRole`, `AgentCapability` |
| `Artifact` | `uri` | `name`, `kind`, `identifier`, `lengthMetres` | `MaterialArtifact`, `Vehicle`, `Watercraft`; `ArtifactIdentifier`, `Length` and its measurement in a `MeasurementUnitOfLength` |
| `Facility` | `uri` | `name`, `kind` | `Facility`, `TransportationFacility`, `Port` |
| `Place` | `uri` | `name`, `kind`, `latitude`, `longitude` | `Site`, `GeospatialRegion`, `GeospatialLocation`, `DelimitingDomain`, `PortionOfGeosphere`, `ThreeDimensionalSpatialRegion`; `SpatialRegionIdentifier` |
| `Act` | `uri` | `name`, `kind`, `date` | `Act`, `PlannedAct`, `Process`, `ActOfArrival`, `ActOfCargoTransportation`, `ActOfOwnership`, `ActOfEmploymentByAnOrganization`, `ActOfReporting`; `TemporalInterval`, `Day`, `DateIdentifier` |
| `Document` | `uri` | `name`, `kind` | `InformationContentEntity`, `DocumentContentEntity`, `Report`, `InformationBearingEntity`, `InformationBearingArtifact` |

| Relationship | Stands for |
|---|---|
| `(Person)-[:MEMBER_OF]->(Organization)` | `HAS_MEMBER_PART`, `HAS_AFFILIATE` |
| `(Organization)-[:PART_OF]->(Organization)` | `HAS_MEMBER_PART`, `HAS_CONTINUANT_PART` |
| `(Organization)-[:HAS_JURISDICTION]->(Place)` | `DELIMITS`, from the delimiting domain |
| `(Act)-[:PERFORMED_BY]->(Person\|Organization)` | `HAS_AGENT`, `HAS_SENDER` |
| `(Act)-[:INVOLVES]->(Person\|Organization\|Artifact)` | `HAS_PARTICIPANT`, `HAS_OBJECT` |
| `(Act)-[:ADDRESSED_TO]->(Organization)` | `HAS_RECIPIENT` |
| `(Act)-[:PART_OF]->(Act)` | `HAS_OCCURRENT_PART` |
| `(Act)-[:PRECEDES]->(Act)` | `PRECEDES` |
| `(Act)-[:OCCURS_AT]->(Place)` | `OCCURS_AT` |
| `(Facility)-[:LOCATED_IN]->(Place)`, `(Place)-[:LOCATED_IN]->(Facility)` | `LOCATED_IN` |
| `(Act)-[:PRODUCES]->(Document)` | `HAS_OUTPUT` |
| `(Document)-[:IS_ABOUT]->(Act)` | `IS_ABOUT` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **No BFO.** The full ontology places every class under the Basic Formal Ontology: independent and dependent
  continuants, occurrents, temporal and spatial regions. The simplified one keeps the things CCO data is usually
  about, and leaves the upper categories out.
- **Kinds are properties, not labels.** CCO has hundreds of kinds of act, artifact, facility and place. Here each is
  the `kind` of one node, holding the name of the CCO class, e.g. an `Act` whose `kind` is `ActOfArrival`. Only the
  kinds of organization are a fixed list.
- **Information is values, not nodes.** In CCO, a name, an identifier, a date and a set of coordinates are each an
  information content entity that designates what it names, carried by an information bearing entity, such as the
  lettering on a hull or a logbook. A length is a quality, measured by a measurement in a unit. Here they are
  `name`, `identifier`, `date`, `latitude` and `longitude`, and `lengthMetres`, on the thing they describe.
- **Roles and capabilities are flattened.** A person's occupation is `occupation`, and what people and organizations
  can do is the names in `capabilities`. Commercial, operator and membership roles, and the acts that realise them,
  are left out; an organization's ownership of an artifact is an act of ownership that it performs and that
  involves the artifact.
- **Time is a date.** The temporal interval an act occupies, and the day, week, month, year and decade it lies within,
  are the act's `date`. Time of day, durations and the relations between intervals are left out.
- **Left out:** qualities other than length, units of measure and currencies, artifact functions, models and
  specifications, the content and bearer of a document as separate things, the coordinate reference system, and the
  extended relations between them.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: the container vessel Saltmarsh
Trader, owned by Larkspur Shipping, arrives at berth 4 of the port of Eastmere on 2 October 2026, and its master
reports the arrival to the port authority. `cypher.py` checks it against the model before writing
[`model.cypher`](model.cypher). E.g. who did what to the vessel, when and where:

```cypher
MATCH (act:Act)-[:INVOLVES]->(:Artifact {name: 'Saltmarsh Trader'})
OPTIONAL MATCH (act)-[:PERFORMED_BY]->(agent)
OPTIONAL MATCH (act)-[:OCCURS_AT]->(place:Place)
RETURN act.kind, act.name, act.date, collect(agent.name) AS by, place.name AS at
ORDER BY act.date
```
