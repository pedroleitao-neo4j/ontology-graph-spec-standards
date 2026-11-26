# LKIF Core 1.1

![LKIF Core 1.1 simplified ontology](model.svg)

`Legal`

See what the law requires of whom: sources bear norms, agents hold them and play roles under them, and the actions
that make law and the statements that communicate it link the two — legal knowledge read as one network of law,
parties and what they do.

## Overview

### Making legal knowledge computable

Legal knowledge engineers, compliance system builders and e-government projects all face the same job: turn law —
statutes, contracts, precedents, the lot — into something a computer can hold and a person can query. LKIF Core is
the core legal ontology of the Legal Knowledge Interchange Format, developed in the European ESTRELLA project by the
Universities of Amsterdam and Bologna and Fraunhofer FOKUS. It covers the concepts legal knowledge is built on:
norms and the sources that bear them, legal persons and public bodies, legal and social roles, actions and
statements, and the commonsense layers beneath.

What makes the job hard is that the law's pieces only mean anything together. A norm is held by an agent, who plays
a role that exists only under some source, in a context created by an action, which itself relied on other norms and
statements. A statute means one thing as the output of an enactment and another as the context of a lease. Every
question worth asking — who is bound, under what, by what chain of events — runs across those layers at once.

That is a graph: sources bearing norms, agents holding and playing, actions performed and resulting, statements
made and addressed. The sample data shows the shape: a parliament enacts a statute bearing three norms on landlords
and tenants, a landlord and a tenant play their roles under a lease, and the tenant's notice of disrepair leads to
the landlord's repairs.

### What it helps with

The simplified model keeps the seven kinds of thing LKIF Core models law with:

| Problem | How the reference ontology helps |
|---|---|
| What a statute, contract or precedent demands | A `LegalSource` `CONTAINS` the `Norm`s it bears, each with its `kind` — `Obligation`, `Permission`, `Prohibition` or `Right` — and the `behaviour` it qualifies, e.g. paying the rent |
| Who a norm binds, and who issued it | An `Agent` `HOLDS` each norm: the body that issued it, or a party it binds |
| What role each party plays, and under what | An `Agent` `PLAYS` a `Role` that is `IN_CONTEXT_OF` the source it exists under, e.g. tenant under a lease |
| How law gets made and changed | An `Action` is `PERFORMED_BY` an agent, `REQUIRES` the norms and statements it relies on, and `RESULTS_IN` the statute, notice or object it creates |
| What was said, by whom and to whom | An `Agent` `MAKES` a `Statement`; the statement is `ADDRESSED_TO` other agents and `STATES` the legal source whose content it declares or promises |
| Who belongs to an organisation | `HAS_MEMBER` links an organisation to its members, persons and organisations alike |
| When something happened | Each `Action` carries the `date` it took place, so a chain of actions can be read in order |

The model trades depth for usability. LKIF Core's deep class hierarchies are collapsed into one `kind` property per
node, so a `LimitedCompany` is an `Agent` with a kind, not six labels deep. The Hohfeldian distinctions between
liberties, claims, powers and immunities are not kept: a right is one kind of norm. A norm's behaviour is a string,
not a node that can be compared with other behaviours, and the commonsense layers — evidence and exceptions, places,
ordered time, parthood — are left out. For questions that need those, the full ontology is the one to use.

## Ontology

The model has two anchors. The law layer is the `LegalSource` and the `Norm`s it `CONTAINS`: what the law is and
what it demands. The party layer is `Agent` and `Role`: who the law is about, and the parts they play under it.
Between them sit the `Action` — performed by an agent, requiring norms and statements, resulting in sources,
statements and objects — and the `Statement` — made by one agent, addressed to others, stating a source. An `Object`
is the physical thing an action involves, e.g. the dwelling being repaired.

The key design choice is that kinds are properties, not labels. LKIF Core's hierarchies, e.g. `LimitedCompany` under
`Company` under `LegalPerson` under `Organisation` under `Agent`, become one label and a `kind`, so every agent can
be found with one pattern. In the same spirit, a norm's behaviour is a value on it rather than a node it qualifies,
a statement states its legal source directly rather than the expression the source bears, a statement's written
medium is a `medium` property, and an action's place in time is a single `date` rather than an ordered temporal
occurrence. A `name` is added to every node, which LKIF Core itself does not give individuals.

On scope: everything here is behavioural law — norms, roles, actions, statements. The full ontology's 158 nodes and
138 relationships also cover propositions, beliefs and intentions, processes and plans, places, time and parthood;
this view has 7 nodes and 15 relationships and leaves those layers to it.

### Entities

