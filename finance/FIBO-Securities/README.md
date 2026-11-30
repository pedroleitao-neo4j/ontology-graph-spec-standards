# FIBO securities and derivatives (EDM Council)

An ontology for the securities and derivatives modules of [FIBO](https://spec.edmcouncil.org/fibo), the
Financial Industry Business Ontology. The EDM Council and the Object Management Group develop it together,
and it is licensed under [MIT](https://opensource.org/licenses/MIT). FIBO is a formal model of the financial
industry: the instruments, products, business entities and processes the industry runs on, described as OWL
ontologies that banks, regulators, data vendors and consultants use for data governance, risk management and
reporting.

This subset takes eighteen modules that cover the instruments financial markets trade, and follows their
imports:

- financial instruments, their issuers, holders and prices, and how trades in them settle
  (`FBC/FinancialInstruments/FinancialInstruments`, `InstrumentPricing`, `Settlement`), and the financial
  products and services built on them (`FBC/ProductsAndServices/FinancialProductsAndServices`)
- securities: their identifiers, such as ISINs and national numbers like CUSIPs, their listings on
  exchanges, their offerings and their classification (`SEC/Securities/SecuritiesIdentification`,
  `SecuritiesListings`, `SecuritiesIssuance`, `SecuritiesClassification`)
- equities: shares, share classes and the rights they confer (`SEC/Equities/EquityInstruments`)
- debt: debt instruments and bonds, with their coupon, redemption and principal repayment terms
  (`SEC/Debt/DebtInstruments`, `SEC/Debt/Bonds`)
- derivatives: their basics, futures and forwards, options, swaps and their legs, credit default swaps,
  interest rate swaps and equity swaps (`DER/DerivativesContracts/DerivativesBasics`, `FuturesAndForwards`,
  `Options`, `Swaps`, `DER/CreditDerivatives/CreditDefaultSwaps`, `DER/RateDerivatives/IRSwaps`,
  `DER/SecurityBasedDerivatives/EquitySwaps`)

Their imports close over the FIBO foundations and business entities these build on (agreements and
contracts, parties, legal entities, ownership and control, accounting, dates and places, and the functional
entities such as exchanges, registries and financial service providers), some of FIBO's indicators, the OMG
Commons Ontology Library, and three modules of the OMG Languages, Countries and Codes (LCC) specification
that securities identifiers use for their country codes.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The ontology, as YAML and as JSON |
| [`generate.py`](generate.py) | Generates both files from the pinned commit of the FIBO repository, with [`../../fibo.py`](../../fibo.py) |
| [`model.svg`](model.svg) | A diagram of the ontology |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: a listed share, a corporate bond and an interest rate swap of a fictional Delaware corporation |
| [`model.cypher`](model.cypher) | A Cypher script creating the model's constraints and loading the sample data |
| [`../../visualise.py`](../../visualise.py) | Generates the diagram (shared by every standard) from `model.json`, checking that `model.yaml` matches it |
| [`../../cypher.py`](../../cypher.py) | Generates `model.cypher` (shared by every standard) from `model.json` and `sample.json` |
| [`simplified/`](simplified) | A simplified ontology of the standard's base entities, as a property graph, with its own diagram, sample data and Cypher script |

## Source

The model is generated from commit
[`33a92cd`](https://github.com/edmcouncil/fibo/tree/33a92cd34285d532c158da97bb42add089f135d3) (27 October
2026) of the [FIBO repository](https://github.com/edmcouncil/fibo), the tip of `master`, whose production
version IRI is dated 2026-10-01 — the commit [FIBO legal modules](../../legal/FIBO-Legal) is generated from.
`generate.py` names the eighteen entry modules above and follows their `owl:imports`, which gives 101 modules:
78 FIBO modules (8 DER, 11 FBC, 10 SEC, 29 FND, 15 BE and 5 IND), 20 modules of the OMG Commons Ontology
Library, and 3 of LCC: `LCC/Countries/CountryRepresentation`, `LCC/Countries/ISO3166-1-CountryCodes` and
`LCC/Languages/LanguageRepresentation`.

`generate.py` holds only what is particular to this standard: the entry modules, the areas of the diagram,
the model's name and description, and the `SIMPLIFIED` spec. The work is done by
[`../../fibo.py`](../../fibo.py), the engine the FIBO standards share. FIBO modules are downloaded from
`raw.githubusercontent.com` at the pinned commit. Commons and LCC modules are downloaded from their IRIs,
`https://www.omg.org/spec/...`, with RDF/XML content negotiation. Each module is fetched once and cached in
memory, and a failed download is reported with its URL and stops the script. To regenerate:

```bash
python3 generate.py                          # downloads the pinned commit from GitHub and Commons and LCC from the OMG
python3 generate.py path/to/fibo             # or a FIBO checkout; Commons and LCC still come from the OMG
```

The script needs only the Python standard library. It prints the module, node and relationship counts, the
labels it had to give a module name, and a report of every construct it had to drop, so nothing is left out
silently.

### What the modules cover

The 1,637 nodes split by area, which follows the module a class is defined in:

- 259 nodes of financial instruments, products and pricing: `FBC/FinancialInstruments`,
  `FBC/ProductsAndServices` and `FBC/DebtAndEquities`
- 241 nodes of securities, equities and debt: `SEC`
- 182 nodes of derivatives: `DER`
- 955 nodes of Commons foundations and other support modules: the FIBO foundations, business entities,
  functional entities and indicators, the 20 Commons and 3 LCC modules, and `Thing`

The model has 2,078 relationships and 229 node properties.

### What is left out

Three groups of FIBO securities modules are deliberately not entry modules, to keep the model to one
closure a reader can take in: funds and collective investment vehicles (`SEC/Funds`), corporate actions and
events (`CAE`), and structured instruments (`DER/DerivativesContracts/StructuredInstruments`), along with
asset- and mortgage-backed securities and the securities issuance processes of `BP`. Each would add its own
modules and those they import.

## Diagram

[`model.svg`](model.svg) draws each node as a card and each relationship as an arrow from domain to range.
A solid, darker arrow is required: a class restriction says every source node has one or more, e.g. every
`Bond` `HAS_INTEREST_PAYMENT_TERMS` some `CouponPaymentTerms`. A dashed arrow means every source node has at
most one, and a thin solid arrow is otherwise unconstrained. Dotted arrows point from a subclass to the
superclass whose label it also carries. With 1,637 cards, the diagram is large — about 50,000 by 16,000
pixels — and is meant to be opened in a browser and searched, rather than read whole.

Cards are coloured by area, which each card also prints, alongside its module (e.g. `SEC/Debt`) and its
number of properties:

- Financial instruments, products and pricing
- Securities: equities and debt
- Derivatives
- Commons foundations and other support modules

Opened in a browser, hovering a card or arrow shows its name and description, and each card links to its
term IRI, which the FIBO and OMG sites resolve. To regenerate:

```bash
python3 ../../visualise.py .   # from this folder
```

## Sample data

`sample.json` and `model.cypher` show three instruments of a fictional Delaware corporation, Aldgate
Robotics, Inc.:

- **Its Class A common stock**, a common share and listed security with ISIN `US01449R1077` and CUSIP
  `01449R107`, registered with the SEC, held in book-entry form and listed on the New York Stock Exchange
  since its 2019 initial public offering at USD 24.00, under a prospectus. It is fully paid, its lifecycle
  having reached the paid-up stage when the IPO proceeds were received, and was quoted at USD 42.17 on
  30 October 2026. A fictional asset manager, Harbor Point Capital LLC, holds 1,250,000 shares as a
  shareholder, and is a party with the corporation to its bylaws, which govern it.
- **Its 4.750% Senior Notes due 2034**, a USD 600,000,000 corporate bond with ISIN `US01449RAB33`, with
  semi-annual coupon payment terms, twenty scheduled coupon payments of USD 14,250,000, and principal
  repayment terms with a single payment at maturity on 15 March 2034. Aldgate is the borrower, Harbor Point a
  noteholder, and a fictional dealer, Meridian Securities LLC, the underwriter that supplied the
  underwriting.
- **A five-year interest rate swap with Meridian** on USD 600,000,000, in which Aldgate receives 3.920% fixed
  and pays SOFR, hedging the notes: its fixed and floating legs with their payers and receivers, SOFR as the
  underlier and as the reference rate the floating rate is based on, net cash settlement terms, and daily
  valuation terms with Meridian as calculation agent.

Around them are the parties' names, legal addresses and jurisdictions; the exchange and its operator; the ISIN
and CUSIP schemes; FactSet Research Systems Inc., which runs CUSIP Global Services, as the national numbering
agency; the SEC as registration authority; and the ISO 3166 country code `US` an ISIN comprises. The data has
155 nodes and 388 relationships.

The data meets every count the model places, but for six minimums that `sample.json` leaves open, each with
its reason:

- `OwnersEquity_HAS_ARGUMENT_PaidInCapital` and `OwnersEquity_HAS_ARGUMENT_RetainedEarnings`: every
  `OwnersEquity` must have paid-in capital and retained earnings, which are themselves `OwnersEquity`, so the
  minimum regresses without end. The shareholders' equity has both; its components don't.
- `Ratio_HAS_NUMERATOR_ScalarQuantityValue` and `Ratio_HAS_DENOMINATOR_ScalarQuantityValue`: Commons makes
  every ratio, and so every interest rate, have numerator and denominator quantities, but a coupon or swap
  rate is given by its percentage, `hasRateValue`.
- `RateBasedLeg_HAS_UNDERLIER_Underlier`: every leg of a rates swap must have an underlier, but a fixed leg
  pays a rate set in the contract. The floating leg's is SOFR.
- `Issuer_ISSUES_FinancialInstrument`: every financial instrument must have an issuer, but a bilateral
  over-the-counter swap is entered into by its parties rather than issued. The share and the notes have
  theirs.

```bash
python3 ../../cypher.py .    # regenerates model.cypher from model.json and sample.json
```

`model.cypher` creates the model's constraints and merges the sample data, so it can be run again. It needs the
Enterprise Edition of Neo4j 5 or later, for its node key and property existence constraints:

```bash
cypher-shell -f model.cypher
```

## Mapping

The mapping is the one [`../../fibo.py`](../../fibo.py) applies to every FIBO standard, described in full in
the [FIBO legal modules' README](../../legal/FIBO-Legal#mapping): each class is a node labelled by its local
name, each `rdfs:subClassOf` a named class an implied label, each object property a relationship from its
domain to its range in the active voice of its inverse pair, each datatype property a property of the classes
of its domain and of those that restrict it, and each class restriction a count at the restricted end. In
this model, 1,086 relationships carry counts and 1,605 come from restrictions, 651 of them qualified
cardinalities; 809 are required at their `from` end. 175 of the 229 node properties are placed by a
restriction, and 91 have an `EXISTS` constraint.

### Where the ontology differs from FIBO

Besides the differences the FIBO legal modules' README lists, which apply here too — every node has a `uri`
key, subclass axioms that are unions aren't kept, properties aren't inherited, individuals and property axioms
beyond subproperties aren't modelled:

- **Labels that two classes share.** 20 labels carry the name of the module that defines them. Fourteen Commons
  classes share their local name with an LCC class, e.g. `Country`, `GeographicRegion`, `Identifier` and `CodeSet`;
  FIBO builds on Commons, so the Commons class keeps the plain label and the LCC class gets its module appended, e.g.
  `CountryCountryRepresentation` and `IdentifierLanguageRepresentation`. `Alpha2Code` and `Alpha3Code` are each
  defined by both LCC's country and its language representation, so both get their module, e.g.
  `Alpha2CodeCountryRepresentation` and `Alpha2CodeLanguageRepresentation`. FIBO itself defines two
  `NotificationProvision`s, in `FND/Agreements/Contracts` and `SEC/Debt/DebtInstruments`, which become
  `NotificationProvisionContracts` and `NotificationProvisionDebtInstruments`. The generator lists them all when it
  runs.
- **Deprecated classes are dropped.** FIBO marks seven classes of the closure deprecated, in favour of Commons or
  another FIBO module: `Authorization`, `AuthorizedParty`, `AuthorizingParty` and `LegallyDelegatedAuthority` of
  `BE/OwnershipAndControl/Executives`, the `Holding` of `FBC/ProductsAndServices/FinancialProductsAndServices`, and
  `TractIdentifier` and `TractOfLand` of `FND/Places/RealProperty`. They aren't nodes, as deprecated properties aren't
  relationships, so their successors keep the plain labels: Commons' `Authorization`, `FND/OwnershipAndControl`'s
  `Holding` and Commons' `TractOfLand`. The sample uses the successors.
- **More is dropped than in the legal modules, for the same reasons.** 53 `owl:hasValue` restrictions, which
  fix a value rather than a type, e.g. that an `EquityOption`'s exercise style is American, or that a
  `CallableBond` is callable; 51 datatype properties without a domain or a restriction, e.g. `hasFloatingRateSpread`; subclass
  axioms that are unions of classes for 21 classes, e.g. a `Dealer` or a `FixedFloatInterestRateSwap`; one
  cardinality of zero, on `PerpetualPreferredShare`; and the facets of `confersNumberOfVotesPerShare`'s
  restricted range. The generator lists every term.
- **Many relationships end at `Thing`.** 407 of the 2,078 relationships touch `Thing`, where neither a
  property, its inverse nor its superproperties says what its domain or range is.

## Validation

The model is valid against the [JSON Schema](https://github.com/neo4j/ontology-graph-spec/blob/main/ontology-graph-spec.schema.json). Every node carries
`Thing`, and every node, relationship and property records the IRI of the term it came from. `cypher.py`
checks the sample data against the model before writing `model.cypher`.
