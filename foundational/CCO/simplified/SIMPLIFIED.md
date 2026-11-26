# Common Core Ontologies 2.2

![Common Core Ontologies 2.2 simplified ontology](model.svg)

`Foundational`

Answer who did what, with what, where and when — across any domain — by joining people, organizations, acts,
artifacts, facilities, places and the documents written about them into one graph.

## Overview

### A common vocabulary for connected data

Many organisations hold records that describe the same world in different words. A shipping log says a vessel
arrived at a berth; a company register says who owns the vessel; a port's files say who governs the district; a
report ties it together. Analysts, data modellers and system integrators spend much of their time reconciling such
sources, each with its own names for people, organisations, places, events and things.

The hard part is not the words but the structure. A question like "who did what to which vessel, when and where,
and what was written about it" crosses every source. The answer needs people and the organisations they belong to,
the acts those people and organisations perform, the artifacts the acts involve, the places they happen at, and the
documents that record them — joined, not filed side by side.

The Common Core Ontologies (CCO) provide the shared middle layer for exactly this: a mid-level ontology, built on
the Basic Formal Ontology and directed as a baseline standard across the US Department of Defense and Intelligence
Community, holding the classes common to data in many domains. This simplified model shows its core: seven nodes
that carry the question across any source, from a vessel's arrival at a port to a hospital's log or a factory's
maintenance record.

### What it helps with

The model answers cross-source questions about people, organisations, acts and places.

| Problem | How the reference ontology helps |
|---|---|
| Records disagree on who is who, and who belongs to whom | `Person` and `Organization` are shared nodes; `MEMBER_OF` puts a person in their organisation or crew, `PART_OF` an organisation in a larger one |
| Events are scattered, each source holding its own fragment | Every `Act` says who `PERFORMED_BY` it, who and what it `INVOLVES`, and where it `OCCURS_AT` |
| An event's parts and order matter, e.g. a voyage and its arrival | `PART_OF` puts the smaller act inside the larger, `PRECEDES` says which came first |
| Things need identity across sources | An `Artifact` carries its own `identifier`, e.g. a ship's IMO number, and its `kind` |
| Ownership and employment are relationships buried in registers | They become `Act`s of ownership and employment that the organisation performs and that involve the vessel or the person |
| Where things stand, and who governs there | `LOCATED_IN` places a `Facility` or `Place`, and `HAS_JURISDICTION` says which organisation governs a region |
| Reports must lead back to what they report | An `Act` `PRODUCES` the `Document`, and the document `IS_ABOUT` the act |

The model keeps only the common core, and a coarse one: kinds of act, artifact, facility and place are names in a
`kind` property, not separate classes, so a domain's finer distinctions — a chemical tanker versus a container
vessel, a berthing act versus a mooring act — are not distinguished. Names, dates, coordinates and measurements are
single values, not the traceable information entities CCO models, and time is a date without times of day or
durations. For anything a domain is specific about, add that domain's own ontology beneath or beside this core.

## Ontology

The model is organised around the `Act`. An act is `PERFORMED_BY` a person or an organization, `INVOLVES` the other
people, organisations and artifacts that take part, happens `OCCURS_AT` a place, and can be `PART_OF` a larger act
or `PRECEDES` a later one. A communication-shaped act — a report, a message — is `ADDRESSED_TO` its recipient and
`PRODUCES` a `Document`, which is `IS_ABOUT` the act it records. Around the acts stand the continuants: `Person` and
`Organization`, joined by membership and parts; `Artifact` and `Facility`, located at `Place`s; and organisations
that `HAS_JURISDICTION` over the regions they govern.

Three design choices shape the model. Kinds are properties, not labels: CCO's hundreds of kinds of act, artifact,
facility and place become one `kind` property holding the CCO class name, e.g. an `Act` of kind `ActOfArrival`.
Information becomes values: in CCO a name, an identifier, a date and a set of coordinates are each information
content entities carried by information bearing entities, and a length is a quality measured in a unit — here they
are `name`, `identifier`, `date`, `latitude`, `longitude` and `lengthMetres` on the thing they describe. And the
upper ontology is gone: BFO's continuants, occurrents and regions are left out, keeping only what CCO data is
usually about.

Roles, capabilities and time are folded in the same way: a person's occupation is `occupation`, what people and
organisations can do is a list in `capabilities`, and the temporal interval an act occupies is its `date`. An
organisation's ownership of an artifact stays as an act it performs that involves the artifact. The whole model is
seven nodes and sixteen relationships, against the full ontology's 1,437 nodes and 311 relationships.

