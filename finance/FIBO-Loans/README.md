# FIBO loans (EDM Council)

An ontology for the loan modules of [FIBO](https://spec.edmcouncil.org/fibo), the Financial Industry Business
Ontology. The EDM Council and the Object Management Group develop it together, and it is licensed under
[MIT](https://opensource.org/licenses/MIT). FIBO is a formal model of the financial industry: the instruments,
products, business entities and processes the industry runs on, described as OWL ontologies that banks,
regulators, data vendors and consultants use for data governance, risk management and reporting.

This subset takes the ten modules of FIBO's `LOAN` domain that cover lending, and follows their imports:

- loans in general: loans, their borrowers, lenders, servicers and collateral, loan phases, and the events in a
  loan's life such as collateral valuations, prepayments and default proceedings (`LOAN/LoansGeneral/Loans`,
  `LOAN/LoansGeneral/LoanEvents`)
- loan applications: the application, the monthly income and debt-to-income ratio a lender decides on, borrower
  assessments, credit ratings and pre-approvals (`LOAN/LoansGeneral/LoanApplications`)
- loan products and specific loans: loan products and offerings, commercial, consumer and student loans, and card
  accounts and payment cards (`LOAN/LoansSpecific/LoanProducts`, `CommercialLoans`, `ConsumerLoans`, `StudentLoans`,
  `CardAccounts`)
- mortgages: loans secured by real estate, closed-end, open-end and reverse mortgage loans, the security agreements
  that pledge the property, lien positions, and mortgage origination (`LOAN/RealEstateLoans/Mortgages`,
  `LOAN/RealEstateLoans/MortgageOrigination`)

Their imports close over the FIBO modules these build on: the foundations (agreements and contracts, parties,
accounting, dates, places), the business entity modules (legal entities, ownership and control), the financial
business and commerce modules (debt, financial instruments, products and services, functional entities), FIBO's
loan regulation module, and the OMG Commons Ontology Library and OMG Languages, Countries and Codes (LCC) modules
they depend on.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The ontology, as YAML and as JSON |
| [`generate.py`](generate.py) | Generates both files from the pinned commit of the FIBO repository, with the engine it shares with the other FIBO standards, [`../../fibo.py`](../../fibo.py) |
| [`model.svg`](model.svg) | A diagram of the ontology |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: a 30-year fixed-rate residential mortgage loan, from application to its first payment |
| [`model.cypher`](model.cypher) | A Cypher script creating the model's constraints and loading the sample data |
| [`simplified/`](simplified) | A simplified ontology of the standard's base entities, as a property graph, with its own diagram, sample data and Cypher script |
| [`../../visualise.py`](../../visualise.py) | Generates the diagram (shared by every standard) from `model.json`, checking that `model.yaml` matches it |
| [`../../cypher.py`](../../cypher.py) | Generates `model.cypher` (shared by every standard) from `model.json` and `sample.json` |

## Source

The model is generated from commit
[`33a92cd`](https://github.com/edmcouncil/fibo/tree/33a92cd34285d532c158da97bb42add089f135d3) (27 October 2026) of
the [FIBO repository](https://github.com/edmcouncil/fibo), the commit [FIBO legal](../../legal/FIBO-Legal) is
generated from, whose production version IRI is dated 2026-10-01. `generate.py` names the ten entry modules
`LOAN/LoansGeneral/Loans`, `LoanEvents` and `LoanApplications`, `LOAN/LoansSpecific/LoanProducts`, `CommercialLoans`,
`ConsumerLoans`, `CardAccounts` and `StudentLoans`, and `LOAN/RealEstateLoans/Mortgages` and `MortgageOrigination`,
the areas of the diagram and the `SIMPLIFIED` spec; [`../../fibo.py`](../../fibo.py), the engine the FIBO standards
share, follows the entry modules' `owl:imports` to their full closure and builds the model. The closure has 84
modules:

| Family | Modules |
|---|---|
| `LOAN` | 11: the ten entry modules and `LOAN/LoansGeneral/LoansRegulatory`, which they import |
| `FND` | 29 foundation modules |
| `BE` | 14 business entity modules |
| `FBC` | 8 financial business and commerce modules |
| `Commons` | 20 modules of the OMG Commons Ontology Library |
| `LCC` | 2 modules of OMG Languages, Countries and Codes: `LCC/Countries/CountryRepresentation` and `LCC/Languages/LanguageRepresentation` |

FIBO modules are downloaded from `raw.githubusercontent.com` at the pinned commit. Modules of the OMG
specifications, Commons and LCC, are downloaded from their IRIs, e.g. `https://www.omg.org/spec/Commons/...`, with
RDF/XML content negotiation. Each module is fetched once and cached in memory, and a failed download is reported
with its URL and stops the script. To regenerate:

```bash
python3 generate.py                          # downloads the pinned commit from GitHub and Commons and LCC from the OMG
python3 generate.py path/to/fibo             # or a FIBO checkout; Commons and LCC still come from the OMG
```

The script needs only the Python standard library. It prints the module, node and relationship counts, the labels
it had to give their module, and a report of every construct it had to drop, so nothing is left out silently.

### What the modules cover

The 1,188 nodes split by area, which follows the module a class is defined in:

- 127 nodes of loans and loan products: `LOAN/LoansGeneral` and `LOAN/LoansSpecific`
- 56 nodes of mortgages and real estate: `LOAN/RealEstateLoans` and `FND/Places`
- 235 nodes of debt, credit and accounts: `FBC/DebtAndEquities`, `FBC/FinancialInstruments`,
  `FBC/ProductsAndServices` and `FND/Accounting`
- 770 nodes of Commons foundations and other support modules: the rest of the FIBO foundations and the business
  entity modules, `FBC/FunctionalEntities`, the 20 Commons and 2 LCC modules, and `Thing`

The `LOAN` modules themselves define 148 classes. The rest of the model is what they stand on: a mortgage loan is a
closed-end credit agreement, a written contract, a debt instrument and a financial instrument, and each of those
comes from another module.

## Diagram

[`model.svg`](model.svg) draws each node as a card and each relationship as an arrow from domain to range. A solid,
darker arrow is required: a class restriction says every source node has one or more, e.g. every `Loan`
`HAS_PRINCIPAL_AMOUNT` some `MonetaryAmount`. A dashed arrow means every source node has at most one, and a thin solid
arrow is otherwise unconstrained. Arrows are named by their relationship type wherever the name fits without
overlapping a card or another name, with required relationships placed first. Dotted arrows point from a subclass to
the superclass whose label it also carries. With 1,188 cards, the diagram is a poster to zoom into rather than a
page to read.

Cards are coloured by area, which each card also prints, alongside its module (e.g. `LOAN/RealEstateLoans`) and its
number of properties:

- Loans and loan products
- Mortgages and real estate
- Debt, credit and accounts
- Commons foundations and other support modules

Opened in a browser, hovering a card or arrow shows its name and description, and each card links to its term IRI,
which the FIBO, Commons and LCC sites resolve. To regenerate:

```bash
python3 ../../visualise.py .   # from this folder; or ../../visualise.py alone to redraw every standard
```

## Sample data

`sample.json` and `model.cypher` show a 30-year fixed-rate residential mortgage loan of USD 400,000 at 6.25% that the
fictional Harbor Point Bank, N.A. makes to Jordan Ellis to buy a single-family house at 14 Linden Lane, Falmouth,
Maine. The data follows the loan from Ellis's application, with her monthly income and debt-to-income ratio, to the
closed-end mortgage loan itself: its lender, borrower and their contract roles, its principal, interest rate,
execution, funding and maturity dates, its debt, disclosure and use-of-proceeds terms, and the loan officer who
originated it. Beside it is the mortgage, the security agreement that gives the bank a first lien on the house,
which Casco Bay Appraisal LLC valued at USD 505,000 in an appraisal, a FIBO collateral valuation event. Then comes the
servicing: the bank, as servicer, opens the loan account under a servicing agreement, numbers and registers it, and
schedules 360 payments, the first of which, USD 2,462.87, is posted on 3 August 2026. Around it are the parties'
names, addresses and jurisdictions, and the US dollar. The data has 83 nodes and 178 relationships.

FIBO asks a great deal of a sample: a loan must have at least two contract parties, a principal party, a counterparty,
a creditor and a debtor, an issuer, a currency, a market category, a document that evidences it and a security
agreement subordinate to it, and each of those has requirements of its own. A borrower, for one, must buy a product
from a supplier, since FIBO makes every `Borrower` a `Customer` and a `Buyer`; in the sample Ellis buys the bank's
fixed-rate mortgage product. The data meets every minimum count the model places but two, which `sample.json`'s
`open` map lists with its reasons: the account's register and the bank as registrar of its account numbers would each
need a `RegistrationAuthority` to manage or designate them, but a bank numbering its own loan accounts has none.

```bash
python3 ../../cypher.py .    # regenerates model.cypher from model.json and sample.json
```

`model.cypher` creates the model's constraints and merges the sample data, so it can be run again. It needs the
Enterprise Edition of Neo4j 5 or later, for its node key and property existence constraints:

```bash
cypher-shell -f model.cypher
```

## Mapping

The mapping is the one [FIBO legal](../../legal/FIBO-Legal#mapping) describes, since both are generated by
[`../../fibo.py`](../../fibo.py): each class is a node labelled by its local name, each `rdfs:subClassOf` a named class
an implied label, each object property a relationship from its domain to its range in upper snake case (one direction
per inverse pair, the active voice kept), each restriction a count or a narrower end, and each datatype property a
property of the classes of its domain or the classes that restrict it. Some examples from the loan modules:

| FIBO (OWL) | Ontology |
|---|---|
| Class, e.g. `fibo-loan-reln-mtg:ClosedEndMortgageLoan` | Node `ClosedEndMortgageLoan` |
| `rdfs:subClassOf`, e.g. `ClosedEndMortgageLoan` of `ClosedEndCredit` and `LoanSecuredByRealEstate` | Implied labels: a `ClosedEndMortgageLoan` node carries 15 labels, from `ClosedEndCredit` and `LoanSecuredByRealEstate` up to `FinancialInstrument` and `Thing` |
| `owl:someValuesFrom` restriction, e.g. `LoanSecuredByRealEstate` ⊑ `isCollateralizedBy` some `RealProperty` | `LoanSecuredByRealEstate` `IS_COLLATERALIZED_BY` `RealProperty` with `min_count: 1` at the `from` end |
| `owl:qualifiedCardinality`, e.g. `LoanApplication` ⊑ `hasApplicationDate` exactly 1 `ExplicitDate` | `LoanApplication` `HAS_APPLICATION_DATE` `ExplicitDate` with `count: 1` |
| Restriction on a datatype property, e.g. `LoanPaymentSchedule` ⊑ `hasAnticipatedNumberOfPayments` min 1 | Property `LoanPaymentSchedule.hasAnticipatedNumberOfPayments`, a `LIST<INTEGER>`, with an `EXISTS` constraint |
| Restriction on a datatype property without a maximum, e.g. `Loan` ⊑ `isInterestOnly` min 0 | Property `Loan.isInterestOnly`, a `LIST<BOOLEAN>`, since neither the property nor the restriction limits it to one value |

802 of the 1,583 relationships carry counts; 525 come from qualified cardinalities. Of the 158 node properties, 135
are placed by a restriction, and 79 `EXISTS` constraints follow from restrictions that require a value. 360
relationships touch `Thing`, where FIBO and Commons leave a property's domain or range open.

### Where the ontology differs from FIBO

Everything [FIBO legal](../../legal/FIBO-Legal#where-the-ontology-differs-from-fibo) lists applies here too: every
node has a `uri` key, qualified cardinalities become counts, datatype-property restrictions place properties,
datatypes are rounded to Neo4j's, properties aren't inherited, and individuals and property axioms beyond
subproperties aren't kept. What is particular to this closure:

- **Labels that two classes share.** 18 labels carry the name of the module that defines them. Fourteen Commons
  classes share their local name with an LCC class, e.g. `Country`, `GeographicRegion`, `Identifier` and `CodeSet`;
  FIBO builds on Commons, so the Commons class keeps the plain label and the LCC class gets its module appended, e.g.
  `CountryCountryRepresentation` and `IdentifierLanguageRepresentation`. `Alpha2Code` and `Alpha3Code` are each
  defined by both LCC's country and its language representation, so both get their module, e.g.
  `Alpha2CodeCountryRepresentation` and `Alpha2CodeLanguageRepresentation`. The generator lists them all when it runs.
- **Deprecated classes are dropped.** FIBO marks seven classes of the closure deprecated, in favour of Commons or
  another FIBO module: `Authorization`, `AuthorizedParty`, `AuthorizingParty` and `LegallyDelegatedAuthority` of
  `BE/OwnershipAndControl/Executives`, the `Holding` of `FBC/ProductsAndServices/FinancialProductsAndServices`, and
  `TractIdentifier` and `TractOfLand` of `FND/Places/RealProperty`. They aren't nodes, as deprecated properties aren't
  relationships, so their successors keep the plain labels: Commons' `Authorization`, `FND/OwnershipAndControl`'s
  `Holding` and Commons' `TractOfLand`.
- **LCC is part of the closure.** `FBC/FunctionalEntities/FinancialServicesEntities` imports LCC's
  `CountryRepresentation`, which imports its `LanguageRepresentation`. Together they define 51 classes: countries,
  subdivisions and their codes, and languages, scripts and their codes. They sit beside Commons' own countries and
  regions, which most of FIBO uses.
- **Some datatype properties are still left out.** 47 datatype properties are neither given a domain nor
  restricted, e.g. `hasGivenName`, `hasURL` and `hasRenewalDate`, and have no node to attach them to.
- **Fifteen subclass axioms that are unions aren't kept.** E.g. a `SecuredLoan` and a `CustomerAccountHolder` are
  subclasses of a union of classes rather than a named class, which can't be an implied label.
- **Three `owl:hasValue` restrictions are dropped**, on `AssignableContract`, `LedgerAccountClassifier` and
  `NegotiableSecurity`, since they fix a value rather than a type.
- **A loan application isn't linked to its loan.** FIBO describes the application, its applicant and the figures in
  it, but no relationship from an application to the loan it leads to, so the sample's application and loan meet
  only through Ellis, who plays both roles.

## Validation

The model is valid against the [JSON Schema](https://github.com/neo4j/ontology-graph-spec/blob/main/ontology-graph-spec.schema.json). Its relationship
endpoints resolve, its keys cover existing properties, its counts are well formed, and its names and descriptions are
within the length limits; every node carries `Thing`, and every node, relationship and property records the IRI of
the term it came from.

## Queries

The loan with its borrower, lender and the property that secures it:

```cypher
MATCH (loan:Loan)-[:HAS_BORROWER]->(:Borrower)<-[:PLAYS_ROLE]-(borrower),
      (loan)-[:HAS_LENDER]->(:Lender)<-[:PLAYS_ROLE]-(lender),
      (loan)-[:IS_COLLATERALIZED_BY]->(property:RealProperty)
RETURN borrower.hasTextualName, lender.hasTextualName, property.uri
```

The loan's principal, rate and maturity:

```cypher
MATCH (loan:Loan)-[:HAS_PRINCIPAL_AMOUNT]->(principal:MonetaryAmount),
      (loan)-[:HAS_INTEREST_RATE]->(rate:InterestRate),
      (loan)-[:HAS_MATURITY_DATE]->(maturity:ExplicitDate)
RETURN principal.hasAmount, rate.hasRateValue, maturity.hasDateValue
```

The payments posted to the loan's account:

```cypher
MATCH (loan:Loan)-[:HAS_CORRESPONDING_ACCOUNT]->(account:LoanSpecificCustomerAccount),
      (payment:IndividualPaymentTransaction)-[:APPLIES_TO_ACCOUNT]->(account),
      (payment)-[:HAS_PAYMENT_AMOUNT]->(amount:MonetaryAmount),
      (payment)-[:HAS_POSTING_DATE]->(posted:PostingDate)
RETURN posted.hasDateValue, amount.hasAmount
ORDER BY posted.hasDateValue
```
