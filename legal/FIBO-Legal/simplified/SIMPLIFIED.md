# FIBO legal modules

![FIBO legal modules simplified ontology](model.svg)

`Legal`

See who is bound to whom, by which contract and under which law — parties, terms and the rights and obligations they
confer, read as one graph, so what each side of an agreement owes and is owed can be listed straight from the model
instead of dug out of the wording.

## Overview

### Contracts and the law around financial parties

FIBO, the Financial Industry Business Ontology, is the EDM Council's formal model of the financial industry: the
instruments, entities and processes the industry runs on, written as OWL ontologies that banks, regulators, data
vendors and consultants use for data governance, risk management and reporting. Its legal modules cover what financial
agreements and the law around them are built on: legal entities and the people who act for them, contracts and their
terms, the rights and obligations agreements and laws confer, and the jurisdictions everything is organised under.

What makes it hard is that the substance of an agreement lives in its wording. A master services agreement names its
parties by the roles they play — supplier, customer — commits each of them to something, gates a commitment on a
condition precedent, gives each side rights that the other side's obligations answer, and sits under a governing law
while its parties sit under the laws they were incorporated in. None of that is visible unless the parties, the terms,
the rights and the law are held together.

The answers lie in connections, because a contract read as a graph is exactly that: parties linked in roles, terms
linked to the contract, rights and obligations conferred by the contract and by the law, each held by a party, each
right implying the obligation that answers it. Around it, entities are organised in jurisdictions, where laws are in
force.

### What it helps with

The reference ontology helps with the questions that come up when agreements are managed as data:

| Problem | How the reference ontology helps |
|---|---|
| What each side of a contract owes and is owed is buried in the terms | `HAS_TERM` brings a `Contract`'s terms out as `ContractTerm` nodes, and `CONFERS` to `LegalConstruct`s `HELD_BY` each party lists the rights and obligations side by side |
| A right is only half the story: someone else has to answer it | `IMPLIES` links a right to the obligation of another party that answers it, so the pairs are explicit |
| Some obligations only bite once a condition is met | `CONDITION_FOR` links a condition precedent to the commitment it gates |
| Parties play named roles — supplier, customer, borrower — and the link between contract and party is easy to lose | `HAS_PARTY` goes straight from the contract to the `LegalEntity` or `Person`, with `role` and `roleName` on the relationship naming the part they play |
| Companies are organised under one law and contracts governed by another, and the two are easy to mix up | `ORGANIZED_IN` and `GOVERNED_BY` to `Jurisdiction`, and `HAS_IN_FORCE` from the jurisdiction to the `Law`s it enforces, keep them apart |
| Legal entities and contracts come in kinds — special purpose vehicles, master agreements — and a label per kind buries the common shape | `kind` on `LegalEntity` and `Contract` names the subclass, e.g. `SpecialPurposeVehicle` or `MasterAgreement`, with one label per node |
| Contracts take effect, run for a term and are signed on a date, and none of it is where the querying is done | `executionDate`, `effectiveDate`, `duration` and `isAssignable` sit on the `Contract` |

The model records what a contract and a law say; whether they are enforceable, and against whom, is for lawyers. It is
a deliberately small view of FIBO's legal modules — seven nodes where the full ontology has 387 — so anything beyond
parties, contracts, terms, rights and jurisdictions, e.g. identity documents, licences and powers of attorney, needs
the full model in the folder above. Where a contract is several kinds at once, e.g. bilateral and written, `kind` holds
the most specific one. And places are names here — a jurisdiction's `region`, an address's `city`, a person's
`citizenship` — not nodes, so anything that turns on geography, such as where two entities overlap, is out of reach.

## Ontology

The model is organised around the contract. On one side are the parties: a `LegalEntity` or a `Person`, each linked by
`HAS_PARTY` in a named role. On the other are the `ContractTerm`s it is made of and the `LegalConstruct`s — rights,
obligations and capacities — it `CONFERS`, each `HELD_BY` a party and, where a right has an answering obligation,
`IMPLIES` it. Around the contract stand the `Jurisdiction` it is `GOVERNED_BY`, the one each entity is `ORGANIZED_IN`,
and the `Law`s each jurisdiction `HAS_IN_FORCE`, which confer constructs of their own.

Three design choices shape it. Party roles sit on the relationship: FIBO has the contract point at a role the party
plays, e.g. `ContractPrincipal` or `Counterparty`; here `HAS_PARTY` goes straight to the party, with `role` for the
FIBO role and `roleName` for the contract's own name for it, e.g. Supplier. Names, identifiers and addresses are
values: FIBO makes a legal name an `OrganizationName`, a registration number an `OrganizationIdentifier` in a scheme,
and an address a node of its own; here they are properties of the entity or person, and the same goes for dates of
birth, citizenship and a contract's dates and duration. And rights, obligations and capacities are one node,
`LegalConstruct`, with `kind` saying which, where FIBO has a hierarchy of contractual and legal rights, contingent and
notification obligations, signatory and litigation capacities, powers of attorney and more.

Kinds are properties everywhere: a contract's subclass, a term's and a legal entity's are each its `kind`, and each
node has one label. The sample data, a three-year master services agreement between two Delaware corporations, shows
the shape: supplier and customer as principal and counterparty, commitments and a condition precedent, the rights each
side holds, and the Delaware General Corporation Law conferring a stockholder's right to inspect a corporation's books.

### Entities