| Entity | What it represents |
|---|---|
| `LegalSource` | A source of law: a statute, regulation, code, contract, treaty, precedent or the like, which bears the norms that hold under it |
| `Norm` | A statement that some behaviour is obliged, allowed or disallowed, or that someone has a right; in LKIF Core every obligation and prohibition is also a permission |
| `Agent` | A natural person, or an organisation such as a company, public body or legislature |
| `Role` | A role an agent plays in some context, e.g. landlord or tenant under a lease |
| `Action` | Something an agent does: an act of law such as an enactment, a decision, a speech act such as giving notice, or any other action |
| `Statement` | Something an agent communicates to others: a written statement such as a bill or a notice, a promise, a declaration or an assertion |
| `Object` | A physical thing actions involve, e.g. a dwelling |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `LegalSource` | `uri` | String | The IRI of the legal source |
| `LegalSource` | `name` | String | What the legal source is called, e.g. the title of a statute |
| `LegalSource` | `kind` | String | The kind of legal source: `Statute`, `Regulation`, `Code`, `Contract`, `Directive`, `Decree`, `Treaty`, `Precedent`, `CustomaryLaw`, `LegalDoctrine`, `CodeOfConduct`, `Resolution`, `InternationalAgreement` or `SoftLaw` |
| `Norm` | `uri` | String | The IRI of the norm |
| `Norm` | `name` | String | A short statement of the norm |
| `Norm` | `kind` | String | Whether the norm obliges, permits or prohibits its behaviour, or grants a right: `Obligation`, `Permission`, `Prohibition` or `Right` |
| `Norm` | `behaviour` | String | The behaviour the norm qualifies, e.g. paying the rent |
| `Agent` | `uri` | String | The IRI of the agent |
| `Agent` | `name` | String | What the agent is called |
| `Agent` | `kind` | String | The kind of agent: `NaturalPerson`, `LegislativeBody`, `PublicBody`, `Company`, `LimitedCompany`, `PublicLimitedCompany`, `Corporation`, `Foundation`, `Association`, `CoOperative`, `Society` or `Organisation` |
| `Role` | `uri` | String | The IRI of the role |
| `Role` | `name` | String | What the role is called, e.g. tenant |
| `Role` | `kind` | String | The kind of role: `LegalRole`, `SocialLegalRole`, `ProfessionalLegalRole`, `SocialRole` or `PersonRole` |
| `Action` | `uri` | String | The IRI of the action |
| `Action` | `name` | String | What the action was |
| `Action` | `kind` | String | The kind of action: `Action`, `ActOfLaw`, `Decision`, `Assignment`, `Delegation`, `Mandate`, `LegalSpeechAct` or `SpeechAct` |
| `Action` | `date` | Date | The day the action took place |
| `Statement` | `uri` | String | The IRI of the statement |
| `Statement` | `name` | String | What the statement is, e.g. a notice of disrepair |
| `Statement` | `kind` | String | The kind of statement: `StatementInWriting`, `Promise`, `Declaration` or `Assertion` |
| `Statement` | `medium` | String | What the statement was written on or delivered by, e.g. a letter |
| `Object` | `uri` | String | The IRI of the object |
| `Object` | `name` | String | What the object is |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `CONTAINS` | `LegalSource` → `Norm` | A norm the legal source bears |
| `HOLDS` | `Agent` → `Norm` | A norm the agent holds: the body that issued it, or a party it binds |
| `HAS_MEMBER` | `Agent` → `Agent` | A member of the organisation, e.g. a member of a legislature |
| `PLAYS` | `Agent` → `Role` | A role the agent plays |
| `IN_CONTEXT_OF` | `Role` → `LegalSource` | The legal source the role exists under, e.g. the lease a tenant is tenant under |
| `PERFORMED_BY` | `Action` → `Agent` | The agent that performed the action. Exactly one per action |
| `REQUIRES` | `Action` → `Norm` | A norm the action depends on, e.g. a permission it exercises |
| `REQUIRES` | `Action` → `Statement` | A statement the action depends on, e.g. the bill an enactment passes |
| `RESULTS_IN` | `Action` → `LegalSource` | A legal source the action creates, e.g. the statute an enactment makes |
| `RESULTS_IN` | `Action` → `Statement` | A statement the action creates, e.g. the notice a tenant gives |
| `RESULTS_IN` | `Action` → `Object` | An object the action creates or changes |
| `INVOLVES` | `Action` → `Object` | An object that takes part in the action |
| `MAKES` | `Agent` → `Statement` | A statement the agent makes, as its author |
| `ADDRESSED_TO` | `Statement` → `Agent` | An agent the statement is addressed to |
| `STATES` | `Statement` → `LegalSource` | The legal source whose content the statement states, declares or promises, e.g. the statute a bill proposes |
