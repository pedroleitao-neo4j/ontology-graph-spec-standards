# LegalRuleML 1.0

![LegalRuleML 1.0 simplified ontology](model.svg)

`Legal`

Turn acts and regulations into a graph of rules: who must do what, which section says so, which rule wins when two
conflict, and what happens when one is broken — questions that only answer themselves when rules, their sources and
the parties that bear them are read as one network.

## Overview

### Legal rules and the texts they come from

Legislative drafters, legal knowledge engineers and compliance analysts all do the same work in different words: take
the text of an act or a regulation and work out what it actually requires. A single duty — a tenant must pay the rent
— turns out to be several facts at once. It comes from a section of an act, issued by a parliament, holding in a
jurisdiction. It falls on whoever is the tenant, not on any one named person. A later section can override it, and
breaching it triggers a penalty stated elsewhere in the same act.

LegalRuleML, an OASIS standard from 2021, is a language for exactly this: the rules legal texts give rise to, the
obligations, permissions, prohibitions and rights inside them, the strengths that resolve conflicts between them, and
the sources, authorities, jurisdictions and parties the rules are stated in and hold for. It is a companion to Akoma
Ntoso: where Akoma Ntoso marks up the documents, LegalRuleML marks up the rules found in them.

The hard part is that no rule stands alone. Whether a duty holds depends on which section it came from, whether a
stronger rule overrides it, whether it is in force on the date in question, and who bears it. Those are connections
between statements, sources, norms and figures — the shape of a graph, not a row in a table.

### What it helps with

The simplified model keeps the eight kinds of thing a LegalRuleML document is about:

| Problem | How the reference ontology helps |
|---|---|
| Which section of which act a rule comes from | Each `Statement` is `BASED_ON` a `LegalSource` with its citation `reference` and `referenceSystem`, and the `Document` `HAS_SOURCE` every text it models |
| Who must, may or must not do something | A prescriptive `Statement` `EXPRESSES` a `Norm` whose `kind` is the obligation, permission, prohibition or right; `BEARER` names the `Figure` it falls on and `AUXILIARY_PARTY` who it is towards, e.g. the landlord the tenant must pay |
| Which rule wins when two conflict | One `Statement` `OVERRIDES` another, and each statement's `strength` — `strict`, `defeasible` or `defeater` — says whether it can be displaced at all |
| What happens when a rule is broken | The prescriptive statement is `REPAIRED_BY` the penalty statement that applies on breach |
| Whether a rule is in force on a date | `status`, `statusChange` and `statusDate` on the `Statement` record the legal status and when it starts or ends |
| Where a rule holds, and who issued it | Each statement `APPLIES_IN` a `Jurisdiction` and is `ISSUED_BY` an `Authority`, e.g. a parliament or a court |
| Who drafted the rules, and who plays the parts in them | An `Agent` `CONTRIBUTED_TO` each statement with a `role` of `Author` or `Editor`, and each `Figure` is `PLAYED_BY` the agents that fill it, e.g. a tenant by name |

The model records what the rules say, not what they mean in a concrete case. Overrides are only those the modeller
marked; a court may read the priorities differently. Applying a norm to a set of facts needs reasoning the graph does
not do. Two statements `ALTERNATIVE_TO` each other record that one source has two readings, not which reading is
right. Every answer here is a starting point for a lawyer, not a determination.

## Ontology

The model is organised around the `Statement`, in three areas. Documents and sources: a `Document` holds the
statements and `HAS_SOURCE` the legal texts they were modelled from. Rules and norms: a statement's `kind` says
whether it prescribes, defines, states a fact or penalises, and a prescriptive one `EXPRESSES` a `Norm` — the
obligation, permission, prohibition or right it gives rise to. Parties and authorities: a norm falls on a `Figure`
such as the tenant, a figure is `PLAYED_BY` an `Agent`, and each statement has its `Authority`, `Jurisdiction` and
`LegalSource` around it.

Three design choices shape it. Kinds and values are properties, not separate nodes: a statement's subclass is its
`kind`, and its strength, legal status and plain-language paraphrase are values on it, so every rule is one node with
everything on it. The metamodel's collections and associations are flattened: instead of an `Association` carrying a
source, authority or jurisdiction to the statements it targets, each statement has its own `BASED_ON`, `ISSUED_BY`
and `APPLIES_IN`. Conflicts are relationships, not reified nodes: one statement simply `OVERRIDES` another, and a
rule is `REPAIRED_BY` its penalty.

Two limits on scope are worth knowing. The link from a rule to the norm it expresses is made explicit here, where the
standard leaves it inside the rule's formula. And the rule logic itself — the RuleML formulas, atoms and terms — is
left out, apart from the terms a norm names as its bearer and auxiliary party, which become figures. The full
ontology has 84 nodes and 64 relationships; this view has 8 nodes and 14.

