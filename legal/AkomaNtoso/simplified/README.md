# Akoma Ntoso 1.0, simplified

A simplified view of the [Akoma Ntoso 1.0 ontology](..) as a property graph, for readers who want to see how Akoma
Ntoso describes legislation before meeting its 315 elements. A **work**, e.g. an act, is realised by
**expressions**: its versions in a language, each of them a document. A document is made of **provisions**, from
chapters down to articles and paragraphs, whose text mentions **entities**: people, organisations, concepts, roles
and events. A document also records the **events** of its lifecycle and the **modifications** it makes to other
documents or undergoes, each from a source provision to a destination one. The model has six nodes and fourteen
relationships, where the full ontology has 261 nodes and 331 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the amending act and principal act of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the schema again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `Work` | `uri` | `kind`, `name`, `subtype`, `country`, `number`, `date`, `dateName` | `FRBRWork`, and the document type, e.g. `Act` |
| `Expression` | `uri` | `name`, `language`, `versionNumber`, `date`, `dateName`, `contains`, `format`, `publishedIn`, `publicationNumber`, `publicationDate`, `keywords` | `FRBRExpression`, `FRBRManifestation`, the document element, e.g. `Act`, its `Publication` and its classification's `Keyword`s |
| `Provision` | `uri` | `kind`, `eId`, `num`, `heading`, `text`, `status` | `Hierarchy` and its 28 elements, e.g. `Chapter`, `Article`, `Paragraph`; `Recital`; `Content` |
| `Entity` | `uri` | `kind`, `eId`, `name`, `href` | `TLC` and its elements, e.g. `TLCPerson`, `TLCOrganization`, `TLCConcept`, `TLCEvent` |
| `Event` | `uri` | `eId`, `date`, `type`, `originatingExpression` | `EventRef`, in the `Lifecycle` |
| `Modification` | `uri` | `eId`, `kind`, `type`, `direction`, `effectiveFrom`, `effectiveTo` | `Modification` and its elements, e.g. `TextualMod`; `ActiveModifications`, `PassiveModifications`; the `TemporalGroup` and `TimeInterval` of its period |

| Relationship | Stands for |
|---|---|
| `(Expression)-[:REALIZES]->(Work)` | `Identification` `HAS_FRBR_LEVEL` |
| `(Work\|Expression)-[:AUTHORED_BY {as}]->(Entity)` | `HAS_FRBR_AUTHOR`, and the `FRBRAuthor`'s `LINKS_TO` |
| `(Expression)-[:HAS_PART]->(Provision)` | `HAS_BODY` and `HAS_HIERARCHY`; `HAS_PREAMBLE`, `HAS_RECITALS` and `HAS_RECITAL` |
| `(Provision)-[:HAS_PART]->(Provision)` | `Hierarchy` `HAS_HIERARCHY` `Hierarchy` |
| `(Provision)-[:MENTIONS {element}]->(Entity)` | `HAS_INLINE_ELEMENT`, and the inline element's `REFERS_TO`, e.g. of a `Person` or `Term` |
| `(Provision)-[:CITES]->(Expression)` | the `href` of a `Ref` |
| `(Expression)-[:CITES]->(Expression)` | `References` `HAS_DOC_REF` |
| `(Expression)-[:HAS_EVENT]->(Event)` | `HAS_LIFECYCLE` and `HAS_EVENT_REF` |
| `(Event)-[:REFERS_TO]->(Entity)` | `EventRef` `REFERS_TO` |
| `(Expression)-[:HAS_MODIFICATION]->(Modification)` | `HAS_ACTIVE_MODIFICATIONS`, `HAS_PASSIVE_MODIFICATIONS` and `HAS_MODIFICATION` |
| `(Modification)-[:SOURCE {pos}]->(Provision)`, `(Modification)-[:DESTINATION {pos}]->(Provision)` | `HAS_SOURCE`, `HAS_DESTINATION`, and the `href` of the `Source` and `Destination` |
| `(Modification)-[:REFERS_TO]->(Entity)` | `Modification` `REFERS_TO` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **One kind of document.** The full model has twelve document types, from `Act` to `Statement`, each with its own
  parts: a debate's speeches, a judgment's motivation and decision, an amendment's blocks. Here, a work's `kind`
  names its type, and only the structure common to legislation is kept: the hierarchy and the recitals.
  Debates, judgments and amendments are left out.
- **The FRBR levels are two nodes.** Akoma Ntoso identifies a document at four levels: work, expression,
  manifestation and item. The work and the expression are nodes here; the manifestation's format is a property of
  the expression, and items are left out. The expression is the document itself: its provisions, lifecycle and
  modifications hang off it.
- **Metadata containers are flattened.** The `Meta` block and its `Identification`, `Lifecycle`, `References`,
  `Analysis`, `Classification` and `TemporalData` sections aren't nodes; what they hold attaches to the expression.
  The publication and the classification's keywords are properties of the expression, and a modification's period is
  its `effectiveFrom` and `effectiveTo`.
- **The hierarchy is one node.** Akoma Ntoso has 28 hierarchical elements, from `Book` to `Subparagraph`, which share
  a content model. Here they are one `Provision`, whose `kind` names the element, and a provision's text is its
  `text` property rather than a `Content` element.
- **Mentions are relationships.** In Akoma Ntoso, the text holds inline elements, e.g. a `person` or a `term`, which
  refer to a top-level class by its eId. Here, a provision `MENTIONS` the entity, and the inline element is the
  relationship's `element` property. Other inline elements, e.g. dates, and the preface's document title and number,
  are left out.
- **Links within and across documents are resolved.** Akoma Ntoso refers to elements by `#` and an eId, and to other
  documents by `href`. Here, the source and destination of a modification and the target of a reference are
  relationships to the provision or expression they identify.
- **Single values.** Properties the schema allows several of, e.g. a work's `frbrName` and `frbrNumber` or a
  hierarchy element's `num` and `heading`, hold one value. Workflow, notes, mappings, judicial arguments, votes and
  proprietary metadata are left out, as are the eIds' companions `wId` and `GUID`.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model, with the text of each provision
abridged. The Consumer Protection (Amendment) Act, 2024 of a fictional jurisdiction substitutes article 3 of the
principal act, the Consumer Protection Act, 2012, from its own article 5. `cypher.py` checks it against the model
before writing [`model.cypher`](model.cypher). E.g. every change made to the principal act, with the provision that
made it and the act it is in:

```cypher
MATCH (:Work {name: 'Consumer Protection Act'})<-[:REALIZES]-(:Expression)-[:HAS_PART*]->(target:Provision)
MATCH (mod:Modification {direction: 'active'})-[:DESTINATION]->(target),
      (mod)-[:SOURCE]->(source:Provision)<-[:HAS_PART*]-(amending:Expression)
RETURN target.num, target.heading, mod.type, mod.effectiveFrom, source.num, amending.name
```
