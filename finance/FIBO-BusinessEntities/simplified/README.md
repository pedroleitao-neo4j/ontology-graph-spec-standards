# FIBO business entities and ownership, simplified

A simplified view of the [FIBO business entities and ownership ontology](..) as a property graph, for readers who want
to see who owns and controls a company before they work through FIBO's roles, situations and the OMG Commons beneath
them. **Legal entities**, from corporations and private limited companies to partnerships and trusts, are organised
in **jurisdictions**. Legal entities and **people** own them, with the percentage and number of shares on the
relationship; people beneficially own them through others; legal entities control them, as a parent controls its
subsidiary; people hold roles in them, as officers, directors, trustees or partners; and **agreements** such as trust
and partnership agreements govern them. The model has four nodes and nine relationships, where the full ontology has
587 nodes and 775 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the corporate group of the full model's sample |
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
| `LegalEntity` | `uri` | `name`, `kind`, `legalForm`, `lei`, `registrationNumber`, `incorporationDate`, `addressLine`, `city`, `postalCode` | `LegalEntity`, `LegalPerson` and the kinds of entity, e.g. `PrivatelyHeldCompany`, `PrivateLimitedCompany`, `LimitedPartnership`, `RevocableTrust`; with its `OrganizationName`, `LegalEntityIdentifier`, `RegistrationIdentifier`, `EntityLegalForm` and `ConventionalStreetAddress` |
| `Person` | `uri` | `name`, `dateOfBirth` | `Person`, `LegallyCompetentNaturalPerson`, with its `PersonName` and `DateOfBirth` |
| `Jurisdiction` | `uri` | `name`, `region` | `Jurisdiction`, and the `GeographicRegion` it reaches |
| `Agreement` | `uri` | `name`, `kind`, `text` | `OrganizationCoveringAgreement`: `TrustAgreement`, `PartnershipAgreement`, `BoardAgreement`, with its main `ContractualElement` |

| Relationship | Stands for |
|---|---|
| `(LegalEntity)-[:ORGANIZED_IN]->(Jurisdiction)` | `IS_ORGANIZED_IN`, at most one per entity |
| `(LegalEntity)-[:OWNS {percentage, units, acquired}]->(LegalEntity)`, `(Person)-[:OWNS {…}]->(LegalEntity)` | An `Owner` role that `OWNS_ASSET` a `Shareholding` and `IS_OWNING_PARTY` of an `EntityOwnership`, with its `hasOwnershipPercentage`, the shareholding's `consistsOfNumberOfUnits` and `hasAcquisitionDate` |
| `(Person)-[:BENEFICIALLY_OWNS {percentage}]->(LegalEntity)` | A `BeneficialOwner` role, its `BeneficialOwnership` and the asset it `HAS_BENEFICIAL_OWNER` |
| `(LegalEntity)-[:CONTROLS {role, basis, since}]->(LegalEntity)` | A `Control` situation, its `HAS_PARTY_IN_CONTROL` and `INVOLVES_CONTROLLED_THING`, and `IS_CONTROLLING_PARTY_OF`; `role` the controlling party's class, e.g. `GlobalUltimateParent`, and `basis` whether the control is `DeJureControl` or `DeFactoControl` |
| `(Person)-[:HOLDS_ROLE {role}]->(LegalEntity)` | A party role the person plays: an officer, a board member, a trustee, trustor or trust beneficiary, a partner, a managing member or a sole proprietor |
| `(Agreement)-[:GOVERNS]->(LegalEntity)` | `GOVERNS`, from `OrganizationCoveringAgreement`, `TrustAgreement`, `PartnershipAgreement` and `BoardAgreement` |
| `(Agreement)-[:HAS_PARTY]->(Person)`, `(Agreement)-[:HAS_PARTY]->(LegalEntity)` | `HAS_CONTRACT_PARTY` and `HAS_PARTY_ROLE`, through the party's role |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Roles and situations become relationships.** FIBO describes ownership and control as situations with the roles
  parties play in them: a shareholder role owns a shareholding, which is the owned asset of an ownership situation
  that has an owning entity and a percentage. Here a shareholder simply `OWNS` the entity, with the percentage,
  number of shares and acquisition date on the relationship, and a parent `CONTROLS` its subsidiary.
- **Kinds of entity, role and agreement are properties.** The full model's dozens of subclasses of legal entity,
  party role and agreement are a `kind` or `role` here, naming the FIBO class, e.g. `PrivateLimitedCompany` or
  `ChiefExecutiveOfficer`.
- **Values stay on the nodes.** Names, the LEI and registration numbers, legal forms, addresses and dates are values
  rather than the identifier, scheme, name and date nodes of the full model.
- **Left out entirely.** Shareholders' equity and issued capital, employment, authorizations and delegated control,
  functional entities, the agreements' documents and the schemes that define identifiers and legal forms; the full
  model keeps them.
