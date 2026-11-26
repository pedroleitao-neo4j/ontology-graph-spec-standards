# ELI 1.4

![ELI 1.4 simplified ontology](model.svg)

`Legal`

Trace legislation as a network — the act, its texts in each language and their files, and the acts it amends, repeals,
corrects, consolidates, transposes and cites — so the state of the law at any moment can be followed act by act instead
of pieced together from Official Journals.

## Overview

### Publishing and tracing legislation

ELI, the European Legislation Identifier, is the framework the EU institutions and a growing number of Member States use
to publish legislation with persistent URIs and shared metadata — `http://data.europa.eu/eli/reg/2016/679/oj` for the
GDPR, for instance. The people who work in this field sit in the Publications Office, in national legislative offices
and parliaments, and at legal publishers and legal tech firms: they publish acts, keep them current, and answer
questions about what the law says now.

What makes it hard is that an act is never one thing. The GDPR exists as the text published in the Official Journal in
2016, the corrigendum of 2018, the consolidated version that folds the correction in, and its translations, each
embodied in files of several formats with different legal weight. Around it stand the directive it repealed, the
directive passed the same day, and the national act that transposes it. The corpus is layered, multilingual and
constantly amended, and its state is spread across publications and recitals rather than stated in one place.

The answers lie in connections, because the relations between acts — amendment, repeal, correction, consolidation,
transposition, citation — are the substance of legislative metadata. Read as a graph, the history of an act and the
network it sits in can be traversed, and the version that is in force, in a language, in a format, picked out.

### What it helps with

The reference ontology helps with the questions that come up when legislation is managed as data:

| Problem | How the reference ontology helps |
|---|---|
| An act exists in many versions — as published, corrected, consolidated — and telling which is current is manual work | `in_force`, `version` and `version_date` on a `LegalResource`, with `CONSOLIDATES` and `CORRECTS` linking each version to what it draws on |
| The same act has a text in each official language, each in several files, and finding the authoritative one means checking every one | An `Expression` `REALIZES` the act and a `Format` `EMBODIES` the text, with `language` and `legal_value` picking out, say, the definitive English PDF |
| Amendments pile up, and their combined effect is only visible by chaining through them | `AMENDS`, `REPEALS`, `CORRECTS` and `CONSOLIDATES` between legal resources make the chain a graph one query traverses |
| National law and EU law refer to each other, and the links live in recitals | `TRANSPOSES` and `IMPLEMENTS` connect a national act to the directive or regulation it follows, e.g. Ireland's Data Protection Act 2018 to the GDPR |
| Citations run through the whole corpus, so finding every act that cites one means reading every other act | `CITES` between legal resources, so every reference to the GDPR, and everything the GDPR refers to, is one pattern |
| Acts are passed and published by many bodies, and apply in some places and not others | `PASSED_BY` and `PUBLISHED_BY` to `Agent`, and `JURISDICTION` and `RELEVANT_FOR` to `Jurisdiction` |
| Articles and annexes are cited as often as whole acts, but are treated as footnotes in most systems | A part of an act is a `LegalResource` of its own, linked by `IS_PART_OF` and named by `type_subdivision` |

The model describes legislation; it does not interpret it. Whether an act bites on a particular question needs legal
judgement: applicability can lag entry into force, and can differ by jurisdiction, and `first_date_entry_in_force` and
`date_applicability` record the dates without deciding anything. Links run between acts here, so a corrigendum corrects
the act, not its English text. The concepts of ELI's authority tables — resource types, languages, formats, legal
values, in-force statuses, versions — are labels as values, e.g. `type_document: 'Regulation'`; the concept URIs are
lost, and a data set that needs them should use the full model in the folder above.

## Ontology

The model follows the FRBR levels, centred on the act. A `LegalResource` is the act itself — a regulation, or its
Article 17 — independent of language and file; an `Expression` is its text in one language; a `Format` is a file or
printed edition of that text, e.g. the PDF in the Official Journal. Around them stand the `Agent`s that pass and
publish legislation and the `Jurisdiction`s it belongs to and is relevant for, and between legal resources run the
relations of the corpus: amendment, repeal, correction, consolidation, transposition, implementation and citation.

Two design choices matter. One label per level: works, legal resources and their subdivisions are all `LegalResource`,
with `type_subdivision` set on the parts of an act; expressions and legal expressions are `Expression`; manifestations
and formats are `Format`. ELI's `ComplexWork`, which groups the versions of an act, is left out — a consolidated
version links to what it consolidates instead. And the authority table concepts are values on the nodes rather than
nodes of their own, with `in_force` and `legal_value` holding ELI's own values, e.g. `inForce` and `definitive`.

Two relationships are required: every text realizes exactly one act, and every file embodies exactly one text. ELI lets
most links, e.g. `amends` and `corrects`, run between works, expressions or manifestations in any combination; here they
run between legal resources only. The full ontology, in the folder above, keeps every level of every link, the subjects
acts are about, rights and licences, and the concept URIs.

