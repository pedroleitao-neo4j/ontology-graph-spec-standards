# ODRL 2.2

![ODRL 2.2 simplified ontology](model.svg)

`Legal`

State what may and may not be done with content, data and services, and what must be done in return — permissions,
prohibitions and duties read together as one graph of policies, assets, parties and limits, so a licence can be checked
where it is used rather than read by a person.

## Overview

### Licensing digital content and data

ODRL is the W3C's Open Digital Rights Language: a machine-readable way to state the terms on which content, data and
services are shared. The people who work in this field are rights and licensing managers at record labels, publishers,
image libraries and data providers; platform engineers who have to enforce the terms at the point of use; and
compliance teams who have to answer for what was allowed when. They negotiate the same shapes of deal again and again —
a catalogue-wide set of rules, an offer to the world, an agreement with one service — each with its limits and its
obligations.

What makes it hard is that the terms of a deal never sit in one place. A permission to stream an album comes with a
geographic limit, a date limit, a duty to pay per stream, a duty to attribute the artist, a consequence if payment is
missed and a prohibition on commercialising the work. Those clauses live in contracts, schedules and emails, and the
question a platform actually needs answered — may this service play this track in this country today — has to be
assembled by hand from all of them.

The answers lie in connections, because a policy already is a small graph: rules held by a policy, each targeting an
asset, granted to and by parties, limited by constraints, and carrying duties that are rules of their own. Stated that
way, one query answers what a party may do with an asset, and what it costs them.

### What it helps with

The reference ontology helps with the questions that come up when rights are stated as data:

| Problem | How the reference ontology helps |
|---|---|
| The terms of a deal are scattered across contracts, schedules and emails, and no one can list what one service may do with one catalogue | A `Policy` holds its rules in one place: `HAS_RULE` permissions, prohibitions and duties, each `TARGETS` the `Asset` it covers |
| The same limits recur in every deal, and are negotiated and recorded again each time | `INHERITS_FROM` lets an `Agreement` reuse the rules of the `Offer` it came from, and the offer a catalogue-wide `Set`, so shared terms are stated once |
| What a party may do, must do and must not do are separate clauses, and only a lawyer can assemble them | `Rule.kind` with `ASSIGNER` and `ASSIGNEE` gather one party's permissions, prohibitions and duties into a single pattern |
| Rights are limited by territory, date, device or payment, and the limits live in the small print | `CONSTRAINED_BY` hangs a `Constraint` off a rule, comparing a `leftOperand` with a `rightOperand` — spatial eq the EU, dateTime lteq 2027-12-31 — and logical constraints combine several |
| Permissions come with strings attached: pay per stream, attribute the artist, or a remedy follows a breach | `REQUIRES`, `CONSEQUENCE` and `REMEDY` link duties to the rules they serve, so a permission's conditions and a prohibition's penalties are explicit |
| Catalogues are albums and tracks, and parties are labels and sublabels, and licences must cover both at once | `PART_OF` links a track to its album and `MEMBER_OF` a label to its group, with `isCollection` marking the collections |
| Terms must be checked automatically, at the point of use | Every term is a node, relationship or value, so what a service may do with an album is one query over the graph |

This is a model for stating and checking terms, not for enforcing or interpreting them. It records what a policy says;
whether a party has complied, and what a court would make of it, is outside it. Where a permission and a prohibition
clash, the `conflict` property says which wins — `perm`, `prohibit` or `invalid` — but choosing it is the drafter's
job. It is also a simplified view: refinements of actions, assets and parties, and terms attached to a policy rather
than to each of its rules, are in the full ontology in the folder above. Every policy should still get a lawyer's eye.

## Ontology

The model is organised around the policy. A `Policy` holds `Rule`s; each rule is about one action on a target `Asset`;
and `Party`s stand around it as assigner and assignee, or in one of ODRL's other functions. `Constraint`s limit a rule,
and link to each other where a logical constraint combines several. Assets and parties form collections of their own
through `PART_OF` and `MEMBER_OF`.

Three design choices shape it. Kinds are properties, not labels: a policy's subclass — `Offer`, `Agreement` — is its
`kind`, and a rule's `Permission`, `Prohibition` or `Duty` is its, so each node has one label and a query for every
rule of a policy is a single pattern. Vocabulary terms are values, not nodes: ODRL's 63 actions, its operators and its
left operands are individuals that data refers to by IRI; here they are values by their ODRL names, e.g. a rule's
`action` is `stream` and a constraint's `operator` is `lteq`. And ODRL's twelve party functions, from
`compensatedParty` to `trackingParty`, are one `INVOLVES` relationship that names the function, while the assigner and
assignee, which every policy and rule has, keep their own relationships.

Duties are rules of their own, which is what lets a duty be the condition of a permission (`REQUIRES`), the consequence
of another duty failing (`CONSEQUENCE`) or the remedy of a broken prohibition (`REMEDY`). The full ontology, in the
folder above, adds refinements, the deprecated scopes and the links between actions; every node, property and
relationship here records what it stands for there.

### Entities

