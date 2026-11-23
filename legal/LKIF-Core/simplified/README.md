# LKIF Core 1.1, simplified

A simplified view of the [LKIF Core 1.1 ontology](..) as a property graph, for readers who want to see how LKIF Core
models law before meeting its twelve modules. A **legal source**, such as a statute or a contract, bears **norms**:
obligations, permissions, prohibitions and rights. **Agents**, natural persons and organisations alike, hold norms,
play **roles** under a legal source, perform **actions** such as enacting a statute, and make **statements**, such as
a bill or a notice, addressed to other agents. Actions can involve physical **objects**. That is the whole model:
seven nodes and fifteen relationships, where the full ontology has 158 nodes and 138 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the fictional residential tenancy of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the modules again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `LegalSource` | `uri` | `name`, `kind` | `LegalSource` and its subclasses: `Statute`, `Regulation`, `Code`, `Contract`, `Directive`, `Decree`, `Treaty`, `Precedent`, `CustomaryLaw`, `LegalDoctrine`, `SoftLaw` and others |
| `Norm` | `uri` | `name`, `kind`, `behaviour` | `Norm`, `Obligation`, `Permission`, `Prohibition`, `Right`; the `NormativelyQualified` behaviour it `QUALIFIES` |
| `Agent` | `uri` | `name`, `kind` | `Agent`, `Person`, `NaturalPerson`, `Organisation`, `LegalPerson`, `PublicBody`, `LegislativeBody`, `Company` and the other legal persons |
| `Role` | `uri` | `name`, `kind` | `Role`, `LegalRole`, `SocialLegalRole`, `ProfessionalLegalRole`, `SocialRole`, `PersonRole` |
| `Action` | `uri` | `name`, `kind`, `date` | `Action`, `PublicAct`, `ActOfLaw`, `Decision`, `Assignment`, `Delegation`, `Mandate`, `SpeechAct`, `Creation`; the `Moment` it takes up |
| `Statement` | `uri` | `name`, `kind`, `medium` | `CommunicatedAttitude`, `StatementInWriting`, `Promise`, `Declaration`, `Assertion`; the `Document` that bears it |
| `Object` | `uri` | `name` | `PhysicalObject`, `Artifact`, `NaturalObject` |

| Relationship | Stands for |
|---|---|
| `(LegalSource)-[:CONTAINS]->(Norm)` | `BEARS` |
| `(Agent)-[:HOLDS]->(Norm)` | `HOLDS` |
| `(Agent)-[:HAS_MEMBER]->(Agent)` | `MEMBER` |
| `(Agent)-[:PLAYS]->(Role)` | `PLAYS` |
| `(Role)-[:IN_CONTEXT_OF]->(LegalSource)` | `CONTEXT` |
| `(Action)-[:PERFORMED_BY]->(Agent)` | `ACTOR` |
| `(Action)-[:REQUIRES]->(Norm\|Statement)` | `REQUIREMENT` |
| `(Action)-[:RESULTS_IN]->(LegalSource\|Statement\|Object)` | `RESULT`, `CREATION` |
| `(Action)-[:INVOLVES]->(Object)` | `PARTICIPANT` |
| `(Agent)-[:MAKES]->(Statement)` | `UTTERS`, `AUTHOR` |
| `(Statement)-[:ADDRESSED_TO]->(Agent)` | `ADDRESSEE` |
| `(Statement)-[:STATES]->(LegalSource)` | `STATES`, `DECLARES`, `PROMISES`, `TOWARDS` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Kinds are properties, not labels.** LKIF Core's deep hierarchies, e.g. `LimitedCompany` under `Company` under
  `PrivateLegalPerson` under `LegalPerson` under `Organisation` under `Agent`, become one label and a `kind`. Each
  node has one label, so every agent can be found with one pattern.
- **Norms name their behaviour.** In LKIF Core a norm qualifies a behaviour, which is a node of its own: obliged,
  allowed or disallowed, and compared with other behaviours by normative relations such as
  `NORMATIVELY_STRICTLY_BETTER`. Here the behaviour is a `behaviour` value on the norm, and the comparisons are left
  out. Rights are one kind of norm; the Hohfeldian distinctions between liberty, claim, power and immunity are not
  kept.
- **Texts are part of their source.** LKIF Core separates a legal source, the medium, from the legal expressions it
  bears, and a statement from the expression it states. Here a statement `STATES` the legal source directly, and a
  statement's written medium, e.g. a letter, is its `medium`.
- **Time is a date.** LKIF Core places each action in a temporal occurrence, ordered by `AFTER`, `DURING` and the
  other relations of its time module. Here an action has a `date`.
- **The commonsense layers are left out:** propositions, beliefs, intentions and epistemic roles such as evidence
  and exceptions; processes and changes other than actions; plans and transactions; places and their spatial
  relations; and parthood. The full model keeps them.
- **`name` is added** to every node, to make the data readable; LKIF Core gives individuals no names of their own.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: a parliament enacts a statute
bearing three norms on landlords and tenants, a landlord and a tenant play their roles under a lease, and the
tenant's notice of disrepair leads to the landlord's repairs. The dates are added; the full sample orders moments
without dating them. `cypher.py` checks it against the model before writing [`model.cypher`](model.cypher). E.g.
the chain of actions behind the repairs, and the norms and statements each one relied on:

```cypher
MATCH (action:Action)-[:PERFORMED_BY]->(agent:Agent)
OPTIONAL MATCH (action)-[:REQUIRES]->(basis)
RETURN action.date, action.name, agent.name, collect(coalesce(basis.name, '')) AS relyingOn
ORDER BY action.date
```
