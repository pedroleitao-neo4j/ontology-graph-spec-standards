#!/usr/bin/env python3
"""Generates the CFIHOS 2.0 ontology from the official CFIHOS V2.0 Data Dictionary (C-DM-002).

Usage: python3 generate.py [path/to/C-DM-002-Data-Dictionary-V2.0-FINAL.xlsx]

Without a path, the data dictionary is downloaded from the JIP36 CFIHOS site. Writes model.json and model.yaml next to
this script. Uses only the Python standard library.
"""

import json
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

DATA_DICTIONARY_URL = (
    "https://www.jip36-cfihos.org/wp-content/uploads/2024/10/C-DM-002-Data-Dictionary-V2.0-FINAL.xlsx"
)
SCHEMA = "https://neo4j.com/docs/ontology-graph-spec/1.1.0/schema.json"
PCA = "https://www.posccaesar.org/cfihos/v2.0/"
MAX_DESCRIPTION = 1024

# Supertype/subtype pairs. The dictionary records these as unnamed identifying relationships; in the graph a subtype
# node also carries its supertype's label.
SUBTYPES = {
    "LEAF NODE COMMISSIONING UNIT": "COMMISSIONING UNIT",
    "VENDOR DOCUMENT": "DOCUMENT MASTER",
    "EQUIPMENT MODEL PART": "MODEL PART",
    "SPARE PART": "MODEL PART",
    "KIT": "MODEL PART",
    "SPECIAL TOOL": "MODEL PART",
    "CONSUMABLE": "MODEL PART",
    "QUALITATIVE PROPERTY": "PROPERTY",
    "QUANTITATIVE PROPERTY": "PROPERTY",
    "PURCHASE ORDER ITEM FOR TAG": "PURCHASE ORDER ITEM",
    "PURCHASE ORDER ITEM FOR MODEL PART": "PURCHASE ORDER ITEM",
    "PURCHASE ORDER ITEM FOR BULK": "PURCHASE ORDER ITEM",
    "TAG CLASS": "TAG OR EQUIPMENT CLASS",
    "EQUIPMENT CLASS": "TAG OR EQUIPMENT CLASS",
    "NON ABSTRACT TAG OR EQUIPMENT CLASS": "TAG OR EQUIPMENT CLASS",
    "TAG CLASS PROPERTY": "TAG OR EQUIPMENT CLASS PROPERTY",
    "EQUIPMENT CLASS PROPERTY": "TAG OR EQUIPMENT CLASS PROPERTY",
}

# Relationship verbs for the unnamed relationships that aren't subtypes, keyed by (parent, child).
UNNAMED_VERBS = {
    ("MODEL PART", "MODEL PART"): "is the original model part of",
    ("COMPONENT ROLE", "TAG OR EQUIPMENT CLASS COMPONENT"): "is the role of",
    ("PROPERTY GROUP ALLOWED FOR PURPOSE", "PROPERTY TO GROUP ASSIGNMENT"): "groups",
    ("TAG", "SPARE PART INTERCHANGEABILITY RECORD EQUIPMENT"): "is fulfilled by",
}

# Relationship types for verbs that don't read well as a type once upper-cased, keyed by verb.
TYPE_OVERRIDES = {
    "is complemented by zero, one or more": "IS_COMPLEMENTED_BY",
    "can be implement through": "CAN_BE_IMPLEMENTED_THROUGH",
    "is document in": "IS_DOCUMENTED_IN",
    "is composing (or a part) of": "IS_PART_OF",
    "is made of / has": "IS_MADE_OF",
    "parent class is specialised in child class": "IS_SPECIALISED_IN",
    "is, for this purchase order, the status required at hand over": "IS_THE_STATUS_REQUIRED_AT_HANDOVER_FOR",
    "is the dimension in which are measured, when quantitative,": "IS_THE_DIMENSION_OF",
}