### Entities

| Entity | What it represents |
|---|---|
| `LegalResource` | An act of legislation, e.g. Regulation (EU) 2016/679, or a part of one, e.g. its Article 17: the work itself, apart from its language and its files. A version of an act at a point in time, e.g. a consolidated text, is a legal resource of its own |
| `Expression` | The text of an act in one language, e.g. the English text of the GDPR |
| `Format` | A file or printed edition of an expression, e.g. the PDF published in the Official Journal |
| `Agent` | An organisation or person that passes or publishes legislation, e.g. a parliament |
| `Jurisdiction` | A country or other administrative area that legislation applies in or is relevant to |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `LegalResource` | `uri` | String | The ELI URI of the act |
| `LegalResource` | `type_document` | String | The type of act, by its label in the EU resource type table, e.g. Regulation, Directive or Corrigendum |
| `LegalResource` | `type_subdivision` | String | For a part of an act, the kind of part, e.g. Article, Chapter or Annex |
| `LegalResource` | `number` | String | An identifier or other disambiguating feature, e.g. the number of a legislation or of an article |
| `LegalResource` | `id_local` | String | The identifier of the act in a local system, e.g. its CELEX number |
| `LegalResource` | `description` | String | An account of the resource, e.g. a summary |
| `LegalResource` | `date_document` | Date | The date of adoption or signature |
| `LegalResource` | `date_publication` | Date | The date the official version of the legislation was published, in hard copy or online |
| `LegalResource` | `first_date_entry_in_force` | Date | The first date any part of the resource or expression came into force |
| `LegalResource` | `date_applicability` | Date | The date the legislation becomes applicable, which can be later than the date it enters into force |
| `LegalResource` | `date_no_longer_in_force` | Date | The last date any part of the legislation is in force, if the date is known |
| `LegalResource` | `in_force` | String | Whether the act is in force: `inForce`, `notInForce` or `partiallyInForce` |
| `LegalResource` | `version` | String | Which version of the act this is, e.g. the Official Journal version or a consolidated one |
| `LegalResource` | `version_date` | Date | The point in time at which the description of the legislation is valid |
| `Expression` | `uri` | String | The ELI URI of the expression |
| `Expression` | `language` | String | The language of the text, by its label in the EU language table, e.g. English. Every expression has one |
| `Expression` | `title` | String | The title, or name, of the expression, e.g. the title of the act in that language |
| `Expression` | `title_short` | String | The established short title of the expression, if any |
| `Expression` | `version_date` | Date | The point in time at which the description of the legislation is valid |
| `Format` | `uri` | String | The URI of the file |
| `Format` | `format` | String | The file format, e.g. PDF, HTML or XHTML. Every format has one |
| `Format` | `legal_value` | String | The legal value of the file: `authoritative`, `definitive`, `official` or `unofficial` |
| `Format` | `published_in` | String | The Official Journal or other publication the format is published in, where no URI identifies it |
| `Agent` | `uri` | String | The URI of the agent |
| `Agent` | `name` | String | What the agent is called |
| `Agent` | `kind` | String | Whether the agent is an `Organization` or a `Person` |
| `Jurisdiction` | `uri` | String | The URI of the area |
| `Jurisdiction` | `name` | String | What the area is called, e.g. Ireland |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `REALIZES` | `Expression` → `LegalResource` | The act whose text this is. Exactly one per expression |
| `EMBODIES` | `Format` → `Expression` | The text this file holds. Exactly one per file |
| `IS_TRANSLATION_OF` | `Expression` → `Expression` | The original expression this one was translated from, where originals and translations need distinguishing; it says nothing about the legal value of either |
| `IS_PART_OF` | `LegalResource` → `LegalResource` | The act this is a part of, e.g. the regulation an article belongs to |
| `PASSED_BY` | `LegalResource` → `Agent` | The body that adopted the act, e.g. a parliament or council |
| `PUBLISHED_BY` | `Format` → `Agent` | The agent that publishes the file, e.g. the Publications Office |
| `AMENDS` | `LegalResource` → `LegalResource` | An act this one changes the text of |
| `REPEALS` | `LegalResource` → `LegalResource` | An act this one ends the force of |
| `CORRECTS` | `LegalResource` → `LegalResource` | An act whose errors this one corrects, as a corrigendum does |
| `CONSOLIDATES` | `LegalResource` → `LegalResource` | An act, or an act amending it, whose text this consolidated version brings together |
| `TRANSPOSES` | `LegalResource` → `LegalResource` | A directive this national act transposes into national law |
| `IMPLEMENTS` | `LegalResource` → `LegalResource` | An act, e.g. an EU regulation, whose implementation this national act ensures |
| `CITES` | `LegalResource` → `LegalResource` | An act this one cites in its text |
| `JURISDICTION` | `LegalResource` → `Jurisdiction` | The area whose legal system the act belongs to |
| `RELEVANT_FOR` | `LegalResource` → `Jurisdiction` | An area the act applies to or is relevant for |
