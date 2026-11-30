# FIBO business entities and ownership (EDM Council)

An ontology for the business entities and ownership modules of [FIBO](https://spec.edmcouncil.org/fibo), the
Financial Industry Business Ontology. The EDM Council and the Object Management Group develop it together, and it is
licensed under [MIT](https://opensource.org/licenses/MIT). FIBO is a formal model of the financial industry: the
instruments, products, business entities and processes the industry runs on, described as OWL ontologies that banks,
regulators, data vendors and consultants use for data governance, risk management and reporting.

This subset takes the thirteen Business Entities (BE) modules that describe the legal entities the industry deals
with and who owns and controls them, and follows their imports:

- legal entities and corporate bodies: corporations, stock and not-for-profit corporations, publicly and privately
  held companies, statutory bodies and special purpose vehicles, their legal forms, registration identifiers and
  Legal Entity Identifiers (`BE/LegalEntities/CorporateBodies`, `FormalBusinessOrganizations`, `LEIEntities`)
- the other forms a business takes: private limited companies and limited liability companies, general and limited
  partnerships, sole proprietorships, trusts, and functional entities such as associations, family offices,
  cooperatives and merchants (`BE/PrivateLimitedCompanies`, `BE/Partnerships`, `BE/SoleProprietorships`,
  `BE/Trusts`, `BE/FunctionalEntities`)
- ownership: owners and shareholders, shareholdings and ownership percentages, and the beneficial owners behind them
  (`BE/OwnershipAndControl/CorporateOwnership`, `OwnershipParties`)
- control: de jure and de facto control, controlling parties, parents, subsidiaries and affiliates, ultimate parents
  (`BE/OwnershipAndControl/CorporateControl`, `ControlParties`)
- executives: boards and board members, corporate officers from the chief executive to the company secretary,
  signatories and auditors (`BE/OwnershipAndControl/Executives`)

Their imports close over the FIBO foundations these build on (ownership and control, parties, people, agreements and
contracts, law, organizations, arrangements, places and addresses, dates and times, accounting) and over the OMG
Commons Ontology Library that the foundations build on.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The ontology, as YAML and as JSON |
| [`generate.py`](generate.py) | Generates both files from the pinned commit of the FIBO repository, with the engine it shares with the other FIBO standards, [`../../fibo.py`](../../fibo.py) |
| [`model.svg`](model.svg) | A diagram of the ontology |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: a family-controlled corporate group, its subsidiary, shareholders, trust and officers |
| [`model.cypher`](model.cypher) | A Cypher script creating the model's constraints and loading the sample data |
| [`../../visualise.py`](../../visualise.py) | Generates the diagram (shared by every standard) from `model.json`, checking that `model.yaml` matches it |
| [`../../cypher.py`](../../cypher.py) | Generates `model.cypher` (shared by every standard) from `model.json` and `sample.json` |
| [`simplified/`](simplified) | A simplified ontology of the standard's base entities, as a property graph, with its own diagram, sample data and Cypher script |

## Source

The model is generated from commit
[`33a92cd`](https://github.com/edmcouncil/fibo/tree/33a92cd34285d532c158da97bb42add089f135d3) (27 October 2026) of
the [FIBO repository](https://github.com/edmcouncil/fibo), the tip of `master`, whose production version IRI is dated
2026-10-01: the same commit as the [FIBO legal modules](../../legal/FIBO-Legal). `generate.py` names the thirteen
entry modules, the diagram's areas and the model's metadata, and the engine shared by the FIBO standards,
[`../../fibo.py`](../../fibo.py), follows their `owl:imports`. That gives 56 modules: 14 FIBO Business Entities
modules (the thirteen entry modules and `BE/LegalEntities/LegalPersons`, which they import), 22 modules of the FIBO
foundations, and 20 modules of the OMG Commons Ontology Library.

FIBO modules are downloaded from `raw.githubusercontent.com` at the pinned commit. Commons modules are downloaded
from their IRIs, `https://www.omg.org/spec/Commons/...`, with RDF/XML content negotiation. Each module is fetched
once and cached in memory, the output doesn't depend on the order of iteration, and a failed download is reported
with its URL and stops the script. To regenerate:

```bash
python3 generate.py                          # downloads the pinned commit from GitHub and Commons from the OMG
python3 generate.py path/to/fibo             # or a FIBO checkout; Commons still comes from the OMG
```

The script needs only the Python standard library. It prints the module, node and relationship counts, the labels it
had to give their module, and a report of every construct it had to drop, so nothing is left out silently.

### What the modules cover

The 587 nodes split by area, which follows the module a class is defined in:

- 85 nodes of legal entities and business organizations: `BE/LegalEntities`, `BE/PrivateLimitedCompanies`,
  `BE/Partnerships`, `BE/SoleProprietorships`, `BE/Trusts` and `BE/FunctionalEntities`
- 96 nodes of ownership and control: `BE/OwnershipAndControl` and `FND/OwnershipAndControl`
- 122 nodes of parties, agreements and law: `FND/Parties`, `FND/AgentsAndPeople`, `FND/Agreements`, `FND/Law` and
  `FND/Organizations`
- 284 nodes of Commons foundations and other support modules: the rest of the FIBO foundations, the 20 Commons
  modules, and `Thing`

The closure declares 590 classes, 4 of them deprecated, 395 object properties and 95 datatype properties. 775
relationships and 98 node properties result.

## Diagram

[`model.svg`](model.svg) draws each node as a card and each relationship as an arrow from domain to range. A solid,
darker arrow is required: a class restriction says every source node has one or more, e.g. every
`LimitedPartnership` `HAS_GENERAL_PARTNER` some `GeneralPartner`. A dashed arrow means every source node has at most
one, and a thin solid arrow is otherwise unconstrained. Arrows are named by their relationship type, e.g.
`HAS_OWNING_ENTITY` or `IS_CONTROLLING_PARTY_OF`, wherever the name fits without overlapping a card or another name,
with required relationships placed first. Dotted arrows point from a subclass to the superclass whose label it also
carries.

Cards are coloured by area, which each card also prints, alongside its module (e.g. `BE/OwnershipAndControl`) and
its number of properties:

- Legal entities and business organizations
- Ownership and control
- Parties, agreements and law
- Commons foundations and other support modules

Opened in a browser, hovering a card or arrow shows its name and description, and each card links to its term IRI,
which the FIBO and Commons sites resolve. To regenerate:

```bash
python3 ../../visualise.py .   # from this folder; or ../../visualise.py alone to redraw every standard
```

## Sample data

`sample.json` and `model.cypher` show a fictional family-controlled corporate group, in 98 nodes and 205
relationships. Harbor Lane Holdings, Inc., a privately held Delaware stock corporation with a Legal Entity
Identifier, is the global ultimate parent of Harbor Lane Logistics Limited, an English private limited company it
wholly owns and controls. The parent's 10,000,000 shares are held 62% by the Okafor Family Trust, a revocable
Delaware trust that controls it as its significant shareholder, and 38% by its founder and chief executive, Maya
Okafor. She settled the trust and is the beneficial owner of its shares, and has delegated their control to the
trustee, Daniel Reyes, who is also a non-executive director. Priya Natarajan is the chief financial officer, and
Amara Okafor the trust's beneficiary.

The data has the entities' names, legal forms, registration identifiers, LEI, addresses and jurisdictions; each
shareholding with its number of shares, acquisition date, ownership situation and percentage, and the shareholders'
equity it is a stake in; the de jure control of the parent over its subsidiary and of the trust over the parent; the
board's and officers' control of the parent, their authority, and the chief executive's employment; and the trust
agreement and the board agreement, with their parties, provisions and documents. The names, numbers, addresses and
codes are fictional, the LEI among them, though its check digits are valid under ISO 17442.

FIBO's ownership model needs every node a party plays to be a role of its own, so the data has one node for each
role a party plays, e.g. Maya Okafor plays `Shareholder`, `BeneficialOwner`, `ChiefExecutiveOfficer` and `Trustor`,
and one node can be several roles, e.g. the trustee is also the `ControllingNominee` the beneficial owner delegates
control to and the counterparty of the trust agreement.

Two minimums are left open, because no finite data can meet them: FIBO requires every `OwnersEquity` to have both a
`PaidInCapital` and a `RetainedEarnings` argument, but `PaidInCapital` and `RetainedEarnings` are themselves kinds
of `OwnersEquity`, so each would need arguments of its own without end. The shareholders' equity of each company has
both arguments, and the arguments have none. `sample.json` records the two in its `open` map.

```bash
python3 ../../cypher.py .    # regenerates model.cypher from model.json and sample.json
```

`model.cypher` creates the model's constraints and merges the sample data, so it can be run again. It needs the
Enterprise Edition of Neo4j 5 or later, for its node key and property existence constraints:

```bash
cypher-shell -f model.cypher
```

## Mapping

The engine maps FIBO's OWL to the graph spec format exactly as for the [FIBO legal
modules](../../legal/FIBO-Legal#mapping), whose README has the full table. In short, with examples from this model:

| FIBO and Commons (OWL) | Ontology |
|---|---|
| Class, e.g. `BE/OwnershipAndControl/CorporateControl/Subsidiary` | Node, labelled by its local name, e.g. `Subsidiary` |
| `rdfs:subClassOf` a named class, e.g. `Subsidiary` of `ControlledAffiliate` | Implied label, e.g. every `Subsidiary` is also a `ControlledAffiliate`; 665 implied labels in all |
| Object property, e.g. `hasOwningEntity` | Relationship from its domain to its range, typed in upper snake case, e.g. `EntityOwnership` `HAS_OWNING_ENTITY` `LegalPerson` |
| Pair of inverse properties, e.g. `ownsAsset` / `isAssetOf` | One relationship, in the active voice, e.g. `Owner` `OWNS_ASSET` `Asset`; the inverse is recorded in `extensions.custom.inverseOf` |
| `owl:someValuesFrom` restriction, e.g. `LimitedPartnership` ⊑ `hasGeneralPartner` some `GeneralPartner` | `min_count: 1` at the `from` end |
| Qualified cardinality, e.g. `Trust` ⊑ `isGovernedBy` exactly 1 `TrustAgreement` | Counts on the relationship to the qualified class, on the inverse here, e.g. `count: 1` at the `to` end of `TrustAgreement` `GOVERNS` `Trust` |
| Restriction on a datatype property, e.g. `Shareholding` ⊑ `consistsOfNumberOfUnits` exactly 1 | Property of the restricted class, single-valued, e.g. `Shareholding.consistsOfNumberOfUnits` a `FLOAT`, with an `EXISTS` constraint |
| Datatype property that isn't functional, e.g. `hasOwnershipPercentage` | A `LIST<T>` on each class of its domain, e.g. `EntityOwnership.hasOwnershipPercentage` a `LIST<FLOAT>` |

347 of the 775 relationships carry counts from a class restriction, 132 of them from qualified cardinalities, and 34
come from functional properties. 87 of the 98 node properties are placed by a restriction, and 49 have an `EXISTS`
constraint because a restriction requires at least one value.

### Where the ontology differs from FIBO

- **Every node has a `uri` key.** FIBO individuals are identified by their IRI. The ontology makes it a property and
  a key, so that nodes can be matched and relationships resolved.
- **Deprecated classes are dropped.** At this commit FIBO has deprecated four classes of
  `BE/OwnershipAndControl/Executives`, `Authorization`, `AuthorizedParty`, `AuthorizingParty` and
  `LegallyDelegatedAuthority`, in favour of the Commons classes of the same names in `Commons/BusinessAuthorizations`,
  along with the properties that used them. They aren't nodes, so the labels belong to the Commons classes, and no two
  classes of the closure share a local name; the board members, officers and nominees of the model are authorised
  through the Commons classes.
- **Deprecated properties are dropped.** FIBO's `authorizes`, `authorizesThrough`, `delegatesControlTo`,
  `hasAuthorizedParty`, `hasAuthorizingParty`, `hasDelegatedControlOf`, `hasResponsibleParty`, `isAuthorizedBy`,
  `isAuthorizedThrough`, `hasDesignation` and `hasTag` are deprecated at this commit. The Commons properties of the
  same names that replace the first ones are kept, e.g. `BeneficialOwner` `DELEGATES_CONTROL_TO` `ControllingNominee`
  comes from `Commons/BusinessAuthorizations`.
- **Some datatype properties are left out.** 31 of the 95 are neither given a domain nor restricted, from `alt`,
  `hasLatitude` and `hasLongitude` to `hasFirstName`, `hasLastName` and `wasFormerlyKnownAs`, and have no node to
  attach them to; the generator lists them.
- **Subclass axioms that are unions aren't kept.** Five classes are subclasses of a union of classes rather than a
  named class, `MeasurementReference`, `Occurrence`, `PhysicalAddressingScheme`, `SettlementNettingProvision` and
  `TaxIdentifier`. That's a choice, not a supertype, so it can't be an implied label.
- **One `owl:hasValue` is dropped.** An `AssignableContract` `isAssignable` true fixes a value rather than a type.
- **Some minimums can't all be met.** FIBO's restrictions on owners' equity need every `PaidInCapital` and
  `RetainedEarnings`, as `OwnersEquity`, to have a `PaidInCapital` and a `RetainedEarnings` of its own. The model
  keeps the counts as FIBO states them; the sample leaves them open, as above.
- **Many relationships end at `Thing`.** Where neither a property, its inverse nor its superproperties gives a
  domain or range, the end is `Thing`, e.g. `Thing` `PLAYS_ROLE` `BoardMember`. 219 of the 775 relationships touch
  `Thing`, which every node also carries as its top label.
- **Individuals and some property axioms aren't modelled.** The closure's 52 named individuals, its 21
  `owl:propertyChainAxiom`s and its 2 `owl:propertyDisjointWith` declarations have no equivalent in the format.

## Validation

The model is valid against the [JSON Schema](https://github.com/neo4j/ontology-graph-spec/blob/main/ontology-graph-spec.schema.json),
and so is the simplified model. Its relationship endpoints resolve, its keys cover existing properties, its counts are
well formed, and every node, relationship and property records the IRI of the term it came from. `cypher.py` checks
the sample data against it before writing `model.cypher`.

## Queries

Who owns which entity, and how much, from the ownership situations:

```cypher
MATCH (owner)-[:PLAYS_ROLE]->(:Owner)-[:IS_OWNING_PARTY]->(o:EntityOwnership)-[:HAS_SUBJECT_ROLE]->(:Role)<-[:PLAYS_ROLE]-(owned)
MATCH (owned)-[:HAS_NAME]->(name:OrganizationName)
RETURN owner.uri, name.hasTextValue AS owned, o.hasOwnershipPercentage AS percentage
```

Who has de jure control of what:

```cypher
MATCH (c:DeJureControl)-[:HAS_PARTY_IN_CONTROL]->(:ControllingParty)<-[:PLAYS_ROLE]-(controller),
      (c)-[:INVOLVES_CONTROLLED_THING]->(:ControlledThing)<-[:PLAYS_ROLE]-(controlled)
RETURN controller.uri, controlled.uri
```

The officers and directors of Harbor Lane Holdings, Inc.:

```cypher
MATCH (p:Person)-[:PLAYS_ROLE]->(role)<-[:HAS_PARTY_IN_CONTROL]-(:Control)-[:INVOLVES_CONTROLLED_THING]->(:ControlledThing)<-[:PLAYS_ROLE]-(:Corporation {uri: 'https://example.com/harbor-lane-group/parent'})
WHERE role:CorporateOfficer OR role:BoardMember
MATCH (p)-[:HAS_NAME]->(name:PersonName)
RETURN name.hasFullLegalName AS person, [l IN labels(role) WHERE l IN ['ChiefExecutiveOfficer', 'ChiefFinancialOfficer', 'NonExecutiveBoardMember']] AS roles
```