TYPES = {"Integer": "INTEGER", "Boolean (Yes/No)": "BOOLEAN", "Date": "DATE", "NUM": "FLOAT"}

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def read_sheets(path):
    """Reads every sheet of an xlsx workbook as a list of rows of strings."""
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    workbook = ET.fromstring(z.read("xl/workbook.xml"))
    targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    sheets = {}
    for sheet in workbook.find("m:sheets", NS):
        target = targets[sheet.get(f"{{{NS['r']}}}id")].lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        rows = []
        for row in ET.fromstring(z.read(target)).iter(f"{{{NS['m']}}}row"):
            cells = {}
            for c in row.findall("m:c", NS):
                if c.get("t") == "inlineStr":
                    value = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
                else:
                    v = c.find("m:v", NS)
                    value = None if v is None else v.text
                    if value is not None and c.get("t") == "s":
                        value = shared[int(value)]
                if value is not None:
                    column = 0
                    for ch in re.match(r"[A-Z]+", c.get("r")).group():
                        column = column * 26 + ord(ch) - 64
                    cells[column - 1] = value.replace("_x000D_", "").strip()
            if cells:
                rows.append([cells.get(i, "") for i in range(max(cells) + 1)] + [""] * 14)
        sheets[sheet.get("name")] = rows[1:]
    return sheets


def words(text):
    return re.findall(r"[A-Za-z0-9]+", text)


def label(entity):
    return "".join(w.capitalize() for w in words(entity))


def camel(name):
    ws = [w.lower() for w in words(name)]
    return ws[0] + "".join(w.capitalize() for w in ws[1:])


def rel_type(verb):
    return TYPE_OVERRIDES.get(verb) or "_".join(w.upper() for w in words(verb))


def tidy(text):
    """Collapses whitespace and normalises the doubled quotes the dictionary uses."""
    return re.sub(r"\s+", " ", text.replace("''", "'")).strip()


def sentence(text):
    text = tidy(text)
    return text if not text or text[-1] in ".:!?" else text + "."


def describe(*parts):
    """Joins the parts that fit within the description limit, keeping the first one even when it must be cut."""
    out = ""
    for i, part in enumerate(p for p in parts if p):
        candidate = f"{out} {part}".strip()
        if len(candidate) <= MAX_DESCRIPTION:
            out = candidate
        elif i == 0:
            out = part[: MAX_DESCRIPTION - 1].rsplit(" ", 1)[0] + "…"
    return out


def example(text):
    text = tidy(re.sub(r"^Example\s*:\s*", "", text))
    return f"e.g. `{text}`." if text and "`" not in text else ""