| Entity | What it represents |
|---|---|
| `Policy` | A group of rules over assets: an `Offer` proposed by an assigner, an `Agreement` granted to an assignee, or a `Set` that states rules without saying to whom they apply |
| `Rule` | A permission, prohibition or duty of a policy, about one action on a target asset. A duty can also be the condition of a permission, the consequence of a failing duty, or the remedy of a broken prohibition |
| `Asset` | A resource the rules are about, or a collection of them: a work, a data set, a service |
| `Party` | A person, organisation or group that rules are granted to, imposed on or otherwise involved in |
| `Constraint` | A condition limiting a rule, comparing a left operand with a value, e.g. spatial eq the EU; or, as a logical constraint, combining other constraints |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Policy` | `uri` | String | The IRI of the policy |
| `Policy` | `kind` | String | The kind of policy: `Set`, `Offer`, `Agreement`, `Request`, `Ticket`, `Assertion` or `Privacy`. Every policy has one |
| `Policy` | `profile` | String | The IRI of the ODRL profile the policy conforms to, if it uses one |
| `Policy` | `conflict` | String | How a clash between a permission and a prohibition is resolved: `perm`, `prohibit` or `invalid` |
| `Rule` | `uri` | String | The IRI of the rule |
| `Rule` | `kind` | String | Whether the rule permits, prohibits or obliges its action: `Permission`, `Prohibition` or `Duty`. Every rule has one |
| `Rule` | `action` | String | The action the rule is about, by its ODRL name, e.g. `play`, `stream`, `distribute` or `compensate`. Exactly one per rule |
| `Asset` | `uri` | String | The IRI of the asset |
| `Asset` | `name` | String | What the asset is called |
| `Asset` | `identifier` | String | An identifier of the asset other than its IRI, e.g. an ISRC or UPC |
| `Asset` | `isCollection` | Boolean | Whether the asset is a collection of other assets, its parts |
| `Party` | `uri` | String | The IRI of the party |
| `Party` | `name` | String | What the party is called |
| `Party` | `identifier` | String | An identifier of the party other than its IRI, e.g. an LEI |
| `Party` | `isCollection` | Boolean | Whether the party is a group of other parties, its members |
| `Constraint` | `uri` | String | The IRI of the constraint |
| `Constraint` | `leftOperand` | String | What is compared, by its ODRL name, e.g. `dateTime`, `spatial` or `payAmount` |
| `Constraint` | `operator` | String | How the left operand is compared with the value: `eq`, `gt`, `gteq`, `lt`, `lteq`, `neq`, `hasPart`, `isA`, `isAllOf`, `isAnyOf`, `isNoneOf` or `isPartOf`; or, for a logical constraint, how its operands combine: `or`, `and`, `xone` or `andSequence`. Every constraint has one |
| `Constraint` | `rightOperand` | String | The value compared with, e.g. 2027-12-31 or the IRI of a place |
| `Constraint` | `dataType` | String | The datatype of the value, e.g. xsd:date, if it isn't a string |
| `Constraint` | `unit` | String | The unit of the value, e.g. the IRI of a currency |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `HAS_RULE` | `Policy` → `Rule` | A permission, prohibition or duty of the policy; the rule's kind says which |
| `INHERITS_FROM` | `Policy` → `Policy` | The policy includes the rules of the policy it inherits from |
| `HAS_POLICY` | `Asset` → `Policy` | A policy that applies to the asset |
| `REQUIRES` | `Rule` → `Rule` | A duty that must be fulfilled for the permission to be exercised |
| `CONSEQUENCE` | `Rule` → `Rule` | A duty that applies if the duty is not fulfilled |
| `REMEDY` | `Rule` → `Rule` | A duty that applies if the prohibition is broken |
| `TARGETS` | `Rule` → `Asset` | The asset the rule's action is performed on |
| `ASSIGNER` | `Policy` → `Party` | The party that issues the policy, e.g. the rights holder making an offer |
| `ASSIGNEE` | `Policy` → `Party` | The party the policy is granted to |
| `ASSIGNER` | `Rule` → `Party` | The party that issues the rule |
| `ASSIGNEE` | `Rule` → `Party` | The party the rule is granted to, or imposed on |
| `INVOLVES` | `Rule` → `Party` | Another part a party plays in a duty, e.g. the party paid, or the party to be credited; the `function` property names it |
| `CONSTRAINED_BY` | `Rule` → `Constraint` | A condition that must hold for the rule to apply |
| `HAS_OPERAND` | `Constraint` → `Constraint` | A constraint a logical constraint combines |
| `PART_OF` | `Asset` → `Asset` | The collection the asset belongs to, e.g. the album of a track |
| `MEMBER_OF` | `Party` → `Party` | The group the party belongs to |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `INVOLVES` | `function` | String | The function of the party, by its ODRL name: `attributedParty`, `attributingParty`, `compensatedParty`, `compensatingParty`, `consentedParty`, `consentingParty`, `contractedParty`, `contractingParty`, `informedParty`, `informingParty`, `trackedParty` or `trackingParty`. Required |
