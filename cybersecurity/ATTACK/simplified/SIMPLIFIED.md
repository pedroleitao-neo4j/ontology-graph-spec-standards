# MITRE ATT&CK 20.1

![MITRE ATT&CK 20.1 simplified ontology](model.svg)

`Cybersecurity`

Read adversary behaviour as one network of tactics, techniques, groups, campaigns and software, with the
mitigations and detections that answer each technique — so a question like "what does APT29 use, and what stops it"
is a single traversal rather than a search across matrices and lists.

## Overview

### Adversary behaviour and the defence against it

MITRE ATT&CK is a knowledge base of what adversaries do in the real world: the tactics that are their objectives, the
techniques that achieve them, the groups behind the activity and the campaigns they run, the malware and tools they
use, and the mitigations and detection strategies that answer each technique. The people who work with it are threat
intelligence analysts, detection engineers, red teams and security architects. They use it to describe an intrusion
in shared terms, to plan defences, and to judge whether their telemetry would catch a given technique.

What makes it hard is that any interesting question cuts across the whole knowledge base. Coverage — which of a
campaign's techniques have a mitigation or a detection — needs the campaign, its techniques, and everything pointing
at those techniques. A group's behaviour is spread across the techniques and software listed under its name, and
under each of its aliases. Sub-techniques bury detail inside their parents, and the same object appears in more than
one of ATT&CK's domains. Reading matrices one cell at a time hides all of this.

ATT&CK itself already publishes the links: every "group uses technique" or "mitigation mitigates technique" statement
is a relationship between two objects. Loaded as a graph, they join up. The sample data shows how: APT29 and the
SolarWinds Compromise attributed to it, the SUNSPOT, SUNBURST, TEARDROP and Raindrop malware with the AdFind and
Mimikatz tools, the techniques from Compromise Software Supply Chain to DCSync with their parents and tactics, and
the mitigations and detections of those techniques, every object and link taken from the ATT&CK 20.1 Enterprise
bundle.

### What it helps with

The kinds of question the model answers:

| Problem | How the reference ontology helps |
|---|---|
| A group's behaviour is spread across the techniques, malware and tools listed under its name and its many aliases | One `Group` node holds every technique and every piece of software it `USES`, its `Campaign`s are `ATTRIBUTED_TO` it, and `aliases` collects its other names |
| Coverage gaps: which of a campaign's techniques has no mitigation or no detection | `Campaign` `USES` `Technique`, and `Mitigation` `MITIGATES` and `Detection` `DETECTS` point at each technique, so covered and uncovered are one query |
| Sub-techniques bury detail inside their parents | `SUBTECHNIQUE_OF` links a sub-technique such as Spearphishing Attachment to its parent Phishing, and `isSubtechnique` tells the two apart |
| Mapping behaviour back to objectives | `ACHIEVES` links each technique to its tactic, so a campaign's techniques group by the adversary's objectives |
| Defences are described in the abstract, with no view of which platforms they apply to | `platforms` on `Technique`, `Software` and `Detection` filters both the threat and the answer, e.g. to Windows |
| In ICS, a technique is only meaningful against the device it targets | `TARGETS` links an ICS technique to the `Asset` it attacks, with the asset's `sectors` and `platforms` |
| Detection strategies are described apart from the telemetry they need | A `Detection` names the data components its analytics read, e.g. `Process Creation`, so a gap between the logs you collect and the detections you want is visible |

ATT&CK is a knowledge base of observed and published behaviour, not a model of your network. A technique with no
mitigation listed is a gap in what ATT&CK records, not proof that none exists; attribution of a campaign to a group
is MITRE's judgement; and a detection strategy is an approach, not a working rule you can deploy. This simplified
model also leaves out each object's description, the domains it appears in and the analytics behind each detection —
all of that is in the full ontology in the folder above.

## Ontology

The model is organised around the technique. On one side is behaviour: each `Technique` `ACHIEVES` at least one
`Tactic`, the adversary's objective, and sub-techniques sit under their parents through `SUBTECHNIQUE_OF`. On
another is the adversary: `Group`s and `Campaign`s use techniques and `Software`, a campaign is `ATTRIBUTED_TO` the
group behind it, and software itself uses techniques. On the third is defence: `Mitigation`s and `Detection`s point
at the techniques they answer. ICS techniques also `TARGETS` an `Asset`, the device or system they attack.

Three design choices shape it. Every node is keyed by the ATT&CK identifier analysts actually use, e.g. `T1566.001`
or `G0016`, rather than the STIX identifier ATT&CK publishes underneath. Malware and tools are one `Software` node,
with `kind` saying which, as the ATT&CK website lists them. And a `Detection` carries the platforms its analytics
run on and the names of the data components they read as plain values, rather than referencing the analytics as
nodes — enough to see what a strategy needs, without the analytics' own detail.

That is the whole model: eight nodes and eleven relationships, where the full ontology has 12 nodes and 16
relationships. Domain-specific properties (the ICS `impactType`, the mobile `tacticType`), the descriptions, the
creation and modification dates and the object versions are in the full model.

### Entities

