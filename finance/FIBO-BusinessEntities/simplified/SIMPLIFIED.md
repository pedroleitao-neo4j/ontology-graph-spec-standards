# FIBO business entities and ownership

![FIBO business entities and ownership simplified ontology](model.svg)

`Finance`

Know who stands behind a company — who owns it and how much, who controls it, who runs it and who benefits — so a
corporate group, its shareholders, trusts and officers are one connected graph.

## Overview

### Who owns and controls a company

Banks, regulators and compliance teams need to know who they are dealing with. Know-your-customer and anti-money
laundering rules require a firm to identify the people who ultimately own or control a client; risk teams need to
roll exposures up to an ultimate parent; regulators collect group structures to see where risk concentrates. The
answers sit in company registries, shareholder lists, trust deeds and board minutes, each describing a piece of the
picture in its own terms.

The pieces are hard to join. A company is owned by another company, which is owned partly by a person and partly by a
trust, which that same person set up and benefits from; a director of one company is the trustee of another. The
Financial Industry Business Ontology (FIBO), maintained by the EDM Council, gives these relationships one vocabulary:
legal entities and their forms, shareholdings and ownership percentages, de jure and de facto control, parents and
subsidiaries, officers, directors, trustees and beneficial owners.

The answer is a graph. Ownership and control are chains: following `OWNS` from a subsidiary up through its parent to
the trust and the person behind it is what finding an ultimate beneficial owner means, and a person's roles across
several entities only show when they are read together.

### What it helps with

The model answers the questions anyone mapping a corporate group asks.

| Problem | How the reference ontology helps |
|---|---|
| An entity must be identified unambiguously | Every `LegalEntity` carries its legal `name`, its `lei`, its `registrationNumber` and its `legalForm` |
| The law an entity is subject to must be known | `ORGANIZED_IN` links each entity to the `Jurisdiction` it is incorporated or registered in |
| Group structure must be traced to the top | `OWNS` and `CONTROLS` between legal entities link a subsidiary to its parent, up to its global ultimate parent |
| Ownership must be quantified | `OWNS` carries the `percentage`, the number of `units` held and the date `acquired` |
| Owners hidden behind trusts or nominees must be found | `BENEFICIALLY_OWNS` links a person to the entity whose shares are held for them, e.g. by a trust |
| The people running an entity must be known | `HOLDS_ROLE` links a person to an entity with their `role`, e.g. `ChiefExecutiveOfficer` or `NonExecutiveBoardMember` |
| Trusts and partnerships have their own parties | `HOLDS_ROLE` also covers trustees, trustors, beneficiaries and partners, and `GOVERNS` links each to its `Agreement` |

Some caution is due. The full ontology expresses ownership and control as situations and roles, so one simplified
`OWNS` stands for a role, a shareholding and an ownership situation; data mapped from FIBO needs those joined. The
simplified model leaves out equity, capital, employment and authorizations, and a beneficial ownership percentage is
only as good as the holding it is computed from.

## Ontology

The model is four nodes and nine relationships. `LegalEntity` holds every kind of entity, `Person` the natural
persons, `Jurisdiction` the places whose law applies and `Agreement` the agreements that govern trusts, partnerships
and boards. `OWNS`, `BENEFICIALLY_OWNS`, `CONTROLS` and `HOLDS_ROLE` connect people and entities to the entities they
own, control or work for.

Two design choices matter. Roles and situations become relationships: where FIBO has a shareholder role owning a
shareholding that is the asset of an ownership situation with a percentage, here a shareholder `OWNS` the entity with
the percentage on the relationship. And kinds become properties: where the full model has dozens of subclasses of
legal entity, party role and agreement, here a `kind` or `role` names the FIBO class.

Values stay on the nodes: names, identifiers, legal forms, addresses and dates are properties. What is left out
entirely are shareholders' equity and capital, employment, authorizations and delegated control, functional
entities, and the schemes behind identifiers and legal forms — the full model, with 587 nodes and 775 relationships,
keeps those.

### Entities

| Entity | What it represents |
|---|---|
| `LegalEntity` | An organisation the law recognises as a person, able to own property, enter contracts and be held liable, e.g. a corporation, a private limited company, a partnership or a trust; with its name, identifiers, legal form and address |
| `Person` | A natural person: someone who can own or control an entity, or hold a role in it |
| `Jurisdiction` | A jurisdiction whose law entities are organised under, e.g. Delaware or England and Wales |
| `Agreement` | An agreement that governs a legal entity: the trust agreement of a trust, the partnership agreement of a partnership, or the agreement setting out a corporation's board |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `LegalEntity` | `uri` | String | The IRI of the legal entity |
| `LegalEntity` | `name` | String | The legal name of the entity |
| `LegalEntity` | `kind` | String | The kind of legal entity, the FIBO class it is, e.g. `PrivateLimitedCompany` |
| `LegalEntity` | `legalForm` | String | The entity legal form under the law of its jurisdiction, e.g. private limited company |
| `LegalEntity` | `lei` | String | The entity's Legal Entity Identifier, the 20-character ISO 17442 code |
| `LegalEntity` | `registrationNumber` | String | The identifier the entity is registered under in its jurisdiction, e.g. a company number |
| `LegalEntity` | `incorporationDate` | Date | When the entity was incorporated |
| `LegalEntity` | `addressLine`, `city`, `postalCode` | String | The entity's legal address |
| `Person` | `uri` | String | The IRI of the person |
| `Person` | `name` | String | The full legal name of the person |
| `Person` | `dateOfBirth` | Date | When the person was born |
| `Jurisdiction` | `uri`, `name` | String | The IRI and name of the jurisdiction |
| `Jurisdiction` | `region` | String | The geographic region the jurisdiction reaches |
| `Agreement` | `uri`, `name` | String | The IRI and name of the agreement |
| `Agreement` | `kind` | String | `TrustAgreement`, `PartnershipAgreement` or `BoardAgreement` |
| `Agreement` | `text` | String | The wording of its main provision |
| `OWNS` | `percentage` | Float | The percentage of the entity owned, e.g. `62.0` |
| `OWNS` | `units` | Float | The number of shares or other units held |
| `OWNS` | `acquired` | Date | When the holding was acquired |
| `BENEFICIALLY_OWNS` | `percentage` | Float | The percentage of the entity the beneficially owned holding amounts to |
| `CONTROLS` | `role` | String | The FIBO role of the controlling entity, e.g. `GlobalUltimateParent` |
| `CONTROLS` | `basis` | String | `DeJure` or `DeFacto` |
| `CONTROLS` | `since` | Date | When the control began |
| `HOLDS_ROLE` | `role` | String | The FIBO role the person holds, e.g. `ChiefExecutiveOfficer` or `Trustee` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `ORGANIZED_IN` | `LegalEntity` → `Jurisdiction` | The jurisdiction whose law the entity is incorporated or registered under |
| `OWNS` | `LegalEntity` → `LegalEntity`, `Person` → `LegalEntity` | A holding of shares or another ownership interest in the entity |
| `BENEFICIALLY_OWNS` | `Person` → `LegalEntity` | The person enjoys the benefits of a holding in the entity that someone else holds |
| `CONTROLS` | `LegalEntity` → `LegalEntity` | The entity controls the other, e.g. as its parent or controlling shareholder |
| `HOLDS_ROLE` | `Person` → `LegalEntity` | A role the person holds in the entity: officer, director, trustee, trustor, beneficiary or partner |
| `GOVERNS` | `Agreement` → `LegalEntity` | The agreement governs the entity |
| `HAS_PARTY` | `Agreement` → `Person`, `Agreement` → `LegalEntity` | A party to the agreement |
