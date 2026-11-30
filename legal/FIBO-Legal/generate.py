#!/usr/bin/env python3
"""Generates the FIBO legal modules ontology from the EDM Council FIBO repository.

Usage: python3 generate.py [path/to/fibo]

The six entry modules are FND/Law/LegalCore, FND/Law/LegalCapacity, FND/Agreements/Agreements,
FND/Agreements/Contracts, FND/Parties/Parties and BE/LegalEntities/LegalPersons, at the pinned
commit of the FIBO repository. Their owl:imports, followed to the full closure, add the FIBO
foundation modules they build on and the OMG Commons Ontology Library modules those depend on.
FIBO modules are downloaded from raw.githubusercontent.com at the pinned commit (or read from a
local checkout given as the argument); Commons modules are downloaded from their IRIs by content
negotiation. The engine shared by the FIBO standards, ../../fibo.py, does the work. Writes
model.json and model.yaml next to this script. Uses only the Python standard library.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # fibo.py, shared by the FIBO standards
from fibo import FIBO, SCHEMA, run  # noqa: E402

ENTRY = [
    FIBO + tail
    for tail in (
        "FND/Law/LegalCore/",
        "FND/Law/LegalCapacity/",
        "FND/Agreements/Agreements/",
        "FND/Agreements/Contracts/",
        "FND/Parties/Parties/",
        "BE/LegalEntities/LegalPersons/",
    )
]

# The area a term's module places it in, for extensions.custom.area and the diagram. Every module
# that is none of these is a Commons module or another support module.
AREAS = (
    ("Law and legal capacity", ("FND/Law",)),
    ("Agreements and contracts", ("FND/Agreements", "FND/Arrangements")),
    ("Parties, people and legal entities", ("FND/Parties", "FND/AgentsAndPeople", "BE/LegalEntities")),
)


META = {
    "schema": SCHEMA,
    "version": "2026-10",
    "id": "fibo-legal-2026-10",
    "name": "FIBO legal modules",
    "description": (
        "The legal modules of the Financial Industry Business Ontology (FIBO), developed by the EDM Council and "
        "the Object Management Group (https://spec.edmcouncil.org/fibo) and licensed under MIT. This subset covers "
        "the concepts financial agreements and the law around them are built on: the legal core of laws, jurisdictions "
        "and legal relations; legal capacity, obligations and the authority to act; agreements, contracts and their "
        "terms and parties; parties and the roles they play; and natural persons and the legal persons that are "
        "responsible for them, such as formal organizations. It is generated from the six entry modules of the FIBO "
        "repository's master branch and the modules their owl:imports close over, which adds the FIBO foundations "
        "and the OMG Commons Ontology Library they are built on: each class is a node, each object property a "
        "relationship from its domain to its range (one direction per inverse pair), each datatype property a "
        "property, each class restriction a count, and each superclass an implied label."
    ),
}


# The simplified ontology, which ../../simplify.py builds into simplified/: legal entities and people enter contracts,
# contracts and laws confer rights, obligations and capacities on them, and jurisdictions hold the laws. Names,
# identifiers, addresses, dates and durations are values on the nodes rather than nodes of their own, and the party
# roles of a contract are properties of the relationship to the party.
SIMPLIFIED = {
    "name": "FIBO legal modules, simplified",
    "description": (
        "A simplified view of the legal modules of FIBO, the EDM Council's Financial Industry Business Ontology, as a "
        "property graph. Legal entities and people are parties to Contracts, whose terms set out what each party "
        "must do. Contracts and Laws confer Rights, Obligations and Capacities on the parties, and every legal entity "
        "is organised in a Jurisdiction, where laws are in force. The kinds of contract, term and legal construct are "
        "properties rather than labels; names, identifiers, addresses, dates and durations are values on the nodes "
        "rather than nodes of their own; and a party's role in a contract is a property of its HAS_PARTY "
        "relationship. Derived from the full FIBO legal ontology in the folder above, which every node, property and "
        "relationship cites."
    ),
    "nodes": {
        "LegalEntity": {
            "source": [
                "LegalEntity", "BusinessEntity", "CharteredLegalPerson", "StatutoryBody", "SpecialPurposeVehicle",
                "VariableInterestEntity", "OrganizationName", "OrganizationIdentifier", "PhysicalAddress",
            ],
            "description": (
                "An organisation the law recognises as a person, able to own property, enter contracts and be held "
                "liable, e.g. a corporation; with its registered name, identifier and address."
            ),
            "area": "Parties",
            "properties": {
                "uri": {"source": "LegalEntity.uri", "key": True, "description": "The IRI of the legal entity."},
                "name": {
                    "source": ["Organization_HAS_NAME_OrganizationName", "Designation.hasTextValue"],
                    "type": "STRING",
                    "required": True,
                    "description": "The legal name of the entity.",
                },
                "kind": {
                    "source": ["BusinessEntity", "CharteredLegalPerson", "StatutoryBody", "SpecialPurposeVehicle", "VariableInterestEntity"],
                    "one_of": ["BusinessEntity", "CharteredLegalPerson", "StatutoryBody", "SpecialPurposeVehicle", "VariableInterestEntity"],
                    "description": "The kind of legal entity, the FIBO subclass of LegalEntity it is, if any.",
                },
                "registrationNumber": {
                    "source": ["OrganizationIdentifier_IDENTIFIES_Organization", "Designation.hasTextValue"],
                    "type": "STRING",
                    "description": "The identifier the entity is registered under, e.g. a state file number.",
                },
                "addressLine": {
                    "source": "PhysicalAddress.hasAddressLine1",
                    "type": "STRING",
                    "description": "The first line of the entity's address.",
                },
                "city": {"source": "PhysicalAddress.hasCityName", "description": "The city of the entity's address."},
                "postalCode": {
                    "source": "PhysicalAddress.hasPostalCode",
                    "description": "The postal code of the entity's address.",
                },
            },
        },
        "Person": {
            "source": ["Person", "PersonName", "DateOfBirth", "Country"],
            "description": "A natural person: someone who can be a party, sign for an entity, or hold rights.",
            "area": "Parties",
            "properties": {
                "uri": {"source": "Person.uri", "key": True, "description": "The IRI of the person."},
                "name": {
                    "source": ["Person_HAS_NAME_PersonName", "PersonName.hasFullLegalName"],
                    "type": "STRING",
                    "required": True,
                    "description": "The full legal name of the person.",
                },
                "dateOfBirth": {
                    "source": ["Person_HAS_DATE_OF_BIRTH_DateOfBirth", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the person was born.",
                },
                "citizenship": {
                    "source": "Person_HAS_CITIZENSHIP_Country",
                    "description": "The country the person is a citizen of.",
                },
            },
        },
        "Contract": {
            "source": [
                "Contract", "WrittenContract", "VerbalContract", "BilateralContract", "MultilateralContract",
                "UnilateralContract", "MasterAgreement", "CollateralAgreement", "ContractDocument",
            ],
            "description": "A binding agreement between parties, enforceable by law, setting out what each must do.",
            "area": "Contracts",
            "properties": {
                "uri": {"source": "Contract.uri", "key": True, "description": "The IRI of the contract."},
                "name": {"description": "What the contract is called, e.g. its title."},
                "kind": {
                    "source": [
                        "BilateralContract", "MultilateralContract", "UnilateralContract", "MasterAgreement",
                        "CollateralAgreement", "VerbalContract", "WrittenContract",
                    ],
                    "one_of": [
                        "BilateralContract", "MultilateralContract", "UnilateralContract", "MasterAgreement",
                        "CollateralAgreement", "VerbalContract", "WrittenContract",
                    ],
                    "description": "The kind of contract, the FIBO subclass of Contract it is.",
                },
                "executionDate": {
                    "source": ["WrittenContract_HAS_EXECUTION_DATE_Date", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the contract was signed.",
                },
                "effectiveDate": {
                    "source": ["Contract_HAS_EFFECTIVE_DATE_Date", "Date.hasDateValue"],
                    "type": "DATE",
                    "description": "When the contract takes effect.",
                },
                "duration": {
                    "source": ["Contract_HAS_CONTRACT_DURATION_Duration", "Duration.hasDurationValue"],
                    "type": "DURATION",
                    "description": "How long the contract runs for, e.g. P3Y.",
                },
                "isAssignable": {
                    "source": "Contract.isAssignable",
                    "type": "BOOLEAN",
                    "description": "Whether a party may assign its rights under the contract to someone else.",
                },
            },
        },
        "ContractTerm": {
            "source": [
                "ContractualElement", "ContractualDefinition", "ContractualCommitment", "ConditionPrecedent",
                "TerminationProvision", "Representation", "Warranty", "NonBindingTerm",
            ],
            "description": (
                "A term of a contract: a definition, a commitment of a party, a condition that must be met, a "
                "termination provision, or a representation or warranty."
            ),
            "area": "Contracts",
            "properties": {
                "uri": {"source": "ContractualElement.uri", "key": True, "description": "The IRI of the term."},
                "kind": {
                    "source": [
                        "ContractualDefinition", "ContractualCommitment", "ConditionPrecedent", "TerminationProvision",
                        "Representation", "Warranty", "NonBindingTerm",
                    ],
                    "one_of": [
                        "ContractualDefinition", "ContractualCommitment", "ConditionPrecedent", "TerminationProvision",
                        "Representation", "Warranty", "NonBindingTerm",
                    ],
                    "required": True,
                    "description": "The kind of term, the FIBO subclass of ContractualElement it is.",
                },
                "text": {
                    "source": "ContractualElement.hasLegalDescription",
                    "type": "STRING",
                    "description": "The wording of the term.",
                },
            },
        },
        "LegalConstruct": {
            "source": ["LegalConstruct", "Right", "Duty", "LegalCapacity", "ContractualRight", "ContractualObligation", "LegalRight", "LegalObligation"],
            "description": (
                "A right, obligation or capacity that a contract or a law confers on a party, e.g. the right to be "
                "paid, the obligation to pay, or the capacity to sign for a company."
            ),
            "area": "Law and rights",
            "properties": {
                "uri": {"source": "LegalConstruct.uri", "key": True, "description": "The IRI of the legal construct."},
                "name": {"description": "What the right, obligation or capacity is, in a few words."},
                "kind": {
                    "source": ["Right", "Duty", "LegalCapacity"],
                    "one_of": ["Right", "Obligation", "Capacity"],
                    "required": True,
                    "description": "Whether it is a right, an obligation (a FIBO Duty) or a legal capacity.",
                },
            },
        },
        "Law": {
            "source": ["Law", "StatuteLaw"],
            "area": "Law and rights",
            "properties": {
                "uri": {"source": "Law.uri", "key": True, "description": "The IRI of the law."},
                "name": {"description": "What the law is called."},
            },
        },
        "Jurisdiction": {
            "source": ["Jurisdiction", "GeographicRegion"],
            "area": "Law and rights",
            "properties": {
                "uri": {"source": "Jurisdiction.uri", "key": True, "description": "The IRI of the jurisdiction."},
                "name": {"description": "What the jurisdiction is called."},
                "region": {
                    "source": ["Jurisdiction_HAS_REACH_GeographicRegion", "GeographicRegion.hasTextualName"],
                    "type": "STRING",
                    "description": "The geographic region the jurisdiction reaches, e.g. a state.",
                },
            },
        },
    },
    "relationships": [
        {
            "type": "ORGANIZED_IN",
            "from": {"node": "LegalEntity", "max_count": 1},
            "to": "Jurisdiction",
            "source": "LegalEntity_IS_ORGANIZED_IN_Jurisdiction",
            "description": "The jurisdiction whose law the entity is incorporated or registered under.",
        },
        {
            "type": "HAS_MEMBER",
            "from": "LegalEntity",
            "to": "Person",
            "source": "Organization_HAS_MEMBER_Party",
            "description": "A person who belongs to the entity, e.g. an officer or employee.",
        },
        {
            "type": "HAS_PARTY",
            "from": "Contract",
            "to": "LegalEntity",
            "source": [
                "Contract_HAS_CONTRACT_PARTY_ContractParty", "LegalPerson_PLAYS_ROLE_ContractParty",
                "Contract_HAS_PRINCIPAL_PARTY_ContractPrincipal", "Contract_HAS_COUNTERPARTY_Counterparty",
            ],
            "description": "A legal entity that is a party to the contract, in the role the relationship names.",
            "properties": {
                "role": {
                    "source": ["ContractPrincipal", "Counterparty", "ContractParty"],
                    "one_of": ["Principal", "Counterparty", "Party"],
                    "required": True,
                    "description": "The FIBO role of the party: the principal party, the counterparty, or just a party.",
                },
                "roleName": {"description": "The role as the contract names it, e.g. Supplier or Customer."},
            },
        },
        {
            "type": "HAS_PARTY",
            "from": "Contract",
            "to": "Person",
            "source": ["Contract_HAS_CONTRACT_PARTY_ContractParty", "Party_PLAYS_ROLE_PartyRole"],
            "description": "A person who is a party to the contract, in the role the relationship names.",
            "properties": {
                "role": {
                    "source": ["ContractPrincipal", "Counterparty", "ContractParty"],
                    "one_of": ["Principal", "Counterparty", "Party"],
                    "required": True,
                    "description": "The FIBO role of the party: the principal party, the counterparty, or just a party.",
                },
                "roleName": {"description": "The role as the contract names it, e.g. Borrower."},
            },
        },
        {
            "type": "GOVERNED_BY",
            "from": "Contract",
            "to": "Jurisdiction",
            "source": "Contract_HAS_GOVERNING_JURISDICTION_Jurisdiction",
            "description": "The jurisdiction whose law governs the contract.",
        },
        {
            "type": "HAS_TERM",
            "from": "Contract",
            "to": "ContractTerm",
            "source": ["Contract_HAS_CONTRACTUAL_ELEMENT_ContractualElement", "Contract_MANDATES_ContractualCommitment"],
            "description": "A term of the contract.",
        },
        {
            "type": "CONDITION_FOR",
            "from": "ContractTerm",
            "to": "ContractTerm",
            "source": "ConditionPrecedent_IS_PREDICATED_ON_ContractualCommitment",
            "description": "The condition must be met before the commitment applies.",
        },
        {
            "type": "CONFERS",
            "from": "Contract",
            "to": "LegalConstruct",
            "source": ["Contract_CONFERS_ContractualRight", "Contract_CONFERS_ContractualObligation", "Contract_CONFERS_LegalConstruct"],
            "description": "A right or obligation the contract gives rise to.",
        },
        {
            "type": "CONFERS",
            "from": "Law",
            "to": "LegalConstruct",
            "source": ["Law_CONFERS_LegalConstruct", "StatuteLaw_CONFERS_LegalRight", "StatuteLaw_MANDATES_LegalObligation"],
            "description": "A right, obligation or capacity the law gives rise to.",
        },
        {
            "type": "HELD_BY",
            "from": "LegalConstruct",
            "to": "LegalEntity",
            "source": ["LegalConstruct_IS_CONFERRED_ON_Party", "Party_HAS_CAPACITY_LegalCapacity"],
            "description": "The legal entity that holds the right, owes the obligation or has the capacity.",
        },
        {
            "type": "HELD_BY",
            "from": "LegalConstruct",
            "to": "Person",
            "source": ["LegalConstruct_IS_CONFERRED_ON_Party", "Party_HAS_CAPACITY_LegalCapacity"],
            "description": "The person who holds the right, owes the obligation or has the capacity.",
        },
        {
            "type": "IMPLIES",
            "from": "LegalConstruct",
            "to": "LegalConstruct",
            "source": ["ContractualRight_IMPLIES_ContractualObligation", "LegalRight_IMPLIES_LegalObligation"],
            "description": "A right implies the obligation of another party that answers it.",
        },
        {
            "type": "HAS_IN_FORCE",
            "from": "Jurisdiction",
            "to": "Law",
            "source": ["Jurisdiction_HAS_IN_FORCE_StatuteLaw", "Thing_HAS_IN_FORCE_Law"],
            "description": "A law in force in the jurisdiction.",
        },
    ],
}


def main():
    run(Path(__file__).parent, ENTRY, AREAS, META, SIMPLIFIED)


if __name__ == "__main__":
    main()
