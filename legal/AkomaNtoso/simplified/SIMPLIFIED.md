# Akoma Ntoso 1.0

![Akoma Ntoso 1.0 simplified ontology](model.svg)

`Legal`

Follow legislation as a living network: acts with versions and nested provisions, provisions that cite and mention
other documents, and amendments that run from one act's provisions into another's — the state of an act in force only
shows when the acts that changed it are read alongside it.

## Overview

### Publishing and amending legislation

Parliaments, official gazettes and publication offices publish legislation for a living: acts, bills, amendments and
judgments, in structure and in versions. Akoma Ntoso, the OASIS LegalDocML standard from 2018, is the XML
representation they use — among them the European Parliament and Commission, the UK's legislation.gov.uk and the
United Nations — marking up a document's structure down to articles and paragraphs, its metadata from FRBR
identification to lifecycle, and the people, organisations and concepts its text refers to.

What makes the work hard is amendment. An act in force is rarely the act as passed: later acts substitute articles,
insert paragraphs and repeal sections, each change taking effect on its own date, and each version of the act exists
in several languages. The text a reader needs is a weave of provisions from many documents, held together by
citations and modifications that point across them. A table of the act's own contents does not hold that weave; a
graph of provisions and the changes between them does.

The sample data shows the shape: the Consumer Protection (Amendment) Act, 2024 substitutes article 3 of the
Consumer Protection Act, 2012 from its own article 5 — the same change recorded as an active modification by the
amending act and a passive one by the principal act.

### What it helps with

The simplified model keeps the six kinds of thing a legislative document is made of:

| Problem | How the reference ontology helps |
|---|---|
| What changed in an act, and which act changed it | Each `Modification` runs from its `SOURCE` provision to the `DESTINATION` provision it changes, with a `type` such as `substitution` or `repeal`, a `direction` of `active` or `passive`, and its `effectiveFrom` |
| Which version of an act you are reading | An `Expression` `REALIZES` the `Work`, with its `language`, `versionNumber` and `date`; the work's `kind` says what sort of document it is, e.g. `Act` or `Bill` |
| Where a provision sits in an act | `HAS_PART` nests provisions — articles in chapters, paragraphs in articles — each with its `kind`, `num` and `heading`, down to the text itself |
| What happened to a document, and when | `HAS_EVENT` gives each expression its lifecycle `Event`s, with a `date` and a `type` of `generation`, `amendment` or `repeal` |
| Who and what a provision's text refers to | A provision `MENTIONS` an `Entity` — a person, organisation, concept, role or event — with the inline `element` that marks it, and `CITES` the other documents the text refers to |
| Who is responsible for a document | `AUTHORED_BY` links the work and the expression to the `Entity` that authored or published them, with the role `as` it played |
| Where and when it was published | `publishedIn`, `publicationNumber` and `publicationDate` on the expression, and its `keywords` from the classification |

The model keeps the structure common to legislation, and no more. Debates, judgments and amendment lists have their
own parts in Akoma Ntoso, which are left out here — a work's `kind` still records that a document is a `Debate` or a
`Judgment`, but its speeches or motivation are not modelled. Properties the schema allows several of, such as a
work's names and numbers, hold one value. An entity is a reference into an ontology, and the ontology itself is not
loaded: beyond its name, kind and `href`, what an entity is rests on that link, outside this graph.

## Ontology

The model is built on Akoma Ntoso's FRBR identification, kept as two nodes. A `Work` is the abstract act — the
Consumer Protection Act, 2012, whatever its versions — and an `Expression` is one version of it in one language,
which is the document itself. Everything hangs off the expression: its provisions, the events of its lifecycle, the
modifications it makes or undergoes, and its publication and classification as properties. The manifestation's
format is a property of the expression, and items are left out.

Two design choices do most of the simplifying. The hierarchy is one node: Akoma Ntoso has 28 hierarchical elements,
from `Book` to `Subparagraph`, which share a content model; here they are one `Provision` whose `kind` names the
element, nesting by `HAS_PART`, with the provision's text as its `text` property. And links are resolved into
relationships: Akoma Ntoso refers to elements by eId and to other documents by `href`, so the source and destination
of a modification and the target of a citation become relationships to the provision or expression they identify.
Metadata containers — the `Meta` block with its identification, lifecycle, references and analysis — are flattened
onto the expression rather than modelled as nodes.