| Entity | What it represents |
|---|---|
| `Tactic` | The adversary's objective, the why of a technique, e.g. Initial Access |
| `Technique` | How an adversary achieves a tactic, e.g. Phishing, or Spearphishing Attachment as a sub-technique of it |
| `Asset` | A device or system an ICS technique targets, e.g. a programmable logic controller |
| `Group` | A set of related intrusion activity tracked under one name, e.g. APT29 |
| `Campaign` | Intrusion activity over a period of time, with common targets and objectives |
| `Software` | Software adversaries use: malware written for malicious ends, or a tool that is commercial, open-source or built into the operating system, e.g. Mimikatz |
| `Mitigation` | A security concept or class of technology that stops a technique succeeding |
| `Detection` | A detection strategy: how to detect a technique, with the platforms its analytics run on and the log or telemetry they read |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Tactic` | `attackId` | String | The tactic's ATT&CK identifier, e.g. `TA0001`. The node's key |
| `Tactic` | `name` | String | The object's ATT&CK name |
| `Tactic` | `shortname` | String | The tactic's short name, e.g. `privilege-escalation`, as used in a technique's kill chain phases |
| `Tactic` | `url` | String | The object's page on attack.mitre.org |
| `Technique` | `attackId` | String | The technique's ATT&CK identifier, e.g. `T1566`, or `T1566.001` for a sub-technique. The node's key |
| `Technique` | `name` | String | The object's ATT&CK name, e.g. `Spearphishing Attachment` |
| `Technique` | `isSubtechnique` | Boolean | Whether the technique is a sub-technique of another |
| `Technique` | `platforms` | List of strings | The platforms the technique applies to, e.g. Windows, Linux or macOS |
| `Technique` | `url` | String | The object's page on attack.mitre.org |
| `Asset` | `attackId` | String | The asset's ATT&CK identifier, `A` followed by four digits. The node's key |
| `Asset` | `name` | String | The object's ATT&CK name |
| `Asset` | `sectors` | List of strings | The sectors the asset belongs to, e.g. General or Energy |
| `Asset` | `platforms` | List of strings | The platforms the asset runs |
| `Group` | `attackId` | String | The group's ATT&CK identifier, e.g. `G0016`. The node's key |
| `Group` | `name` | String | The object's ATT&CK name |
| `Group` | `aliases` | List of strings | The other names the group is known by |
| `Group` | `url` | String | The object's page on attack.mitre.org |
| `Campaign` | `attackId` | String | The campaign's ATT&CK identifier, e.g. `C0024`. The node's key |
| `Campaign` | `name` | String | The object's ATT&CK name |
| `Campaign` | `firstSeen` | Zoned datetime | When the campaign was first seen |
| `Campaign` | `lastSeen` | Zoned datetime | When the campaign was last seen |
| `Campaign` | `url` | String | The object's page on attack.mitre.org |
| `Software` | `attackId` | String | The software's ATT&CK identifier, e.g. `S0559`. The node's key |
| `Software` | `name` | String | The object's ATT&CK name |
| `Software` | `kind` | String | Whether it is `malware`, written for malicious ends, or a `tool` that is commercial, open-source or built in |
| `Software` | `aliases` | List of strings | The other names the software is known by |
| `Software` | `platforms` | List of strings | The platforms the software runs on |
| `Software` | `url` | String | The object's page on attack.mitre.org |
| `Mitigation` | `attackId` | String | The mitigation's ATT&CK identifier, `M` followed by four digits. The node's key |
| `Mitigation` | `name` | String | The object's ATT&CK name |
| `Mitigation` | `url` | String | The object's page on attack.mitre.org |
| `Detection` | `attackId` | String | The detection strategy's ATT&CK identifier, `DET` followed by four digits. The node's key |
| `Detection` | `name` | String | The object's ATT&CK name |
| `Detection` | `platforms` | List of strings | The platforms the strategy's analytics run on, e.g. Windows |
| `Detection` | `dataComponents` | List of strings | The data components the analytics read, by name, e.g. `Process Creation` |
| `Detection` | `url` | String | The object's page on attack.mitre.org |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `ACHIEVES` | `Technique` → `Tactic` | The tactic the technique achieves, its kill chain phase. Every technique achieves at least one |
| `SUBTECHNIQUE_OF` | `Technique` → `Technique` | The parent of a sub-technique, e.g. Spearphishing Attachment of Phishing. A sub-technique has one parent |
| `TARGETS` | `Technique` → `Asset` | A device or system the ICS technique targets, e.g. a programmable logic controller |
| `USES` | `Group` → `Technique` | A technique the group uses in its attacks |
| `USES` | `Group` → `Software` | Malware or a tool the group uses |
| `USES` | `Campaign` → `Technique` | A technique used in the campaign |
| `USES` | `Campaign` → `Software` | Malware or a tool used in the campaign |
| `USES` | `Software` → `Technique` | A technique the malware or tool implements, or can be used for |
| `ATTRIBUTED_TO` | `Campaign` → `Group` | The group the campaign is attributed to |
| `MITIGATES` | `Mitigation` → `Technique` | The technique the mitigation prevents, or makes harder |
| `DETECTS` | `Detection` → `Technique` | The technique the detection strategy detects |
