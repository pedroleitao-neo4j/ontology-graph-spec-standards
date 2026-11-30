#!/usr/bin/env python3
"""Generates the FIBO business entities and ownership ontology from the EDM Council FIBO repository.

Usage: python3 generate.py [path/to/fibo]

The thirteen entry modules are the Business Entities (BE) modules for legal entities and the
organizations they form, BE/LegalEntities/CorporateBodies, FormalBusinessOrganizations and
LEIEntities, BE/PrivateLimitedCompanies, BE/Partnerships, BE/SoleProprietorships, BE/Trusts and
BE/FunctionalEntities, and for who owns and controls them, BE/OwnershipAndControl/CorporateOwnership,
CorporateControl, ControlParties, OwnershipParties and Executives, at the pinned commit of the FIBO
repository. Their owl:imports, followed to the full closure, add the FIBO foundation modules they
build on and the OMG Commons Ontology Library modules those depend on. FIBO modules are downloaded
from raw.githubusercontent.com at the pinned commit (or read from a local checkout given as the
argument); Commons modules are downloaded from their IRIs by content negotiation. The engine shared
by the FIBO standards, ../../fibo.py, does the work. Writes model.json and model.yaml next to this
script. Uses only the Python standard library.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # fibo.py, shared by the FIBO standards
from fibo import FIBO, SCHEMA, run  # noqa: E402

ENTRY = [
    FIBO + tail
    for tail in (
        "BE/LegalEntities/CorporateBodies/",
        "BE/LegalEntities/FormalBusinessOrganizations/",
        "BE/LegalEntities/LEIEntities/",
        "BE/OwnershipAndControl/CorporateOwnership/",
        "BE/OwnershipAndControl/CorporateControl/",
        "BE/OwnershipAndControl/ControlParties/",
        "BE/OwnershipAndControl/OwnershipParties/",
        "BE/OwnershipAndControl/Executives/",
        "BE/Trusts/Trusts/",
        "BE/Partnerships/Partnerships/",
        "BE/SoleProprietorships/SoleProprietorships/",
        "BE/PrivateLimitedCompanies/PrivateLimitedCompanies/",
        "BE/FunctionalEntities/FunctionalEntities/",
    )
]

# The area a term's module places it in, for extensions.custom.area and the diagram. Every module
# that is none of these is a Commons module or another support module.
AREAS = (
    (
        "Legal entities and business organizations",
        (
            "BE/LegalEntities", "BE/PrivateLimitedCompanies", "BE/Partnerships", "BE/SoleProprietorships",
            "BE/Trusts", "BE/FunctionalEntities",
        ),
    ),
    ("Ownership and control", ("BE/OwnershipAndControl", "FND/OwnershipAndControl")),
    ("Parties, agreements and law", ("FND/Parties", "FND/AgentsAndPeople", "FND/Agreements", "FND/Law", "FND/Organizations")),
)


META = {
    "schema": SCHEMA,
    "version": "2026-10",
    "id": "fibo-business-entities-2026-10",
    "name": "FIBO business entities and ownership",
    "description": (
        "The business entities and ownership modules of the Financial Industry Business Ontology (FIBO), developed by "
        "the EDM Council and the Object Management Group (https://spec.edmcouncil.org/fibo) and licensed under MIT. "
        "This subset covers the legal entities the financial industry deals with and who owns and controls them: "
        "corporations, private limited companies, partnerships, sole proprietorships, trusts and functional entities, "
        "with their legal forms, registration identifiers and Legal Entity Identifiers (LEIs); and the ownership, "
        "shareholdings and equity, de jure and de facto control, parents, subsidiaries and affiliates, boards, "
        "officers and executives, and the beneficial owners behind them. It is generated from the thirteen entry "
        "modules of the FIBO repository's master branch and the modules their owl:imports close over, which adds "
        "the FIBO foundations and the OMG Commons Ontology Library they are built on: each class is a node, each "
        "object property a relationship from its domain to its range (one direction per inverse pair), each datatype "
        "property a property, each class restriction a count, and each superclass an implied label."
    ),
}


ENTITY_KINDS = [
    "PrivatelyHeldCompany", "PubliclyHeldCompany", "StockCorporation", "NotForProfitCorporation", "PrivateLimitedCompany",
    "LimitedLiabilityCompany", "GeneralPartnership", "LimitedPartnership", "LimitedLiabilityPartnership",
    "SoleProprietorship", "RevocableTrust", "IrrevocableTrust", "StatutoryBody", "SpecialPurposeVehicle", "JointVenture",
]
PERSON_ROLES = [
    "ChiefExecutiveOfficer", "ChiefFinancialOfficer", "CompanySecretary", "ExecutiveBoardMember",
    "NonExecutiveBoardMember", "Trustee", "Trustor", "TrustBeneficiary", "GeneralPartner", "LimitedPartner",
    "ManagingMember", "SoleProprietor",
]
CONTROL_ROLES = [
    "GlobalUltimateParent", "DomesticUltimateParent", "MajorityControllingParty", "SoleControllingParty",
    "JointControllingParty", "SignificantShareholder",
]
AGREEMENT_KINDS = ["TrustAgreement", "PartnershipAgreement", "BoardAgreement"]


def holding_properties(owner):
    """The values of a holding of shares or another interest in a legal entity, on the relationship to it."""
    return {
        "percentage": {
            "source": "EntityOwnership.hasOwnershipPercentage",
            "type": "FLOAT",
            "description": f"The percentage of the entity {owner} owns, e.g. 62.0.",
        },
        "units": {
            "source": "Shareholding.consistsOfNumberOfUnits",
            "description": "The number of shares or other units held.",
        },
        "acquired": {
            "source": "Asset.hasAcquisitionDate",
            "type": "DATE",
            "description": "When the holding was acquired.",
        },
    }


# The simplified ontology, which ../../simplify.py builds into simplified/: legal entities and people own and control
# legal entities, people hold roles in them, agreements govern them, and every entity is organised in a jurisdiction.
# Names, identifiers, legal forms, addresses and dates are values on the nodes, and shareholdings, ownership
# situations and roles are relationships with properties rather than nodes of their own.
SIMPLIFIED = {
    "name": "FIBO business entities and ownership, simplified",
    "description": (
        "A simplified view of the business entities and ownership modules of FIBO, the EDM Council's Financial "
        "Industry Business Ontology, as a property graph. Legal entities, from corporations and private limited "
        "companies to partnerships and trusts, are organised in Jurisdictions. Legal entities and People own them, "
        "with the percentage and number of shares on the OWNS relationship; people beneficially own them through "
        "others; legal entities control them, as a parent controls a subsidiary; people hold roles in them, as "
        "officers, directors, trustees or partners; and agreements such as trust and partnership agreements govern "
        "them. The kinds of entity, role and agreement are properties rather than labels; names, identifiers such as "
        "the LEI, legal forms, addresses and dates are values on the nodes rather than nodes of their own. Derived "
        "from the full FIBO business entities ontology in the folder above, which every node, property and "
        "relationship cites."
    ),
    "nodes": {
        "LegalEntity": {
            "source": ["LegalEntity", "LegalPerson", *ENTITY_KINDS, "OrganizationName", "LegalEntityIdentifier",
                       "RegistrationIdentifier", "EntityLegalForm", "ConventionalStreetAddress"],
            "description": (
                "An organisation the law recognises as a person, able to own property, enter contracts and be held "
                "liable, e.g. a corporation, a private limited company, a partnership or a trust; with its name, "
                "identifiers, legal form and address."
            ),
            "area": "Legal entities",
            "properties": {
                "uri": {"source": "LegalEntity.uri", "key": True, "description": "The IRI of the legal entity."},
                "name": {
                    "source": ["Organization_HAS_NAME_OrganizationName", "Designation.hasTextValue"],
                    "type": "STRING",
                    "required": True,
                    "description": "The legal name of the entity.",
                },
                "kind": {
                    "source": ENTITY_KINDS,
                    "one_of": ENTITY_KINDS,
                    "description": "The kind of legal entity, the FIBO class it is, e.g. PrivateLimitedCompany.",
                },
                "legalForm": {
                    "source": ["EntityLegalForm_CLASSIFIES_LegalPerson", "EntityLegalForm.hasTextualName"],
                    "type": "STRING",
                    "description": "The entity legal form under the law of its jurisdiction, as ISO 20275 lists it, "
                    "e.g. private limited company.",
                },
                "lei": {
                    "source": ["LegalEntityIdentifier_IDENTIFIES_LegalPerson", "Designation.hasTextValue"],
                    "type": "STRING",
                    "pattern": r"^[A-Z0-9]{18}[0-9]{2}$",
                    "description": "The entity's Legal Entity Identifier, the 20-character ISO 17442 code.",
                },
                "registrationNumber": {
                    "source": ["RegistrationIdentifier_IDENTIFIES_FormalOrganization", "Designation.hasTextValue"],
                    "type": "STRING",
                    "description": "The identifier the entity is registered under in its jurisdiction, e.g. a "
                    "company number.",
                },
                "incorporationDate": {
                    "source": ["StockCorporation_HAS_DATE_OF_INCORPORATION_ExplicitDate", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "description": "When the entity was incorporated.",
                },
                "addressLine": {
                    "source": ["LegalEntity_HAS_LEGAL_ADDRESS_ConventionalStreetAddress",
                               "ConventionalStreetAddress.hasAddressLine1"],
                    "description": "The first line of the entity's legal address.",
                },
                "city": {"source": "PhysicalAddress.hasCityName", "description": "The city of the legal address."},
                "postalCode": {
                    "source": "PhysicalAddress.hasPostalCode",
                    "description": "The postal code of the legal address.",
                },
            },
        },
        "Person": {
            "source": ["Person", "LegallyCompetentNaturalPerson", "PersonName", "DateOfBirth"],
            "description": "A natural person: someone who can own or control an entity, or hold a role in it.",
            "area": "People",
            "properties": {
                "uri": {"source": "Person.uri", "key": True, "description": "The IRI of the person."},
                "name": {
                    "source": ["Person_HAS_NAME_PersonName", "PersonName.hasFullLegalName"],
                    "type": "STRING",
                    "required": True,
                    "description": "The full legal name of the person.",
                },
                "dateOfBirth": {
                    "source": ["Person_HAS_DATE_OF_BIRTH_DateOfBirth", "ExplicitDate.hasDateValue"],
                    "type": "DATE",
                    "description": "When the person was born.",
                },
            },
        },
        "Jurisdiction": {
            "source": ["Jurisdiction", "GeographicRegion"],
            "area": "Jurisdictions and agreements",
            "properties": {
                "uri": {"source": "Jurisdiction.uri", "key": True, "description": "The IRI of the jurisdiction."},
                "name": {"description": "What the jurisdiction is called, e.g. Delaware."},
                "region": {
                    "source": ["Jurisdiction_HAS_REACH_GeographicRegion", "GeographicRegion.hasTextualName"],
                    "type": "STRING",
                    "description": "The geographic region the jurisdiction reaches, e.g. a state or a country.",
                },
            },
        },
        "Agreement": {
            "source": ["OrganizationCoveringAgreement", *AGREEMENT_KINDS, "ContractualElement"],
            "description": (
                "An agreement that governs a legal entity: the trust agreement of a trust, the partnership agreement "
                "of a partnership, or the agreement setting out a corporation's board."
            ),
            "area": "Jurisdictions and agreements",
            "properties": {
                "uri": {"source": "OrganizationCoveringAgreement.uri", "key": True, "description": "The IRI of the agreement."},
                "name": {"description": "What the agreement is called."},
                "kind": {
                    "source": AGREEMENT_KINDS,
                    "one_of": AGREEMENT_KINDS,
                    "required": True,
                    "description": "The kind of agreement, the FIBO class it is.",
                },
                "text": {
                    "source": "ContractualElement.hasLegalDescription",
                    "type": "STRING",
                    "description": "The wording of its main provision.",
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
            "type": "OWNS",
            "from": "LegalEntity",
            "to": "LegalEntity",
            "source": ["EntityOwnership", "EntityOwnership_HAS_OWNING_ENTITY_LegalPerson", "Owner_OWNS_ASSET_Asset",
                       "Shareholding"],
            "description": "A holding of shares or another ownership interest in another entity, e.g. a parent's "
            "holding in its subsidiary.",
            "properties": holding_properties("the owner"),
        },
        {
            "type": "OWNS",
            "from": "Person",
            "to": "LegalEntity",
            "source": ["EntityOwnership", "EntityOwnership_HAS_OWNING_ENTITY_LegalPerson", "Owner_OWNS_ASSET_Asset",
                       "Shareholding"],
            "description": "A holding of shares or another ownership interest in an entity, held directly.",
            "properties": holding_properties("the person"),
        },
        {
            "type": "BENEFICIALLY_OWNS",
            "from": "Person",
            "to": "LegalEntity",
            "source": ["BeneficialOwnership", "BeneficialOwner_IS_OWNING_PARTY_BeneficialOwnership",
                       "Asset_HAS_BENEFICIAL_OWNER_BeneficialOwner"],
            "description": "The person enjoys the benefits of a holding in the entity that someone else holds, e.g. "
            "shares held by a trust the person settled.",
            "properties": {
                "percentage": {
                    "source": "EntityOwnership.hasOwnershipPercentage",
                    "type": "FLOAT",
                    "description": "The percentage of the entity the beneficially owned holding amounts to.",
                },
            },
        },
        {
            "type": "CONTROLS",
            "from": "LegalEntity",
            "to": "LegalEntity",
            "source": ["Control_HAS_PARTY_IN_CONTROL_ControllingParty", "Control_INVOLVES_CONTROLLED_THING_ControlledThing",
                       "EntityControllingParty_IS_CONTROLLING_PARTY_OF_LegalEntity", *CONTROL_ROLES],
            "description": "The entity controls the other, e.g. as its parent or its controlling shareholder.",
            "properties": {
                "role": {
                    "source": CONTROL_ROLES,
                    "one_of": CONTROL_ROLES,
                    "required": True,
                    "description": "The FIBO role of the controlling entity, e.g. GlobalUltimateParent.",
                },
                "basis": {
                    "source": ["DeJureControl", "DeFactoControl"],
                    "one_of": ["DeJure", "DeFacto"],
                    "description": "Whether the control is de jure, by right, e.g. a majority of the votes, or de "
                    "facto, by influence or investment.",
                },
                "since": {
                    "source": "ControlledThing.isInitiallyControlledOn",
                    "type": "DATE",
                    "description": "When the control began.",
                },
            },
        },
        {
            "type": "HOLDS_ROLE",
            "from": "Person",
            "to": "LegalEntity",
            "source": ["Party_PLAYS_ROLE_PartyRole", "Employer_HAS_EMPLOYEE_Employee", "Trust_HAS_PARTY_ROLE_Trustee",
                       "Trust_HAS_PARTY_ROLE_Trustor", "Trust_HAS_PARTY_ROLE_TrustBeneficiary", *PERSON_ROLES],
            "description": "A role the person holds in the entity: an officer, a director, a trustee, settlor or "
            "beneficiary of a trust, or a partner.",
            "properties": {
                "role": {
                    "source": PERSON_ROLES,
                    "one_of": PERSON_ROLES,
                    "required": True,
                    "description": "The FIBO role the person holds, e.g. ChiefExecutiveOfficer or Trustee.",
                },
            },
        },
        {
            "type": "GOVERNS",
            "from": "Agreement",
            "to": "LegalEntity",
            "source": ["OrganizationCoveringAgreement_GOVERNS_LegalEntity", "TrustAgreement_GOVERNS_Trust",
                       "PartnershipAgreement_GOVERNS_Partnership", "BoardAgreement_GOVERNS_StockCorporation"],
            "description": "The agreement governs the entity, e.g. a trust agreement its trust.",
        },
        {
            "type": "HAS_PARTY",
            "from": "Agreement",
            "to": "Person",
            "source": ["Contract_HAS_CONTRACT_PARTY_ContractParty", "Agreement_HAS_PARTY_ROLE_PartyRole"],
            "description": "A person who is a party to the agreement, e.g. the settlor or trustee of a trust.",
        },
        {
            "type": "HAS_PARTY",
            "from": "Agreement",
            "to": "LegalEntity",
            "source": ["Contract_HAS_CONTRACT_PARTY_ContractParty", "Agreement_HAS_PARTY_ROLE_PartyRole"],
            "description": "A legal entity that is a party to the agreement, e.g. the corporation a board agreement "
            "covers.",
        },
    ],
}


def main():
    run(Path(__file__).parent, ENTRY, AREAS, META, SIMPLIFIED)


if __name__ == "__main__":
    main()