def build(sheets):
    dictionary = sheets["Data Dictionary"]
    entities, attributes = {}, {}
    for row in dictionary:
        if row[1].startswith("Entity"):
            entities[row[2]] = row
            attributes[row[2]] = []
        elif row[1].startswith("Attribute"):
            attributes[row[2]].append(row)

    nodes = {}
    for name, row in entities.items():
        node_label = label(name)
        properties, keys, constraints = {}, [], {}
        for attr in attributes[name]:
            pid = camel(attr[3])
            fmt = attr[8]
            length = re.match(r"Text, max (\d+) characters", fmt)
            prop = {
                "type": "STRING" if length else TYPES.get(fmt, "FLOAT" if fmt.startswith("Decimal") else "STRING"),
                "name": pid,
            }
            prop["description"] = describe(
                sentence(attr[4]),
                f"Must be present in {attr[9]}." if attr[9] else "",
                f"At most {length.group(1)} characters." if length else "",
                example(attr[6]),
                sentence(attr[5]),
            )
            if attr[10]:
                prop["reference"] = PCA + attr[10]
            if length:
                prop["pattern"] = f"^[\\s\\S]{{0,{length.group(1)}}}$"
            prop["extensions"] = {"custom": {"cfihosCode": attr[10], "format": fmt, "requirement": attr[7]}}
            properties[pid] = prop
            if attr[7] == "Identifier":
                keys.append(pid)
            elif attr[7] == "Mandatory":
                constraints[f"exists_{node_label}_{pid}"] = {
                    "type": "EXISTS",
                    "properties": [pid],
                    "name": f"{pid}_{node_label}_exists",
                }
        if keys:
            constraints = {
                f"key_{node_label}": {
                    "type": "KEY",
                    "properties": keys,
                    "name": f"{'_'.join(keys)}_{node_label}_key",
                },
                **constraints,
            }
        labels = {"identifier": node_label}
        if name in SUBTYPES:
            labels["implied"] = [label(SUBTYPES[name])]
        nodes[node_label] = {
            "labels": labels,
            "description": describe(sentence(row[4]), sentence(row[5])),
            "reference": PCA + row[10],
            "properties": properties,
            "constraints": constraints,
            "extensions": {"custom": {"cfihosCode": row[10], "section": row[0], "dataSource": row[11]}},
        }

    # The parent-to-child verb of an unnamed relationship is otherwise recorded on the child's foreign key attributes.
    attribute_verbs = {}
    for name, attrs in attributes.items():
        for attr in attrs:
            if attr[9] and attr[13] and attr[13] != "is subtype of":
                attribute_verbs.setdefault((attr[9], name), attr[13])

    relationships = {}
    for row in sheets["Relationships"]:
        section, p2c, parent, verb, child, kind, _, optionality, c2p = row[:9]
        if not verb:
            if SUBTYPES.get(child) == parent or (parent == child and parent in SUBTYPES):
                continue  # A subtype, or a subtype's copy of its supertype's self relationship.
            verb = UNNAMED_VERBS.get((parent, child)) or attribute_verbs[(parent, child)]
            p2c = f"One {parent} {verb} zero, one or more {child}(S)"
        rtype = rel_type(verb)
        rid = f"{label(parent)}_{rtype}_{label(child)}"
        mandatory = optionality == "Mandatory"
        relationships[rid] = {
            "type": rtype,
            "from": {"node": label(parent)},
            "to": {"node": label(child), **({"count": 1} if mandatory else {"max_count": 1})},
            "description": describe(
                sentence(p2c),
                f"Each {child} has {'exactly one' if mandatory else 'at most one'} {parent}.",
                f"Identifying: the {parent} identifier is part of the {child} key." if kind == "Identifying" else "",
            ),
            "extensions": {"custom": {"verb": verb, "section": section, "identifying": kind == "Identifying"}},
        }

    return {
        "schema": SCHEMA,
        "version": "2.0",
        "id": "cfihos-2.0",
        "name": "CFIHOS 2.0",
        "description": (
            "The Capital Facilities Information Handover Specification (CFIHOS) V2.0 data model, published by IOGP "
            "JIP36 (https://www.jip36-cfihos.org/cfihos-standards/). CFIHOS standardises the engineering data and "
            "documents that contractors and suppliers hand over to the owner/operator of a process or energy "
            "facility: the plant breakdown structure and its tags, the equipment and model parts that fulfil them, "
            "purchase orders and spares, the reference data library (tag and equipment classes, properties, units of "
            "measure, disciplines and document types) that classifies them, and the documents that describe them. "
            "Generated from the CFIHOS V2.0 Data Dictionary (C-DM-002): each entity is a node, each attribute a "
            "property, each identifier a key, and each relationship a relationship from parent to child entity."
        ),
        "nodes": nodes,
        "relationships": relationships,
    }


