# ODRL 2.2, simplified

A simplified view of the [ODRL 2.2 ontology](..) as a property graph, for readers who want to see how ODRL works
before meeting the whole vocabulary. A **policy** holds **rules**: permissions, prohibitions and duties. Each rule
lets, forbids or obliges a **party** to perform an action on an **asset**, and **constraints** can limit it, e.g. to
a territory or a date. That is the whole model: five nodes and sixteen relationships, where the full ontology has 27
nodes and 67 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the music licence offer and agreement of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the vocabulary again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Policy` | `uri` | `kind`, `profile`, `conflict` | `Policy` and its subclasses `Set`, `Offer`, `Agreement`, `Request`, `Ticket`, `Assertion`, `Privacy`; `ConflictTerm` |
| `Rule` | `uri` | `kind`, `action` | `Rule` and its subclasses `Permission`, `Prohibition`, `Duty`; `Action` |
| `Asset` | `uri` | `name`, `identifier`, `isCollection` | `Asset`, `AssetCollection` |
| `Party` | `uri` | `name`, `identifier`, `isCollection` | `Party`, `PartyCollection` |
| `Constraint` | `uri` | `leftOperand`, `operator`, `rightOperand`, `dataType`, `unit` | `Constraint`, `LogicalConstraint`, `LeftOperand`, `Operator`, `RightOperand` |

| Relationship | Stands for |
|---|---|
| `(Policy)-[:HAS_RULE]->(Rule)` | `PERMISSION`, `PROHIBITION`, `OBLIGATION` |
| `(Policy)-[:INHERITS_FROM]->(Policy)` | `INHERIT_FROM` |
| `(Asset)-[:HAS_POLICY]->(Policy)` | `HAS_POLICY` |
| `(Rule)-[:REQUIRES]->(Rule)` | a permission's `DUTY` |
| `(Rule)-[:CONSEQUENCE]->(Rule)`, `(Rule)-[:REMEDY]->(Rule)` | `CONSEQUENCE`, `REMEDY` |
| `(Rule)-[:TARGETS]->(Asset)` | `TARGET` |
| `(Policy\|Rule)-[:ASSIGNER]->(Party)`, `(Policy\|Rule)-[:ASSIGNEE]->(Party)` | `ASSIGNER`, `ASSIGNEE` |
| `(Rule)-[:INVOLVES {function}]->(Party)` | the other party functions, e.g. `COMPENSATED_PARTY`, `INFORMING_PARTY` |
| `(Rule)-[:CONSTRAINED_BY]->(Constraint)` | `CONSTRAINT` |
| `(Constraint)-[:HAS_OPERAND]->(Constraint)` | a logical constraint's `or`, `and`, `xone`, `andSequence` |
| `(Asset)-[:PART_OF]->(Asset)`, `(Party)-[:MEMBER_OF]->(Party)` | `PART_OF` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Kinds are properties, not labels.** A policy's subclass, e.g. `Offer`, is its `kind`, and so is a rule's
  `Permission`, `Prohibition` or `Duty`. Each node has one label, so a query for every rule of a policy is a single
  pattern.
- **Vocabulary terms are values, not nodes.** ODRL's 63 actions, its operators and its left operands are individuals
  that data refers to by IRI. Here they are values by their ODRL names, e.g. a rule's `action` is `stream` and a
  constraint's `operator` is `lteq`. The full model's `INCLUDED_IN` and `IMPLIES` between actions are left out.
- **Logical constraints are constraints.** A logical constraint is a `Constraint` whose `operator` is `or`, `and`,
  `xone` or `andSequence`, with `HAS_OPERAND` to the constraints it combines. In the full model it is a node of its
  own that holds their IRIs.
- **One relationship for the party functions.** ODRL has a property for each part a party can play in a duty:
  `compensatedParty`, `attributingParty` and ten others. Here, `INVOLVES` names the function in a property. The
  assigner and assignee, which every policy and rule has, keep their own relationships.
- **Fewer places to hang things.** Targets, constraints and party functions are attached to rules, where ODRL lets
  them sit on the policy too and apply to all of its rules. Refinements of actions, assets and parties, a rule's
  `output` and `relation`, and the deprecated scope classes are left out.
- **Single values.** ODRL declares no functional properties, so every property in the full model is a list. Here,
  `profile`, `identifier`, `rightOperand`, `dataType` and `unit` hold one value. `name` is added, to make the data
  readable; ODRL leaves names to other vocabularies such as Dublin Core.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model. Northwind Records offers its
album Harbour Lights for streaming, and agrees terms with the streaming service Tunely. `cypher.py` checks it against
the model before writing [`model.cypher`](model.cypher). E.g. what Tunely may do, and under which conditions:

```cypher
MATCH (:Party {name: 'Tunely'})<-[:ASSIGNEE]-(rule:Rule {kind: 'Permission'})-[:TARGETS]->(asset:Asset)
OPTIONAL MATCH (rule)-[:CONSTRAINED_BY]->(c:Constraint)
OPTIONAL MATCH (rule)-[:REQUIRES]->(duty:Rule)
RETURN rule.action, asset.name, collect(DISTINCT c.leftOperand + ' ' + c.operator) AS limits,
       collect(DISTINCT duty.action) AS duties
```
