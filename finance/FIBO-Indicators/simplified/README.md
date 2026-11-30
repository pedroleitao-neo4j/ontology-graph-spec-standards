# FIBO indicators and market data, simplified

A simplified view of the [FIBO indicators and market data ontology](..) as a property graph, for readers who want to
see how FIBO describes rates, indices and economic indicators before they work through its modules and the
instruments, entities and OMG Commons beneath them. **Publishers**, such as interest rate authorities and
statistical agencies, publish **indicators**: interest rate benchmarks, reference indices and economic indicators.
An indicator has **observations**, each a value at a time or for a period; an exchange rate is an observation between
two **currencies**. An index is made of **securities**, each with a weight and a trading status. The model has five
nodes and nine relationships, where the full ontology has 1,468 nodes and 1,799 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the day's market data of the full model's sample |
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
| `Indicator` | `uri` | `name`, `kind`, `isSeasonallyAdjusted` | `InterestRateBenchmark`, `ReferenceIndex` and `EquityIndex`, `EconomicIndicator` and `ConsumerPriceIndex` |
| `Observation` | `uri` | `kind`, `value`, `observedAt`, `periodStart`, `periodEnd` | `MarketRate`: `ReferenceInterestRate`, `OvernightRate`, `QuotedExchangeRate`, `CurrencySpotRate`, `CurrencySpotMidRate`; `NumericIndexValue`; the `ExplicitDatePeriod` it is for |
| `Publisher` | `uri` | `name`, `kind` | `Publisher`, `InterestRateAuthority`, `StatisticalInformationPublisher`, and the `LegalEntity` or `GovernmentBody` that plays the role, with its `OrganizationName` |
| `Currency` | `uri` | `code`, `name` | `Currency` |
| `Security` | `uri` | `name`, `issuer`, `tradingStatus` | `Security`, `Share`, `CommonShare`, with the `SecurityTradingStatus` that classifies it |

| Relationship | Stands for |
|---|---|
| `(Publisher)-[:PUBLISHES]->(Indicator)` | `Publisher_PRODUCES_InterestRateBenchmark`, and the `StatisticalProgram` that `PROVIDES` an indicator |
| `(Publisher)-[:PUBLISHES]->(Observation)` | `InterestRateAuthority_PRODUCES_ReferenceInterestRate`, `HAS_EXCHANGE_RATE_QUOTATION_SOURCE` |
| `(Indicator)-[:HAS_OBSERVATION]->(Observation)` | a benchmark's `CLASSIFIES` of its rates, a measure's `HAS_QUANTITY_VALUE` |
| `(Indicator)-[:IN_CURRENCY]->(Currency)` | a benchmark's `HAS_REFERENCE_CURRENCY` |
| `(Observation)-[:IN_CURRENCY]->(Currency)` | a rate's `HAS_REFERENCE_CURRENCY`, `HAS_CURRENCY` |
| `(Observation)-[:BASE_CURRENCY]->(Currency)` | an exchange rate's `HAS_BASE_CURRENCY` |
| `(Observation)-[:QUOTE_CURRENCY]->(Currency)` | an exchange rate's `HAS_QUOTE_CURRENCY` |
| `(Indicator)-[:HAS_CONSTITUENT {weight}]->(Security)` | an index's `IS_BASED_ON` its basket, the basket's `HAS_MEMBER` constituents and each constituent's `COMPRISES`, with its `hasWeight` |
| `(Security)-[:DENOMINATED_IN]->(Currency)` | `IS_DENOMINATED_IN` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Indicators and observations are told apart.** FIBO puts the value on the rate itself: an `OvernightRate` is a
  ratio with a rate value, classified by its `InterestRateBenchmark`; an index or economic indicator has a
  `NumericIndexValue`. Here the benchmark, the index and the indicator are `Indicator`s, and every value, a rate
  fixing, an exchange rate or an index level, is an `Observation` of one, with its `value`, when it was observed, and
  the period it is for.
- **Baskets become weights.** FIBO bases an index on a weighted basket of constituents, each of which comprises a
  security and has a weight. Here the index points at the securities directly, and the weight is a property of the
  `HAS_CONSTITUENT` relationship.
- **Roles fold into the publisher.** In FIBO, an organisation plays a publisher role, e.g. `InterestRateAuthority`,
  and the role produces the rate. Here the `Publisher` is the organisation, with the role it plays as its `kind`.
- **Values, names and statuses are properties.** A rate's numerator and denominator, the dates of a reporting
  period, an organisation's name and a security's trading status are each nodes in FIBO, and properties here.
- **Kinds are properties, not labels.** An indicator's FIBO class, an observation's and a publisher's role are each
  its `kind`, and each node has one label.
- **Left out:** the statistical programmes, populations, areas and fixed baskets behind an economic indicator; a
  security's contract, issuer and holder roles, documents, equity and lifecycle; weighting functions; volatilities,
  spreads and term structures; and the FIBO foundations and OMG Commons and LCC classes that hold everything up.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: a day's fictional market data,
from a benchmark rate fixing and a euro exchange rate to an equity index's close and a consumer price index release.
`cypher.py` checks it against the model before writing [`model.cypher`](model.cypher). E.g. the index's constituents
and its level:

```cypher
MATCH (index:Indicator {kind: 'ReferenceIndex'})-[c:HAS_CONSTITUENT]->(s:Security)
MATCH (index)-[:HAS_OBSERVATION]->(level:Observation)
RETURN index.name, level.value, s.issuer, c.weight, s.tradingStatus
ORDER BY c.weight DESC
```
