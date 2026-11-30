#!/usr/bin/env python3
"""Generates the FIBO securities and derivatives ontology from the EDM Council FIBO repository.

Usage: python3 generate.py [path/to/fibo]

The eighteen entry modules are the FBC modules of financial instruments, their pricing and settlement, and financial
products and services; the SEC modules of securities identification, listings, issuance and classification, equity
instruments, debt instruments and bonds; and the DER modules of derivatives basics, futures and forwards, options,
swaps, credit default swaps, interest rate swaps and equity swaps, at the pinned commit of the FIBO repository. Their
owl:imports, followed to the full closure, add the FIBO foundation and business entity modules they build on, the OMG
Commons Ontology Library modules those depend on, and the OMG Languages, Countries and Codes (LCC) modules the
securities identifiers use. FIBO modules are downloaded from raw.githubusercontent.com at the pinned commit (or read
from a local checkout given as the argument); OMG modules are downloaded from their IRIs by content negotiation. The
engine shared by the FIBO standards, ../../fibo.py, does the work. Writes model.json and model.yaml next to this
script. Uses only the Python standard library.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # fibo.py, shared by the FIBO standards
from fibo import FIBO, SCHEMA, run  # noqa: E402

ENTRY = [
    FIBO + tail
    for tail in (
        "FBC/FinancialInstruments/FinancialInstruments/",
        "FBC/FinancialInstruments/InstrumentPricing/",
        "FBC/FinancialInstruments/Settlement/",
        "FBC/ProductsAndServices/FinancialProductsAndServices/",
        "SEC/Securities/SecuritiesIdentification/",
        "SEC/Securities/SecuritiesListings/",
        "SEC/Securities/SecuritiesIssuance/",
        "SEC/Securities/SecuritiesClassification/",
        "SEC/Equities/EquityInstruments/",
        "SEC/Debt/DebtInstruments/",
        "SEC/Debt/Bonds/",
        "DER/DerivativesContracts/DerivativesBasics/",
        "DER/DerivativesContracts/FuturesAndForwards/",
        "DER/DerivativesContracts/Options/",
        "DER/DerivativesContracts/Swaps/",
        "DER/CreditDerivatives/CreditDefaultSwaps/",
        "DER/RateDerivatives/IRSwaps/",
        "DER/SecurityBasedDerivatives/EquitySwaps/",
    )
]

# The area a term's module places it in, for extensions.custom.area and the diagram. Every module
# that is none of these is a Commons module or another support module.
AREAS = (
    ("Financial instruments, products and pricing", ("FBC/FinancialInstruments", "FBC/ProductsAndServices", "FBC/DebtAndEquities")),
    ("Securities: equities and debt", ("SEC",)),
    ("Derivatives", ("DER",)),
)


META = {
    "schema": SCHEMA,
    "version": "2026-10",
    "id": "fibo-securities-2026-10",
    "name": "FIBO securities and derivatives",
    "description": (
        "The securities and derivatives modules of the Financial Industry Business Ontology (FIBO), developed by the "
        "EDM Council and the Object Management Group (https://spec.edmcouncil.org/fibo) and licensed under MIT. This "
        "subset covers the instruments financial markets trade: financial instruments, their issuers, pricing and "
        "settlement; financial products and services; securities, their identifiers such as ISINs and CUSIPs, their "
        "listings, offerings and classification; equities such as shares and their classes; debt instruments and bonds, "
        "with their coupon and principal repayment terms; and derivatives: futures and forwards, options, swaps and "
        "their legs, credit default swaps, interest rate swaps and equity swaps. It is generated from eighteen entry "
        "modules of the FIBO repository's master branch and the modules their owl:imports close over, which adds the "
        "FIBO foundations and business entities they are built on, the OMG Commons Ontology Library, and the OMG "
        "Languages, Countries and Codes modules the identifiers use: each class is a node, each object property a "
        "relationship from its domain to its range (one direction per inverse pair), each datatype property a "
        "property, each class restriction a count, and each superclass an implied label."
    ),
}


# The kinds of security and derivative the simplified ontology names, each a FIBO class.
SECURITY_KINDS = ["CommonShare", "PreferredShare", "CorporateBond", "SovereignBond", "MunicipalBond", "Bond", "DebtInstrument"]
DERIVATIVE_KINDS = ["InterestRateSwap", "CreditDefaultSwap", "EquitySwap", "Swap", "CallOption", "PutOption", "Option", "Future", "Forward"]

# The simplified ontology, which ../../simplify.py builds into simplified/: organizations issue, hold and underwrite
# securities, which are listed on exchanges; derivatives are entered into by parties, exchange legs and are written on
# underliers such as reference rates or securities. Identifiers, prices, rates, currencies and dates are values on
# the nodes rather than nodes of their own, and a party's role in a derivative is a property of its relationship.
SIMPLIFIED = {
    "name": "FIBO securities and derivatives, simplified",
    "description": (
        "A simplified view of the securities and derivatives modules of FIBO, the EDM Council's Financial Industry "
        "Business Ontology, as a property graph. Organizations issue Securities, such as shares and bonds, hold them and "
        "underwrite them, and securities are listed on Exchanges. Derivatives, such as swaps, options and futures, are "
        "entered into by organizations, exchange Legs that each organization pays or receives, and are written on an "
        "underlier, a ReferenceRate or a Security. The kinds of security, derivative and leg are properties rather than "
        "labels; identifiers such as the ISIN, prices, coupon and leg rates, currencies and dates are values on the nodes "
        "rather than nodes of their own; and an organization's role in a derivative is a property of its HAS_PARTY "
        "relationship. Derived from the full FIBO securities and derivatives ontology in the folder above, which every "
        "node, property and relationship cites."
    ),
    "nodes": {
        "Organization": {
            "source": ["LegalEntity", "Corporation", "StockCorporation", "OrganizationName", "ConventionalStreetAddress"],
            "description": (
                "An organization that issues, holds, underwrites or trades securities and derivatives, e.g. a "
                "corporation, a bank or an asset manager; with its legal name and address."
            ),
            "area": "Parties and markets",
            "properties": {
                "uri": {"source": "LegalEntity.uri", "key": True, "description": "The IRI of the organization."},
                "name": {
                    "source": ["Organization_HAS_NAME_OrganizationName", "Designation.hasTextValue"],
                    "type": "STRING",
                    "required": True,
                    "description": "The legal name of the organization.",
                },
                "city": {"source": "PhysicalAddress.hasCityName", "description": "The city of its legal address."},
                "jurisdiction": {
                    "source": "LegalEntity_IS_ORGANIZED_IN_Jurisdiction",
                    "description": "The jurisdiction it is organized in, e.g. Delaware.",
                },
            },
        },
        "Exchange": {
            "source": "Exchange",
            "description": "A regulated market on which securities are listed and traded, e.g. the New York Stock Exchange.",
            "area": "Parties and markets",
            "properties": {
                "uri": {"source": "Exchange.uri", "key": True, "description": "The IRI of the exchange."},
                "name": {"source": "Exchange.hasFormalName", "type": "STRING", "required": True,
                         "description": "The formal name of the exchange."},
                "acronym": {"source": "Exchange.hasFacilityAcronym", "type": "STRING",
                            "description": "The acronym the exchange is known by, e.g. NYSE."},
            },
        },
        "Security": {
            "source": ["Security", "Share", "CommonShare", "Bond", "CorporateBond", "DebtInstrument", "ListedSecurity",
                       "InternationalSecuritiesIdentificationNumber", "NationalSecuritiesIdentifyingNumber", "SecurityPrice"],
            "description": (
                "A tradable financial instrument an issuer issues to investors: a share, which confers ownership of the "
                "issuer, or a bond or other debt instrument, which the issuer must repay with interest."
            ),
            "area": "Securities",
            "properties": {
                "uri": {"source": "Security.uri", "key": True, "description": "The IRI of the security."},
                "name": {"source": ["FinancialInstrument.hasInstrumentDescription", "Bond.hasSeries"], "type": "STRING",
                         "description": "What the security is called, e.g. its class or series."},
                "kind": {
                    "source": SECURITY_KINDS,
                    "one_of": SECURITY_KINDS,
                    "required": True,
                    "description": "The kind of security, the FIBO class it is.",
                },
                "isin": {
                    "source": ["InternationalSecuritiesIdentificationNumber", "Designation.hasTextValue"],
                    "type": "STRING",
                    "pattern": "^[A-Z]{2}[A-Z0-9]{9}[0-9]$",
                    "description": "The International Securities Identification Number of the security (ISO 6166).",
                },
                "nationalId": {
                    "source": ["NationalSecuritiesIdentifyingNumber", "Designation.hasTextValue"],
                    "type": "STRING",
                    "description": "Its national identifier, e.g. a CUSIP in the United States.",
                },
                "currency": {
                    "source": "FinancialInstrument_IS_DENOMINATED_IN_Currency",
                    "description": "The ISO 4217 code of the currency the security is denominated in, e.g. USD.",
                },
                "price": {
                    "source": ["Security_HAS_PRICE_SecurityPrice", "MonetaryAmount.hasAmount"],
                    "type": "FLOAT",
                    "description": "Its latest price, in its currency; for a bond, per 100 of face value.",
                },
                "priceDateTime": {
                    "source": "SecurityPrice.hasObservedDateTime",
                    "type": "ZONED DATETIME",
                    "description": "When the price was observed.",
                },
                "sharesOutstanding": {
                    "source": "Share.hasSharesOutstanding",
                    "type": "INTEGER",
                    "description": "For a share, the number of shares outstanding.",
                },
                "couponRate": {
                    "source": ["CouponPaymentTerms_HAS_INTEREST_RATE_BondCoupon", "InterestRate.hasRateValue"],
                    "type": "FLOAT",
                    "description": "For a bond, its coupon as a percentage a year, e.g. 4.75.",
                },
                "maturityDate": {
                    "source": ["CreditAgreementRepaidAtMaturity_HAS_MATURITY_DATE_ExplicitDate", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "For a bond, when its principal is repaid.",
                },
            },
        },
        "Derivative": {
            "source": ["DerivativeInstrument", "Swap", "InterestRateSwap", "Option", "Future", "Forward"],
            "description": (
                "A contract whose value derives from an underlier, such as a reference rate or a security: a swap, an "
                "option, a future or a forward."
            ),
            "area": "Derivatives",
            "properties": {
                "uri": {"source": "DerivativeInstrument.uri", "key": True, "description": "The IRI of the derivative."},
                "name": {"source": "FinancialInstrument.hasInstrumentDescription", "type": "STRING",
                         "description": "What the derivative is, in a few words."},
                "kind": {
                    "source": DERIVATIVE_KINDS,
                    "one_of": DERIVATIVE_KINDS,
                    "required": True,
                    "description": "The kind of derivative, the FIBO class it is.",
                },
                "currency": {
                    "source": "FinancialInstrument_IS_DENOMINATED_IN_Currency",
                    "description": "The ISO 4217 code of the currency it is denominated in.",
                },
                "expirationDate": {
                    "source": ["DerivativeInstrument_HAS_EXPIRATION_DATE_Date", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the derivative expires.",
                },
            },
        },
        "Leg": {
            "source": ["SwapLeg", "InterestRateSwapLeg", "FixedInterestRateLeg", "FloatingInterestRateLeg"],
            "description": "One side of a swap: the payments one party makes to the other, at a fixed or a floating rate.",
            "area": "Derivatives",
            "properties": {
                "uri": {"source": "SwapLeg.uri", "key": True, "description": "The IRI of the leg."},
                "kind": {
                    "source": ["FixedInterestRateLeg", "FloatingInterestRateLeg"],
                    "one_of": ["Fixed", "Floating"],
                    "required": True,
                    "description": "Whether the leg pays a fixed or a floating rate.",
                },
                "rate": {
                    "source": ["InterestRateSwapLeg_HAS_INTEREST_RATE_InterestRate", "InterestRate.hasRateValue"],
                    "type": "FLOAT",
                    "description": "The leg's rate as a percentage a year: the fixed rate, or the latest floating rate.",
                },
                "currency": {
                    "source": "SwapLeg_IS_DENOMINATED_IN_Currency",
                    "description": "The ISO 4217 code of the currency the leg pays in.",
                },
                "terms": {"source": "ContractualElement.hasLegalDescription", "type": "STRING",
                          "description": "The leg's terms, e.g. its notional, frequency and day count."},
            },
        },
        "ReferenceRate": {
            "source": ["ReferenceInterestRate", "OvernightRate", "InterestRateBenchmark", "Underlier"],
            "description": "A published rate a floating leg or a rate derivative is based on, e.g. SOFR.",
            "area": "Derivatives",
            "properties": {
                "uri": {"source": "ReferenceInterestRate.uri", "key": True, "description": "The IRI of the reference rate."},
                "name": {"source": "ReferenceInterestRate_HAS_QUANTITY_KIND_InterestRateBenchmark", "type": "STRING",
                         "required": True, "description": "The benchmark the rate is, e.g. SOFR."},
                "rate": {"source": "InterestRate.hasRateValue", "type": "FLOAT",
                         "description": "Its latest value as a percentage a year."},
            },
        },
    },
    "relationships": [
        {
            "type": "ISSUES",
            "from": "Organization",
            "to": {"node": "Security", "min_count": 1},
            "source": ["Thing_PLAYS_ROLE_Issuer", "Issuer_ISSUES_FinancialInstrument"],
            "description": "The organization issues the security, in the FIBO role of Issuer.",
        },
        {
            "type": "HOLDS",
            "from": "Organization",
            "to": "Security",
            "source": ["Owner_OWNS_ASSET_Asset", "DebtInstrument_HAS_LENDER_Lender", "Shareholding.consistsOfNumberOfUnits"],
            "description": "The organization holds the security, as a shareholder or a lender.",
            "properties": {
                "units": {"source": "Shareholding.consistsOfNumberOfUnits", "type": "FLOAT",
                          "description": "How many shares or units it holds, if known."},
            },
        },
        {
            "type": "UNDERWRITES",
            "from": "Organization",
            "to": "Security",
            "source": ["Underwriter_UNDERWRITES_SecuritiesOffering", "SecuritiesOffering_APPLIES_TO_Security"],
            "description": "The organization underwrites an offering of the security.",
        },
        {
            "type": "LISTED_ON",
            "from": "Security",
            "to": "Exchange",
            "source": ["Listing_LISTS_ListedSecurity", "ListedSecurity_HAS_HOME_EXCHANGE_Exchange"],
            "description": "The security is listed on the exchange.",
            "properties": {
                "listingDate": {"source": "Listing.hasListingDate", "type": "ZONED DATETIME",
                                "description": "When the listing began."},
            },
        },
        {
            "type": "HAS_PARTY",
            "from": "Derivative",
            "to": "Organization",
            "source": ["Contract_HAS_CONTRACT_PARTY_ContractParty", "LegalPerson_PLAYS_ROLE_ContractParty",
                       "WrittenContract_HAS_PRINCIPAL_PARTY_ContractPrincipal", "WrittenContract_HAS_COUNTERPARTY_Counterparty"],
            "description": "An organization that is a party to the derivative, in the role the relationship names.",
            "properties": {
                "role": {
                    "source": ["ContractPrincipal", "Counterparty"],
                    "one_of": ["Principal", "Counterparty"],
                    "required": True,
                    "description": "The FIBO role of the party: the principal party or the counterparty.",
                },
            },
        },
        {
            "type": "HAS_LEG",
            "from": "Derivative",
            "to": "Leg",
            "source": ["Swap_HAS_LEG_SwapLeg", "InterestRateSwap_HAS_LEG_InterestRateSwapLeg"],
            "description": "A leg of the swap.",
        },
        {
            "type": "PAID_BY",
            "from": {"node": "Leg", "max_count": 1},
            "to": "Organization",
            "source": "SwapLeg_HAS_BUYER_SwapPayingParty",
            "description": "The organization that makes the leg's payments.",
        },
        {
            "type": "RECEIVED_BY",
            "from": {"node": "Leg", "max_count": 1},
            "to": "Organization",
            "source": "SwapLeg_HAS_SELLER_SwapReceivingParty",
            "description": "The organization that receives the leg's payments.",
        },
        {
            "type": "BASED_ON",
            "from": "Leg",
            "to": "ReferenceRate",
            "source": ["FloatingInterestRate_IS_BASED_ON_ReferenceInterestRate", "RateBasedLeg_HAS_UNDERLIER_Underlier"],
            "description": "The reference rate a floating leg's rate is based on.",
        },
        {
            "type": "HAS_UNDERLIER",
            "from": "Derivative",
            "to": "ReferenceRate",
            "source": "DerivativeInstrument_HAS_UNDERLIER_Underlier",
            "description": "The reference rate the derivative is written on, e.g. for an interest rate swap.",
        },
        {
            "type": "HAS_UNDERLIER",
            "from": "Derivative",
            "to": "Security",
            "source": ["DerivativeInstrument_HAS_UNDERLIER_Underlier", "SecurityBasedDerivative_HAS_UNDERLIER_Underlier"],
            "description": "The security the derivative is written on, e.g. the share of an equity option.",
        },
    ],
}


def main():
    run(Path(__file__).parent, ENTRY, AREAS, META, SIMPLIFIED)


if __name__ == "__main__":
    main()
