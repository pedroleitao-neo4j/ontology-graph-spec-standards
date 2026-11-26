# CASE 1.5.0

![CASE 1.5.0 simplified ontology](model.svg)

`Cybersecurity`

Record a cyber-investigation as one graph — warrants, investigators, seizures, tools, exhibits and reports — so the
chain of evidence from a search warrant to a forensic report can be read end to end, and defended.

## Overview

### Cyber-investigation and digital forensics

A cyber-investigation brings together two worlds. Investigators and lawyers work the case: applying for warrants,
seizing devices, deciding charges. Forensic examiners work the evidence: imaging disks behind write blockers,
extracting phones, digging through files and messages for what happened. Between them sits a growing pile of
objects — laptops, disk images, archives, emails, logs, reports — each handled by a different tool at a different
time by a different person.

The hard part is not any single extraction or analysis. It is keeping the whole story straight. An exhibit picked up
in one seizure becomes the input to an imaging action, whose output becomes the input to an analysis, whose output
goes into a report a lawyer reads months later. Every step must be traceable: which warrant covered the search, who
handled the exhibit, which tool produced which artefact, and what each action built on. Courts throw out evidence
when that story has gaps.

No single tool holds that story. Warrants live in case files, imaging logs in the lab, findings in reports. The
answers lie in the connections between them: one graph of authorisations, people, actions, tools, exhibits and their
provenance records, where every action says who performed it, what it acted on, what it produced and which earlier
action informed it. That is what CASE, the Cyber-investigation Analysis Standard Expression, standardises, and what
this simplified model shows.

### What it helps with

The model answers the questions an investigator, an examiner or a lawyer asks of a case.

| Problem | How the reference ontology helps |
|---|---|
| The chain of custody must stand up in court | Each `ProvenanceRecord` carries its `exhibitNumber` and `rootExhibitNumber` and `RECORDS` the evidence it covers; every `Action` that touches it links with `ACTED_ON` or `PRODUCED` |
| Nobody can see which action produced which artefact | Every `Action` names what it worked on with `ACTED_ON` and what came out with `PRODUCED`, on `Evidence` and `ProvenanceRecord` alike |
| The steps of an examination were done by different people with different tools | `PERFORMED_BY` and `INVOLVES` name the people, `USED` names the tools, and `INFORMED_BY` chains each action to the ones before it |
| It is unclear which permission covered which action | `AUTHORIZED_BY` ties the `Investigation` to each `Authorization`, and an action can `ACTED_ON` the warrant it executed or `PRODUCE` one it applied for |
| An examiner's or a suspect's actions form a story, not a list | `HAS_STEP` gathers the steps of an action lifecycle, e.g. the examiner's acquisitions and analysis, or the suspect's actions as reconstructed |
| Who is involved, and in what capacity | A `Person`'s `role` is `Investigator`, `Examiner`, `Subject` or `Attorney`, and every action says who performed it |
| A tool failed and the record of it matters | `REPORTED_ERROR` links the action to the evidence that records the error, e.g. the log of a failed extraction |

The model records what happened, not that it happened correctly: a complete chain of records is evidence of good
process, not proof of an unbroken one. Evidence here is a name and a description only — serial numbers, hashes and
other details live in facets the full UCO model keeps. And people are their roles: someone who is both a witness and
a subject appears twice. Every result still needs an examiner's and a lawyer's judgement.

## Ontology

The model is organised around the `Investigation`, which `INCLUDES` its actions, people, provenance records and
evidence, and is `AUTHORIZED_BY` the warrants and consents it relies on. At the centre sit the actions: each
`PERFORMED_BY` a person, `ACTED_ON` what it worked on, `PRODUCED` what came out, `USED` its tools, and `INFORMED_BY`
the actions before it. Around them, `ProvenanceRecord` nodes give the evidence its exhibit numbers and carry its
chain of custody, `RECORDS`-ing the evidence they cover.

Two design choices matter. Roles and kinds are properties, not labels: a person's `role` says investigator, examiner,
subject or attorney, and an action's `kind` says whether it is an investigative action, an action under investigation
or a lifecycle that groups steps. And UCO's generic objects are split by what they are: where the full ontology points
every relationship at a catch-all `UcoObject`, here an action acts on `Evidence`, `ProvenanceRecord` or
`Authorization`, and uses a `Tool`, so the relationships read as what happened.

Scope follows the same logic. Observables have no facets — a device or file is an `Evidence` node with a name and
description, its serial number and hash left to the UCO model — and an action's location, creator and markings are
left out along with UCO's general record-keeping properties. What remains is the investigation's own shape, in seven
nodes and eighteen relationships.

### Entities

