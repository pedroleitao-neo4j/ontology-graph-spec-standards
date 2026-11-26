# MITRE D3FEND 1.6.0

![MITRE D3FEND 1.6.0 simplified ontology](model.svg)

`Cybersecurity`

Join an attack to its defences through the artifacts both touch — Spearphishing Link produces an email, Sender
Reputation Analysis analyses it — so the countermeasures for any technique, and the tactics they serve, are one
traversal of the graph.

## Overview

### Countermeasures and the artifacts they act on

D3FEND is MITRE's knowledge graph of cybersecurity countermeasures, funded by the NSA Cybersecurity Directorate. It
answers a question every defender has: what actually stops this? It names the defensive techniques — URL Analysis,
Executable Allowlisting, File Hashing — the tactics they serve, such as Detect, Isolate or Harden, and the digital
and physical artifacts they act on: emails, files, processes, network traffic. Alongside them it imports the
offensive techniques of ATT&CK, ATLAS and SPARTA, and it maps everything to CWE weaknesses, ATT&CK mitigations and
controls from NIST SP 800-53 and DISA CCI.

What makes it hard is that the answer to "what defends against this attack" is never a single object. It runs from
the offensive technique, through the artifact it produces or touches, to the defensive techniques that analyse,
filter or block that artifact, and on to the tactic each serves and the controls that map to it. D3FEND also holds
over 4,400 classes linked by 317 different relations, from `analyzes` and `blocks` to `may-produce` and `unmounts`,
so the path from attack to defence is easy to lose in the hierarchy.

The links are the content. D3FEND states directly that one technique analyses a kind of artifact and another produces
it, and the defences for an attack are found by walking from one to the other through the artifact between them. The
sample data shows it end to end: the ATT&CK techniques Spearphishing Attachment and Spearphishing Link and the User
Execution that follows them, the email, URL, mail traffic and executable file they produce, access or execute, and
the D3FEND techniques that act on those artifacts, with their references, the ATT&CK mitigations and the NIST SP
800-53 controls.

### What it helps with

The kinds of question the model answers:

| Problem | How the reference ontology helps |
|---|---|
| A new technique lands in ATT&CK or ATLAS and the question is what stops it | An `OffensiveTechnique` `ACTS_ON` an `Artifact` and `DefensiveTechnique`s `ACTS_ON` the same one, so attack and defence meet in two hops through, e.g., the email both touch |
| The catalogue of defences is flat, with no view of what each is for | `ENABLES` links each defensive technique to its `DefensiveTactic`, e.g. Detect, Isolate or Harden, and `SUBTECHNIQUE_OF` places it in the hierarchy from File Analysis to Dynamic Analysis |
| Compliance asks which controls a countermeasure satisfies | `Control` `MAPS_TO` `DefensiveTechnique`, with `match` saying how closely, and `catalog` naming the catalogue, e.g. NIST SP 800-53 R5 |
| ATT&CK mitigations are named in the abstract, without concrete techniques | `Mitigation` `MAPS_TO` the `DefensiveTechnique`s that realise it |
| Weaknesses are tracked against software, not against what defences act on | `Weakness` `AFFECTS` the `Artifact` it concerns, with `cweId` naming the CWE |
| A countermeasure is claimed but not evidenced | `DOCUMENTED_BY` links a defensive technique to the `Reference` its knowledge base article cites, with `title`, `authors` and `link` |
| Some defences are stated against the attack itself, not its artifacts | `RESTRICTS` links a defensive technique directly to the offensive technique it restricts |

D3FEND is a research knowledge graph, not a product catalogue or a set of instructions. Its mappings are its
curators' assertions; an `ACTS_ON` link is about a class of artifact, such as Email, not about your own mail server;
and a `may-` prefixed action, e.g. `may-contain`, marks a possibility, not a certainty. The references are citations,
not endorsements. This simplified model also leaves out events, agents and sensors, analytical purposes and the
detail of each class's knowledge base article — all of that is in the full ontology in the folder above.

## Ontology

The model has two sides, meeting on the artifacts in the middle. The defensive side holds `DefensiveTechnique`s,
each `ENABLES` a `DefensiveTactic` and `ACTS_ON` the `Artifact`s it analyses, filters, blocks or hardens. The
offensive side holds the `OffensiveTechnique`s D3FEND imports from ATT&CK, ATLAS and SPARTA, each `ENABLES` an
`OffensiveTactic` and `ACTS_ON` the same artifacts — which is how an attack meets its defences. Around them sit
`Weakness`es affecting artifacts, ATT&CK `Mitigation`s and external `Control`s mapping to defensive techniques, and
the `Reference`s that document them.

