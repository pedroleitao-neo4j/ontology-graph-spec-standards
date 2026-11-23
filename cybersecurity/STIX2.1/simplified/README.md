# STIX 2.1, simplified

A simplified view of the [STIX 2.1 ontology](..) as a property graph, for readers who want to see how threat
intelligence fits together before meeting all of STIX. **Threat actors** run **campaigns**, which use **attack
patterns**, **malware** and **infrastructure** and target **identities**, **locations** and **vulnerabilities**.
**Indicators** detect them, based on **observables** such as files, domains and addresses; **sightings** record
where an indicator was seen; and **courses of action** mitigate them. That is twelve nodes and 32 relationships,
where the full ontology has 43 nodes and 216 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the phishing campaign bundle of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the sources again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

Property names are STIX's own, e.g. `first_seen` and `is_family`, so they read the same as in a STIX bundle. Every
node is keyed on its STIX `id`.

| Node | Properties | Stands for, in the full ontology |
|---|---|---|
| `ThreatActor` | `kind`, `name`, `aliases`, `types`, `sophistication`, `primary_motivation`, `first_seen`, `description` | `ThreatActor`, `IntrusionSet` |
| `Campaign` | `name`, `objective`, `first_seen`, `last_seen`, `description` | `Campaign` |
| `AttackPattern` | `name`, `external_id`, `kill_chain_phases`, `description` | `AttackPattern` |
| `Malware` | `kind`, `name`, `types`, `is_family`, `capabilities`, `first_seen`, `description` | `Malware`, `Tool` |
| `Infrastructure` | `name`, `types`, `first_seen`, `description` | `Infrastructure` |
| `Identity` | `name`, `identity_class`, `sectors`, `description` | `Identity` |
| `Location` | `name`, `region`, `country`, `city` | `Location` |
| `Vulnerability` | `name`, `description` | `Vulnerability` |
| `Indicator` | `name`, `types`, `pattern`, `pattern_type`, `valid_from`, `valid_until`, `description` | `Indicator` |
| `Sighting` | `first_seen`, `last_seen`, `count`, `description` | `Sighting` |
| `Observable` | `kind`, `value`, `sha256`, `observed_at` | the 18 cyber-observable objects, e.g. `File`, `DomainName`, `Ipv4Addr`; `ObservedData` |
| `CourseOfAction` | `name`, `description` | `CourseOfAction` |

| Relationship | Stands for |
|---|---|
| `(Campaign)-[:ATTRIBUTED_TO]->(ThreatActor)`, `(ThreatActor)-[:ATTRIBUTED_TO]->(ThreatActor)` | `attributed-to`, including an intrusion set's to its threat actor |
| `(ThreatActor\|Campaign)-[:USES]->(AttackPattern\|Malware)`, `(ThreatActor)-[:USES]->(Infrastructure)` | `uses`; for infrastructure, also `owns` |
| `(Malware)-[:USES]->(AttackPattern\|Infrastructure)` | `uses`, and `beacons-to` |
| `(Malware)-[:DROPS]->(Malware)`, `(AttackPattern)-[:DELIVERS]->(Malware)` | `drops`, `delivers` |
| `(Campaign\|ThreatActor)-[:TARGETS]->(Identity)`, `(Campaign)-[:TARGETS]->(Location)` | `targets` |
| `(Malware)-[:EXPLOITS]->(Vulnerability)` | `exploits` |
| `(ThreatActor\|Identity)-[:LOCATED_AT]->(Location)` | `located-at` |
| `(Indicator)-[:INDICATES]->(ThreatActor\|Campaign\|Malware\|Infrastructure)` | `indicates` |
| `(Indicator)-[:BASED_ON]->(Observable)` | `based-on` an observed data object, and its `object_refs` |
| `(Sighting)-[:SIGHTING_OF]->(Indicator)`, `(Sighting)-[:SEEN_BY]->(Identity)`, `(Sighting)-[:OBSERVED]->(Observable)` | `sighting_of_ref`, `where_sighted_refs`, `observed_data_refs` |
| `(Malware)-[:HAS_SAMPLE]->(Observable)` | `sample_refs` |
| `(Malware)-[:COMMUNICATES_WITH]->(Observable)`, `(Infrastructure)-[:CONSISTS_OF]->(Observable)` | `communicates-with`, `consists-of` |
| `(Observable)-[:REFERS_TO {via}]->(Observable)` | the references between observables, e.g. `resolves_to_refs`, `from_ref`, `image_ref`, named in `via` |
| `(CourseOfAction)-[:MITIGATES]->(AttackPattern\|Malware\|Vulnerability)` | `mitigates` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Kinds are properties, not labels.** An intrusion set is a `ThreatActor` with `kind` `intrusion-set`, and a tool
  is a `Malware` with `kind` `tool`. The two pairs play the same part in most queries, and STIX defines nearly the
  same relationships for both.
- **One node for every observable.** STIX has 18 cyber-observable object types, each with its own properties. Here
  they are one `Observable`, with its type in `kind`, the value that identifies it to a reader in `value` (an
  address, a file name, a command line, an email subject) and a file's SHA-256 in `sha256`. Their other properties,
  e.g. a file's size or a process's PID, are left out, and the references between them are one `REFERS_TO`
  relationship naming the STIX reference in `via`.
- **Observed data is folded away.** An observed data object wraps the observables seen together and when. Here an
  indicator is `BASED_ON` the observables directly and a sighting `OBSERVED` them; when they were seen is
  `observed_at`.
- **Structured values are plain values.** STIX holds external references and kill chain phases as structured JSON.
  Here an attack pattern has its catalogue identifier, e.g. `T1566.001`, in `external_id`, and its phases as a list
  of names; a file's hashes become `sha256`.
- **Fewer relationship types.** The common relationships `related-to`, `derived-from` and `duplicate-of`, and
  `impersonates`, `authored-by`, `hosts`, `originates-from`, `variant-of`, `investigates` and `remediates` are left
  out, as are the relationships from attack patterns, tools and infrastructure to targets. A sighting is of an
  indicator only; STIX allows any domain object.
- **Containers and metadata are left out.** Reports, groupings, notes and opinions, which collect or comment on other
  objects; malware analyses and incidents; `created_by_ref`; the marking definitions, e.g. TLP:AMBER, and granular
  markings; language content and extension definitions; and the common properties every object carries, such as
  `spec_version`, `created`, `modified`, `confidence` and `labels`.
- **Relationship objects carry nothing.** In the full model a relationship such as `USES` carries the identifier and
  timestamps of its STIX relationship object. Here it carries no properties, except `REFERS_TO`'s `via`.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: Operation Quiet Invoice, a
fictional phishing campaign against a UK building society, by the threat actor Scarlet Ledger through the LEDGERFALL
intrusion set. `cypher.py` checks it against the model before writing [`model.cypher`](model.cypher). E.g. the
techniques of the campaign, with what mitigates them:

```cypher
MATCH (:Campaign {name: 'Operation Quiet Invoice'})-[:USES]->(technique:AttackPattern)
OPTIONAL MATCH (action:CourseOfAction)-[:MITIGATES]->(technique)
RETURN technique.external_id, technique.name, technique.kill_chain_phases, collect(action.name) AS mitigations
ORDER BY technique.external_id
```
