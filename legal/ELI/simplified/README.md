# ELI 1.4, simplified

A simplified view of the [ELI 1.4 ontology](..) as a property graph, for readers who want to see how the European
Legislation Identifier describes legislation before meeting the whole ontology. An **act**, or a part of one such as
an article, is a legal resource. Its text in one language is an **expression**, and each file or printed edition of
that text is a **format**. Acts are passed and published by **agents**, apply in **jurisdictions**, and amend,
repeal, correct, consolidate, transpose, implement and cite each other. That is the whole model: five nodes and
fifteen relationships, where the full ontology has 22 nodes and 71 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the GDPR and the legislation around it, as in the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the ontology again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `LegalResource` | `uri` | `type_document`, `type_subdivision`, `number`, `id_local`, `description`, `date_document`, `date_publication`, `first_date_entry_in_force`, `date_applicability`, `date_no_longer_in_force`, `in_force`, `version`, `version_date` | `LegalResource`, `LegalResourceSubdivision`, `Work`, `WorkSubdivision`; `ResourceType`, `SubdivisionType`, `InForce`, `Version` |
| `Expression` | `uri` | `language`, `title`, `title_short`, `version_date` | `LegalExpression`, `Expression`; `Language` |
| `Format` | `uri` | `format`, `legal_value`, `published_in` | `Format`, `Manifestation`; `FormatType`, `LegalValue` |
| `Agent` | `uri` | `name`, `kind` | `Agent`, `Organization`, `Person` |
| `Jurisdiction` | `uri` | `name` | `AdministrativeArea` |

| Relationship | Stands for |
|---|---|
| `(Expression)-[:REALIZES]->(LegalResource)` | `REALIZES` |
| `(Format)-[:EMBODIES]->(Expression)` | `EMBODIES` |
| `(Expression)-[:IS_TRANSLATION_OF]->(Expression)` | `IS_TRANSLATION_OF` |
| `(LegalResource)-[:IS_PART_OF]->(LegalResource)` | `IS_PART_OF` |
| `(LegalResource)-[:PASSED_BY]->(Agent)` | `PASSED_BY` |
| `(Format)-[:PUBLISHED_BY]->(Agent)` | `PUBLISHER_AGENT`, and the `publisher` property |
| `(LegalResource)-[:AMENDS\|REPEALS\|CORRECTS\|CONSOLIDATES]->(LegalResource)` | `AMENDS`, `REPEALS`, `CORRECTS`, `CONSOLIDATES` |
| `(LegalResource)-[:TRANSPOSES\|IMPLEMENTS]->(LegalResource)` | `TRANSPOSES`, `ENSURES_IMPLEMENTATION_OF` |
| `(LegalResource)-[:CITES]->(LegalResource)` | the `cites` property, which holds IRIs in the full model |
| `(LegalResource)-[:JURISDICTION\|RELEVANT_FOR]->(Jurisdiction)` | `JURISDICTION`, `RELEVANT_FOR` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Authority table concepts are values, not nodes.** ELI classifies acts with concepts from controlled tables: the
  resource type, the language, the file format, the legal value, whether the act is in force, and its version. In
  the full model each is a node linked to the act. Here each is a property holding the concept's label, e.g.
  `type_document: 'Regulation'` or `language: 'English'`, and `in_force` and `legal_value` hold ELI's own values.
  The concept URIs are lost; a data set that needs them should use the full model.
- **One label per level.** Works, legal resources and their subdivisions are all `LegalResource`, with
  `type_subdivision` set on the parts of an act. Expressions and legal expressions are `Expression`, manifestations
  and formats are `Format`. ELI's `ComplexWork`, which groups the versions of an act, is left out; a consolidated
  version links to what it consolidates instead.
- **Links between acts sit on the act.** ELI lets most links, e.g. `amends` and `corrects`, run between works,
  expressions or manifestations in any combination. Here they run between legal resources only, so a corrigendum
  corrects the act, not its English text.
- **Every text realizes one act, and every file embodies one text.** ELI makes both functional. Here they are
  required too, so the diagram draws them solid.
- **Single values.** Most properties are lists in the full model, as ELI declares few of them functional. Here
  `number`, `id_local`, `description`, `title`, `title_short`, `published_in` and `date_applicability` hold one
  value. `name` is added to agents and jurisdictions, whose labels ELI leaves to the authority tables.
- **Left out:** the subjects an act is about (`is_about`), rights and licences, `commences`, `applies`,
  `basis_for`, `is_derivative_of`, `has_annex`, `is_another_publication_of`, `published_in_format`, rights holders,
  countersignatories and the persons responsible for an act, and the citations by case law.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: the GDPR with its English and
French texts and their files, three of its articles, its corrigendum and consolidated version, the directive it
repealed, the Law Enforcement Directive, and Ireland's Data Protection Act 2018. `cypher.py` checks it against the
model before writing [`model.cypher`](model.cypher). E.g. every act linked to the GDPR, in either direction, with
its English title:

```cypher
MATCH (gdpr:LegalResource {uri: 'http://data.europa.eu/eli/reg/2016/679/oj'})-[link]-(other:LegalResource)
WHERE other.type_subdivision IS NULL
OPTIONAL MATCH (other)<-[:REALIZES]-(text:Expression {language: 'English'})
RETURN type(link) AS link, startNode(link) = gdpr AS fromGdpr, other.uri, text.title
```