Two design choices matter. The verbs are values: where D3FEND links techniques and artifacts by dozens of
properties, from `analyzes` and `blocks` to `may-produce`, here a technique `ACTS_ON` an artifact with the verb as
its `action`, and artifacts `RELATES_TO` each other with a `relation`. One pattern then joins any attack to its
defences, and the `may-` prefix keeps the distinction between what a technique does and what it may do. Kinds are
properties, not labels: the artifact classes — File, Process, NetworkTraffic and so on — are one `Artifact` node's
`kind`, and the offensive techniques of every threat model are one node with the `framework` they come from.

The hierarchies stay, because D3FEND's techniques and artifacts only make sense through them: `SUBTECHNIQUE_OF`
keeps Dynamic Analysis under File Analysis, and `SUBTYPE_OF` keeps an Email under Document File, and so under File.
That is the whole model: nine nodes and thirteen relationships, where the full ontology has 28 nodes and 317
relationships.

### Entities

| Entity | What it represents |
|---|---|
| `DefensiveTactic` | What a defender aims to do, e.g. Harden, Detect, Isolate or Evict |
| `DefensiveTechnique` | A countermeasure, e.g. URL Analysis or Executable Allowlisting, in a hierarchy from broad to specific |
| `OffensiveTactic` | An adversary's objective, imported from ATT&CK, ATLAS or SPARTA |
| `OffensiveTechnique` | An offensive technique, imported from ATT&CK Enterprise, ICS or Mobile, ATLAS or SPARTA, e.g. Spearphishing Link |
| `Weakness` | A weakness, from MITRE CWE, that an artifact may have, e.g. CWE-79 |
| `Artifact` | A thing techniques act on: digital, e.g. an email, a URL, a process or network traffic, or physical, e.g. a sensor's hardware; artifacts form a hierarchy |
| `Mitigation` | An ATT&CK Enterprise mitigation, related to the defensive techniques that realise it |
| `Control` | A security control from an external catalogue, e.g. NIST SP 800-53 SI-3(10), mapped to D3FEND |
| `Reference` | A work that documents a defensive technique: a patent, paper, article or specification |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `DefensiveTactic` | `uri` | String | The IRI of the D3FEND class the node stands for. Unique in the knowledge base, and the node's key |
| `DefensiveTactic` | `name` | String | The class's name, its rdfs:label in D3FEND |
| `DefensiveTechnique` | `uri` | String | The IRI of the D3FEND class the node stands for. Unique in the knowledge base, and the node's key |
| `DefensiveTechnique` | `name` | String | The class's name, its rdfs:label in D3FEND |
| `DefensiveTechnique` | `d3fendId` | String | The technique's D3FEND identifier, e.g. `D3-FH` for File Hashing |
| `DefensiveTechnique` | `definition` | String | The class's definition in D3FEND |
| `OffensiveTactic` | `uri` | String | The IRI of the D3FEND class the node stands for. Unique in the knowledge base, and the node's key |
| `OffensiveTactic` | `name` | String | The class's name, its rdfs:label in D3FEND |
| `OffensiveTactic` | `attackId` | String | The tactic's identifier in its source framework, e.g. `T1003` |
| `OffensiveTactic` | `framework` | String | The threat model the tactic comes from: `ATLAS`, `ATT&CK Enterprise`, `ATT&CK ICS`, `ATT&CK Mobile` or `SPARTA` |
| `OffensiveTechnique` | `uri` | String | The IRI of the D3FEND class the node stands for. Unique in the knowledge base, and the node's key |
| `OffensiveTechnique` | `name` | String | The class's name, its rdfs:label in D3FEND |
| `OffensiveTechnique` | `attackId` | String | The technique's identifier in its source framework, e.g. `T1003` |
| `OffensiveTechnique` | `framework` | String | The threat model the technique comes from: `ATLAS`, `ATT&CK Enterprise`, `ATT&CK ICS`, `ATT&CK Mobile` or `SPARTA` |
| `Weakness` | `uri` | String | The IRI of the D3FEND class the node stands for. Unique in the knowledge base, and the node's key |
| `Weakness` | `name` | String | The class's name, its rdfs:label in D3FEND |
| `Weakness` | `cweId` | String | The weakness's CWE identifier, e.g. `CWE-79` |
| `Artifact` | `uri` | String | The IRI of the D3FEND class the node stands for. Unique in the knowledge base, and the node's key |
| `Artifact` | `name` | String | The class's name, its rdfs:label in D3FEND |
| `Artifact` | `kind` | String | The broad kind of artifact: `File`, `Software`, `Process`, `NetworkTraffic` or `NetworkNode` for the digital artifacts D3FEND groups so, else `DigitalArtifact` or `PhysicalArtifact` |
| `Artifact` | `definition` | String | The class's definition in D3FEND |
| `Mitigation` | `uri` | String | The IRI of the D3FEND individual the node stands for. Unique in the knowledge base, and the node's key |
| `Mitigation` | `name` | String | The mitigation's name, its rdfs:label in D3FEND |
| `Mitigation` | `attackId` | String | The mitigation's ATT&CK ID, e.g. `M1021` |
| `Control` | `uri` | String | The IRI of the D3FEND individual the node stands for. Unique in the knowledge base, and the node's key |
| `Control` | `name` | String | The control's name, its rdfs:label in D3FEND, e.g. `CCI-000015` |
| `Control` | `controlName` | String | The name of the control or control enhancement, e.g. `Account Management \| Automated System Account Management` |
| `Control` | `kind` | String | The kind of control: `CCIControl` or `NISTControl` |
| `Control` | `catalog` | String | The catalogue the control belongs to, by name, e.g. NIST SP 800-53 R5 |
| `Reference` | `uri` | String | The IRI of the D3FEND individual the node stands for. Unique in the knowledge base, and the node's key |
| `Reference` | `title` | String | The title of the referenced work |
| `Reference` | `kind` | String | The kind of reference: `AcademicPaperReference`, `BookReference`, `ExternalKnowledgeBase`, `GuidelineReference`, `InternetArticleReference`, `PatentReference`, `SourceCodeReference`, `SpecificationReference`, `TechniqueReference` or `UserManualReference` |
| `Reference` | `organization` | String | The organisation that created or owns the referenced work |
| `Reference` | `authors` | String | The authors of the referenced work |
| `Reference` | `link` | String | The link to the referenced work |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `ENABLES` | `DefensiveTechnique` → `DefensiveTactic` | The tactic the defensive technique serves |
| `ENABLES` | `OffensiveTechnique` → `OffensiveTactic` | The tactic the offensive technique serves |
| `SUBTECHNIQUE_OF` | `DefensiveTechnique` → `DefensiveTechnique` | The broader defensive technique this one is a kind of |
| `SUBTECHNIQUE_OF` | `OffensiveTechnique` → `OffensiveTechnique` | The parent of a sub-technique, e.g. Phishing of Spearphishing Link |
| `SUBTYPE_OF` | `Artifact` → `Artifact` | The broader artifact this one is a kind of, e.g. File of Executable File |
| `ACTS_ON` | `DefensiveTechnique` → `Artifact` | An artifact the defensive technique acts on; the `action` says how, e.g. analyses or blocks |
| `ACTS_ON` | `OffensiveTechnique` → `Artifact` | An artifact the offensive technique acts on; the `action` says how, e.g. produces or executes |
| `RELATES_TO` | `Artifact` → `Artifact` | How one artifact relates to another; the `relation` says how, e.g. may-contain or attached-to |
| `AFFECTS` | `Weakness` → `Artifact` | An artifact that has, or may have, the weakness |
| `RESTRICTS` | `DefensiveTechnique` → `OffensiveTechnique` | An offensive technique the defensive technique restricts directly |
| `MAPS_TO` | `Mitigation` → `DefensiveTechnique` | A defensive technique D3FEND relates the mitigation to |
| `MAPS_TO` | `Control` → `DefensiveTechnique` | A defensive technique the control maps to; the `match` says how closely |
| `DOCUMENTED_BY` | `DefensiveTechnique` → `Reference` | A reference from the technique's knowledge base article |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `ACTS_ON` | `action` | String | What a defensive technique does to the artifact, the D3FEND verb in lower case, e.g. `analyzes`, `filters`, `blocks`, `hardens`, `isolates` or `may-access` |
| `ACTS_ON` | `action` | String | What an offensive technique does to the artifact, the D3FEND verb in lower case, e.g. `produces`, `accesses`, `executes`, `modifies` or `may-create` |
| `RELATES_TO` | `relation` | String | The relation between two artifacts, the D3FEND verb in lower case, e.g. `contains`, `may-contain`, `attached-to`, `executes` or `communicates-with` |
| `MAPS_TO` | `match` | String | How closely the control matches the technique: exactly, broader, narrower or related |
