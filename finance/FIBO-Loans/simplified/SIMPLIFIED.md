# FIBO loans

![FIBO loans simplified ontology](model.svg)

`Finance`

Follow a loan from application to payment — who borrowed, who lent, who services it, what secures it and what has
been paid — as one graph, so a lender's book can be queried by borrower, collateral or servicer instead of being
reassembled from separate systems.

## Overview

### Lending, from application to repayment

FIBO, the Financial Industry Business Ontology, is the EDM Council's formal model of the financial industry: the
instruments, entities and processes the industry runs on, written as OWL ontologies that banks, regulators, data
vendors and consultants use for data governance, risk management and reporting. Its loan modules cover lending:
applications and the figures a lender decides on, loans and the parties to them, the collateral that secures them,
their servicing, and the mortgages, commercial, consumer and student loans and card accounts built on them.

What makes lending data hard is that one loan touches many hands and many systems. The application lives in an
origination system, the loan contract in a document store, the mortgage in a land registry, the appraisal with a
valuation firm, and the payments in a servicing platform. A borrower is one person, but they are an applicant in one
system, a debtor in another and a property owner in a third, and the bank is both the lender and, often, the servicer.

The answers lie in connections. A loan read as a graph links its borrower, lender, originator and servicer, the
property that secures it and who owns and valued that property, and the payments made towards it. Questions such as
"which loans does this servicer collect on" or "how much of the property's value is borrowed against" become a walk
from one node to the next.

### What it helps with

The reference ontology helps with the questions that come up when loans are managed as data:

| Problem | How the reference ontology helps |
|---|---|
| The same person is an applicant, a borrower and an owner in different systems | One `Party` `SUBMITTED` the `LoanApplication`, is the loan's `HAS_BORROWER` and `OWNS` the `Property` |
| The lender and the servicer may or may not be the same company | `HAS_LENDER` and `SERVICED_BY` are separate relationships from the `Loan`, to the same or different `Party` |
| A loan's terms are spread across documents | `principalAmount`, `interestRate`, `term`, `executionDate`, `fundingDate` and `maturityDate` sit on the `Loan` |
| Collateral and its value are held apart from the loan | `SECURED_BY` links the loan to the `Property`, with its `lienPosition`, and the property carries its `appraisedValue`, so loan-to-value is one query |
| Who valued the collateral matters for risk and audit | `APPRAISED_BY` links the property to the appraiser |
| Payments are recorded against an account, not a loan | `HAS_PAYMENT` goes straight from the `Loan` to each `Payment`, and the account number and balance are on the loan |
| Loans come in kinds — mortgage, commercial, student — and a label per kind buries the common shape | `kind` on `Loan` names the FIBO subclass, e.g. `ClosedEndMortgageLoan`, with one label per node |

The model records what a loan is and what has happened to it, not whether it performs: delinquency, default and
credit risk need the full model's loan events, credit assessments and ratings. It is a deliberately small view — five
nodes where the full ontology has 1,188 — so loan products, card accounts, guarantees, contractual terms and
regulation need the full model in the folder above. FIBO also has no relationship from an application to the loan it
leads to, so they meet only through the party who submitted one and borrows the other.

## Ontology

The model is organised around the loan. On one side are the parties, each a `Party` that is a legal entity or a
person, linked from the `Loan` by the role they play: `HAS_BORROWER`, `HAS_LENDER`, `ORIGINATED_BY` and `SERVICED_BY`.
On the other is the `Property` it is `SECURED_BY`, which a party `OWNS` and a party has `APPRAISED_BY` it. Before the
loan comes the `LoanApplication` a party `SUBMITTED`; after it, the `Payment`s the loan `HAS_PAYMENT`.

Three design choices shape it. Party roles are relationships: FIBO has the loan point at a role the party plays, such
as `Borrower` or `Servicer`; here the loan points straight at the party, and the relationship's type names the role.
The mortgage is the `SECURED_BY` relationship: FIBO separates the loan from the mortgage, a security agreement that
pledges the property; here the loan points at the property, and the lien position is a property of the relationship.
And amounts, rates, dates, names and addresses are values: FIBO makes each of them a node — a `MonetaryAmount` in a
`Currency`, a `FixedInterestRate`, an `ExplicitDate`, a `ConventionalStreetAddress` — and here they are properties.

The loan's account is folded into it too: its number, balance and scheduled number of payments are properties of the
`Loan`. The sample data, a 30-year fixed-rate mortgage loan of USD 400,000 at 6.25% to a homebuyer in Maine, shows the
shape: the bank as lender and servicer, its loan officer as originator, the house as collateral with a first lien and
an appraised value of USD 505,000, the application, and the first monthly payment.

### Entities

