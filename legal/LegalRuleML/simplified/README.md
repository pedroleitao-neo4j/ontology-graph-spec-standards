# LegalRuleML 1.0, simplified

A simplified view of the [LegalRuleML 1.0 ontology](..) as a property graph, for readers who want to see how
LegalRuleML models legal rules before they work through its metamodel. A **document** holds **statements**, which
are rules drawn from a **legal source** such as a section of an act. An **authority** issues each rule, and it holds
in a **jurisdiction**. A prescriptive statement expresses a **norm**: an obligation, permission, prohibition or right.
A **figure** of the law, such as the tenant, bears the norm, and an **agent** plays the figure. Defeasible rules can
override one another, and a penalty repairs the breach of a rule. The model has eight nodes and fourteen
relationships, where the full ontology has 84 nodes and 64 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the rules of the fictional tenancy act in the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the RDFS modules again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Document` | `uri` | `name` | `LegalRuleMLDocument` |
| `LegalSource` | `uri` | `name`, `reference`, `referenceSystem` | `LegalSource`; `LegalReference` and `Reference` |
| `Statement` | `uri` | `name`, `kind`, `strength`, `status`, `statusChange`, `statusDate`, `paraphrase`, `comment`, `template` | `Statement` and its subclasses `PrescriptiveStatement`, `ConstitutiveStatement`, `FactualStatement`, `PenaltyStatement`; `Strength`; `TemporalCharacteristic`, `LegalStatus`, `StatusDevelopment`, `TimeTerm`; `Paraphrase`, `Comment`, `Template` |
| `Norm` | `uri` | `name`, `kind` | `DeonticSpecification` and its subclasses `Obligation`, `Permission`, `Prohibition`, `Right`, `Violation`, `Compliance`, `SuborderList` |
| `Figure` | `uri` | `name` | `Figure`, `Function`, and the `Data` terms norms name as their bearers |
| `Agent` | `uri` | `name` | `Agent`, `Actor` |
| `Authority` | `uri` | `name` | `Authority` |
| `Jurisdiction` | `uri` | `name` | `Jurisdiction` |

| Relationship | Stands for |
|---|---|
| `(Document)-[:CONTAINS]->(Statement)` | `HAS_STATEMENTS` and the `Statements` collection's `HAS_STATEMENT` |
| `(Document)-[:HAS_SOURCE]->(LegalSource)` | `HAS_LEGAL_SOURCES` and the `LegalSources` collection's `HAS_LEGAL_SOURCE` |
| `(Document)-[:QUALIFIED_BY]->(Norm)` | the `Statements` collection's `HAS_QUALIFICATION` |
| `(Statement)-[:BASED_ON]->(LegalSource)` | an `Association`'s `APPLIES_SOURCE` and `TO_TARGET` |
| `(Statement)-[:ISSUED_BY]->(Authority)` | an `Association`'s `APPLIES_AUTHORITY` and `TO_TARGET` |
| `(Statement)-[:APPLIES_IN]->(Jurisdiction)` | an `Association`'s `APPLIES_JURISDICTION` and `TO_TARGET` |
| `(Statement)-[:EXPRESSES]->(Norm)` | the deontic formula inside a rule statement, which the RDFS doesn't model as a property |
| `(Statement)-[:OVERRIDES]->(Statement)` | an `OverrideStatement` with its `Override`'s `OVER` and `UNDER` |
| `(Statement)-[:REPAIRED_BY]->(Statement)` | a `ReparationStatement` with its `Reparation`'s `TO_PRESCRIPTIVE_STATEMENT` and `APPLIES_PENALTY` |
| `(Statement)-[:ALTERNATIVE_TO]->(Statement)` | two members of one `Alternatives` |
| `(Norm)-[:BEARER]->(Figure)`, `(Norm)-[:AUXILIARY_PARTY]->(Figure)` | `BEARER`, `AUXILIARY_PARTY` |
| `(Figure)-[:PLAYED_BY]->(Agent)` | `HAS_ACTOR` |
| `(Agent)-[:CONTRIBUTED_TO {role}]->(Statement)` | a `Role`, `Author` or `Editor`, with its `FILLED_BY` and `FOR_EXPRESSION` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **No collections.** LegalRuleML gathers its parts into collections: `Statements`, `LegalSources`, `Agents`,
  `Figures`, `Roles`, `Authorities`, `Jurisdictions`, `Associations`, `TemporalCharacteristics` and more. The
  document links straight to its statements and sources here, and the other collections are left out.
- **Associations become direct relationships.** In the full model, an `Association` ties sources, authorities,
  jurisdictions, strengths and temporal characteristics to the statements it targets, and a `Context` applies the
  associations. Here, each statement has its own `BASED_ON`, `ISSUED_BY` and `APPLIES_IN`. An association that
  targets several statements becomes one relationship from each.
- **Values, not nodes.** A statement's strength (`strict`, `defeasible` or `defeater`), its legal status
  (`InForce`, `Efficacious`, `Applicable`) and whether the status `Starts` or `Ends` are values on it. Its
  paraphrase, comment and template are text on it, rather than the wrappers of XML literals.
- **Kinds are properties, not labels.** A statement's subclass is its `kind`, and so is a norm's. Each node has one
  label.
- **Overrides and reparations are relationships.** The full model reifies them: an `OverrideStatement` holds an
  `Override` that points over one statement and under another. Here, one statement `OVERRIDES` another. In the same
  way, a rule is `REPAIRED_BY` its penalty.
- **Statements express norms.** In LegalRuleML, a rule's deontic specification is a formula inside the rule, which
  the RDFS doesn't link to the statement. `EXPRESSES` makes the link explicit. Rule logic, the RuleML formulas,
  atoms, terms and data, is left out, apart from the terms a norm names as its bearer and auxiliary party, which
  become figures.
- **Left out:** the times of a document beyond a statement's status date, suborder lists' ordering, and the
  scopes, wrappers and well-formed expressions of the metamodel.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: four sections of a fictional
Residential Tenancies (Example) Act 2024 of Victoria. `cypher.py` checks it against the model before writing
[`model.cypher`](model.cypher). E.g. every norm on the landlord, the section it comes from, and the rules that
override it:

```cypher
MATCH (:Figure {name: 'landlord'})<-[:BEARER]-(norm:Norm)<-[:EXPRESSES]-(s:Statement)-[:BASED_ON]->(src:LegalSource)
OPTIONAL MATCH (s)<-[:OVERRIDES]-(stronger:Statement)
RETURN norm.kind, norm.name, s.strength, src.reference, collect(stronger.name) AS overriddenBy
```
