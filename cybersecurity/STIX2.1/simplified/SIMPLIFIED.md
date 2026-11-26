# STIX 2.1

![STIX 2.1 simplified ontology](model.svg)

`Cybersecurity`

Exchange cyber threat intelligence as a connected picture — the actors, campaigns, malware, infrastructure,
indicators and sightings, and the observables beneath them all — so who did what, through which infrastructure,
spotted by which indicator, is one graph rather than a bundle of separate objects.

## Overview

### Exchanging cyber threat intelligence

STIX 2.1 is the OASIS Standard language for exchanging cyber threat intelligence: a shared way for one team to tell
another about an adversary. The people who work with it are threat intelligence analysts, SOC teams and the sharing
communities — ISACs and vendors — that pass them intelligence. A report describes a threat actor and its motives,
the campaign it runs, the techniques and malware it uses, the infrastructure it controls, the organisations and
countries it targets, and the indicators others can watch for.

What makes it hard is that the intelligence is only as useful as the connections in it. An indicator is a pattern; on
its own it says a domain looks bad. Its value is that it points at malware, which communicates with that domain and
belongs to a campaign attributed to an actor targeting your sector. STIX exchanges exactly these links, as
relationship objects between domain objects, but a bundle of hundreds of JSON objects buries the thread: the answer
is spread across objects, references and timestamps.

Read as a graph, the thread is the data. The sample data shows the shape of a real bundle: Operation Quiet Invoice, a
fictional phishing campaign against a UK building society, run by the threat actor Scarlet Ledger through the
LEDGERFALL intrusion set, with the real ATT&CK attack patterns it uses, the InvoiceDrop dropper and LedgerRAT
implant, the command and control infrastructure, the email, files, processes, domain, addresses and network traffic
observed on the victim's network, and the indicators, sighting and courses of action around them.

### What it helps with

The kinds of question the model answers:

| Problem | How the reference ontology helps |
|---|---|
| A campaign's picture is scattered across actors, techniques, malware, infrastructure and targets | `Campaign` `ATTRIBUTED_TO` its `ThreatActor` and `USES` `AttackPattern`, `Malware` and `Infrastructure`, and `TARGETS` the `Identity`s and `Location`s concerned |
| An indicator fires, and the question is what it means | `Indicator` `INDICATES` the `ThreatActor`, `Campaign`, `Malware` or `Infrastructure` behind it, and is `BASED_ON` the `Observable` its pattern came from |
| Who else has seen this, and where | `Sighting` records `SIGHTING_OF` the indicator, `SEEN_BY` the `Identity` that saw it, and `OBSERVED` the observables involved, with `first_seen`, `last_seen` and `count` |
| Malware arrives as dropper, implant and exfiltration tool with no structure between them | `AttackPattern` `DELIVERS` `Malware`, one `Malware` `DROPS` another, and each `COMMUNICATES_WITH` the domains and addresses it contacts |
| Host and network telemetry needs to join the intelligence | The 18 cyber-observable types are one `Observable` node with `kind` and `value`, and `REFERS_TO` links them, e.g. a domain to the address it resolves to |
| Patching priorities: which vulnerabilities the threats in the feed actually use | `Malware` `EXPLOITS` `Vulnerability`, and `CourseOfAction` `MITIGATES` the vulnerability, the malware or the technique |
| The same adversary appears under several names and guises | `aliases` collects a `ThreatActor`'s other names, and an intrusion set is a `ThreatActor` of `kind` `intrusion-set`, `ATTRIBUTED_TO` the actor behind it |

STIX records what the producer believes. Attribution, and every `INDICATES` link, is a judgement — this simplified
model keeps none of the confidence values or timestamps that qualify it, which the full ontology in the folder above
does carry. Indicators expire (`valid_until`), and observables here are reduced to a kind, a value and a hash, so a
file's size or a process's PID is lost. Relationships carry no properties except `REFERS_TO`'s `via`, so a link
between two objects carries none of its own provenance.

## Ontology

The model is organised around the adversary and the campaign. `ThreatActor` runs `Campaign`s; both `USES`
`AttackPattern`s (the techniques), `Malware` and, for the actor, `Infrastructure`. The campaign `TARGETS`
`Identity`s and `Location`s, malware `EXPLOITS` `Vulnerability`s, and `AttackPattern` `DELIVERS` the malware that
follows it. Around that core sits the detection layer: `Indicator`s `INDICATES` the objects behind them and are
`BASED_ON` `Observable`s; `Sighting`s record where an indicator was seen, by whom, with which observables. The
`Observable` is the join between intelligence and telemetry: infrastructure `CONSISTS_OF` observables, malware
`COMMUNICATES_WITH` them and `HAS_SAMPLE`s of them, and observables `REFERS_TO` each other. `CourseOfAction`
`MITIGATES` the technique, malware or vulnerability.

