# FIBO securities and derivatives

![FIBO securities and derivatives simplified ontology](model.svg)

`Finance`

Describe the instruments markets trade — shares, bonds, swaps, options and futures — with who issues, holds and
underwrites them, where they are listed, and what a derivative's legs pay, so every instrument and its parties is one
connected graph.

## Overview

### One description of every instrument

Banks, asset managers, exchanges and regulators all hold data about the same instruments, and each describes them its
own way. A bond is a row in a trading system, a set of terms in a legal document, a position in a portfolio and a line
in a regulatory report, and the four rarely agree on what the bond is, who issued it or how it pays. FIBO, the
Financial Industry Business Ontology developed by the EDM Council and the Object Management Group, exists to fix
that: one formal description of the instruments, the parties around them and the terms that bind them.

What makes an instrument useful to describe is what surrounds it. A share is issued by a company, listed on an
exchange, identified by an ISIN and held by investors. A bond pays a coupon until it matures. A swap exchanges two
legs between two parties, one fixed and one floating, the floating one based on a published reference rate. Those
facts sit in different systems, under different identifiers.

The answer is a graph. An organization issues, holds and underwrites securities; a derivative links its parties
through its legs and to the rate or security it is written on. Asking which instruments an issuer has outstanding,
who holds them, or which swaps hedge which bonds only works when the instruments and their parties are read together.

### What it helps with

The model answers the questions anyone managing instrument data asks.

| Problem | How the reference ontology helps |
|---|---|
| The same instrument has many identifiers | Every `Security` carries its `isin` and its `nationalId`, e.g. a CUSIP, beside its `uri` |
| An issuer's instruments must be found together | `ISSUES` links an `Organization` to each `Security` it issues; every security has an issuer |
| Holdings must be traced to their holders | `HOLDS` links an `Organization` to the securities it holds, with how many `units` |
| Listings and prices must be known | `LISTED_ON` links a security to its `Exchange` with its `listingDate`; each security keeps its latest `price` and `priceDateTime` |
| Bond terms must be compared | A bond's `couponRate`, `maturityDate` and `currency` are values on it |
| A derivative's exposures must be understood | `HAS_PARTY` names its parties and their `role`; `HAS_LEG` its legs; `PAID_BY` and `RECEIVED_BY` who pays and receives each |
| Rate exposure must be tracked | `BASED_ON` and `HAS_UNDERLIER` link legs and derivatives to the `ReferenceRate`, e.g. SOFR, they depend on |
| The kind of instrument matters | Each `Security`, `Derivative` and `Leg` has a `kind`, e.g. `CommonShare`, `InterestRateSwap` or `Floating` |

Some caution is due. The simplified model keeps an instrument's main values but not its full terms: coupon
schedules, repayment, settlement and valuation terms are in the full ontology, and a leg keeps its terms only as
text. It collapses the roles FIBO separates, such as issuer, lender and swap payer, into relationships, so an
organization's role is read from the relationship's type. And it covers equities, debt and derivatives; funds,
corporate actions and structured products are outside the full ontology too.

## Ontology

The model is six nodes and eleven relationships. `Organization` holds the companies, banks and managers involved,
and `Exchange` the markets. `Security` holds the shares and bonds an organization issues, holds or underwrites.
`Derivative` holds the contracts written on rates or securities, `Leg` the two sides of a swap, and `ReferenceRate`
the published rates floating legs depend on.

Two design choices matter. Roles become relationships: where the full model has an organization play an `Issuer`,
`Shareholder`, `Lender`, `SwapPayingParty` or `Underwriter` role, here it `ISSUES`, `HOLDS`, `UNDERWRITES` or pays a
leg directly, and only a derivative party's role is kept, as a property. And values stay on the nodes: identifiers,
prices, coupons, maturities, currencies and rates are properties rather than the identifier, price, rate and date
nodes of the full model.

What is left out entirely are offerings and prospectuses, identifier schemes and numbering agencies, lifecycles,
owners' equity, contract terms and schedules, and the foundations of places, addresses, dates and quantities — the
full model, with 1,637 nodes and 2,078 relationships, keeps those.

### Entities