### Entities

| Entity | What it represents |
|---|---|
| `Organization` | An organisation, e.g. a company or a government body, or another group of people acting together, such as a crew |
| `Person` | A person, acting as an agent |
| `Artifact` | Something made by people for a purpose, e.g. a vehicle, a weapon, a tool |
| `Facility` | A building or installation built for a purpose, e.g. a port, an airport or a hospital |
| `Place` | Somewhere on Earth: a location such as a berth, a region an organisation governs, or a portion of the geosphere such as a shore |
| `Act` | Something people or organisations do, e.g. employ someone, own something, transport cargo, arrive somewhere or report; or another process they take part in |
| `Document` | Information written down, e.g. a report, a register entry or a log |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Organization` | `uri` | String | The IRI of the organisation |
| `Organization` | `name` | String | What the organisation is called, e.g. its legal name |
| `Organization` | `kind` | String | The kind of group: `CommercialOrganization`, `GovernmentOrganization`, `Government`, `CivilOrganization`, `Crew` or `Organization` |
| `Organization` | `capabilities` | List of strings | What the organisation is able to do, e.g. cargo shipping |
| `Person` | `uri` | String | The IRI of the person |
| `Person` | `name` | String | The person's name |
| `Person` | `occupation` | String | The person's occupation, e.g. master mariner |
| `Person` | `capabilities` | List of strings | What the person is able to do, e.g. ship handling |
| `Artifact` | `uri` | String | The IRI of the artifact |
| `Artifact` | `name` | String | What the artifact is called |
| `Artifact` | `kind` | String | The kind of artifact, by its CCO class, e.g. `Watercraft` |
| `Artifact` | `identifier` | String | An identifier of the artifact, e.g. a ship's IMO number or a serial number |
| `Artifact` | `lengthMetres` | Float | The artifact's length, in metres |
| `Facility` | `uri` | String | The IRI of the facility |
| `Facility` | `name` | String | What the facility is called |
| `Facility` | `kind` | String | The kind of facility, by its CCO class, e.g. `Port` |
| `Place` | `uri` | String | The IRI of the place |
| `Place` | `name` | String | What the place is called |
| `Place` | `kind` | String | The kind of place, by its CCO class, e.g. `GeospatialLocation` or `DelimitingDomain` |
| `Place` | `latitude` | Float | The latitude, in decimal degrees, WGS 84 |
| `Place` | `longitude` | Float | The longitude, in decimal degrees, WGS 84 |
| `Act` | `uri` | String | The IRI of the act |
| `Act` | `name` | String | What the act is called |
| `Act` | `kind` | String | The kind of act, by its CCO class, e.g. `ActOfArrival` |
| `Act` | `date` | Date | The day the act happened, or began |
| `Document` | `uri` | String | The IRI of the document |
| `Document` | `name` | String | What the document is called |
| `Document` | `kind` | String | The kind of document, by its CCO class, e.g. `Report` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `MEMBER_OF` | `Person` → `Organization` | An organisation or group the person is a member of |
| `PART_OF` | `Organization` → `Organization` | The larger organisation this one is part of, e.g. the government of a port authority |
| `HAS_JURISDICTION` | `Organization` → `Place` | The region the organisation governs or operates in |
| `PERFORMED_BY` | `Act` → `Person` | A person who performs the act, or sends the communication |
| `PERFORMED_BY` | `Act` → `Organization` | An organisation that performs the act |
| `INVOLVES` | `Act` → `Person` | A person who takes part in the act without performing it, e.g. the person employed |
| `INVOLVES` | `Act` → `Organization` | An organisation or group that takes part in the act, e.g. a crew |
| `INVOLVES` | `Act` → `Artifact` | An artifact the act uses or acts on, e.g. the vessel owned or sailed |
| `ADDRESSED_TO` | `Act` → `Organization` | The recipient of a communication, e.g. the authority a report is sent to |
| `PART_OF` | `Act` → `Act` | The larger act this one is part of, e.g. the voyage an arrival ends |
| `PRECEDES` | `Act` → `Act` | The act happens before the other |
| `OCCURS_AT` | `Act` → `Place` | Where the act happens |
| `LOCATED_IN` | `Facility` → `Place` | Where the facility stands |
| `LOCATED_IN` | `Place` → `Facility` | The facility a place is within, e.g. the port of a berth |
| `PRODUCES` | `Act` → `Document` | A document the act produces, e.g. the report of an act of reporting |
| `IS_ABOUT` | `Document` → `Act` | The act the document is about |
