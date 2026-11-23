# MITRE ATT&CK 20.1, simplified

A simplified view of the [MITRE ATT&CK 20.1 ontology](..) as a property graph, for readers who want to see how
ATT&CK fits together before meeting the whole model. **Techniques**, and the sub-techniques under them, achieve
**tactics**, the adversary's objectives. **Groups** and their **campaigns** use techniques and **software**, and
software uses techniques too. **Mitigations** and **detections** answer techniques, and ICS techniques target
**assets**. That is the whole model: eight nodes and eleven relationships, where the full ontology has 12 nodes and
16 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: APT29 and the SolarWinds Compromise, as in the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the STIX bundles again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Tactic` | `attackId` | `name`, `shortname`, `url` | `Tactic` |
| `Technique` | `attackId` | `name`, `isSubtechnique`, `platforms`, `url` | `Technique` |
| `Asset` | `attackId` | `name`, `sectors`, `platforms` | `Asset` |
| `Group` | `attackId` | `name`, `aliases`, `url` | `Group` |
| `Campaign` | `attackId` | `name`, `firstSeen`, `lastSeen`, `url` | `Campaign` |
| `Software` | `attackId` | `name`, `kind`, `aliases`, `platforms`, `url` | `Malware`, `Tool` |
| `Mitigation` | `attackId` | `name`, `url` | `Mitigation` |
| `Detection` | `attackId` | `name`, `platforms`, `dataComponents`, `url` | `DetectionStrategy`, `Analytic`, `DataComponent` |

| Relationship | Stands for |
|---|---|
| `(Technique)-[:ACHIEVES]->(Tactic)` | `KILL_CHAIN_PHASE` |
| `(Technique)-[:SUBTECHNIQUE_OF]->(Technique)` | `SUBTECHNIQUE_OF` |
| `(Technique)-[:TARGETS]->(Asset)` | `TARGETS` |
| `(Group\|Campaign)-[:USES]->(Technique\|Software)`, `(Software)-[:USES]->(Technique)` | `USES` from groups, campaigns, malware and tools |
| `(Campaign)-[:ATTRIBUTED_TO]->(Group)` | `ATTRIBUTED_TO` |
| `(Mitigation)-[:MITIGATES]->(Technique)` | `MITIGATES` |
| `(Detection)-[:DETECTS]->(Technique)` | `DETECTS` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **ATT&CK IDs are the keys.** Every node is keyed by the ID analysts use, e.g. `T1566.001` or `G0016`, where the
  full model keys on the STIX identifier, e.g. `attack-pattern--…`. The STIX identifier, the description, the
  creation and modification dates, the object version and the domains are left out.
- **One label per node.** The full model gives every node the `ATTACKObject` label as well as its own. Here, each
  node has only its own.
- **Malware and tools are software.** `Software` stands for both, with `kind` saying which, as the ATT&CK website
  lists them. `isFamily` on malware is left out.
- **Detections carry their analytics.** In ATT&CK 20.1, a detection strategy references analytics, and each
  analytic references the data components it reads. Here, a `Detection` holds its analytics' platforms and the names
  of their data components as values. The analytics themselves, their IDs and their per-platform logic are left out.
- **Domain-specific properties are left out.** The ICS `impactType`, the mobile `tacticType` and `remoteSupport` of
  techniques are not kept. `Asset` stays, for ICS users, but the sample, from the Enterprise domain, has none.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: APT29 and the SolarWinds
Compromise attributed to it, the malware and tools they use, the techniques with their parents and tactics, and the
mitigations and detections of those techniques. `cypher.py` checks it against the model before writing
[`model.cypher`](model.cypher). E.g. the techniques of the campaign, by tactic, with how many mitigations and
detections each has:

```cypher
MATCH (:Campaign {name: 'SolarWinds Compromise'})-[:USES]->(t:Technique)-[:ACHIEVES]->(tactic:Tactic)
OPTIONAL MATCH (m:Mitigation)-[:MITIGATES]->(t)
OPTIONAL MATCH (d:Detection)-[:DETECTS]->(t)
RETURN tactic.name AS tactic, t.attackId, t.name, count(DISTINCT m) AS mitigations, count(DISTINCT d) AS detections
ORDER BY tactic, t.attackId
```