| Entity | What it represents |
|---|---|
| `Investigation` | An exploration of the facts of a cyber-relevant set of suspicious activity: the case itself, its form, status and times |
| `Authorization` | An authoritative permission the investigation relies on, e.g. a search warrant or an owner's consent |
| `Person` | A person taking part in the investigation, in one of its roles |
| `Action` | Something done: an investigative action such as seizing a device, an action under investigation such as sending an email, or a lifecycle grouping one party's actions as steps |
| `ProvenanceRecord` | The provenance of a set of exhibits: its exhibit numbers, and the chain of custody as actions act on and produce it |
| `Evidence` | Something the investigation handles: a device, a disk image or extraction, a file, a message, a log or a report |
| `Tool` | Software or hardware used to perform an action, e.g. a forensic imaging tool |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Investigation` | `uri` | String | The IRI of the investigation |
| `Investigation` | `name` | String | What the investigation is called |
| `Investigation` | `form` | String | A label for the type of investigation, e.g. `case`, `incident` or `suspicious-activity` |
| `Investigation` | `status` | String | A label for the status of the investigation, e.g. open or closed |
| `Investigation` | `focus` | List of strings | The topical focus of the investigation |
| `Investigation` | `description` | String | What the investigation is about |
| `Investigation` | `startTime` | Zoned datetime | When the investigation began |
| `Investigation` | `endTime` | Zoned datetime | When the investigation ended |
| `Authorization` | `uri` | String | The IRI of the authorisation |
| `Authorization` | `name` | String | What the authorisation is |
| `Authorization` | `type` | String | A label for the type of authorisation, e.g. a warrant |
| `Authorization` | `identifier` | String | The authorisation's identifier, e.g. a warrant number |
| `Authorization` | `startTime` | Zoned datetime | When the authorisation takes effect |
| `Authorization` | `endTime` | Zoned datetime | When the authorisation ends |
| `Person` | `uri` | String | The IRI of the person in their role |
| `Person` | `name` | String | Who the person is |
| `Person` | `role` | String | The role the person plays: `Investigator`, `Examiner`, `Subject` or `Attorney` |
| `Action` | `uri` | String | The IRI of the action |
| `Action` | `name` | String | What the action was |
| `Action` | `kind` | String | What sort of action it is: `InvestigativeAction`, `Action`, `ExaminerActionLifecycle`, `SubjectActionLifecycle` or `VictimActionLifecycle` |
| `Action` | `status` | String | The current state of the action, e.g. `Success`, `Fail` or `Ongoing` |
| `Action` | `startTime` | Zoned datetime | When performance of the action began |
| `Action` | `endTime` | Zoned datetime | When performance of the action ended |
| `Action` | `count` | Integer | The number of times the action was performed |
| `ProvenanceRecord` | `uri` | String | The IRI of the record |
| `ProvenanceRecord` | `name` | String | What the record is of |
| `ProvenanceRecord` | `exhibitNumber` | String | An identifier assigned to a set of objects, unique within the investigation |
| `ProvenanceRecord` | `rootExhibitNumber` | List of strings | The exhibit number the objects started under, linking a later record back to the first |
| `Evidence` | `uri` | String | The IRI of the object |
| `Evidence` | `name` | String | What the object is |
| `Evidence` | `description` | String | A description of the object |
| `Tool` | `uri` | String | The IRI of the tool |
| `Tool` | `name` | String | The tool and its version |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `AUTHORIZED_BY` | `Investigation` → `Authorization` | An authorisation the investigation relies on, e.g. a warrant |
| `INCLUDES` | `Investigation` → `Action` | An action that is part of the investigation |
| `INCLUDES` | `Investigation` → `Person` | A person that is part of the investigation |
| `INCLUDES` | `Investigation` → `ProvenanceRecord` | A provenance record that is part of the investigation |
| `INCLUDES` | `Investigation` → `Evidence` | Evidence that is part of the investigation |
| `PERFORMED_BY` | `Action` → `Person` | The person who performed the action |
| `INVOLVES` | `Action` → `Person` | Another person who took part in the action |
| `ACTED_ON` | `Action` → `Evidence` | The evidence the action was performed on |
| `PRODUCED` | `Action` → `Evidence` | The evidence the action produced |
| `ACTED_ON` | `Action` → `ProvenanceRecord` | The provenance record the action was performed on |
| `PRODUCED` | `Action` → `ProvenanceRecord` | The provenance record the action produced |
| `ACTED_ON` | `Action` → `Authorization` | The authorisation the action was performed on, e.g. the warrant a search executed |
| `PRODUCED` | `Action` → `Authorization` | The authorisation the action produced, e.g. a warrant application |
| `USED` | `Action` → `Tool` | A tool used to perform the action |
| `REPORTED_ERROR` | `Action` → `Evidence` | A record of an error the action met, e.g. the log of a failed extraction |
| `INFORMED_BY` | `Action` → `Action` | An earlier action that led to this one, e.g. the seizure an examination follows |
| `HAS_STEP` | `Action` → `Action` | An action that is a step of the action or lifecycle |
| `RECORDS` | `ProvenanceRecord` → `Evidence` | The evidence the record is for, under its exhibit number |