### Entities

| Entity | What it represents |
|---|---|
| `Document` | A LegalRuleML document: the rules modelled from one or more legal texts, with their metadata |
| `LegalSource` | A legal text, or a part of one, that statements are drawn from, e.g. a section of an act, with the reference that identifies it in a citation system |
| `Statement` | A statement of a document: a prescriptive rule that gives rise to a norm, a constitutive rule that defines a term, a fact, or a penalty for breaking another rule |
| `Norm` | A deontic specification: an obligation, permission, prohibition or right a rule gives rise to, or the violation or compliance of one |
| `Figure` | A function in the law that norms are borne by, e.g. the tenant or the landlord |
| `Agent` | A person or organisation: one that plays a figure, or one that drafted the rules |
| `Authority` | A person or organisation with the power to create, endorse or enforce legal norms |
| `Jurisdiction` | A geographic area or subject matter over which an authority applies its legal power |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Document` | `uri` | String | The IRI of the document |
| `Document` | `name` | String | What the document models, e.g. the act its rules come from |
| `LegalSource` | `uri` | String | The IRI of the legal source |
| `LegalSource` | `name` | String | What the source is called, e.g. Section 30 |
| `LegalSource` | `reference` | String | The identifier of the source in its citation system, e.g. an act and section |
| `LegalSource` | `referenceSystem` | String | The name of the citation system the reference belongs to |
| `Statement` | `uri` | String | The IRI of the statement |
| `Statement` | `name` | String | A short name for the statement |
| `Statement` | `kind` | String | The kind of statement: `Prescriptive`, `Constitutive`, `Factual` or `Penalty` |
| `Statement` | `strength` | String | How the rule stands up to rebuttal: `strict`, it cannot be defeated; `defeasible`, a stronger rule can override it; `defeater`, it only blocks other rules |
| `Statement` | `status` | String | The legal status the statement has: `Applicable`, `Efficacious` or `InForce` |
| `Statement` | `statusChange` | String | Whether the status starts or ends at `statusDate`: `Starts` or `Ends` |
| `Statement` | `statusDate` | Date | When the status starts or ends |
| `Statement` | `paraphrase` | String | The statement in plain language |
| `Statement` | `comment` | String | A comment on the statement |
| `Statement` | `template` | String | A template the statement follows, with placeholders for its terms |
| `Norm` | `uri` | String | The IRI of the norm |
| `Norm` | `name` | String | What the norm requires or allows, in a few words |
| `Norm` | `kind` | String | The kind of norm: `Obligation`, `Permission`, `Prohibition`, `Right`, `Violation`, `Compliance` or `SuborderList` |
| `Figure` | `uri` | String | The IRI of the figure |
| `Figure` | `name` | String | The function, e.g. tenant |
| `Agent` | `uri` | String | The IRI of the agent |
| `Agent` | `name` | String | What the agent is called |
| `Authority` | `uri` | String | The IRI of the authority |
| `Authority` | `name` | String | What the authority is called, e.g. a parliament or a court |
| `Jurisdiction` | `uri` | String | The IRI of the jurisdiction |
| `Jurisdiction` | `name` | String | What the jurisdiction is called, e.g. a state or country |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `CONTAINS` | `Document` → `Statement` | A statement of the document |
| `HAS_SOURCE` | `Document` → `LegalSource` | A legal source the document models |
| `QUALIFIED_BY` | `Document` → `Norm` | A norm that holds for every statement of the document, e.g. a right that frames them |
| `BASED_ON` | `Statement` → `LegalSource` | The legal source the statement is drawn from |
| `ISSUED_BY` | `Statement` → `Authority` | The authority that issued the rule |
| `APPLIES_IN` | `Statement` → `Jurisdiction` | The jurisdiction the rule holds in |
| `EXPRESSES` | `Statement` → `Norm` | The norm the statement gives rise to, or states |
| `OVERRIDES` | `Statement` → `Statement` | The statement prevails over the other where both apply |
| `REPAIRED_BY` | `Statement` → `Statement` | The penalty that applies when the prescriptive statement is breached |
| `ALTERNATIVE_TO` | `Statement` → `Statement` | The statement is another reading of the same legal source as the other |
| `BEARER` | `Norm` → `Figure` | The figure the norm is on: who must, may or must not act, or who holds the right |
| `AUXILIARY_PARTY` | `Norm` → `Figure` | The figure the norm is towards, e.g. the landlord the tenant must pay |
| `PLAYED_BY` | `Figure` → `Agent` | An agent who plays the figure, e.g. a tenant by name |
| `CONTRIBUTED_TO` | `Agent` → `Statement` | The agent had a part in writing the statement |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `CONTRIBUTED_TO` | `role` | String | The agent's part: `Author` or `Editor` |
