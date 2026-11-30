#!/usr/bin/env python3
"""Generates the FIBO indicators and market data ontology from the EDM Council FIBO repository.

Usage: python3 generate.py [path/to/fibo]

The nine entry modules are IND/InterestRates/InterestRates, IND/InterestRates/CommonInterestRates,
IND/InterestRates/MarketDataProviders, IND/ForeignExchange/ForeignExchange, IND/Indicators/Indicators,
IND/MarketIndices/BasketIndices, IND/EconomicIndicators/EconomicIndicators,
MD/TemporalCore/SecurityTradingStatuses and MD/TemporalCore/SecurityCreditStatuses, at the pinned
commit of the FIBO repository. Their owl:imports, followed to the full closure, add the FIBO modules
they build on, from the foundations to the financial instruments, securities and derivatives that
market data describes, and the OMG Commons Ontology Library and Languages, Countries and Codes (LCC)
modules those depend on. FIBO modules are downloaded from raw.githubusercontent.com at the pinned
commit (or read from a local checkout given as the argument); OMG modules are downloaded from their
IRIs by content negotiation. The engine shared by the FIBO standards, ../../fibo.py, does the work.
Writes model.json and model.yaml next to this script. Uses only the Python standard library.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # fibo.py, shared by the FIBO standards
from fibo import FIBO, SCHEMA, run  # noqa: E402

# MD/DebtTemporal/DebtAnalytics is left out on purpose: on its own it imports the loan modules and the
# securities issuance processes, a closure of 128 modules and 2,315 nodes, most of them unrelated to market data.
ENTRY = [
    FIBO + tail
    for tail in (
        "IND/InterestRates/InterestRates/",
        "IND/InterestRates/CommonInterestRates/",
        "IND/InterestRates/MarketDataProviders/",
        "IND/ForeignExchange/ForeignExchange/",
        "IND/Indicators/Indicators/",
        "IND/MarketIndices/BasketIndices/",
        "IND/EconomicIndicators/EconomicIndicators/",
        "MD/TemporalCore/SecurityTradingStatuses/",
        "MD/TemporalCore/SecurityCreditStatuses/",
    )
]

# The area a term's module places it in, for extensions.custom.area and the diagram. Every module
# that is none of these is a FIBO foundation, a Commons or LCC module, or another support module.
AREAS = (
    ("Interest rates, FX and market data", ("IND/InterestRates", "IND/ForeignExchange", "MD")),
    ("Indicators and indices", ("IND/Indicators", "IND/MarketIndices", "IND/EconomicIndicators")),
    ("Instruments, markets and entities", ("FBC", "SEC", "DER", "BE")),
)


META = {
    "schema": SCHEMA,
    "version": "2026-10",
    "id": "fibo-indicators-2026-10",
    "name": "FIBO indicators and market data",
    "description": (
        "The indicators and market data modules of the Financial Industry Business Ontology (FIBO), developed by the "
        "EDM Council and the Object Management Group (https://spec.edmcouncil.org/fibo) and licensed under MIT. This "
        "subset covers the figures markets publish and quote: reference interest rates such as overnight and interbank "
        "rates, the benchmarks that classify them and the authorities that publish them; foreign exchange rates, spot "
        "and forward; market rates, prices, spreads and volatilities; reference indices such as equity and credit "
        "indices and the weighted baskets they are based on; economic indicators such as consumer and producer price "
        "indices, employment and unemployment rates and the statistical populations and areas they cover; and the "
        "trading and credit statuses of securities. It is generated from nine entry modules of the FIBO repository's "
        "master branch and the modules their owl:imports close over, which adds the FIBO foundations, business "
        "entities, financial instruments, securities and derivatives, and the OMG Commons Ontology Library and "
        "Languages, Countries and Codes modules they are built on: each class is a node, each object property a "
        "relationship from its domain to its range (one direction per inverse pair), each datatype property a "
        "property, each class restriction a count, and each superclass an implied label."
    ),
}


# The simplified ontology, which ../../simplify.py builds into simplified/: publishers publish indicators, an
# indicator has observations, each a value at a time, an index is made of weighted securities, and rates are in
# currencies. Rates, levels, dates and names are values on the nodes rather than nodes of their own, a
# constituent's weight is a property of its relationship to the security, and statuses are properties of the
# security.
SIMPLIFIED = {
    "name": "FIBO indicators and market data, simplified",
    "description": (
        "A simplified view of the indicators and market data modules of FIBO, the EDM Council's Financial Industry "
        "Business Ontology, as a property graph. Publishers, such as interest rate authorities and statistical "
        "agencies, publish Indicators: interest rate benchmarks, reference indices and economic indicators. An "
        "indicator has Observations, each a value at a time or for a period, such as a day's fixing of an overnight "
        "rate, an index's closing level or a month's consumer price index; an exchange rate is an observation between "
        "two Currencies. An index is made of Securities, each with a weight, and each security has a trading status. "
        "The kinds of indicator, observation and publisher are properties rather than labels; values, dates and names "
        "are values on the nodes rather than nodes of their own; and a constituent's weight is a property of its "
        "HAS_CONSTITUENT relationship. Derived from the full FIBO indicators and market data ontology in the folder "
        "above, which every node, property and relationship cites."
    ),
    "nodes": {
        "Indicator": {
            "source": ["InterestRateBenchmark", "ReferenceIndex", "EquityIndex", "EconomicIndicator", "ConsumerPriceIndex"],
            "description": (
                "Something markets or agencies measure and publish over time: an interest rate benchmark, a reference "
                "index such as an equity index, or an economic indicator such as a consumer price index."
            ),
            "area": "Indicators",
            "properties": {
                "uri": {"source": "InterestRateBenchmark.uri", "key": True, "description": "The IRI of the indicator."},
                "name": {
                    "source": "ReferenceIndex.hasIndexName",
                    "type": "STRING",
                    "required": True,
                    "description": "What the indicator is called, e.g. its index name.",
                },
                "kind": {
                    "source": ["InterestRateBenchmark", "ReferenceIndex", "EconomicIndicator"],
                    "one_of": ["InterestRateBenchmark", "ReferenceIndex", "EconomicIndicator"],
                    "required": True,
                    "description": "The kind of indicator, the FIBO class it is or specialises.",
                },
                "isSeasonallyAdjusted": {
                    "source": "EconomicIndicator.isSeasonallyAdjusted",
                    "type": "BOOLEAN",
                    "description": "Whether an economic indicator's figures are seasonally adjusted.",
                },
            },
        },
        "Observation": {
            "source": [
                "MarketRate", "ReferenceInterestRate", "OvernightRate", "QuotedExchangeRate", "CurrencySpotRate",
                "CurrencySpotMidRate", "NumericIndexValue", "ExplicitDatePeriod",
            ],
            "description": (
                "A value of an indicator at a time or for a period: a fixing of an interest rate, a quoted exchange "
                "rate, or the level of an index or economic indicator."
            ),
            "area": "Observations",
            "properties": {
                "uri": {"source": "MarketRate.uri", "key": True, "description": "The IRI of the observation."},
                "kind": {
                    "source": ["ReferenceInterestRate", "QuotedExchangeRate", "NumericIndexValue"],
                    "one_of": ["InterestRate", "ExchangeRate", "IndexValue"],
                    "required": True,
                    "description": "Whether the observation is an interest rate, an exchange rate or an index value.",
                },
                "value": {
                    "source": ["MarketRate.hasRateValue", "ScalarQuantityValue.hasNumericValue"],
                    "type": "FLOAT",
                    "required": True,
                    "description": "The value observed: a rate in percent, an exchange rate, or an index level.",
                },
                "observedAt": {
                    "source": [
                        "MarketRate.hasQuotationDateTime", "NumericIndexValue.hasMeasurementDateTime",
                        "EconomicIndicator.hasReleaseDateTime",
                    ],
                    "type": "ZONED DATETIME",
                    "description": "When the value was quoted, measured or released.",
                },
                "periodStart": {
                    "source": ["ExplicitDatePeriod_HAS_START_DATE_ExplicitDate", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "description": "The first day of the period the value is for, e.g. a month for a price index.",
                },
                "periodEnd": {
                    "source": ["ExplicitDatePeriod_HAS_END_DATE_ExplicitDate", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "description": "The last day of the period the value is for.",
                },
            },
        },
        "Publisher": {
            "source": [
                "Publisher", "InterestRateAuthority", "StatisticalInformationPublisher", "LegalEntity", "GovernmentBody",
                "OrganizationName",
            ],
            "description": (
                "An organisation that publishes indicators and quotes rates, e.g. a central bank administering a "
                "benchmark rate or a statistical agency releasing a price index."
            ),
            "area": "Publishers and currencies",
            "properties": {
                "uri": {"source": "Publisher.uri", "key": True, "description": "The IRI of the publisher."},
                "name": {
                    "source": ["Organization_HAS_NAME_OrganizationName", "Designation.hasTextValue"],
                    "type": "STRING",
                    "required": True,
                    "description": "The name of the organisation.",
                },
                "kind": {
                    "source": ["InterestRateAuthority", "StatisticalInformationPublisher"],
                    "one_of": ["InterestRateAuthority", "StatisticalInformationPublisher"],
                    "description": "The publisher role the organisation plays, the FIBO subclass of Publisher.",
                },
            },
        },
        "Currency": {
            "source": "Currency",
            "area": "Publishers and currencies",
            "properties": {
                "uri": {"source": "Currency.uri", "key": True, "description": "The IRI of the currency."},
                "code": {
                    "source": "Currency.hasNumericCode",
                    "type": "STRING",
                    "required": True,
                    "description": "The ISO 4217 numeric code of the currency, e.g. 840 for the US dollar.",
                },
                "name": {
                    "source": "Currency.hasTextualName",
                    "type": "STRING",
                    "required": True,
                    "description": "The name of the currency, e.g. US Dollar.",
                },
            },
        },
        "Security": {
            "source": ["Security", "Share", "CommonShare", "SecurityTradingStatus", "SharePaymentStatus"],
            "description": "A security an index is made of, e.g. a company's common share, with its trading status.",
            "area": "Indicators",
            "properties": {
                "uri": {"source": "Security.uri", "key": True, "description": "The IRI of the security."},
                "name": {"description": "What the security is called, e.g. the issuer's name and the share class."},
                "issuer": {
                    "source": ["Issuer_ISSUES_FinancialInstrument", "Designation.hasTextValue"],
                    "type": "STRING",
                    "description": "The name of the organisation that issued the security.",
                },
                "tradingStatus": {
                    "source": ["SecurityTradingStatus_CLASSIFIES_Security", "Active", "Inactive", "ActivelyTrading", "TradingHalted"],
                    "one_of": ["Active", "Inactive", "ActivelyTrading", "TradingHalted"],
                    "description": "The security's trading status, the FIBO SecurityTradingStatus that classifies it.",
                },
            },
        },
    },
    "relationships": [
        {
            "type": "PUBLISHES",
            "from": "Publisher",
            "to": "Indicator",
            "source": ["Publisher_PRODUCES_InterestRateBenchmark", "StatisticalProgram_PROVIDES_StatisticalMeasure"],
            "description": "An indicator the publisher administers or releases.",
        },
        {
            "type": "PUBLISHES",
            "from": "Publisher",
            "to": "Observation",
            "source": [
                "InterestRateAuthority_PRODUCES_ReferenceInterestRate",
                "QuotedExchangeRate_HAS_EXCHANGE_RATE_QUOTATION_SOURCE_Publisher",
            ],
            "description": "A value the publisher fixes or quotes, e.g. a day's rate or an exchange rate.",
        },
        {
            "type": "HAS_OBSERVATION",
            "from": "Indicator",
            "to": "Observation",
            "source": ["InterestRateBenchmark_CLASSIFIES_ReferenceInterestRate", "QualifiedMeasure_HAS_QUANTITY_VALUE_NumericIndexValue"],
            "description": "A value of the indicator, e.g. a day's fixing of a benchmark rate or a month's index level.",
        },
        {
            "type": "IN_CURRENCY",
            "from": "Indicator",
            "to": "Currency",
            "source": "InterestRateBenchmark_HAS_REFERENCE_CURRENCY_Currency",
            "description": "The currency an interest rate benchmark is for.",
        },
        {
            "type": "IN_CURRENCY",
            "from": "Observation",
            "to": "Currency",
            "source": ["ReferenceInterestRate_HAS_REFERENCE_CURRENCY_Currency", "PercentageMonetaryAmount_HAS_CURRENCY_Currency"],
            "description": "The currency an interest rate is for.",
        },
        {
            "type": "BASE_CURRENCY",
            "from": {"node": "Observation", "max_count": 1},
            "to": "Currency",
            "source": "ExchangeRate_HAS_BASE_CURRENCY_Currency",
            "description": "The currency an exchange rate prices, e.g. the euro in EUR/USD.",
        },
        {
            "type": "QUOTE_CURRENCY",
            "from": {"node": "Observation", "max_count": 1},
            "to": "Currency",
            "source": "QuotedExchangeRate_HAS_QUOTE_CURRENCY_Currency",
            "description": "The currency an exchange rate is quoted in, e.g. the US dollar in EUR/USD.",
        },
        {
            "type": "HAS_CONSTITUENT",
            "from": "Indicator",
            "to": "Security",
            "source": [
                "EquityIndex_IS_BASED_ON_BasketOfEquities", "WeightedBasket_HAS_MEMBER_WeightedBasketConstituent",
                "SecuritiesBasketConstituent_COMPRISES_Security",
            ],
            "description": "A security the index's basket is made of.",
            "properties": {
                "weight": {
                    "source": "WeightedBasketConstituent.hasWeight",
                    "type": "FLOAT",
                    "required": True,
                    "description": "The share of the basket the security makes up, e.g. 0.5 for half.",
                },
            },
        },
        {
            "type": "DENOMINATED_IN",
            "from": "Security",
            "to": "Currency",
            "source": "FinancialInstrument_IS_DENOMINATED_IN_Currency",
            "description": "The currency the security is denominated in.",
        },
    ],
}


def main():
    run(Path(__file__).parent, ENTRY, AREAS, META, SIMPLIFIED)


if __name__ == "__main__":
    main()
