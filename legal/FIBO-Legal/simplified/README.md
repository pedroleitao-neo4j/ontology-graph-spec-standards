# FIBO legal modules, simplified

A simplified view of the [FIBO legal ontology](..) as a property graph, for readers who want to see how FIBO describes
legal entities and contracts before they work through its modules and the OMG Commons beneath them. **Legal
entities** and **people** are parties to **contracts**, whose **terms** set out what each party must do. Contracts and
**laws** confer rights, obligations and capacities, called **legal constructs**, on the parties. Every legal entity
is organised in a **jurisdiction**, where laws are in force. The model has seven nodes and thirteen relationships,
where the full ontology has 387 nodes and 535 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the master services agreement of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the FIBO modules again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `LegalEntity` | `uri` | `name`, `kind`, `registrationNumber`, `addressLine`, `city`, `postalCode` | `LegalEntity` and its subclasses, e.g. `BusinessEntity`, `StatutoryBody`; `OrganizationName`, `OrganizationIdentifier`, `PhysicalAddress` |
| `Person` | `uri` | `name`, `dateOfBirth`, `citizenship` | `Person`; `PersonName`, `DateOfBirth`, and the `Country` of citizenship |
| `Contract` | `uri` | `name`, `kind`, `executionDate`, `effectiveDate`, `duration`, `isAssignable` | `Contract` and its subclasses, e.g. `BilateralContract`, `MasterAgreement`; its `Date`s and `Duration`; `ContractDocument` |
| `ContractTerm` | `uri` | `kind`, `text` | `ContractualElement` and its subclasses, e.g. `ContractualCommitment`, `ConditionPrecedent`, `TerminationProvision` |
| `LegalConstruct` | `uri` | `name`, `kind` | `LegalConstruct`: `Right`, `Duty` and `LegalCapacity` and their subclasses, e.g. `ContractualRight`, `LegalObligation` |
| `Law` | `uri` | `name` | `Law`, `StatuteLaw` |
| `Jurisdiction` | `uri` | `name`, `region` | `Jurisdiction`, and the `GeographicRegion` it reaches |

| Relationship | Stands for |
|---|---|
| `(LegalEntity)-[:ORGANIZED_IN]->(Jurisdiction)` | `IS_ORGANIZED_IN` |
| `(LegalEntity)-[:HAS_MEMBER]->(Person)` | an organisation's `HAS_MEMBER` |
| `(Contract)-[:HAS_PARTY {role, roleName}]->(LegalEntity\|Person)` | `HAS_CONTRACT_PARTY`, `HAS_PRINCIPAL_PARTY`, `HAS_COUNTERPARTY`, with the party's `PLAYS_ROLE` |
| `(Contract)-[:GOVERNED_BY]->(Jurisdiction)` | `HAS_GOVERNING_JURISDICTION` |
| `(Contract)-[:HAS_TERM]->(ContractTerm)` | `HAS_CONTRACTUAL_ELEMENT`, `MANDATES` |
| `(ContractTerm)-[:CONDITION_FOR]->(ContractTerm)` | a condition precedent's `IS_PREDICATED_ON` |
| `(Contract\|Law)-[:CONFERS]->(LegalConstruct)` | `CONFERS`, and a statute's `MANDATES` |
| `(LegalConstruct)-[:HELD_BY]->(LegalEntity\|Person)` | `IS_CONFERRED_ON`, `HAS_CAPACITY` |
| `(LegalConstruct)-[:IMPLIES]->(LegalConstruct)` | a right's `IMPLIES` |
| `(Jurisdiction)-[:HAS_IN_FORCE]->(Law)` | `HAS_IN_FORCE` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Party roles are on the relationship.** In FIBO, a party plays a role, such as `ContractPrincipal` or
  `Counterparty`, and the contract points at the role, not at the party. Here, `HAS_PARTY` goes straight from the
  contract to the party, and names the role in `role`, with the contract's own name for it, e.g. Supplier, in
  `roleName`.
- **Names, identifiers and addresses are values.** FIBO makes a legal name an `OrganizationName`, a registration
  number an `OrganizationIdentifier` in an identification scheme, and an address a `ConventionalStreetAddress` that
  indexes a location. Here they are properties of the entity or person. The same goes for dates of birth, citizenship
  and a contract's dates and duration.
- **One node for rights, obligations and capacities.** FIBO has a hierarchy of legal constructs: contractual and
  legal rights, contingent and notification obligations, liability, signatory and litigation capacities, powers of
  attorney and more. Here they are one `LegalConstruct`, whose `kind` is `Right`, `Obligation` or `Capacity`.
- **Kinds are properties, not labels.** A contract's subclass, a term's and a legal entity's are each its `kind`,
  and each node has one label. Where a contract is several kinds at once, e.g. bilateral and written, `kind` holds
  the most specific one.
- **No places.** Countries, states and municipalities are nodes with region kinds in the full model. Here they are
  names: a jurisdiction's `region`, an address's `city`, a person's `citizenship`.
- **Left out:** the contract document, which only records the contract; identity documents, licences and
  authorisations; goals, objectives and strategies; schedules, measures and statistics from FIBO's foundations; and
  the OMG Commons classes that hold everything up, such as `Agent`, `Role`, `Situation` and `Designation`.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: a three-year master services
agreement between two fictional Delaware corporations. `cypher.py` checks it against the model before writing
[`model.cypher`](model.cypher). E.g. what each party to the agreement owes and is owed:

```cypher
MATCH (c:Contract {name: 'Master Services Agreement'})-[p:HAS_PARTY]->(party:LegalEntity)
OPTIONAL MATCH (c)-[:CONFERS]->(lc:LegalConstruct)-[:HELD_BY]->(party)
RETURN party.name, p.roleName, collect(lc.kind + ': ' + lc.name) AS rightsAndObligations
```
