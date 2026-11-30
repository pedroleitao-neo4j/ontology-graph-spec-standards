#!/usr/bin/env python3
"""Generates the FIBO loans ontology from the EDM Council FIBO repository.

Usage: python3 generate.py [path/to/fibo]

The ten entry modules are LOAN/LoansGeneral/Loans, LOAN/LoansGeneral/LoanEvents,
LOAN/LoansGeneral/LoanApplications, LOAN/LoansSpecific/LoanProducts, LOAN/LoansSpecific/CommercialLoans,
LOAN/LoansSpecific/ConsumerLoans, LOAN/LoansSpecific/CardAccounts, LOAN/LoansSpecific/StudentLoans,
LOAN/RealEstateLoans/Mortgages and LOAN/RealEstateLoans/MortgageOrigination, at the pinned commit of the
FIBO repository. Their owl:imports, followed to the full closure, add the FIBO foundation, business entity
and financial business and commerce modules they build on, and the modules of the OMG Commons Ontology
Library and the OMG Languages, Countries and Codes (LCC) specification those depend on. FIBO modules are
downloaded from raw.githubusercontent.com at the pinned commit (or read from a local checkout given as the
argument); OMG modules are downloaded from their IRIs by content negotiation. The engine shared by the FIBO
standards, ../../fibo.py, does the work. Writes model.json and model.yaml next to this script. Uses only the
Python standard library.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # fibo.py, shared by the FIBO standards
from fibo import FIBO, SCHEMA, run  # noqa: E402

ENTRY = [
    FIBO + tail
    for tail in (
        "LOAN/LoansGeneral/Loans/",
        "LOAN/LoansGeneral/LoanEvents/",
        "LOAN/LoansGeneral/LoanApplications/",
        "LOAN/LoansSpecific/LoanProducts/",
        "LOAN/LoansSpecific/CommercialLoans/",
        "LOAN/LoansSpecific/ConsumerLoans/",
        "LOAN/LoansSpecific/CardAccounts/",
        "LOAN/LoansSpecific/StudentLoans/",
        "LOAN/RealEstateLoans/Mortgages/",
        "LOAN/RealEstateLoans/MortgageOrigination/",
    )
]

# The area a term's module places it in, for extensions.custom.area and the diagram. Every module
# that is none of these is a Commons module or another support module.
AREAS = (
    ("Loans and loan products", ("LOAN/LoansGeneral", "LOAN/LoansSpecific")),
    ("Mortgages and real estate", ("LOAN/RealEstateLoans", "FND/Places")),
    ("Debt, credit and accounts", ("FBC/DebtAndEquities", "FBC/ProductsAndServices", "FBC/FinancialInstruments", "FND/Accounting")),
)


META = {
    "schema": SCHEMA,
    "version": "2026-10",
    "id": "fibo-loans-2026-10",
    "name": "FIBO loans",
    "description": (
        "The loan modules of the Financial Industry Business Ontology (FIBO), developed by the EDM Council and the "
        "Object Management Group (https://spec.edmcouncil.org/fibo) and licensed under MIT. This subset covers lending: "
        "loans in general, their borrowers, lenders, servicers and collateral, their phases and the events in their "
        "lives such as collateral valuations, prepayments and default proceedings; loan applications and the income, "
        "ratios and assessments a lender decides on; loan products and the regulation around them; commercial, "
        "consumer and student loans and card accounts; and mortgages, from origination to the loans secured by real "
        "estate and the security agreements that pledge it. It is generated from the ten entry modules of the FIBO "
        "repository's master branch and the modules their owl:imports close over, which adds the FIBO foundations, "
        "business entity and financial business and commerce modules, and the OMG Commons Ontology Library and "
        "Languages, Countries and Codes (LCC) modules they are built on: each class is a node, each object property a "
        "relationship from its domain to its range (one direction per inverse pair), each datatype property a "
        "property, each class restriction a count, and each superclass an implied label."
    ),
}

LOAN_KINDS = [
    "ClosedEndMortgageLoan", "OpenEndMortgageLoan", "ReverseMortgageLoan", "CommercialLoan", "ConsumerLoan",
    "SecuredConsumerLoan", "UnsecuredConsumerLoan", "StudentLoan", "MotorVehicleLoan", "GovernmentSponsoredLoan",
]

# The simplified ontology, which ../../simplify.py builds into simplified/: a party applies for a loan, a lender
# makes it to a borrower, a servicer collects its payments, and a property secures it. The kind of loan is a property
# rather than a label; amounts, rates, dates, names, addresses and identifiers are values on the nodes rather than
# nodes of their own; and the roles parties play in a loan are the relationships from it.
SIMPLIFIED = {
    "name": "FIBO loans, simplified",
    "description": (
        "A simplified view of the loan modules of FIBO, the EDM Council's Financial Industry Business Ontology, as a "
        "property graph. A Party submits a LoanApplication; a Loan is made by its lender to its borrower, originated "
        "by a loan officer and serviced by a servicer, all Parties; a Property secures it, owned by its borrower and "
        "appraised by an appraiser; and its Payments are made into its account. The kind of loan and the kind of party "
        "are properties rather than labels; amounts, interest rates, dates, names, addresses and account numbers are "
        "values on the nodes rather than nodes of their own; and the roles a party plays in a loan are the "
        "relationships from the loan to it. Derived from the full FIBO loans ontology in the folder above, which "
        "every node, property and relationship cites."
    ),
    "nodes": {
        "Loan": {
            "source": ["Loan", *LOAN_KINDS, "LoanSpecificCustomerAccount", "AccountIdentifier", "LoanPaymentSchedule"],
            "description": (
                "A loan: an agreement under which a lender lends a principal amount to a borrower, to be repaid with "
                "interest, e.g. a mortgage loan; with the account its payments are made into."
            ),
            "area": "Loans",
            "properties": {
                "uri": {"source": "Loan.uri", "key": True, "description": "The IRI of the loan."},
                "kind": {
                    "source": LOAN_KINDS,
                    "one_of": LOAN_KINDS,
                    "description": "The kind of loan, the FIBO subclass of Loan it is, if any.",
                },
                "principalAmount": {
                    "source": ["Loan_HAS_PRINCIPAL_AMOUNT_MonetaryAmount", "MonetaryAmount.hasAmount"],
                    "type": "FLOAT",
                    "required": True,
                    "description": "The amount lent.",
                },
                "currency": {
                    "source": ["FinancialInstrument_IS_DENOMINATED_IN_Currency", "Currency.hasTextualName"],
                    "type": "STRING",
                    "description": "The currency the loan is denominated in, e.g. US Dollar.",
                },
                "interestRate": {
                    "source": ["Thing_HAS_INTEREST_RATE_InterestRate", "InterestRate.hasRateValue"],
                    "type": "FLOAT",
                    "description": "The annual interest rate, in percent, e.g. 6.25.",
                },
                "executionDate": {
                    "source": ["WrittenContract_HAS_EXECUTION_DATE_Date", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the loan agreement was signed.",
                },
                "fundingDate": {
                    "source": ["LoanSecuredByRealEstate_HAS_INITIAL_FUNDING_DATE_TransactionDate", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the loan was first funded.",
                },
                "maturityDate": {
                    "source": ["Loan_HAS_MATURITY_DATE_ExplicitDate", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "description": "When the loan is due to be repaid in full.",
                },
                "term": {
                    "source": ["Contract_HAS_CONTRACT_DURATION_Duration", "Duration.hasDurationValue"],
                    "type": "DURATION",
                    "description": "How long the loan runs for, e.g. P30Y.",
                },
                "numberOfPayments": {
                    "source": ["Loan_HAS_CORRESPONDING_ACCOUNT_LoanSpecificCustomerAccount", "LoanPaymentSchedule.hasAnticipatedNumberOfPayments"],
                    "type": "INTEGER",
                    "description": "How many payments the loan's payment schedule anticipates, e.g. 360.",
                },
                "isInterestOnly": {
                    "source": "Loan.isInterestOnly",
                    "type": "BOOLEAN",
                    "description": "Whether the borrower pays only interest for a time.",
                },
                "governingLaw": {
                    "source": ["Contract_HAS_GOVERNING_JURISDICTION_Jurisdiction", "GeographicRegion.hasTextualName"],
                    "type": "STRING",
                    "description": "The jurisdiction whose law governs the loan, e.g. Maine.",
                },
                "accountNumber": {
                    "source": ["AccountIdentifier_IDENTIFIES_Account", "Designation.hasTextValue"],
                    "type": "STRING",
                    "description": "The number of the loan's account with its servicer.",
                },
                "balance": {
                    "source": ["Account_HAS_BALANCE_Balance", "MonetaryAmount.hasAmount"],
                    "type": "FLOAT",
                    "description": "The principal still owed, as the loan's account last showed it.",
                },
            },
        },
        "Party": {
            "source": ["LegalEntity", "LegallyCompetentNaturalPerson", "Person", "Agent"],
            "description": "A person or organisation that applies for, makes, owes, originates, services or secures a loan.",
            "area": "Parties",
            "properties": {
                "uri": {"source": "Agent.uri", "key": True, "description": "The IRI of the party."},
                "name": {
                    "source": "Agent.hasTextualName",
                    "type": "STRING",
                    "required": True,
                    "description": "The party's name, e.g. its legal name.",
                },
                "kind": {
                    "source": ["LegalEntity", "LegallyCompetentNaturalPerson"],
                    "one_of": ["LegalEntity", "Person"],
                    "required": True,
                    "description": "Whether the party is a legal entity, e.g. a bank, or a natural person.",
                },
                "dateOfBirth": {
                    "source": ["Person_HAS_DATE_OF_BIRTH_DateOfBirth", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "description": "When a person was born.",
                },
            },
        },
        "LoanApplication": {
            "source": ["LoanApplication", "BorrowerMonthlyIncome", "AllBorrowersMonthlyIncome", "TotalDebtExpenseRatio"],
            "area": "Loans",
            "properties": {
                "uri": {"source": "LoanApplication.uri", "key": True, "description": "The IRI of the application."},
                "applicationDate": {
                    "source": ["LoanApplication_HAS_APPLICATION_DATE_ExplicitDate", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "required": True,
                    "description": "When the application was made.",
                },
                "purpose": {
                    "source": "LoanApplication.hasIntendedLoanPurpose",
                    "type": "STRING",
                    "description": "What the applicant intends the loan for.",
                },
                "preApprovalRequested": {
                    "source": "LoanApplication.isPreApprovalRequested",
                    "type": "BOOLEAN",
                    "description": "Whether the applicant asked to be pre-approved.",
                },
                "monthlyIncome": {
                    "source": ["LoanApplication_COMPRISES_AllBorrowersMonthlyIncome", "MonetaryAmount.hasAmount"],
                    "type": "FLOAT",
                    "description": "The qualifying monthly income of all the borrowers on the application.",
                },
                "debtToIncomeRatio": {
                    "source": "LoanApplication_COMPRISES_TotalDebtExpenseRatio",
                    "type": "FLOAT",
                    "description": "All the borrowers' monthly debt payments over their monthly income, e.g. 0.3.",
                },
            },
        },
        "Property": {
            "source": ["RealProperty", "ConventionalStreetAddress", "AppraisedValue"],
            "description": "Real property, land and the buildings on it, that secures a loan; with its address and appraised value.",
            "area": "Collateral",
            "properties": {
                "uri": {"source": "RealProperty.uri", "key": True, "description": "The IRI of the property."},
                "addressLine": {
                    "source": "ConventionalStreetAddress.hasAddressLine1",
                    "type": "STRING",
                    "description": "The first line of the property's address.",
                },
                "city": {"source": "PhysicalAddress.hasCityName", "description": "The city of the property's address."},
                "postalCode": {
                    "source": "PhysicalAddress.hasPostalCode",
                    "description": "The postal code of the property's address.",
                },
                "region": {
                    "source": ["PhysicalAddress_HAS_SUBDIVISION_CountrySubdivision", "GeographicRegion.hasTextualName"],
                    "type": "STRING",
                    "description": "The state or other subdivision the property is in, e.g. Maine.",
                },
                "dwellingUnits": {
                    "source": "RealProperty.hasNumberOfDwellingUnits",
                    "type": "INTEGER",
                    "description": "How many homes the property has.",
                },
                "appraisedValue": {
                    "source": ["Appraisal_ESTIMATES_VALUE_AT_AppraisedValue", "MonetaryAmount.hasAmount"],
                    "type": "FLOAT",
                    "description": "The market value an appraiser estimated for the property.",
                },
            },
        },
        "Payment": {
            "source": ["IndividualPaymentTransaction", "Payment"],
            "description": "A payment of principal, interest or fees made towards a loan.",
            "area": "Loans",
            "properties": {
                "uri": {"source": "IndividualPaymentTransaction.uri", "key": True, "description": "The IRI of the payment."},
                "amount": {
                    "source": ["Payment_HAS_PAYMENT_AMOUNT_MonetaryAmount", "MonetaryAmount.hasAmount"],
                    "type": "FLOAT",
                    "required": True,
                    "description": "How much was paid.",
                },
                "date": {
                    "source": ["IndividualTransaction_HAS_TRANSACTION_DATE_TransactionDate", "Date.hasDateValue"],
                    "type": "DATE",
                    "required": True,
                    "description": "When the payment was made.",
                },
                "postingDate": {
                    "source": ["IndividualTransaction_HAS_POSTING_DATE_PostingDate", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the payment was posted to the account.",
                },
                "description": {
                    "source": "IndividualTransaction.hasTransactionDescription",
                    "type": "STRING",
                    "description": "What the payment was for.",
                },
            },
        },
    },
    "relationships": [
        {
            "type": "SUBMITTED",
            "from": "Party",
            "to": "LoanApplication",
            "source": ["Thing_PLAYS_ROLE_Role", "Requester_SUBMITS_LoanApplication"],
            "description": "The party applied for a loan with the application.",
        },
        {
            "type": "HAS_BORROWER",
            "from": "Loan",
            "to": "Party",
            "source": ["DebtInstrument_HAS_BORROWER_Borrower", "Thing_PLAYS_ROLE_Borrower"],
            "description": "The party the loan is made to, who owes it.",
        },
        {
            "type": "HAS_LENDER",
            "from": "Loan",
            "to": "Party",
            "source": ["DebtInstrument_HAS_LENDER_Lender", "Thing_PLAYS_ROLE_Lender"],
            "description": "The party that makes the loan and is owed it.",
        },
        {
            "type": "ORIGINATED_BY",
            "from": "Loan",
            "to": "Party",
            "source": "LoanSecuredByRealEstate_HAS_ORIGINATOR_PERSON_LegallyCompetentNaturalPerson",
            "description": "The loan officer who originated the loan.",
        },
        {
            "type": "SERVICED_BY",
            "from": "Loan",
            "to": "Party",
            "source": ["LoanSecuredByRealEstate_IS_SERVICED_BY_Servicer", "LegalEntity_PLAYS_ROLE_FinancialServiceProvider"],
            "description": "The party that collects the loan's payments on the lender's behalf.",
        },
        {
            "type": "SECURED_BY",
            "from": "Loan",
            "to": "Property",
            "source": [
                "LoanSecuredByRealEstate_IS_COLLATERALIZED_BY_RealProperty", "Mortgage_IS_COLLATERALIZED_BY_RealProperty",
                "LoanSecuredByRealEstate_REFERS_TO_SecurityAgreement",
            ],
            "description": "The property pledged as collateral for the loan, by the mortgage that secures it.",
            "properties": {
                "lienPosition": {
                    "source": "LenderLienPosition_CLASSIFIES_SecurityAgreement",
                    "description": "The priority of the lender's lien on the property, e.g. first.",
                },
            },
        },
        {
            "type": "OWNS",
            "from": "Party",
            "to": "Property",
            "source": "Owner_OWNS_ASSET_Asset",
            "description": "The party owns the property.",
        },
        {
            "type": "APPRAISED_BY",
            "from": "Property",
            "to": "Party",
            "source": ["Appraiser_PROVIDES_Appraisal", "Appraiser_PROVIDES_CollateralValuation"],
            "description": "The party that valued the property, in its appraisal.",
        },
        {
            "type": "HAS_PAYMENT",
            "from": "Loan",
            "to": "Payment",
            "source": [
                "Loan_HAS_CORRESPONDING_ACCOUNT_LoanSpecificCustomerAccount", "IndividualTransaction_APPLIES_TO_ACCOUNT_Account",
                "PaymentSchedule_HAS_MEMBER_Payment",
            ],
            "description": "A payment made towards the loan, into its account.",
        },
    ],
}


def main():
    run(Path(__file__).parent, ENTRY, AREAS, META, SIMPLIFIED)


if __name__ == "__main__":
    main()