| Entity | What it represents |
|---|---|
| `LegalEntity` | An organisation the law recognises as a person, able to own property, enter contracts and be held liable, e.g. a corporation, with its registered name, identifier and address |
| `Person` | A natural person: someone who can be a party, sign for an entity, or hold rights |
| `Contract` | A binding agreement between parties, enforceable by law, setting out what each must do |
| `ContractTerm` | A term of a contract: a definition, a commitment of a party, a condition that must be met, a termination provision, or a representation or warranty |
| `LegalConstruct` | A right, obligation or capacity that a contract or a law confers on a party, e.g. the right to be paid, the obligation to pay, or the capacity to sign for a company |
| `Law` | A rule a community recognises as regulating the behaviour of its members, and may enforce with penalties |
| `Jurisdiction` | The power of a court or regulatory agency to adjudicate, issue orders and apply the law over some geographic area |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `LegalEntity` | `uri` | String | The IRI of the legal entity |
| `LegalEntity` | `name` | String | The legal name of the entity. Every entity has one |
| `LegalEntity` | `kind` | String | The kind of legal entity: `BusinessEntity`, `CharteredLegalPerson`, `StatutoryBody`, `SpecialPurposeVehicle` or `VariableInterestEntity` |
| `LegalEntity` | `registrationNumber` | String | The identifier the entity is registered under, e.g. a state file number |
| `LegalEntity` | `addressLine` | String | The first line of the entity's address |
| `LegalEntity` | `city` | String | The city of the entity's address |
| `LegalEntity` | `postalCode` | String | The postal code of the entity's address |
| `Person` | `uri` | String | The IRI of the person |
| `Person` | `name` | String | The full legal name of the person. Every person has one |
| `Person` | `dateOfBirth` | Date | When the person was born |
| `Person` | `citizenship` | String | The country the person is a citizen of |
| `Contract` | `uri` | String | The IRI of the contract |
| `Contract` | `name` | String | What the contract is called, e.g. its title |
| `Contract` | `kind` | String | The kind of contract: `BilateralContract`, `MultilateralContract`, `UnilateralContract`, `MasterAgreement`, `CollateralAgreement`, `VerbalContract` or `WrittenContract` |
| `Contract` | `executionDate` | Date | When the contract was signed |
| `Contract` | `effectiveDate` | Date | When the contract takes effect |
| `Contract` | `duration` | Duration | How long the contract runs for, e.g. P3Y |
| `Contract` | `isAssignable` | Boolean | Whether a party may assign its rights under the contract to someone else |
| `ContractTerm` | `uri` | String | The IRI of the term |
| `ContractTerm` | `kind` | String | The kind of term: `ContractualDefinition`, `ContractualCommitment`, `ConditionPrecedent`, `TerminationProvision`, `Representation`, `Warranty` or `NonBindingTerm`. Every term has one |
| `ContractTerm` | `text` | String | The wording of the term |
| `LegalConstruct` | `uri` | String | The IRI of the legal construct |
| `LegalConstruct` | `name` | String | What the right, obligation or capacity is, in a few words |
| `LegalConstruct` | `kind` | String | Whether it is a `Right`, an `Obligation` or a `Capacity`. Every construct has one |
| `Law` | `uri` | String | The IRI of the law |
| `Law` | `name` | String | What the law is called |
| `Jurisdiction` | `uri` | String | The IRI of the jurisdiction |
| `Jurisdiction` | `name` | String | What the jurisdiction is called |
| `Jurisdiction` | `region` | String | The geographic region the jurisdiction reaches, e.g. a state |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `ORGANIZED_IN` | `LegalEntity` → `Jurisdiction` | The jurisdiction whose law the entity is incorporated or registered under. At most one per entity |
| `HAS_MEMBER` | `LegalEntity` → `Person` | A person who belongs to the entity, e.g. an officer or employee |
| `HAS_PARTY` | `Contract` → `LegalEntity` | A legal entity that is a party to the contract, in the role the relationship names |
| `HAS_PARTY` | `Contract` → `Person` | A person who is a party to the contract, in the role the relationship names |
| `GOVERNED_BY` | `Contract` → `Jurisdiction` | The jurisdiction whose law governs the contract |
| `HAS_TERM` | `Contract` → `ContractTerm` | A term of the contract |
| `CONDITION_FOR` | `ContractTerm` → `ContractTerm` | The condition must be met before the commitment applies |
| `CONFERS` | `Contract` → `LegalConstruct` | A right or obligation the contract gives rise to |
| `CONFERS` | `Law` → `LegalConstruct` | A right, obligation or capacity the law gives rise to |
| `HELD_BY` | `LegalConstruct` → `LegalEntity` | The legal entity that holds the right, owes the obligation or has the capacity |
| `HELD_BY` | `LegalConstruct` → `Person` | The person who holds the right, owes the obligation or has the capacity |
| `IMPLIES` | `LegalConstruct` → `LegalConstruct` | A right implies the obligation of another party that answers it |
| `HAS_IN_FORCE` | `Jurisdiction` → `Law` | A law in force in the jurisdiction |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `HAS_PARTY` | `role` | String | The FIBO role of the party: `Principal`, `Counterparty` or `Party`. Required, on both `HAS_PARTY` relationships |
| `HAS_PARTY` | `roleName` | String | The role as the contract names it, e.g. Supplier or Customer, on both `HAS_PARTY` relationships |