The full ontology has 261 nodes and 331 relationships; this view has 6 nodes and 14. Mentions are also relationships
here: the inline element that marks a reference in the text, e.g. a `person` or a `term`, becomes the `element`
property of a `MENTIONS` relationship from the provision to the entity it refers to.

### Entities

| Entity | What it represents |
|---|---|
| `Work` | A legal work as an abstract whole, e.g. the Consumer Protection Act, 2012, whatever its versions, languages and formats: the FRBR work of Akoma Ntoso's identification |
| `Expression` | A version of a work in a language — the document itself, e.g. the act as consolidated on 1 April 2024 in English — with its publication and classification |
| `Provision` | A unit of a document's text: a chapter, article, section, paragraph or any other element of the hierarchy, or a recital of the preamble; provisions nest, down to the ones that hold text |
| `Entity` | Something a document's text refers to: a person, organisation, concept, role, event, place and the like — a top-level class of the references section, pointing at its definition in an ontology |
| `Event` | An event in the lifecycle of a document, e.g. its enactment or an amendment |
| `Modification` | A change one document makes to another, e.g. the substitution of an article: recorded by the amending document as active, and by the amended one as passive |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Work` | `uri` | String | The work's IRI: its FRBR work URI, e.g. /akn/zz/act/2012/12, under the publisher's base |
| `Work` | `kind` | String | The type of document: `Act`, `Amendment`, `AmendmentList`, `Bill`, `Debate`, `DebateReport`, `Doc`, `DocumentCollection`, `Judgment`, `OfficialGazette`, `Portion` or `Statement` |
| `Work` | `name` | String | The name of the work |
| `Work` | `subtype` | String | The specific subtype of the document, used in the work-level IRI |
| `Work` | `country` | String | The ISO 3166-1 Alpha-2 code of the country or jurisdiction |
| `Work` | `number` | String | The number of the work |
| `Work` | `date` | Date | The date of the work, e.g. its enactment date; `dateName` says which |
| `Work` | `dateName` | String | What the date is, e.g. Enactment date |
| `Expression` | `uri` | String | The expression's IRI: its FRBR expression URI, e.g. /akn/zz/act/2012/12/eng@, under the publisher's base |
| `Expression` | `name` | String | The title of the document |
| `Expression` | `language` | String | The language of the expression, as an ISO 639-2 code, e.g. eng |
| `Expression` | `versionNumber` | String | The version number identifying this expression |
| `Expression` | `date` | Date | The date of the expression, e.g. its enactment or consolidation date |
| `Expression` | `dateName` | String | What the date is, e.g. Consolidation date |
| `Expression` | `contains` | String | Whether the document is original or modified: `originalVersion`, `singleVersion` or `multipleVersions` |
| `Expression` | `format` | String | The format of the manifestation the document is held in, e.g. application/akn+xml |
| `Expression` | `publishedIn` | String | Where the document was published, e.g. Official Gazette |
| `Expression` | `publicationNumber` | String | The number of the issue or notice it was published in |
| `Expression` | `publicationDate` | Date | The date it was published |
| `Expression` | `keywords` | List of strings | The keywords that classify the document, e.g. from a legal thesaurus |
| `Provision` | `uri` | String | The document's IRI, followed by ! and the provision's path, or # and its eId |
| `Provision` | `kind` | String | The element the provision is: `Alinea`, `Article`, `Book`, `Chapter`, `Clause`, `Division`, `Hcontainer`, `Indent`, `Level`, `List`, `Paragraph`, `Part`, `Point`, `Proviso`, `Rule`, `Section`, `Subchapter`, `Subclause`, `Subdivision`, `Sublist`, `Subparagraph`, `Subpart`, `Subrule`, `Subsection`, `Subtitle`, `Title`, `Tome`, `Transitional` or `Recital` |
| `Provision` | `eId` | String | The identifier of the element under Akoma Ntoso's naming convention |
| `Provision` | `num` | String | Its number as printed, e.g. 5 |
| `Provision` | `heading` | String | Its heading |
| `Provision` | `text` | String | The text of the provision, if it holds any directly |
| `Provision` | `status` | String | The status of the piece of text: `removed`, `temporarilyRemoved`, `translated`, `editorial`, `edited`, `verbatim`, `incomplete`, `unknown`, `undefined` or `ignored` |
| `Entity` | `uri` | String | The document's IRI, followed by # and the entity's eId |
| `Entity` | `kind` | String | What the entity is: `Person`, `Organization`, `Concept`, `Event`, `Location`, `Object`, `Process`, `Role`, `Term` or `Reference` |
| `Entity` | `eId` | String | The identifier of the reference under Akoma Ntoso's naming convention |
| `Entity` | `name` | String | How the entity is shown, e.g. the Speaker |
| `Entity` | `href` | String | The link to the entity's definition, in an ontology or elsewhere |
| `Event` | `uri` | String | The document's IRI, followed by the event's path |
| `Event` | `eId` | String | The identifier of the event, where it has one |
| `Event` | `date` | Date | The date the event took place |
| `Event` | `type` | String | The type of the event: `generation`, `amendment` or `repeal` |
| `Event` | `originatingExpression` | Boolean | Whether the event is the one originating this expression |
| `Modification` | `uri` | String | The document's IRI, followed by the modification's path |
| `Modification` | `eId` | String | The identifier of the modification under Akoma Ntoso's naming convention |
| `Modification` | `kind` | String | What it changes: the text, meaning, scope, force, efficacy or legal system — `TextualMod`, `MeaningMod`, `ScopeMod`, `ForceMod`, `EfficacyMod` or `LegalSystemMod` |
| `Modification` | `type` | String | The type of the textual modification: `repeal`, `substitution`, `insertion`, `replacement`, `renumbering`, `split` or `join` |
| `Modification` | `direction` | String | `active` when the document makes the modification, `passive` when it undergoes it |
| `Modification` | `effectiveFrom` | Date | When the modification takes effect |
| `Modification` | `effectiveTo` | Date | When the modification ceases to have effect, if it does |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `REALIZES` | `Expression` → `Work` | The work the expression is a version of. Exactly one per expression |
| `AUTHORED_BY` | `Work` → `Entity` | A person or organisation responsible for the work |
| `AUTHORED_BY` | `Expression` → `Entity` | A person or organisation responsible for the expression or its manifestation |
| `HAS_PART` | `Expression` → `Provision` | A top-level provision of the document: a recital of its preamble, or a part of its body |
| `HAS_PART` | `Provision` → `Provision` | A provision nested in the provision, e.g. an article of a chapter. Each provision has at most one parent |
| `MENTIONS` | `Provision` → `Entity` | An entity the provision's text refers to, e.g. a person or a defined term |
| `CITES` | `Provision` → `Expression` | Another document the provision's text refers to |
| `CITES` | `Expression` → `Expression` | Another document the document refers to, as its references section records |
| `HAS_EVENT` | `Expression` → `Event` | An event in the document's lifecycle |
| `REFERS_TO` | `Event` → `Entity` | The event, as an entity of the references section, e.g. the assent of the President |
| `HAS_MODIFICATION` | `Expression` → `Modification` | A modification the document makes, or undergoes; its direction says which |
| `SOURCE` | `Modification` → `Provision` | The provision that makes the modification |
| `DESTINATION` | `Modification` → `Provision` | The provision the modification changes |
| `REFERS_TO` | `Modification` → `Entity` | An entity the modification concerns, e.g. the concept it changes |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `AUTHORED_BY` (`Work` → `Entity`) | `as` | String | Their role, e.g. drafting legislature |
| `AUTHORED_BY` (`Expression` → `Entity`) | `as` | String | The role they had, e.g. publisher |
| `MENTIONS` | `element` | String | The inline element that marks the mention, e.g. person, term or def |
| `SOURCE` | `pos` | String | The position of the source reference: `start`, `before`, `inside`, `after`, `end` or `unspecified` |
| `DESTINATION` | `pos` | String | The position of the destination reference: `start`, `before`, `inside`, `after`, `end` or `unspecified` |
