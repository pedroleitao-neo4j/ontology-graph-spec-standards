# FIBO securities and derivatives, simplified

A simplified view of the [FIBO securities and derivatives ontology](..) as a property graph, for readers who want to
see how FIBO describes the instruments markets trade before they work through its modules and the foundations
beneath them. **Organizations** issue, hold and underwrite **securities**, such as shares and bonds, which are listed
on **exchanges**. **Derivatives**, such as swaps, options and futures, are entered into by organizations, exchange
**legs** that one organization pays and another receives, and are written on an underlier: a **reference rate** or a
security. The model has six nodes and eleven relationships, where the full ontology has 1,637 nodes and 2,078
relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the share, notes and swap of the full model's sample |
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
| `Organization` | `uri` | `name`, `city`, `jurisdiction` | `LegalEntity`, `Corporation`, `StockCorporation`, with its `OrganizationName` and `ConventionalStreetAddress` |
| `Exchange` | `uri` | `name`, `acronym` | `Exchange` |
| `Security` | `uri` | `name`, `kind`, `isin`, `nationalId`, `currency`, `price`, `priceDateTime`, `sharesOutstanding`, `couponRate`, `maturityDate` | `Security`, `Share`, `CommonShare`, `Bond`, `CorporateBond`, `DebtInstrument`, `ListedSecurity`, with its `InternationalSecuritiesIdentificationNumber`, `NationalSecuritiesIdentifyingNumber` and `SecurityPrice` |
| `Derivative` | `uri` | `name`, `kind`, `currency`, `expirationDate` | `DerivativeInstrument`, `Swap`, `InterestRateSwap`, `Option`, `Future`, `Forward` |
| `Leg` | `uri` | `kind`, `rate`, `currency`, `terms` | `SwapLeg`, `InterestRateSwapLeg`, `FixedInterestRateLeg`, `FloatingInterestRateLeg` |
| `ReferenceRate` | `uri` | `name`, `rate` | `ReferenceInterestRate`, `OvernightRate`, `InterestRateBenchmark`, `Underlier` |

| Relationship | Stands for |
|---|---|
| `(Organization)-[:ISSUES]->(Security)` | An organization playing the `Issuer` role, which `ISSUES` the `FinancialInstrument`; every security has one |
| `(Organization)-[:HOLDS {units}]->(Security)` | `Owner` `OWNS_ASSET` an `Asset`, e.g. a `Shareholding` of so many units, or a `DebtInstrument` `HAS_LENDER` the holder |
| `(Organization)-[:UNDERWRITES]->(Security)` | `Underwriter` `UNDERWRITES` a `SecuritiesOffering` that `APPLIES_TO` the security |
| `(Security)-[:LISTED_ON {listingDate}]->(Exchange)` | A `Listing` that `LISTS` the `ListedSecurity`, whose home exchange it is |
| `(Derivative)-[:HAS_PARTY {role}]->(Organization)` | `HAS_CONTRACT_PARTY`, through the `ContractParty` role the organization plays, with `HAS_PRINCIPAL_PARTY` and `HAS_COUNTERPARTY` as the role |
| `(Derivative)-[:HAS_LEG]->(Leg)` | `Swap` `HAS_LEG` `SwapLeg` |
| `(Leg)-[:PAID_BY]->(Organization)`, `(Leg)-[:RECEIVED_BY]->(Organization)` | `SwapLeg` `HAS_BUYER` `SwapPayingParty` and `HAS_SELLER` `SwapReceivingParty` |
| `(Leg)-[:BASED_ON]->(ReferenceRate)` | `FloatingInterestRate` `IS_BASED_ON` `ReferenceInterestRate`, and a rate-based leg's underlier |
| `(Derivative)-[:HAS_UNDERLIER]->(ReferenceRate)`, `(Derivative)-[:HAS_UNDERLIER]->(Security)` | `DerivativeInstrument` `HAS_UNDERLIER` an `Underlier`, which a rate or a security plays |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Roles collapse into relationships.** FIBO separates an organization from the roles it plays: issuer,
  shareholder, lender, borrower, swap payer and receiver, underwriter. The simplified model links the
  organization to the instrument directly, and keeps the role a derivative party plays as `role`.
- **Kinds are properties.** The full ontology's hierarchy of securities, derivatives and legs becomes a `kind`,
  e.g. `CommonShare`, `CorporateBond` or `InterestRateSwap`, or `Fixed` or `Floating` for a leg.
- **Values stay on the nodes.** An ISIN or CUSIP, a price and when it was observed, a coupon, a maturity date, a
  currency and a leg's rate are properties rather than nodes of their own, as are an organization's name, city and
  jurisdiction. A currency is its ISO 4217 code.
- **Contract terms are text.** The coupon, repayment, settlement and valuation terms of the full model, with their
  schedules, payments and amounts, are left out; a leg keeps its terms as text.
- **Left out entirely.** Offerings and prospectuses, identifier schemes and numbering agencies, registration
  authorities, lifecycles, owners' equity, settlement and valuation, and the foundations of places, addresses,
  dates and quantities.
