# FIBO indicators and market data (EDM Council)

An ontology for the indicators and market data modules of [FIBO](https://spec.edmcouncil.org/fibo), the Financial
Industry Business Ontology. The EDM Council and the Object Management Group develop it together, and it is licensed
under [MIT](https://opensource.org/licenses/MIT). FIBO is a formal model of the financial industry: the instruments,
products, business entities and processes the industry runs on, described as OWL ontologies that banks, regulators,
data vendors and consultants use for data governance, risk management and reporting.

This subset takes the nine modules that describe the figures markets and agencies publish, and follows their
imports:

- interest rates: reference rates such as overnight, interbank and base rates, the benchmarks that classify them,
  the authorities that publish them and the market data providers that distribute them
  (`IND/InterestRates/InterestRates`, `CommonInterestRates` and `MarketDataProviders`)
- foreign exchange: quoted exchange rates, spot and forward, their volatilities, and foreign exchange services
  (`IND/ForeignExchange/ForeignExchange`)
- indicators: market rates, quoted prices, spreads, volatilities and term structures
  (`IND/Indicators/Indicators`)
- market indices: reference indices such as equity and credit indices, the weighted baskets they are based on, and
  their weighting functions (`IND/MarketIndices/BasketIndices`)
- economic indicators: consumer and producer price indices, inflation, earnings, productivity, employment and
  unemployment, and the statistical populations, areas and programmes behind them
  (`IND/EconomicIndicators/EconomicIndicators`)
- market data statuses: the trading, lifecycle, credit and cash flow statuses of securities
  (`MD/TemporalCore/SecurityTradingStatuses` and `SecurityCreditStatuses`)

Their imports close over much more than market data. The indicators are about instruments, so the closure takes in
the FIBO foundations, business entities, financial instruments, securities and some derivatives, and the OMG Commons
Ontology Library and Languages, Countries and Codes (LCC) modules those build on.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The ontology, as YAML and as JSON |
| [`generate.py`](generate.py) | Generates both files from the pinned commit of the FIBO repository |
| [`model.svg`](model.svg) | A diagram of the ontology |
| [`diagram.json`](diagram.json) | How the diagram colours cards and draws arrows |
| [`sample.json`](sample.json) | Sample data: a day's market data, from a benchmark rate fixing to a consumer price index release |
| [`model.cypher`](model.cypher) | A Cypher script creating the model's constraints and loading the sample data |
| [`../../fibo.py`](../../fibo.py) | The engine `generate.py` calls, shared by every FIBO standard, e.g. [FIBO legal modules](../../legal/FIBO-Legal) |
| [`../../visualise.py`](../../visualise.py) | Generates the diagram (shared by every standard) from `model.json`, checking that `model.yaml` matches it |
| [`../../cypher.py`](../../cypher.py) | Generates `model.cypher` (shared by every standard) from `model.json` and `sample.json` |
| [`simplified/`](simplified) | A simplified ontology of the standard's base entities, as a property graph, with its own diagram, sample data and Cypher script |

## Source

The model is generated from commit
[`33a92cd`](https://github.com/edmcouncil/fibo/tree/33a92cd34285d532c158da97bb42add089f135d3) (27 October 2026) of
the [FIBO repository](https://github.com/edmcouncil/fibo), the tip of `master`, whose production version IRI is
dated 2026-10-01. `generate.py` names the nine entry modules above and calls [`fibo.py`](../../fibo.py), the engine
shared by the FIBO standards, which follows their `owl:imports` to 115 modules: 88 FIBO modules (29 of the
foundations, 24 of business entities, 19 of financial business and commerce, 7 of indicators, 5 of securities, 2 of
derivatives and 2 of market data), 20 modules of the OMG Commons Ontology Library and 7 of LCC.

FIBO modules are downloaded from `raw.githubusercontent.com` at the pinned commit. OMG modules, Commons and LCC
alike, are downloaded from their IRIs, `https://www.omg.org/spec/...`, with RDF/XML content negotiation. The seven
LCC modules, country representation, the ISO 3166-1 country codes and ISO 3166-2 subdivision codes with their US,
Canadian and British regions, and language representation, come in through `MarketDataProviders`, FIBO's ISO 4217
currency codes, and the functional entity and government entity modules that name countries and their regulators.
To regenerate:

```bash
python3 generate.py                          # downloads the pinned commit from GitHub and Commons and LCC from the OMG
python3 generate.py path/to/fibo             # or a FIBO checkout; Commons and LCC still come from the OMG
```

The script needs only the Python standard library. It prints the module, node and relationship counts and a report
of every construct it had to drop, so nothing is left out silently.

`MD/DebtTemporal/DebtAnalytics`, the remaining market data module, is left out on purpose. On its own it imports the
loan modules and the securities issuance processes, a closure of 128 modules and 2,305 nodes, most of them nothing to
do with market data; with it, this ontology would grow from 1,468 nodes to 2,427.

### What the modules cover

The 1,468 nodes split by area, which follows the module a class is defined in:

- 39 nodes of interest rates, FX and market data: `IND/InterestRates` (11), `IND/ForeignExchange` (13) and
  `MD/TemporalCore` (15)
- 79 nodes of indicators and indices: `IND/EconomicIndicators` (58), `IND/Indicators` (13) and `IND/MarketIndices`
  (8)
- 791 nodes of instruments, markets and entities: the `FBC`, `SEC`, `DER` and `BE` modules the indicators refer to
- 559 nodes of Commons foundations and other support modules: the FIBO foundations, the 20 Commons modules, the 7 LCC
  modules, and `Thing`

Only 118 of the nodes are defined in the indicators and market data modules themselves. The rest is the closure:
`CommonInterestRates` and `MarketDataProviders` import securities and derivatives modules, and `BasketIndices` and
`SecurityTradingStatuses` import the securities modules a basket or a status is about; each of these entry modules
alone closes over 1,000 to 1,460 nodes. The relationships run 1,799, and the nodes have 196 properties.

## Diagram

[`model.svg`](model.svg) draws each node as a card and each relationship as an arrow from domain to range. A solid,
darker arrow is required: a class restriction says every source node has one or more, e.g. every `ReferenceIndex`
`IS_BASED_ON` some `WeightedBasket`; 635 relationships are. A dashed arrow means every source node has at most one, and
a thin solid arrow is otherwise unconstrained. Arrows are named by their relationship type wherever the name fits
without overlapping a card or another name, with required relationships placed first. Dotted arrows point from a
subclass to the superclass whose label it also carries. With 1,468 cards the diagram is large; it is best opened in a
browser and searched.

Cards are coloured by area, which each card also prints, alongside its module (e.g. `IND/InterestRates`) and its
number of properties:

- Interest rates, FX and market data
- Indicators and indices
- Instruments, markets and entities
- Commons foundations and other support modules

Opened in a browser, hovering a card or arrow shows its name and description, and each card links to its term IRI,
which the FIBO and OMG sites resolve. To regenerate:

```bash
python3 ../../visualise.py .   # from this folder; or ../../visualise.py alone to redraw every standard
```

## Sample data

`sample.json` and `model.cypher` show a day's market data, Tuesday 3 March 2026, all of it fictional:

- **A benchmark rate.** Harbor Reserve Bank, a legal entity playing the role of `InterestRateAuthority`, produces
  the Harbor Overnight Financing Rate, an `InterestRateBenchmark` for the US dollar, and the day's `OvernightRate`
  fixing of 4.31%, as the ratio of 4.31 US dollars of interest to 100 of principal.
- **An exchange rate.** The same bank quotes a `CurrencySpotMidRate` of 1.0842 US dollars to the euro, with the euro
  as its base and dealt currency and the dollar as its quote currency.
- **An equity index.** The Northwind Three Index, an `EquityIndex`, closes at 1,287.45 points. It is based on a
  `BasketOfEquities` of three `SecuritiesBasketConstituent`s weighted 0.5, 0.3 and 0.2, each the `CommonShare` of a
  New York company. Each share is a full FIBO security: issued by its company as `Issuer`, held by an index fund as
  `Counterparty`, denominated in US dollars, evidenced by a share certificate, conferring ownership of its
  shareholders' equity, and in the trading stage of the security lifecycle, which gives it an `Active` trading status
  and a fully paid `SharePaymentStatus`.
- **An economic indicator.** The Federal Bureau of Price Statistics, a government body playing the role of
  `StatisticalInformationPublisher`, runs a consumer price `StatisticalProgram` that provides the seasonally adjusted
  `ConsumerPriceIndex` for February 2026, 319.08, from a `FixedBasket` of food, shelter and energy, over the urban
  civilian population of a US statistical area.

The data has 108 nodes and 238 relationships, and meets every count of the model but three, which its `open` map
lists with the reason for each:

- `CivilianNonInstitutionalPopulation` `HAS_MEMBER` `CivilianNonInstitutionalPerson`: FIBO requires a statistical
  population to have members, but a population of some 270 million people isn't enumerated person by person.
- `OwnersEquity` `HAS_ARGUMENT` `PaidInCapital` and `RetainedEarnings`: every `OwnersEquity` must have both as
  arguments, and `PaidInCapital` and `RetainedEarnings` are themselves `OwnersEquity`, so each would need arguments
  of its own without end. No finite data meets the restriction; each shareholders' equity in the sample has its two
  arguments and stops there.

```bash
python3 ../../cypher.py .    # regenerates model.cypher from model.json and sample.json
```

`model.cypher` creates the model's constraints and merges the sample data, so it can be run again. It needs the
Enterprise Edition of Neo4j 5 or later, for its node key and property existence constraints:

```bash
cypher-shell -f model.cypher
```

Once loaded, the day's overnight fixing and who published it:

```cypher
MATCH (authority:InterestRateAuthority)-[:PRODUCES]->(rate:OvernightRate)<-[:CLASSIFIES]-(:InterestRateBenchmark)
MATCH (entity:LegalEntity)-[:PLAYS_ROLE]->(authority), (entity)-[:HAS_NAME]->(name:OrganizationName)
RETURN name.hasTextValue AS publisher, rate.hasRateValue AS percent, rate.hasQuotationDateTime AS quoted
```

The index's constituents, their weights and their trading status:

```cypher
MATCH (:EquityIndex)-[:IS_BASED_ON]->(:BasketOfEquities)-[:HAS_CONSTITUENT]->(c:SecuritiesBasketConstituent)
MATCH (c)-[:COMPRISES]->(share:CommonShare)<-[:CLASSIFIES]-(status:SecurityTradingStatus)
MATCH (issuer:Issuer)-[:ISSUES]->(share), (corp:LegalEntity)-[:PLAYS_ROLE]->(issuer), (corp)-[:HAS_NAME]->(n)
RETURN n.hasTextValue AS company, c.hasWeight AS weight, labels(status) AS status
ORDER BY weight DESC
```

## Mapping

The mapping is the one every FIBO standard shares, since [`fibo.py`](../../fibo.py) does it; the
[FIBO legal modules README](../../legal/FIBO-Legal/README.md#mapping) gives it in full, with examples. In short:

| FIBO, Commons and LCC (OWL) | Ontology |
|---|---|
| Class, e.g. `fibo-ind-ir-ir:ReferenceInterestRate` | Node, labelled by its local name, e.g. `ReferenceInterestRate` |
| `owl:Thing` | The `Thing` node, whose label every node carries |
| `rdfs:subClassOf` a named class, e.g. `OvernightRate` of `ReferenceInterestRate` | Implied label |
| Object property, e.g. `hasReferenceCurrency` | Relationship from its domain to its range, e.g. `HAS_REFERENCE_CURRENCY` |
| Pair of inverse properties | One relationship, in the active voice; the inverse in `extensions.custom.inverseOf` |
| `owl:someValuesFrom`, `owl:allValuesFrom` and cardinality restrictions, qualified or not | Relationships from the restricted class, with counts |
| Datatype property, e.g. `hasRateValue`, or a restriction on one | Property of each class of its domain, or of the restricted class |
| Term IRI | `reference` and `extensions.custom.iri`, with `module`, `area`, `subPropertyOf` and `disjointWith` |

Of the 1,799 relationships, 1,377 come at least in part from restrictions, 588 of them from qualified cardinalities,
and 911 carry counts. Of the 196 node properties, 165 are placed by a restriction rather than a declared domain, and
87 give their node an `EXISTS` constraint.

### Where the ontology differs from FIBO

Everything the [FIBO legal modules README](../../legal/FIBO-Legal/README.md#where-the-ontology-differs-from-fibo)
says applies here too: every node has a `uri` key, qualified cardinalities become counts, datatype-property
restrictions place properties, many relationships end at `Thing` (393 of the 1,799 here), individuals and property
axioms beyond subproperties aren't kept. What this closure adds:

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
  `Holding` and Commons' `TractOfLand`. The generator's report also names deprecated individuals, e.g. retired rate
  sources such as `JPY-TIBOR-TIBM_5_Banks`, which aren't modelled anyway.
- **The named rates are individuals.** `CommonInterestRates` publishes the benchmarks it knows, 529 of them, such as
  `USD-SOFR`, `EUR-EuroSTR`, `GBP-SONIA` and `EUR-EURIBOR`, as named individuals of `InterestRateBenchmark`. The
  ontology describes the classes, so they aren't nodes; data adds them, as the sample does with its own benchmark.
- **More constructs are dropped.** The generator reports 65 classes with `owl:hasValue` restrictions, e.g.
  `AverageHourlyEarnings`, 23 subclass axioms that are unions, e.g. `BrokerDealer`, 50 datatype properties without a
  domain or a restriction, e.g. `hasIndexValue`, the datatype facets of 3 properties, and one cardinality of zero.

## Validation

The model is valid against the [JSON Schema](https://github.com/neo4j/ontology-graph-spec/blob/main/ontology-graph-spec.schema.json). Its relationship
endpoints resolve, its keys cover existing properties, its counts are well formed, and its names and
descriptions are within the length limits, which covers the core validation rules; every node carries
`Thing`, and every node, relationship and property records the IRI of the term it came from.