def yaml(value, indent=0):
    """Emits YAML in block style, with every string JSON-quoted so it is read back unchanged."""
    pad = "  " * indent
    lines = []
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}{json.dumps(k)}:")
                lines.append(yaml(v, indent + 1))
            else:
                lines.append(f"{pad}{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}")
    else:
        for v in value:
            if isinstance(v, (dict, list)) and v:
                lines.append(f"{pad}-")
                lines.append(yaml(v, indent + 1))
            else:
                lines.append(f"{pad}- {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(lines)


# The simplified ontology, which ../../simplify.py builds into simplified/: tags in a plant, the equipment that
# fulfils them and its model, the reference data classes and properties, the purchase order and the documents of the
# handover. Foreign key columns become relationships, the association entities of the data dictionary become
# relationships with properties, and the subtypes of model parts and plant breakdowns become a kind.
SIMPLIFIED = {
    "name": "CFIHOS 2.0, simplified",
    "description": (
        "A simplified view of CFIHOS 2.0, the Capital Facilities Information Handover Specification, as a property "
        "graph. A Plant is broken down into units; its Tags, the functional positions of a design such as a pump "
        "P-2001A, sit in those units, are classed by the CFIHOS reference data and are fulfilled by physical "
        "Equipment of a manufacturer's ModelPart. Purchase orders buy the model parts, and revisions of documents "
        "refer to the tags, model parts and orders they describe. The data dictionary's association entities, e.g. "
        "TAG PROPERTY or PURCHASE ORDER ITEM, are relationships with properties, and its foreign key columns are "
        "relationships. Derived from the full CFIHOS 2.0 ontology in the folder above, which every node, property "
        "and relationship cites."
    ),
    "nodes": {
        "Plant": {
            "source": ["Plant", "Site"],
            "area": "Plant and tags",
            "properties": {
                "plantCode": {"source": "Plant.plantCode", "key": True},
                "name": {"source": "Plant.plantName", "required": True},
                "site": {"source": ["Site.siteName", "Plant.siteCode"], "description": "The name of the site the plant is on."},
            },
        },
        "PlantUnit": {
            "source": ["ProcessUnit", "Area", "CommissioningUnit", "MaintenanceUnit", "ConstructionAssembly"],
            "description": (
                "A part of a plant's breakdown: a process unit dividing it by function, an area dividing it by "
                "geography, or a unit for its commissioning, maintenance or construction."
            ),
            "area": "Plant and tags",
            "properties": {
                "plantCode": {"source": "ProcessUnit.plantCode", "key": True},
                "kind": {
                    "source": ["ProcessUnit", "Area", "CommissioningUnit", "MaintenanceUnit", "ConstructionAssembly"],
                    "key": True,
                    "one_of": ["ProcessUnit", "Area", "CommissioningUnit", "MaintenanceUnit", "ConstructionAssembly"],
                    "description": "Which breakdown of the plant the unit belongs to.",
                },
                "code": {
                    "source": ["ProcessUnit.processUnitCode", "Area.areaCode"],
                    "key": True,
                    "description": "The code of the unit within its plant, e.g. 20 or A20.",
                },
                "name": {"source": ["ProcessUnit.processUnitName", "Area.areaName"], "description": "The name of the unit."},
            },
        },
        "Tag": {
            "source": ["Tag"],
            "area": "Plant and tags",
            "properties": {
                "plantCode": {"source": "Tag.plantCode", "key": True},
                "tagName": {"source": "Tag.tagName", "key": True},
                "description": {"source": "Tag.tagDescription", "required": True},
                "status": {"source": "Tag.tagStatus", "description": "The engineering status of the tag, e.g. AFC or ASB, as built."},
                "productionCritical": {"source": "Tag.productionCriticalItemIndicator"},
                "safetyCritical": {"source": "Tag.safetyCriticalItemIndicator"},
            },
        },
        "Equipment": {
            "source": ["Equipment"],
            "area": "Equipment and purchasing",
            "properties": {
                "equipmentCode": {"source": "Equipment.equipmentCode", "key": True},
                "serialNumber": {"source": "Equipment.equipmentManufacturerSerialNumber"},
                "installationDate": {"source": "Equipment.equipmentActualInstallationDate"},
                "warrantyEndDate": {"source": "Equipment.equipmentWarrantyEndDate"},
                "price": {"source": "Equipment.equipmentPrice"},
                "currency": {
                    "source": ["Equipment.isoCurrencyCode", "IsoCurrency"],
                    "description": "The ISO 4217 code of the currency of the price, e.g. EUR.",
                },
            },
        },
        "ModelPart": {
            "source": ["ModelPart", "EquipmentModelPart", "SparePart", "Kit", "SpecialTool", "Consumable"],
            "area": "Equipment and purchasing",
            "properties": {
                "manufacturerName": {"source": "ModelPart.manufacturerCompanyName", "key": True},
                "name": {"source": "ModelPart.modelPartName", "key": True},
                "description": {"source": "ModelPart.modelPartDescription"},
                "kind": {
                    "source": ["ModelPart.modelPartType", "ModelPartType"],
                    "one_of": ["EQUIPMENT", "SPARE PART", "KIT", "SPECIAL TOOL", "CONSUMABLE"],
                    "required": True,
                    "description": "The type of model part: a complete equipment item, a spare part, a kit, a special tool or a consumable.",
                },
            },
        },
        "Company": {
            "source": ["Company", "IsoCountry"],
            "area": "Equipment and purchasing",
            "properties": {
                "name": {"source": "Company.companyName", "key": True},
                "country": {"source": "Company.isoCountryCode", "description": "The ISO 3166 code of the company's country, e.g. NO."},
                "isManufacturer": {"source": "Company.manufacturerIndicator"},
                "isSupplier": {"source": "Company.supplierIndicator"},
                "email": {"source": "Company.companyEmailAddress"},
            },
        },
        "PurchaseOrder": {
            "source": ["PurchaseOrder", "Project"],
            "area": "Equipment and purchasing",
            "properties": {
                "issuerName": {"source": "PurchaseOrder.purchaseOrderIssuerCompanyName", "key": True},
                "number": {"source": "PurchaseOrder.purchaseOrderNumber", "key": True},
                "date": {"source": "PurchaseOrder.purchaseOrderDate"},
                "description": {"source": "PurchaseOrder.purchaseOrderDescription"},
                "project": {"source": ["PurchaseOrder.projectCode", "Project"], "description": "The code of the project the order is placed for."},
            },
        },
        "Class": {
            "source": ["TagOrEquipmentClass", "TagClass", "EquipmentClass"],
            "description": (
                "A class of the CFIHOS reference data library, e.g. centrifugal pump: a tag class for the function a "
                "tag delivers, an equipment class for the physical make-up of equipment and model parts, or both."
            ),
            "area": "Reference data",
            "properties": {
                "name": {"source": "TagOrEquipmentClass.tagOrEquipmentClassName", "key": True},
                "definition": {"source": "TagOrEquipmentClass.tagOrEquipmentClassDefinition"},
                "isTagClass": {"source": ["TagOrEquipmentClass.tagClassIndicator", "TagClass"]},
                "isEquipmentClass": {"source": ["TagOrEquipmentClass.equipmentClassIndicator", "EquipmentClass"]},
                "cfihosCode": {"source": "TagOrEquipmentClass.cfihosUniqueCode"},
            },
        },
        "Property": {
            "source": ["Property", "QuantitativeProperty", "QualitativeProperty", "UnitOfMeasureDimension"],
            "area": "Reference data",
            "properties": {
                "name": {"source": "Property.propertyName", "key": True},
                "definition": {"source": "Property.propertyDefinition"},
                "dataType": {"source": "Property.propertyDataType"},
                "dimension": {
                    "source": ["Property.unitOfMeasureDimensionCode", "UnitOfMeasureDimension"],
                    "description": "The dimension the property is measured in, for a quantitative property, e.g. L3T-1.",
                },
                "cfihosCode": {"source": "Property.cfihosUniqueCode"},
            },
        },
        "Document": {
            "source": ["DocumentMaster", "VendorDocument", "DisciplineDocumentType", "DocumentType", "Discipline"],
            "description": "A document handed over with the facility, e.g. a vendor data sheet, across its revisions.",
            "area": "Documents",
            "properties": {
                "documentNumber": {"source": "DocumentMaster.documentNumber", "key": True},
                "title": {"source": "DocumentMaster.documentTitle"},
                "documentType": {
                    "source": ["DocumentType.documentTypeName", "DocumentMaster.disciplineDocumentTypeShortCode"],
                    "description": "The type of document, e.g. Data sheet.",
                },
                "discipline": {"source": "Discipline.disciplineName", "description": "The engineering discipline of the document, e.g. Mechanical."},
            },
        },
        "DocumentRevision": {
            "source": ["DocumentRevision", "DocumentStatus", "Transmittal", "AdditionalFile"],
            "area": "Documents",
            "properties": {
                "documentNumber": {"source": "DocumentRevision.documentNumber", "key": True},
                "revisionCode": {"source": "DocumentRevision.documentRevisionCode", "key": True},
                "date": {"source": "DocumentRevision.documentRevisionDate", "required": True},
                "status": {"source": "DocumentRevision.documentStatusCode", "description": "The status of the revision, e.g. ASB, as built."},
                "author": {"source": "DocumentRevision.documentRevisionAuthor"},
                "approver": {"source": "DocumentRevision.documentRevisionApprover"},
                "fileName": {"source": "DocumentRevision.documentRevisionFileName"},
                "transmittalNumber": {
                    "source": ["DocumentRevision.transmittalNumber", "Transmittal"],
                    "description": "The number of the transmittal that delivered the revision.",
                },
            },
        },
    },
    "relationships": [
        {
            "type": "PART_OF",
            "from": {"node": "PlantUnit", "count": 1},
            "to": "Plant",
            "source": [
                "Plant_IS_FUNCTIONALLY_DIVIDED_IN_ProcessUnit", "Plant_IS_GEOGRAPHICALLY_DIVIDED_IN_Area",
                "Plant_IS_COMMISSIONED_BY_CommissioningUnit", "Plant_IS_MAINTAINED_BY_MaintenanceUnit",
                "Plant_IS_CONSTRUCTED_BY_ConstructionAssembly",
            ],
            "description": "The plant the unit divides.",
        },
        {
            "type": "LOCATED_IN",
            "from": "Tag",
            "to": "PlantUnit",
            "source": [
                "ProcessUnit_IS_FUNCTIONALLY_DIVIDED_IN_Tag", "Area_LOCATES_Tag", "ConstructionAssembly_GROUPS_Tag",
                "LeafNodeCommissioningUnit_GROUPS_Tag", "MaintenanceSystem_GROUPS_Tag",
            ],
            "description": "A unit of the plant the tag belongs to: its process unit, its area, and the units that commission, maintain and construct it.",
        },
        {
            "type": "PART_OF",
            "from": {"node": "Tag", "max_count": 1},
            "to": "Tag",
            "source": "Tag_IS_FUNCTIONALLY_DIVIDED_IN_Tag",
            "description": "The parent tag, e.g. the pump of a pump's motor.",
        },
        {
            "type": "CONNECTED_TO",
            "from": "Tag",
            "to": "Tag",
            "source": ["TagPhysicalConnection", "Tag_IS_THE_ORIGIN_OF_TagPhysicalConnection", "Tag_IS_THE_END_OF_TagPhysicalConnection"],
            "description": "A physical connection from one tag to another, e.g. a motor driving a pump.",
        },
        {
            "type": "CLASSIFIED_AS",
            "from": {"node": "Tag", "count": 1},
            "to": "Class",
            "source": "TagClass_DEFINES_THE_FUNCTION_DELIVERED_BY_Tag",
            "description": "The tag class that defines the function the tag delivers.",
        },
        {
            "type": "DESIGNED_BY",
            "from": "Tag",
            "to": "Company",
            "source": "Company_DESIGNS_Tag",
            "description": "The company that designed the tag.",
        },
        {
            "type": "FULFILLED_BY",
            "from": "Tag",
            "to": {"node": "Equipment", "max_count": 1},
            "source": "Tag_IS_FULFILLED_BY_Equipment",
            "description": "The equipment installed to fulfil the tag's function.",
        },
        {
            "type": "CLASSIFIED_AS",
            "from": {"node": "Equipment", "count": 1},
            "to": "Class",
            "source": "EquipmentClass_DEFINES_THE_PHYSICAL_COMPOSITION_OF_Equipment",
            "description": "The equipment class of the equipment.",
        },
        {
            "type": "OF_MODEL",
            "from": {"node": "Equipment", "max_count": 1},
            "to": "ModelPart",
            "source": "ModelPart_IS_THE_MODEL_OF_Equipment",
            "description": "The manufacturer's model the equipment is an item of.",
        },
        {
            "type": "SOLD_BY",
            "from": {"node": "Equipment", "max_count": 1},
            "to": "Company",
            "source": "Company_SELLS_Equipment",
            "description": "The vendor that sold the equipment.",
        },
        {
            "type": "DELIVERED_UNDER",
            "from": {"node": "Equipment", "max_count": 1},
            "to": "PurchaseOrder",
            "source": ["PurchaseOrderItem_RESULTS_IN_THE_RECEIPT_OF_Equipment", "Equipment.purchaseOrderItemNumber"],
            "description": "The purchase order, and its item, under which the equipment was received.",
            "properties": {
                "itemNumber": {"source": "PurchaseOrderItem.purchaseOrderItemNumber", "description": "The number of the order item."},
            },
        },
        {
            "type": "CLASSIFIED_AS",
            "from": {"node": "ModelPart", "count": 1},
            "to": "Class",
            "source": "EquipmentClass_DEFINES_THE_PHYSICAL_COMPOSITION_OF_ModelPart",
            "description": "The equipment class of the model part.",
        },
        {
            "type": "MADE_BY",
            "from": {"node": "ModelPart", "count": 1},
            "to": "Company",
            "source": "Company_MAKES_ModelPart",
            "description": "The manufacturer of the model part.",
        },
        {
            "type": "SPECIALISES",
            "from": {"node": "Class", "max_count": 1},
            "to": "Class",
            "source": "TagOrEquipmentClass_IS_SPECIALISED_IN_TagOrEquipmentClass",
            "description": "The parent class in the reference data hierarchy.",
        },
        {
            "type": "HAS_PROPERTY",
            "from": "Class",
            "to": "Property",
            "source": ["TagOrEquipmentClassProperty", "Property_IS_PRESENT_IN_TagOrEquipmentClassProperty"],
            "description": "A property that tags, equipment or model parts of the class are described by.",
            "properties": {
                "siUnit": {
                    "source": "TagOrEquipmentClassProperty.siUnitOfMeasureName",
                    "description": "The SI unit the property is given in, e.g. cubic metre per hour.",
                },
            },
        },
        {
            "type": "HAS_VALUE",
            "from": "Tag",
            "to": "Property",
            "source": ["TagProperty", "Tag_HAS_TagProperty", "Property_IS_PRESENT_IN_TagProperty"],
            "description": "The value of a property for the tag, as designed.",
            "properties": {
                "value": {"source": "TagProperty.tagPropertyValue", "required": True},
                "unit": {"source": "TagProperty.unitOfMeasureName"},
            },
        },
        {
            "type": "HAS_VALUE",
            "from": "Equipment",
            "to": "Property",
            "source": ["EquipmentProperty", "Equipment_HAS_EquipmentProperty", "Property_IS_PRESENT_IN_EquipmentProperty"],
            "description": "The value of a property for the equipment item, as built.",
            "properties": {
                "value": {"source": "EquipmentProperty.equipmentPropertyValue", "required": True},
                "unit": {"source": "EquipmentProperty.unitOfMeasureName"},
            },
        },
        {
            "type": "HAS_VALUE",
            "from": "ModelPart",
            "to": "Property",
            "source": ["ModelPartProperty", "ModelPart_HAS_ModelPartProperty", "Property_IS_PRESENT_IN_ModelPartProperty"],
            "description": "The value of a property for the model, as the manufacturer gives it.",
            "properties": {
                "value": {"source": "ModelPartProperty.modelPartPropertyValue", "required": True},
                "unit": {"source": "ModelPartProperty.unitOfMeasureName"},
            },
        },
        {
            "type": "ISSUED_BY",
            "from": {"node": "PurchaseOrder", "count": 1},
            "to": "Company",
            "source": "Company_ISSUES_PurchaseOrder",
            "description": "The company that issued the order.",
        },
        {
            "type": "ISSUED_TO",
            "from": {"node": "PurchaseOrder", "count": 1},
            "to": "Company",
            "source": "Company_RECEIVES_PurchaseOrder",
            "description": "The company the order was placed with.",
        },
        {
            "type": "ORDERS",
            "from": "PurchaseOrder",
            "to": "ModelPart",
            "source": ["PurchaseOrderItem", "PurchaseOrder_INCLUDES_PurchaseOrderItem", "ModelPart_IS_SPECIFIED_IN_PurchaseOrderItem"],
            "description": "An item of the order, for a model part.",
            "properties": {
                "itemNumber": {"source": "PurchaseOrderItem.purchaseOrderItemNumber", "required": True},
                "description": {"source": "PurchaseOrderItem.purchaseOrderItemDescription"},
                "quantity": {"source": "PurchaseOrderItem.purchaseOrderItemQuantity"},
                "unit": {"source": "PurchaseOrderItem.unitOfMeasureName"},
                "deliveryDate": {"source": "PurchaseOrderItem.purchaseOrderItemLatestRevisedDeliveryDate"},
            },
        },
        {
            "type": "HAS_REVISION",
            "from": "Document",
            "to": {"node": "DocumentRevision", "count": 1},
            "source": "DocumentMaster_IS_SUBJECT_TO_DocumentRevision",
            "description": "A revision of the document.",
        },
        {
            "type": "ORIGINATED_BY",
            "from": {"node": "DocumentRevision", "count": 1},
            "to": "Company",
            "source": "Company_GENERATES_DocumentRevision",
            "description": "The company that produced the revision.",
        },
        {
            "type": "REFERS_TO",
            "from": {"node": "DocumentRevision", "count": 1},
            "to": "Plant",
            "source": "Plant_HAS_DocumentRevision",
            "description": "The plant the revision belongs to.",
        },
        {
            "type": "REFERS_TO",
            "from": "DocumentRevision",
            "to": "Tag",
            "source": ["DocumentRevisionTagReference", "Tag_IS_REFERENCED_BY_DocumentRevisionTagReference"],
            "description": "A tag the revision describes.",
        },
        {
            "type": "REFERS_TO",
            "from": "DocumentRevision",
            "to": "Equipment",
            "source": ["DocumentRevisionEquipmentReference", "Equipment_IS_REFERENCED_BY_DocumentRevisionEquipmentReference"],
            "description": "An equipment item the revision describes.",
        },
        {
            "type": "REFERS_TO",
            "from": "DocumentRevision",
            "to": "ModelPart",
            "source": ["DocumentRevisionModelPartReference", "ModelPart_IS_REFERENCED_BY_DocumentRevisionModelPartReference"],
            "description": "A model part the revision describes.",
        },
        {
            "type": "REFERS_TO",
            "from": "DocumentRevision",
            "to": "PurchaseOrder",
            "source": ["DocumentRevisionPurchaseOrderReference", "PurchaseOrder_IS_REFERENCED_BY_DocumentRevisionPurchaseOrderReference"],
            "description": "A purchase order the revision relates to.",
        },
    ],
}


def main():
    if len(sys.argv) > 1:
        source = sys.argv[1]
    else:
        source = Path(tempfile.mkdtemp()) / "C-DM-002.xlsx"
        # The site rejects Python's default user agent.
        request = urllib.request.Request(DATA_DICTIONARY_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request) as response:
            source.write_bytes(response.read())
    model = build(read_sheets(source))
    out = Path(__file__).parent
    (out / "model.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    (out / "model.yaml").write_text(yaml(model) + "\n")
    print(f"{len(model['nodes'])} nodes, {len(model['relationships'])} relationships")
    sys.path.insert(0, str(out.resolve().parents[1]))  # simplify.py, shared by every standard
    import simplify

    simplify.write(model, SIMPLIFIED, out)


if __name__ == "__main__":
    main()
