# MITRE D3FEND 1.6.0, simplified

A simplified view of the [MITRE D3FEND 1.6.0 ontology](..) as a property graph, for readers who want to see how
D3FEND works before meeting its 4,400-odd classes and 317 relationships. **Defensive techniques** serve
**defensive tactics**, such as Detect or Isolate, and act on **artifacts**: they analyse, filter, block or harden
them. **Offensive techniques**, from ATT&CK, ATLAS and SPARTA, serve **offensive tactics** and act on the same
artifacts. The artifacts are where an attack meets its defences: Spearphishing Link produces an email, and Sender
Reputation Analysis analyses emails. **Weaknesses** affect artifacts, ATT&CK **mitigations** and external
**controls** map to defensive techniques, and **references** document them. That is the whole model: nine nodes and
thirteen relationships, where the full ontology has 28 nodes and 317 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: phishing and its defences, as in the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the Turtle file again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `DefensiveTactic` | `uri` | `name` | `DefensiveTactic` |
| `DefensiveTechnique` | `uri` | `name`, `d3fendId`, `definition` | `DefensiveTechnique`, `AnalyticTechnique` |
| `OffensiveTactic` | `uri` | `name`, `attackId`, `framework` | `OffensiveTactic` |
| `OffensiveTechnique` | `uri` | `name`, `attackId`, `framework` | `OffensiveTechnique`, `ATTACKICSTechnique`, `ATTACKMobileTechnique`, `ATLASTechnique`, `SPARTATechnique` |
| `Weakness` | `uri` | `name`, `cweId` | `Weakness` |
| `Artifact` | `uri` | `name`, `kind`, `definition` | `Artifact`, `DigitalArtifact`, `PhysicalArtifact`, `File`, `Software`, `Process`, `NetworkTraffic`, `NetworkNode` |
| `Mitigation` | `uri` | `name`, `attackId` | `ATTACKEnterpriseMitigation` |
| `Control` | `uri` | `name`, `controlName`, `kind`, `catalog` | `ExternalControl`, `ControlCatalog` |
| `Reference` | `uri` | `title`, `kind`, `organization`, `authors`, `link` | `TechniqueReference` |

| Relationship | Stands for |
|---|---|
| `(DefensiveTechnique)-[:ENABLES]->(DefensiveTactic)`, `(OffensiveTechnique)-[:ENABLES]->(OffensiveTactic)` | `ENABLES` |
| `(DefensiveTechnique)-[:SUBTECHNIQUE_OF]->(DefensiveTechnique)`, the same for `OffensiveTechnique`, and `(Artifact)-[:SUBTYPE_OF]->(Artifact)` | `SUBCLASS_OF` |
| `(DefensiveTechnique)-[:ACTS_ON {action}]->(Artifact)` | the 52 relationships from defensive techniques to artifacts, e.g. `ANALYZES`, `FILTERS`, `BLOCKS`, `HARDENS` |
| `(OffensiveTechnique)-[:ACTS_ON {action}]->(Artifact)` | the 82 relationships from offensive techniques to artifacts, e.g. `PRODUCES`, `ACCESSES`, `EXECUTES` |
| `(Artifact)-[:RELATES_TO {relation}]->(Artifact)` | the 101 relationships between artifacts, e.g. `MAY_CONTAIN`, `ATTACHED_TO`, `EXECUTES` |
| `(Weakness)-[:AFFECTS]->(Artifact)` | `WEAKNESS_OF`, `MAY_BE_WEAKNESS_OF` |
| `(DefensiveTechnique)-[:RESTRICTS]->(OffensiveTechnique)` | `RESTRICTS` |
| `(Mitigation)-[:MAPS_TO]->(DefensiveTechnique)` | `RELATED` |
| `(Control)-[:MAPS_TO {match}]->(DefensiveTechnique)` | `EXACTLY`, `BROADER`, `NARROWER`, `RELATED` |
| `(DefensiveTechnique)-[:DOCUMENTED_BY]->(Reference)` | `KB_REFERENCE` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Verbs are values.** D3FEND links techniques and artifacts by dozens of properties, from `analyzes` and `blocks` to
  `may-produce` and `unmounts`, and the full model makes each a relationship type. Here, a technique `ACTS_ON` an
  artifact, with the D3FEND property as its `action`, e.g. `analyzes`; artifacts `RELATES_TO` each other with a
  `relation`, e.g. `may-contain`. A single pattern then joins an attack to its defences through the artifacts
  between them. To keep the distinction between what a technique does and what it may do, the `may-` prefix stays
  in the value.
- **Kinds are properties, not labels.** The artifact classes the full model labels, `File`, `Process`,
  `NetworkTraffic` and so on, are an artifact's `kind`. The offensive technique classes of ATT&CK ICS and Mobile,
  ATLAS and SPARTA are one `OffensiveTechnique`, with the `framework` they come from. Analytic techniques are
  defensive techniques. No node carries the `D3FENDClass` label.
- **Hierarchies stay, by name.** D3FEND is a class hierarchy, and its techniques and artifacts make sense through
  it: Dynamic Analysis is a kind of File Analysis. Here, `SUBTECHNIQUE_OF` and `SUBTYPE_OF` keep it, where the full
  model has `SUBCLASS_OF` between any two classes. ATT&CK's per-tactic grouping classes, e.g. Initial Access
  Technique, are not kept in the sample: their techniques enable the tactic directly.
- **Fewer things.** Events, agents and sensors, and the relationships to and from them, are left out, as are
  analytical purposes. Control catalogues are the `catalog` of a control; ATT&CK data sources are left out. Of the
  class annotations, only the name, the D3FEND, ATT&CK and CWE identifiers and the definition are kept: the
  knowledge base articles, synonyms, labels, comments and links are in the full model.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: phishing, the user execution
that follows it, the artifacts they produce, access or execute, and the D3FEND techniques that analyse, filter or
block those artifacts, with their references, the ATT&CK mitigations and the NIST SP 800-53 controls. `cypher.py`
checks it against the model before writing [`model.cypher`](model.cypher). E.g. the defences against each phishing
technique, through the artifacts both act on:

```cypher
MATCH (attack:OffensiveTechnique)-[a:ACTS_ON]->(artifact:Artifact)<-[d:ACTS_ON]-(defence:DefensiveTechnique)
MATCH (defence)-[:SUBTECHNIQUE_OF*0..]->(:DefensiveTechnique)-[:ENABLES]->(tactic:DefensiveTactic)
RETURN attack.attackId, attack.name, a.action, artifact.name, d.action, defence.name, tactic.name
ORDER BY attack.attackId
```