| Entity | What it represents |
|---|---|
| `Organization` | An organization that issues, holds, underwrites or trades securities and derivatives, e.g. a corporation, a bank or an asset manager; with its legal name and address |
| `Exchange` | A regulated market on which securities are listed and traded, e.g. the New York Stock Exchange |
| `Security` | A tradable financial instrument an issuer issues to investors: a share, which confers ownership of the issuer, or a bond or other debt instrument, which the issuer must repay with interest |
| `Derivative` | A contract whose value derives from an underlier, such as a reference rate or a security: a swap, an option, a future or a forward |
| `Leg` | One side of a swap: the payments one party makes to the other, at a fixed or a floating rate |
| `ReferenceRate` | A published rate a floating leg or a rate derivative is based on, e.g. SOFR |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| All | `uri` | String | The IRI of the node |
| `Organization` | `name` | String | The legal name of the organization |
| `Organization` | `city` | String | The city of its legal address |
| `Organization` | `jurisdiction` | String | The jurisdiction it is organized in, e.g. `Delaware` |
| `Exchange` | `name` | String | The formal name of the exchange |
| `Exchange` | `acronym` | String | The acronym the exchange is known by, e.g. `NYSE` |
| `Security` | `name` | String | What the security is called, e.g. its class or series |
| `Security` | `kind` | String | The kind of security: `CommonShare`, `PreferredShare`, `CorporateBond`, `SovereignBond`, `MunicipalBond`, `Bond` or `DebtInstrument` |
| `Security` | `isin` | String | Its International Securities Identification Number, e.g. `US01449R1077` |
| `Security` | `nationalId` | String | Its national identifier, e.g. a CUSIP |
| `Security` | `currency` | String | The ISO 4217 code of its currency, e.g. `USD` |
| `Security` | `price` | Float | Its latest price; for a bond, per 100 of face value |
| `Security` | `priceDateTime` | Zoned datetime | When the price was observed |
| `Security` | `sharesOutstanding` | Integer | For a share, the number of shares outstanding |
| `Security` | `couponRate` | Float | For a bond, its coupon as a percentage a year, e.g. `4.75` |
| `Security` | `maturityDate` | Date | For a bond, when its principal is repaid |
| `Derivative` | `name` | String | What the derivative is, in a few words |
| `Derivative` | `kind` | String | The kind of derivative: `InterestRateSwap`, `CreditDefaultSwap`, `EquitySwap`, `Swap`, `CallOption`, `PutOption`, `Option`, `Future` or `Forward` |
| `Derivative` | `currency` | String | The ISO 4217 code of its currency |
| `Derivative` | `expirationDate` | Date | When it expires |
| `Leg` | `kind` | String | `Fixed` or `Floating` |
| `Leg` | `rate` | Float | The fixed rate, or the latest floating rate, as a percentage a year |
| `Leg` | `currency` | String | The ISO 4217 code of the currency it pays in |
| `Leg` | `terms` | String | Its terms, e.g. its notional, frequency and day count |
| `ReferenceRate` | `name` | String | The benchmark the rate is, e.g. `SOFR` |
| `ReferenceRate` | `rate` | Float | Its latest value as a percentage a year |
| `HOLDS` | `units` | Float | How many shares or units are held |
| `LISTED_ON` | `listingDate` | Zoned datetime | When the listing began |
| `HAS_PARTY` | `role` | String | `Principal` or `Counterparty` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `ISSUES` | `Organization` → `Security` | The organization issues the security; every security has an issuer |
| `HOLDS` | `Organization` → `Security` | The organization holds the security, as a shareholder or a lender |
| `UNDERWRITES` | `Organization` → `Security` | The organization underwrites an offering of the security |
| `LISTED_ON` | `Security` → `Exchange` | The security is listed on the exchange |
| `HAS_PARTY` | `Derivative` → `Organization` | An organization that is a party to the derivative, in the role named |
| `HAS_LEG` | `Derivative` → `Leg` | A leg of the swap |
| `PAID_BY` | `Leg` → `Organization` | The organization that makes the leg's payments |
| `RECEIVED_BY` | `Leg` → `Organization` | The organization that receives the leg's payments |
| `BASED_ON` | `Leg` → `ReferenceRate` | The reference rate a floating leg's rate is based on |
| `HAS_UNDERLIER` | `Derivative` → `ReferenceRate`, `Derivative` → `Security` | The rate or security the derivative is written on |