Four design choices shape it. Kinds are properties, not labels: an intrusion set is a `ThreatActor` with `kind`
`intrusion-set`, a tool is a `Malware` with `kind` `tool`, and the 18 cyber-observable types are one `Observable`
with a `kind` and the `value` that identifies it to a reader. Observed data is folded away: where STIX wraps the
observables seen together, an indicator is `BASED_ON` them directly and a sighting `OBSERVED` them, with when they
were seen as `observed_at`. Structured values are plain values, e.g. an ATT&CK identifier in `external_id`. And
property names are STIX's own — `first_seen`, `is_family` — so the model reads the same as a bundle.

That is the whole model: twelve nodes and 32 relationships, where the full ontology has 43 nodes and 216
relationships. Reports, groupings, notes and opinions, marking definitions and the common properties every STIX
object carries — timestamps, confidence, labels — are in the full model.

### Entities

| Entity | What it represents |
|---|---|
| `ThreatActor` | The adversary: a threat actor, the people or organisation behind malicious activity, or an intrusion set, a cluster of activity believed to come from one actor |
| `Campaign` | A grouping of adversary behaviour: malicious activities or attacks over a period of time against a specific set of targets |
| `AttackPattern` | A way an adversary attempts to compromise targets, e.g. a technique from ATT&CK |
| `Malware` | Malicious code, or a legitimate tool an attacker uses, e.g. a remote access trojan or Rclone; a family groups its instances |
| `Infrastructure` | Systems, software services and associated physical or virtual resources, e.g. command and control |
| `Identity` | An individual, organisation or group, e.g. ACME, Inc., or a class of them |
| `Location` | A geographic location: a region, a civic address, or latitude and longitude |
| `Vulnerability` | A mistake in software that can be directly used to gain access to a system or network |
| `Indicator` | A pattern that can be used to detect suspicious or malicious activity |
| `Sighting` | The belief that something, most often an indicator, was seen |
| `Observable` | Something observed on a network or host: a file, domain name, IP address, URL, email, process or user account |
| `CourseOfAction` | An action taken to prevent an attack, or to respond to one in progress |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `ThreatActor` | `id` | String | The object's STIX identifier, e.g. `threat-actor--…`. Required, and the node's key |
| `ThreatActor` | `kind` | String | Whether the adversary is a `threat-actor` or an `intrusion-set` |
| `ThreatActor` | `name` | String | The actor's name. Required |
| `ThreatActor` | `aliases` | List of strings | The other names the actor is believed to use |
| `ThreatActor` | `types` | List of strings | What kind of actor it is, e.g. `crime-syndicate`, `nation-state` or `hacktivist` |
| `ThreatActor` | `sophistication` | String | The actor's skill or expertise, from the open vocabulary `threat-actor-sophistication-ov`: `none`, `minimal`, `intermediate`, `advanced`, `expert`, `innovator` or `strategic` |
| `ThreatActor` | `primary_motivation` | String | The actor's main motivation, from the open vocabulary `attack-motivation-ov`, e.g. `ideology`, `notoriety` or `revenge` |
| `ThreatActor` | `first_seen` | Zoned datetime | When the actor was first seen |
| `ThreatActor` | `description` | String | More details and context about the actor |
| `Campaign` | `id` | String | The object's STIX identifier, e.g. `campaign--…`. Required, and the node's key |
| `Campaign` | `name` | String | The campaign's name. Required |
| `Campaign` | `objective` | String | The campaign's primary goal, objective or intended effect |
| `Campaign` | `first_seen` | Zoned datetime | When the campaign was first seen |
| `Campaign` | `last_seen` | Zoned datetime | When the campaign was last seen |
| `Campaign` | `description` | String | More details and context about the campaign |
| `AttackPattern` | `id` | String | The object's STIX identifier, e.g. `attack-pattern--…`. Required, and the node's key |
| `AttackPattern` | `name` | String | The pattern's name. Required |
| `AttackPattern` | `external_id` | String | The pattern's identifier in an external catalogue, e.g. ATT&CK's `T1566.001` |
| `AttackPattern` | `kill_chain_phases` | List of strings | The kill chain phases the pattern belongs to, e.g. `initial-access` |
| `AttackPattern` | `description` | String | More details and context about the pattern |
| `Malware` | `id` | String | The object's STIX identifier, e.g. `malware--…`. Required, and the node's key |
| `Malware` | `kind` | String | Whether it is `malware` or a `tool` |
| `Malware` | `name` | String | The malware's or tool's name |
| `Malware` | `types` | List of strings | What it does, e.g. `dropper` or `remote-access-trojan`, or for a tool, `exfiltration` |
| `Malware` | `is_family` | Boolean | Whether the object is a malware family (`true`) or an instance (`false`). Required |
| `Malware` | `capabilities` | List of strings | What the malware can do, from the open vocabulary `malware-capabilities-ov`, e.g. `communicates-with-c2`, `exfiltrates-data` or `steals-authentication-credentials` |
| `Malware` | `first_seen` | Zoned datetime | When the instance or family was first seen |
| `Malware` | `description` | String | More details and context about the malware |
| `Infrastructure` | `id` | String | The object's STIX identifier, e.g. `infrastructure--…`. Required, and the node's key |
| `Infrastructure` | `name` | String | The infrastructure's name. Required |
| `Infrastructure` | `types` | List of strings | What the infrastructure is for, e.g. `command-and-control` or `phishing` |
| `Infrastructure` | `first_seen` | Zoned datetime | When the infrastructure was first seen performing malicious activities |
| `Infrastructure` | `description` | String | More details and context about the infrastructure |
| `Identity` | `id` | String | The object's STIX identifier, e.g. `identity--…`. Required, and the node's key |
| `Identity` | `name` | String | The identity's name. Required |
| `Identity` | `identity_class` | String | The type of entity it describes, from the open vocabulary `identity-class-ov`: `individual`, `group`, `system`, `organization`, `class` or `unknown` |
| `Identity` | `sectors` | List of strings | The sectors the identity belongs to, from the open vocabulary `industry-sector-ov`, e.g. `financial-services` or `government` |
| `Identity` | `description` | String | More details and context about the identity |
| `Location` | `id` | String | The object's STIX identifier, e.g. `location--…`. Required, and the node's key |
| `Location` | `name` | String | The location's name |
| `Location` | `region` | String | The region it describes, from the open vocabulary `region-ov`, e.g. `northern-america` or `western-europe` |
| `Location` | `country` | String | The country it describes |
| `Location` | `city` | String | The city it describes |
| `Vulnerability` | `id` | String | The object's STIX identifier, e.g. `vulnerability--…`. Required, and the node's key |
| `Vulnerability` | `name` | String | The vulnerability's name, usually its CVE identifier, e.g. `CVE-2017-11882` |
| `Vulnerability` | `description` | String | More details and context about the vulnerability |
| `Indicator` | `id` | String | The object's STIX identifier, e.g. `indicator--…`. Required, and the node's key |
| `Indicator` | `name` | String | The indicator's name |
| `Indicator` | `types` | List of strings | What the indicator points to, e.g. `malicious-activity` or `attribution` |
| `Indicator` | `pattern` | String | The detection pattern, e.g. a STIX pattern or a YARA rule. Required |
| `Indicator` | `pattern_type` | String | The pattern language: `stix`, `pcre`, `sigma`, `snort`, `suricata` or `yara`. Required |
| `Indicator` | `valid_from` | Zoned datetime | When the indicator starts being valuable intelligence. Required |
| `Indicator` | `valid_until` | Zoned datetime | When the indicator stops being valuable intelligence |
| `Indicator` | `description` | String | More details and context about the indicator |
| `Sighting` | `id` | String | The object's STIX identifier, e.g. `sighting--…`. Required, and the node's key |
| `Sighting` | `first_seen` | Zoned datetime | The start of the window during which the sighted object was seen |
| `Sighting` | `last_seen` | Zoned datetime | The end of the window during which the sighted object was seen |
| `Sighting` | `count` | Integer | How many times the object was seen, from 0 to 999,999,999 |
| `Sighting` | `description` | String | More details and context about the sighting |
| `Observable` | `id` | String | The observable's STIX identifier, e.g. `file--…`. Required, and the node's key |
| `Observable` | `kind` | String | The observable's type: `artifact`, `autonomous-system`, `directory`, `domain-name`, `email-addr`, `email-message`, `file`, `ipv4-addr`, `ipv6-addr`, `mac-addr`, `mutex`, `network-traffic`, `process`, `software`, `url`, `user-account`, `windows-registry-key` or `x509-certificate` |
| `Observable` | `value` | String | What identifies the observable to a reader: the value of an address, domain or URL, a file's name, a process's command line, an email's subject or an account's login |
| `Observable` | `sha256` | String | The SHA-256 hash of a file or artifact |
| `Observable` | `observed_at` | Zoned datetime | When the observable was first observed, or created |
| `CourseOfAction` | `id` | String | The object's STIX identifier, e.g. `course-of-action--…`. Required, and the node's key |
| `CourseOfAction` | `name` | String | The course of action's name. Required |
| `CourseOfAction` | `description` | String | More details and context about the course of action |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `ATTRIBUTED_TO` | `Campaign` → `ThreatActor` | The adversary believed to run the campaign |
| `ATTRIBUTED_TO` | `ThreatActor` → `ThreatActor` | The threat actor believed to be behind an intrusion set |
| `USES` | `ThreatActor` → `AttackPattern` | A technique the adversary uses |
| `USES` | `ThreatActor` → `Malware` | Malware or a tool the adversary uses |
| `USES` | `ThreatActor` → `Infrastructure` | Infrastructure the adversary uses or owns |
| `USES` | `Campaign` → `AttackPattern` | A technique used in the campaign |
| `USES` | `Campaign` → `Malware` | Malware or a tool used in the campaign |
| `USES` | `Malware` → `AttackPattern` | A technique the malware carries out |
| `USES` | `Malware` → `Infrastructure` | Infrastructure the malware uses, e.g. the command and control server it beacons to |
| `DROPS` | `Malware` → `Malware` | Malware or a tool that this one installs on the victim's system |
| `DELIVERS` | `AttackPattern` → `Malware` | Malware the technique delivers, e.g. a phishing attachment |
| `TARGETS` | `Campaign` → `Identity` | An organisation, sector or person the campaign targets |
| `TARGETS` | `Campaign` → `Location` | A country or region the campaign targets |
| `TARGETS` | `ThreatActor` → `Identity` | An organisation, sector or person the adversary targets |
| `EXPLOITS` | `Malware` → `Vulnerability` | A vulnerability the malware exploits |
| `LOCATED_AT` | `ThreatActor` → `Location` | Where the threat actor is based |
| `LOCATED_AT` | `Identity` → `Location` | Where the organisation or person is |
| `INDICATES` | `Indicator` → `ThreatActor` | Matching the indicator points to activity by the adversary |
| `INDICATES` | `Indicator` → `Campaign` | Matching the indicator points to the campaign |
| `INDICATES` | `Indicator` → `Malware` | Matching the indicator points to the malware or tool |
| `INDICATES` | `Indicator` → `Infrastructure` | Matching the indicator points to the infrastructure |
| `BASED_ON` | `Indicator` → `Observable` | An observable the indicator's pattern was derived from |
| `SIGHTING_OF` | `Sighting` → `Indicator` | The indicator that was seen. Exactly one per sighting |
| `SEEN_BY` | `Sighting` → `Identity` | The organisation where the sighting was made |
| `OBSERVED` | `Sighting` → `Observable` | An observable seen as part of the sighting |
| `HAS_SAMPLE` | `Malware` → `Observable` | A file or artifact that is a sample of the malware |
| `COMMUNICATES_WITH` | `Malware` → `Observable` | A domain, address or URL the malware contacts |
| `CONSISTS_OF` | `Infrastructure` → `Observable` | A domain, address or other observable that is part of the infrastructure |
| `REFERS_TO` | `Observable` → `Observable` | One observable refers to another, e.g. a domain resolves to an address, or a process runs a file |
| `MITIGATES` | `CourseOfAction` → `AttackPattern` | The course of action prevents or responds to the technique |
| `MITIGATES` | `CourseOfAction` → `Malware` | The course of action prevents or responds to the malware or tool |
| `MITIGATES` | `CourseOfAction` → `Vulnerability` | The course of action remediates the vulnerability |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `REFERS_TO` | `via` | String | The STIX reference property the link comes from, e.g. `resolves_to_refs`, `from_ref`, `to_refs`, `body_raw_ref`, `parent_directory_ref`, `image_ref`, `parent_ref`, `opened_connection_refs`, `creator_user_ref`, `src_ref`, `dst_ref` or `belongs_to_ref` |
