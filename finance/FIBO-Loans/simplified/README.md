# FIBO loans, simplified

A simplified view of the [FIBO loans ontology](..) as a property graph, for readers who want to see how FIBO describes
lending before they work through its modules and the FIBO foundations and OMG Commons beneath them. A **party**
submits a **loan application**. A **loan** is made by its lender to its borrower, originated by a loan officer and
serviced by a servicer, all of them parties. A **property** secures it, owned by its borrower and appraised by an
appraiser, and **payments** are made towards it. The model has five nodes and nine relationships, where the full
ontology has 1,188 nodes and 1,583 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the residential mortgage loan of the full model's sample |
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
| `Loan` | `uri` | `kind`, `principalAmount`, `currency`, `interestRate`, `executionDate`, `fundingDate`, `maturityDate`, `term`, `numberOfPayments`, `isInterestOnly`, `governingLaw`, `accountNumber`, `balance` | `Loan` and its subclasses, e.g. `ClosedEndMortgageLoan`, `CommercialLoan`, `StudentLoan`; its `MonetaryAmount`s, `InterestRate`, dates and `Duration`; the `LoanSpecificCustomerAccount`, its `AccountIdentifier` and `LoanPaymentSchedule` |
| `Party` | `uri` | `name`, `kind`, `dateOfBirth` | `Agent`: a `LegalEntity` or a `LegallyCompetentNaturalPerson`, and a person's `DateOfBirth` |
| `LoanApplication` | `uri` | `applicationDate`, `purpose`, `preApprovalRequested`, `monthlyIncome`, `debtToIncomeRatio` | `LoanApplication`, with the `AllBorrowersMonthlyIncome`, `BorrowerMonthlyIncome` and `TotalDebtExpenseRatio` it comprises |
| `Property` | `uri` | `addressLine`, `city`, `postalCode`, `region`, `dwellingUnits`, `appraisedValue` | `RealProperty`, its `ConventionalStreetAddress`, and the `AppraisedValue` of its appraisal |
| `Payment` | `uri` | `amount`, `date`, `postingDate`, `description` | `IndividualPaymentTransaction`, a `Payment`, with its amount and dates |

| Relationship | Stands for |
|---|---|
| `(Party)-[:SUBMITTED]->(LoanApplication)` | a `Requester`'s `SUBMITS`, with the party's `PLAYS_ROLE` |
| `(Loan)-[:HAS_BORROWER]->(Party)` | `HAS_BORROWER`, with the party's `PLAYS_ROLE` of `Borrower` |
| `(Loan)-[:HAS_LENDER]->(Party)` | `HAS_LENDER`, with the party's `PLAYS_ROLE` of `Lender` |
| `(Loan)-[:ORIGINATED_BY]->(Party)` | `HAS_ORIGINATOR_PERSON` |
| `(Loan)-[:SERVICED_BY]->(Party)` | `IS_SERVICED_BY`, with the entity's `PLAYS_ROLE` of `Servicer` |
| `(Loan)-[:SECURED_BY {lienPosition}]->(Property)` | the loan's and its mortgage's `IS_COLLATERALIZED_BY`, the loan's `REFERS_TO` the mortgage, and the `LenderLienPosition` that classifies it |
| `(Party)-[:OWNS]->(Property)` | an `Owner`'s `OWNS_ASSET` |
| `(Property)-[:APPRAISED_BY]->(Party)` | an `Appraiser`'s `PROVIDES` of an `Appraisal` and a `CollateralValuation` |
| `(Loan)-[:HAS_PAYMENT]->(Payment)` | the loan's `HAS_CORRESPONDING_ACCOUNT`, a transaction's `APPLIES_TO_ACCOUNT`, and the schedule's `HAS_MEMBER` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Party roles are relationships.** In FIBO, a party plays a role, such as `Borrower`, `Lender` or `Servicer`, and
  the loan points at the role, not at the party; a role also brings contract-party, creditor, debtor, customer and
  supplier roles with it. Here the loan points straight at the `Party`, and the relationship's type names the role:
  `HAS_BORROWER`, `HAS_LENDER`, `ORIGINATED_BY`, `SERVICED_BY`.
- **The mortgage is the `SECURED_BY` relationship.** FIBO separates the loan from the mortgage, a security
  agreement subordinate to it that pledges the property, with lien position and ownership interest classifiers of
  its own. Here the loan is `SECURED_BY` the property directly, and the lien position is a property of the
  relationship.
- **Amounts, rates, dates, names and addresses are values.** FIBO makes the principal a `MonetaryAmount` in a
  `Currency`, the rate a `FixedInterestRate` that is a ratio of two amounts, each date an `ExplicitDate`, a name a
  value of an `Agent` and an address a `ConventionalStreetAddress` that indexes a location in a subdivision. Here
  they are properties of the loan, party or property.
- **The account is part of the loan.** FIBO's loan has a `LoanSpecificCustomerAccount`, defined by a servicing
  agreement, numbered by a registered `AccountIdentifier`, with a balance and a payment schedule. Here the account
  number, balance and number of scheduled payments are properties of the `Loan`, and its payments hang off the loan.
- **The application's figures are values.** The applicants' monthly income and the debt-to-income ratio are
  properties of the `LoanApplication`. FIBO gives the ratio as a numerator and a denominator; here it is their
  quotient, e.g. 0.3.
- **Kinds are properties, not labels.** A loan's subclass is its `kind`, e.g. `ClosedEndMortgageLoan`, and a party's
  is `LegalEntity` or `Person`.
- **An application isn't linked to its loan.** FIBO has no relationship from a loan application to the loan it
  leads to, so neither does this model; they meet through the party who submitted one and borrows the other.
- **Left out:** loan products and offerings, card accounts and payment cards, the loan's contractual terms and
  documents, its debt, market category and issuer, the payment schedule as a node, credit assessments and ratings,
  loan phases and events other than appraisal, guarantees and mortgage insurance, the jurisdictions and places
  beyond a region's name, and the FIBO foundations, Commons and LCC classes that hold everything up.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: Harbor Point Bank, N.A.'s 30-year
fixed-rate mortgage loan of USD 400,000 at 6.25% to Jordan Ellis for a house in Falmouth, Maine. `cypher.py` checks it
against the model before writing [`model.cypher`](model.cypher). E.g. who plays which part in the loan:

```cypher
MATCH (loan:Loan)-[r]->(party:Party)
RETURN type(r) AS role, party.name, party.kind
ORDER BY role
```

And how much of the property's value the loan borrows against:

```cypher
MATCH (loan:Loan)-[s:SECURED_BY]->(p:Property)
RETURN p.addressLine, s.lienPosition, loan.principalAmount / p.appraisedValue AS loanToValue
```
