# CASE 1.5.0, simplified

A simplified view of the [CASE 1.5.0 ontology](..) as a property graph, for readers who want to see how a cyber
investigation is recorded before meeting CASE and UCO in full. An **investigation** is authorised by
**authorizations**, such as a search warrant, and includes the **actions** taken in it. Each action is performed by
a **person** in a role (investigator, examiner, subject or attorney), acts on **evidence** with **tools**, produces
more evidence, and is informed by the actions before it. **Provenance records** give the evidence exhibit numbers
and carry its chain of custody. The model has seven nodes and eighteen relationships. The full ontology has 18 nodes
and 12 relationships: it has fewer relationships because its UCO relationships, e.g. `OBJECT`, point at the generic
`UcoObject`, which the simplified model splits into what it is.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the police investigation into leaked designs of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading CASE and UCO again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Investigation` | `uri` | `name`, `form`, `status`, `focus`, `description`, `startTime`, `endTime` | `Investigation`, a `ContextualCompilation` |
| `Authorization` | `uri` | `name`, `type`, `identifier`, `startTime`, `endTime` | `Authorization` |
| `Person` | `uri` | `name`, `role` | `Role` and its subclasses `Investigator`, `Examiner`, `Subject`, `Attorney` |
| `Action` | `uri` | `name`, `kind`, `status`, `startTime`, `endTime`, `count` | `Action`, `InvestigativeAction`, and `ActionLifecycle` with its examiner, subject and victim subclasses |
| `ProvenanceRecord` | `uri` | `name`, `exhibitNumber`, `rootExhibitNumber` | `ProvenanceRecord` |
| `Evidence` | `uri` | `name`, `description` | `UcoObject`: the devices, images, files, messages, logs and reports an investigation handles |
| `Tool` | `uri` | `name` | `UcoObject`, as the instrument of an action |

| Relationship | Stands for |
|---|---|
| `(Investigation)-[:AUTHORIZED_BY]->(Authorization)` | `RELEVANT_AUTHORIZATION` |
| `(Investigation)-[:INCLUDES]->(Action\|Person\|ProvenanceRecord\|Evidence)` | the investigation's `OBJECT` |
| `(Action)-[:PERFORMED_BY]->(Person)` | `PERFORMER` |
| `(Action)-[:INVOLVES]->(Person)` | `PARTICIPANT` |
| `(Action)-[:ACTED_ON]->(Evidence\|ProvenanceRecord\|Authorization)` | the action's `OBJECT` |
| `(Action)-[:PRODUCED]->(Evidence\|ProvenanceRecord\|Authorization)` | `RESULT` |
| `(Action)-[:USED]->(Tool)` | `INSTRUMENT` |
| `(Action)-[:REPORTED_ERROR]->(Evidence)` | `ERROR` |
| `(Action)-[:INFORMED_BY]->(Action)` | `WAS_INFORMED_BY` |
| `(Action)-[:HAS_STEP]->(Action)` | `SUBACTION` |
| `(ProvenanceRecord)-[:RECORDS]->(Evidence)` | the provenance record's `OBJECT` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Roles and kinds are properties, not labels.** A person's `role` is `Investigator`, `Examiner`, `Subject` or
  `Attorney`, and an action's `kind` says whether it is an investigative action, an action under investigation or an
  action lifecycle. Each node has one label, without the `UcoObject` and `UcoThing` labels every CASE node carries.
- **People are their roles.** CASE records the role a person plays as an object of its own, which UCO relates to an
  identity through a relationship this model leaves out. Here, a `Person` is the person in that role, named after
  them.
- **Generic objects are split by what they are.** UCO's `OBJECT`, `RESULT` and `INSTRUMENT` point at any
  `UcoObject`. Here, they point at `Evidence`, `ProvenanceRecord`, `Authorization` or `Tool`, so the relationship
  types read as what happened, e.g. `(:Action)-[:USED]->(:Tool)`.
- **Observables have no facets.** In UCO, a device or file is an observable whose details are in facets, e.g. a
  device's serial number or a file's hash. The model leaves out facets, and evidence has a `name` and a
  `description` only. The [UCO model](../../UCO) has them.
- **Single values, and fewer of UCO's general properties.** An authorisation's `identifier` and an object's
  `description` hold one value, where UCO allows several. `tag`, `specVersion`, `objectStatus`, the creation and
  modification times of the record, and the `ENVIRONMENT` of an action are left out, as are an action's location,
  its creator and its markings, which the full model leaves to UCO too.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model. In Operation Kestrel, a police
investigation into an engineer suspected of leaking gearbox designs, the investigator seizes a laptop and a phone and
hands them to a forensic examiner, who images and extracts them and finds the leaked archive and the email that sent
it. `cypher.py` checks it against the model before writing [`model.cypher`](model.cypher). E.g. the chain of
actions that led to the forensic report, with who performed each and the tools they used:

```cypher
MATCH (:Evidence {name: 'Forensic examination report NDF-2026-0112'})<-[:PRODUCED]-(:Action)-[:INFORMED_BY*0..]->(action:Action)
WITH DISTINCT action
MATCH (action)-[:PERFORMED_BY]->(person:Person)
OPTIONAL MATCH (action)-[:USED]->(tool:Tool)
RETURN action.startTime, action.name, action.status, person.role, collect(tool.name) AS tools
ORDER BY action.startTime
```
