# FIBO indicators and market data

![FIBO indicators and market data simplified ontology](model.svg)

`Finance`

Keep every published rate, index level and economic release with the indicator it belongs to, the organisation
that published it and the currencies and securities it is about, so a day's market data is one connected graph.

## Overview

### Rates, indices and releases that everyone relies on

Banks, asset managers and regulators run on numbers someone else publishes. A floating-rate loan resets against an
overnight benchmark; a fund tracks an equity index; a pension adjusts with the consumer price index; a treasury
converts at the day's exchange rate. Each number comes from a different source, in a different format, and
systems tend to store it as a bare figure in a column, losing what it measures, who published it, for which period,
and in which currency.

The Financial Industry Business Ontology (FIBO), developed by the EDM Council and the Object Management Group,
gives those numbers a shared vocabulary. Its indicators modules describe reference interest rates and the
benchmarks that classify them, exchange rates, reference indices and the baskets behind them, and economic
indicators and the statistical programmes that produce them. Its market data modules describe the trading and
credit statuses of securities.

The answer is a graph. An indicator is something measured over time; each observation of it is a value at a time
or for a period; a publisher stands behind it; and an index is only as meaningful as the securities it is made of.
Asking which loans depend on a benchmark, which funds hold the constituents of an index, or how a figure was revised
only works when the value, its indicator and its context are read together.

### What it helps with

The model answers the questions anyone storing or using market data asks.

| Problem | How the reference ontology helps |
|---|---|
| A rate is stored without what it measures | Every `Observation` belongs to an `Indicator` through `HAS_OBSERVATION`, e.g. the day's fixing of an overnight benchmark |
| The source of a figure is unknown | `PUBLISHES` links a `Publisher`, an interest rate authority or a statistical agency, to the indicators it administers and the values it fixes or quotes |
| A value's timing is ambiguous | An `Observation` records when it was observed in `observedAt`, and the period it is for in `periodStart` and `periodEnd`, e.g. February for a price index released in March |
| Exchange rates are quoted both ways | An exchange rate's `BASE_CURRENCY` and `QUOTE_CURRENCY` say which currency is priced in which |
| Interest rates must be matched by currency | `IN_CURRENCY` links a benchmark and its fixings to the currency they are for |
| An index's makeup must be known | `HAS_CONSTITUENT` links an index to its securities, with each one's `weight` |
| A constituent may stop trading | Each `Security` carries its `tradingStatus`, e.g. `Active` or `TradingHalted` |

Some caution is due. FIBO describes the kinds of indicator rather than the indicators themselves: the benchmarks it
knows, such as SOFR or €STR, are individuals in its modules, not part of the model, and data adds the indicators it
needs. The simplified model folds FIBO's baskets, roles and statistical programmes away; the full model keeps a
constituent's own node, the role an organisation plays as publisher, and the population and area an economic
indicator covers.

## Ontology

The model is five nodes and nine relationships. `Indicator` holds what is measured, `Observation` each value of it,
and `Publisher` who stands behind both. `Currency` and `Security` hold what the values are about.

Two design choices matter. Indicators and observations are told apart: where FIBO puts the value on the rate itself
and classifies it by its benchmark, or attaches an index value to an index, here every value is an `Observation` of
an `Indicator`, whatever kind it is. And baskets become weights: where FIBO bases an index on a weighted basket of
constituents, each comprising a security, here the index points at the securities directly and the weight sits on
the `HAS_CONSTITUENT` relationship.

What is left out entirely are a security's contract, issuer and holder roles and lifecycle, the statistical
programmes, populations and areas behind economic indicators, volatilities, spreads and term structures, and the
foundations FIBO builds on — the full model, with 1,468 nodes and 1,799 relationships, keeps those.

### Entities

| Entity | What it represents |
|---|---|
| `Indicator` | Something markets or agencies measure and publish over time: an interest rate benchmark, a reference index such as an equity index, or an economic indicator such as a consumer price index |
| `Observation` | A value of an indicator at a time or for a period: a fixing of an interest rate, a quoted exchange rate, or the level of an index or economic indicator |
| `Publisher` | An organisation that publishes indicators and quotes rates, e.g. a central bank administering a benchmark rate or a statistical agency releasing a price index |
| `Currency` | A currency, e.g. the US dollar or the euro |
| `Security` | A security an index is made of, e.g. a company's common share, with its trading status |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Indicator` | `uri` | String | The IRI of the indicator |
| `Indicator` | `name` | String | What the indicator is called, e.g. its index name |
| `Indicator` | `kind` | String | `InterestRateBenchmark`, `ReferenceIndex` or `EconomicIndicator` |
| `Indicator` | `isSeasonallyAdjusted` | Boolean | Whether an economic indicator's figures are seasonally adjusted |
| `Observation` | `uri` | String | The IRI of the observation |
| `Observation` | `kind` | String | `InterestRate`, `ExchangeRate` or `IndexValue` |
| `Observation` | `value` | Float | The value observed: a rate in percent, an exchange rate, or an index level |
| `Observation` | `observedAt` | Zoned datetime | When the value was quoted, measured or released |
| `Observation` | `periodStart` | Date | The first day of the period the value is for |
| `Observation` | `periodEnd` | Date | The last day of the period the value is for |
| `Publisher` | `uri` | String | The IRI of the publisher |
| `Publisher` | `name` | String | The name of the organisation |
| `Publisher` | `kind` | String | `InterestRateAuthority` or `StatisticalInformationPublisher` |
| `Currency` | `uri` | String | The IRI of the currency |
| `Currency` | `code` | String | The ISO 4217 numeric code, e.g. `840` for the US dollar |
| `Currency` | `name` | String | The name of the currency, e.g. `US Dollar` |
| `Security` | `uri` | String | The IRI of the security |
| `Security` | `name` | String | What the security is called |
| `Security` | `issuer` | String | The name of the organisation that issued it |
| `Security` | `tradingStatus` | String | `Active`, `Inactive`, `ActivelyTrading` or `TradingHalted` |
| `HAS_CONSTITUENT` | `weight` | Float | The share of the index's basket the security makes up, e.g. `0.5` |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `PUBLISHES` | `Publisher` → `Indicator` | An indicator the publisher administers or releases |
| `PUBLISHES` | `Publisher` → `Observation` | A value the publisher fixes or quotes |
| `HAS_OBSERVATION` | `Indicator` → `Observation` | A value of the indicator |
| `IN_CURRENCY` | `Indicator` → `Currency`, `Observation` → `Currency` | The currency a benchmark or rate is for |
| `BASE_CURRENCY` | `Observation` → `Currency` | The currency an exchange rate prices |
| `QUOTE_CURRENCY` | `Observation` → `Currency` | The currency an exchange rate is quoted in |
| `HAS_CONSTITUENT` | `Indicator` → `Security` | A security the index is made of, with its weight |
| `DENOMINATED_IN` | `Security` → `Currency` | The currency the security is denominated in |