| Entity | What it represents |
|---|---|
| `Loan` | A loan: an agreement under which a lender lends a principal amount to a borrower, to be repaid with interest, e.g. a mortgage loan; with the account its payments are made into |
| `Party` | A person or organisation that applies for, makes, owes, originates, services or secures a loan |
| `LoanApplication` | A request by a potential borrower to a potential lender to borrow money, containing the information used to decide whether to grant the loan |
| `Property` | Real property, land and the buildings on it, that secures a loan; with its address and appraised value |
| `Payment` | A payment of principal, interest or fees made towards a loan |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Loan` | `uri` | String | The IRI of the loan |
| `Loan` | `kind` | String | The kind of loan: `ClosedEndMortgageLoan`, `OpenEndMortgageLoan`, `ReverseMortgageLoan`, `CommercialLoan`, `ConsumerLoan`, `SecuredConsumerLoan`, `UnsecuredConsumerLoan`, `StudentLoan`, `MotorVehicleLoan` or `GovernmentSponsoredLoan` |
| `Loan` | `principalAmount` | Float | The amount lent. Every loan has one |
| `Loan` | `currency` | String | The currency the loan is denominated in, e.g. US Dollar |
| `Loan` | `interestRate` | Float | The annual interest rate, in percent, e.g. 6.25 |
| `Loan` | `executionDate` | Date | When the loan agreement was signed |
| `Loan` | `fundingDate` | Date | When the loan was first funded |
| `Loan` | `maturityDate` | Date | When the loan is due to be repaid in full |
| `Loan` | `term` | Duration | How long the loan runs for, e.g. P30Y |
| `Loan` | `numberOfPayments` | Integer | How many payments the loan's payment schedule anticipates, e.g. 360 |
| `Loan` | `isInterestOnly` | Boolean | Whether the borrower pays only interest for a time |
| `Loan` | `governingLaw` | String | The jurisdiction whose law governs the loan, e.g. Maine |
| `Loan` | `accountNumber` | String | The number of the loan's account with its servicer |
| `Loan` | `balance` | Float | The principal still owed, as the loan's account last showed it |
| `Party` | `uri` | String | The IRI of the party |
| `Party` | `name` | String | The party's name, e.g. its legal name. Every party has one |
| `Party` | `kind` | String | `LegalEntity`, e.g. a bank, or `Person`. Every party has one |
| `Party` | `dateOfBirth` | Date | When a person was born |
| `LoanApplication` | `uri` | String | The IRI of the application |
| `LoanApplication` | `applicationDate` | Date | When the application was made. Every application has one |
| `LoanApplication` | `purpose` | String | What the applicant intends the loan for |
| `LoanApplication` | `preApprovalRequested` | Boolean | Whether the applicant asked to be pre-approved |
| `LoanApplication` | `monthlyIncome` | Float | The qualifying monthly income of all the borrowers on the application |
| `LoanApplication` | `debtToIncomeRatio` | Float | All the borrowers' monthly debt payments over their monthly income, e.g. 0.3 |
| `Property` | `uri` | String | The IRI of the property |
| `Property` | `addressLine` | String | The first line of the property's address |
| `Property` | `city` | String | The city of the property's address |
| `Property` | `postalCode` | String | The postal code of the property's address |
| `Property` | `region` | String | The state or other subdivision the property is in, e.g. Maine |
| `Property` | `dwellingUnits` | Integer | How many homes the property has |
| `Property` | `appraisedValue` | Float | The market value an appraiser estimated for the property |
| `Payment` | `uri` | String | The IRI of the payment |
| `Payment` | `amount` | Float | How much was paid. Every payment has one |
| `Payment` | `date` | Date | When the payment was made. Every payment has one |
| `Payment` | `postingDate` | Date | When the payment was posted to the account |
| `Payment` | `description` | String | What the payment was for |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `SUBMITTED` | `Party` → `LoanApplication` | The party applied for a loan with the application |
| `HAS_BORROWER` | `Loan` → `Party` | The party the loan is made to, who owes it |
| `HAS_LENDER` | `Loan` → `Party` | The party that makes the loan and is owed it |
| `ORIGINATED_BY` | `Loan` → `Party` | The loan officer who originated the loan |
| `SERVICED_BY` | `Loan` → `Party` | The party that collects the loan's payments on the lender's behalf |
| `SECURED_BY` | `Loan` → `Property` | The property pledged as collateral for the loan, by the mortgage that secures it |
| `OWNS` | `Party` → `Property` | The party owns the property |
| `APPRAISED_BY` | `Property` → `Party` | The party that valued the property, in its appraisal |
| `HAS_PAYMENT` | `Loan` → `Payment` | A payment made towards the loan, into its account |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `SECURED_BY` | `lienPosition` | String | The priority of the lender's lien on the property, e.g. first |
