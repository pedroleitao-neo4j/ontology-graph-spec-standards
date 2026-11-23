#!/usr/bin/env python3
"""Generates the IEC CIM (CGMES 3.0) ontology from the official CGMES 3.0 RDFS profile files published by ENTSO-E.

Usage: python3 generate.py [path/to/application-profiles-library | path/to/RDFS folder | path/to/archive.zip]

Without a path, the RDFS files are downloaded from the ENTSO-E application profiles library on GitHub, tag cgmes3.0.
Writes model.json and model.yaml next to this script. Uses only the Python standard library.
"""

import json
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

COMMIT = "8eff738bda72dc3a97fc24bf021dc78773814111"  # tag cgmes3.0 of entsoe/application-profiles-library
RAW = f"https://raw.githubusercontent.com/entsoe/application-profiles-library/{COMMIT}/CGMES/RDFS"
BLOB = f"https://github.com/entsoe/application-profiles-library/blob/{COMMIT}/CGMES/RDFS"
VERSION = "3.0.0"  # of CGMES; the vocabularies are versioned 3.0.0, except the first dynamics profile, 1.0.0
SCHEMA = "https://neo4j.com/docs/ontology-graph-spec/1.1.0/schema.json"
MAX_DESCRIPTION = 1024

# The profiles of IEC 61970-600-2, by the keyword each vocabulary declares, in the order that decides which profile a
# class or property is shown under when several declare it. The file header profile (FH) describes the header of an
# exchange file rather than the power system, so it isn't read.
PROFILES = {
    "EQ": "Equipment",
    "EQBD": "EquipmentBoundary",
    "OP": "Operation",
    "SC": "ShortCircuit",
    "TP": "Topology",
    "SSH": "SteadyStateHypothesis",
    "SV": "StateVariables",
    "DY": "Dynamics",
    "DL": "DiagramLayout",
    "GL": "GeographicalLocation",
}
FILE = "61970-600-2_{}-AP-Voc-RDFS2020.rdf"

BASE = "http://iec.ch/TC57/CIM100"  # the xml:base of every vocabulary, against which #Name references resolve
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
RDFS = "{http://www.w3.org/2000/01/rdf-schema#}"
CIMS = "{http://iec.ch/TC57/1999/rdf-schema-extensions-19990926#}"
DCAT = "{http://www.w3.org/ns/dcat#}"
DCTERMS = "{http://purl.org/dc/terms/}"

PRIMITIVES = {
    "Float": "FLOAT",
    "Decimal": "FLOAT",
    "Integer": "INTEGER",
    "Boolean": "BOOLEAN",
    "String": "STRING",
    "URI": "STRING",
    "MonthDay": "STRING",
    "DateTime": "ZONED DATETIME",
    "Date": "DATE",
}
VALUE_KINDS = ("Primitive", "CIMDatatype", "Compound", "enumeration")  # stereotypes of the classes that are values


def words(text):
    """The words of a CamelCase name, e.g. DCConductingEquipment → DC, Conducting, Equipment."""
    return re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z\d]+|[A-Z]+|\d+", text)


def rel_type(name):
    return "HAS_" + "_".join(w.upper() for w in words(name))


def tidy(text):
    return re.sub(r"\s+", " ", text or "").strip()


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


def phrase(lower, upper):
    """How a multiplicity reads, e.g. (0, 1) → 'at most one'."""
    if (lower, upper) == (1, 1):
        return "exactly one"
    if (lower, upper) == (0, 1):
        return "at most one"
    if lower == 1 and upper is None:
        return "one or more"
    if lower == 0 and upper is None:
        return "zero or more"
    if lower == upper:
        return f"exactly {lower}"
    return f"between {lower} and {'*' if upper is None else upper}"


def multiplicity(lower, upper):
    return f"{lower}..{'*' if upper is None else upper}"


def ends(lower, upper):
    """The count constraints of a relationship end, from a multiplicity. Zero or more is unconstrained."""
    if (lower, upper) == (1, 1):
        return {"count": 1}
    if (lower, upper) == (0, 1):
        return {"max_count": 1}
    if (lower, upper) == (0, None):
        return {}
    return {k: v for k, v in (("min_count", lower), ("max_count", upper)) if v or v is not None}


#----------------------------------
#   Reading the RDFS profiles
#----------------------------------


def iri(ref):
    """A reference as a full IRI, e.g. #Terminal → http://iec.ch/TC57/CIM100#Terminal."""
    return BASE + ref if ref.startswith("#") else ref


def local(ref):
    return ref.rsplit("#", 1)[-1]


def resource(element, tag):
    found = element.find(tag)
    return iri(found.get(RDF + "resource")) if found is not None and found.get(RDF + "resource") else None


def read_multiplicity(ref):
    """A cims:multiplicity as (lower, upper), with None for unbounded, e.g. M:0..n → (0, None) and M:1 → (1, 1)."""
    bounds = local(ref).split(":", 1)[1].split("..")
    lower, upper = bounds[0], bounds[-1]
    return int(lower), None if upper == "n" else int(upper)


def read_profile(keyword, path):
    """The descriptions of one vocabulary, keyed by IRI, each with the line it starts on in the file."""
    lines = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = re.search(r'rdf:about\s*=\s*"([^"]+)"', line)
        if match:
            lines.setdefault(iri(match.group(1)), number)
    root = ET.parse(path).getroot()
    header = next(d for d in root if resource(d, RDF + "type") == "http://www.w3.org/2002/07/owl#Ontology")
    if header.findtext(DCAT + "keyword") != keyword:
        sys.exit(f"{path.name}: expected the {keyword} profile, found {header.findtext(DCAT + 'keyword')}")
    out = {}
    for d in root:
        about = d.get(RDF + "about")
        if not about:
            continue
        out[iri(about)] = {
            "label": d.findtext(RDFS + "label"),
            "comment": d.findtext(RDFS + "comment") or "",
            "type": resource(d, RDF + "type"),
            "stereotypes": [local(s.get(RDF + "resource")) if s.get(RDF + "resource") else s.text
                            for s in d.findall(CIMS + "stereotype")],
            "superclasses": [iri(s.get(RDF + "resource")) for s in d.findall(RDFS + "subClassOf")],
            "category": resource(d, CIMS + "belongsToCategory"),
            "domain": resource(d, RDFS + "domain"),
            "range": resource(d, RDFS + "range"),
            "dataType": resource(d, CIMS + "dataType"),
            "multiplicity": resource(d, CIMS + "multiplicity"),
            "inverse": resource(d, CIMS + "inverseRoleName"),
            "used": d.findtext(CIMS + "AssociationUsed"),
            "fixed": d.findtext(CIMS + "isFixed"),
            "profile": keyword,
            "reference": f"{BLOB}/{path.name}#L{lines.get(iri(about), 1)}",
        }
    return out, tidy(header.findtext(DCTERMS + "title"))


def find_files(source):
    """The RDFS file of each profile: downloaded, or found in a given folder or zip archive of the library."""
    if source is None:
        folder = Path(tempfile.mkdtemp())
        for name in PROFILES.values():
            with urllib.request.urlopen(f"{RAW}/{FILE.format(name)}") as response:
                (folder / FILE.format(name)).write_bytes(response.read())
        source = folder
    elif source.is_file():
        folder = Path(tempfile.mkdtemp())
        zipfile.ZipFile(source).extractall(folder)
        source = folder
    files = {}
    for keyword, name in PROFILES.items():
        # The library also holds draft (Beta) vocabularies of the next edition; only the CGMES 3.0 ones are read.
        found = [p for p in source.rglob(FILE.format(name)) if "Beta" not in str(p)]
        if not found:
            sys.exit(f"{source}: no {FILE.format(name)}")
        files[keyword] = found[0]
    return files


def merge(files):
    """Every class and property of every profile, keyed by IRI: the declarations of each, in profile order."""
    declarations, titles = {}, {}
    for keyword, path in files.items():
        profile, titles[keyword] = read_profile(keyword, path)
        for about, d in profile.items():
            declarations.setdefault(about, []).append(d)
    return declarations, titles


#----------------------------------
#   The CIM model as data
#----------------------------------


def build(files):
    declarations, titles = merge(files)

    def first(about, key):
        return next((d[key] for d in declarations.get(about, []) if d[key]), None)

    def stereotypes(about):
        return {s for d in declarations.get(about, []) for s in d["stereotypes"]}

    def is_class(about):
        return any(d["type"] == RDFS[1:-1] + "Class" for d in declarations[about])

    classes = [a for a in declarations if is_class(a) and not stereotypes(a) & set(VALUE_KINDS)]
    nodes_of = {a: local(a) for a in classes}
    if len(set(nodes_of.values())) != len(nodes_of):
        sys.exit("two classes share a name")

    # The literals of every enumeration: the descriptions whose type is the enumeration.
    literals = {}
    for about, decls in declarations.items():
        kind = decls[0]["type"]
        if kind in declarations and "enumeration" in stereotypes(kind):
            values = literals.setdefault(kind, [])
            if local(about).split(".", 1)[1] not in values:
                values.append(local(about).split(".", 1)[1])

    def bounds(about):
        """The loosest multiplicity the profiles declare, since a merged graph holds the data of every profile."""
        declared = [read_multiplicity(d["multiplicity"]) for d in declarations[about] if d["multiplicity"]]
        if not declared:
            return 0, 1
        lowers, uppers = [l for l, _ in declared], [u for _, u in declared]
        return min(lowers), None if None in uppers else max(uppers)

    def profiles_of(about):
        return [d["profile"] for d in declarations[about]]

    def primary(about):
        """The profile a class or property is defined in: the first that declares it other than as a description of
        a class defined elsewhere."""
        decls = declarations[about]
        return next((d for d in decls if "Description" not in d["stereotypes"]), decls[0])

    def unit_of(datatype):
        """The fixed unit of a CIM data type with its multiplier, e.g. ActivePower → MW, or None for none."""
        fixed = {local(a).split(".", 1)[1]: first(a, "fixed") for a in declarations if a.startswith(datatype + ".")}
        text = "".join(v for v in (fixed.get("multiplier"), fixed.get("unit")) if v and v != "none")
        return text or None

    def property_type(about):
        """(Neo4j type, allowed values, CIM type, unit) of an attribute."""
        datatype, enumeration = first(about, "dataType"), first(about, "range")
        if enumeration:
            if enumeration not in literals:
                sys.exit(f"{local(about)}: {local(enumeration)} is not an enumeration")
            return "STRING", literals[enumeration], local(enumeration), None
        name = local(datatype)
        kinds = stereotypes(datatype)
        if "Primitive" in kinds and name in PRIMITIVES:
            return PRIMITIVES[name], [], name, None
        if "CIMDatatype" in kinds:  # a value with a fixed unit and multiplier, typed by its value attribute
            value = first(datatype + ".value", "dataType")
            return PRIMITIVES[local(value)], [], name, unit_of(datatype)
        if "Compound" in kinds:  # a structured value, e.g. StreetAddress
            return "STRING", [], name, None
        sys.exit(f"{local(about)}: unknown data type {datatype}")

    nodes, relationships = {}, {}
    for about in classes:
        name = nodes_of[about]
        main = primary(about)
        supers = sorted({s for d in declarations[about] for s in d["superclasses"]})
        if len(supers) > 1:
            sys.exit(f"{name} has more than one superclass: {supers}")
        # CIMXML (IEC 61970-552) identifies every object by its rdf:ID, or rdf:about where a profile describes an
        # object defined in another; the class model itself only names the mRID of an IdentifiedObject.
        properties = {
            "rdfId": {
                "type": "STRING",
                "name": "rdfId",
                "description": f"The identifier of the {name}: the rdf:ID of its element in a CGMES (CIMXML) file, "
                "or the rdf:about, without its leading #, of the elements that describe it in other profiles. For "
                "an IdentifiedObject it is derived from its mRID.",
                "reference": "https://www.entsoe.eu/digital/cim/cim-for-grid-models-exchange/",
                "extensions": {"custom": {"cimType": "rdf:ID"}},
            }
        }
        constraints = {f"key_{name}": {"type": "KEY", "properties": ["rdfId"], "name": f"rdfId_{name}_key"}}

        attributes = sorted(
            a for a in declarations
            if first(a, "domain") == about and "attribute" in stereotypes(a)
        )
        for attribute in attributes:
            pid = first(attribute, "label")
            if pid in properties:
                sys.exit(f"{name}.{pid} is declared twice")
            lower, upper = bounds(attribute)
            neo4j, one_of, cim_type, unit = property_type(attribute)
            if upper is None or upper > 1:
                neo4j = f"LIST<{neo4j}>"
            kinds = stereotypes(attribute)
            prop = {
                "type": neo4j,
                "name": pid,
                "description": describe(
                    sentence(primary(attribute)["comment"]),
                    f"Multiplicity {multiplicity(lower, upper)}." if (lower, upper) != (0, 1) else "",
                    f"CIM type {cim_type}, in {unit}." if unit else "",
                ),
                "reference": primary(attribute)["reference"],
                "extensions": {
                    "custom": {
                        k: v
                        for k, v in (
                            ("cimType", cim_type),
                            ("unit", unit),
                            ("lower", lower),
                            ("upper", upper),
                            ("profiles", profiles_of(attribute)),
                            ("european", attribute.startswith(BASE + "-European#")),
                            ("deprecated", "deprecated" in kinds),
                        )
                        if v is not None and v is not False
                    }
                },
            }
            if one_of:
                prop["one_of"] = one_of
            properties[pid] = prop
            if lower >= 1:
                constraints[f"exists_{name}_{pid}"] = {
                    "type": "EXISTS",
                    "properties": [pid],
                    "name": f"{pid}_{name}_exists",
                }

        category = local(main["category"]) if main["category"] else ""
        nodes[name] = {
            "labels": {
                "identifier": name,
                **({"implied": [local(s) for s in supers]} if supers else {}),
            },
            **({"description": describe(sentence(main["comment"]))} if tidy(main["comment"]) else {}),
            "reference": main["reference"],
            "properties": properties,
            "constraints": constraints,
            "extensions": {
                "custom": {
                    k: v
                    for k, v in (
                        ("profile", main["profile"]),
                        ("profiles", profiles_of(about)),
                        # Only the dynamics profile keeps the CIM packages; the others put every class in the profile.
                        ("package", category.removeprefix("Package_") if not category.endswith("Profile") else None),
                        ("abstract", "concrete" not in stereotypes(about)),
                        ("european", about.startswith(BASE + "-European#")),
                        ("deprecated", "deprecated" in stereotypes(about)),
                    )
                    if v is not None and v is not False
                }
            },
        }

    # Each association is declared at both ends; the end CGMES exchanges, AssociationUsed Yes, is the relationship.
    for about in sorted(a for a in declarations if first(a, "used") == "Yes"):
        source, target, inverse = first(about, "domain"), first(about, "range"), first(about, "inverse")
        if source not in nodes_of or target not in nodes_of:
            sys.exit(f"{local(about)} doesn't join two classes")
        if inverse not in declarations or first(inverse, "used") != "No":
            sys.exit(f"{local(about)}: its inverse {local(inverse or '')} isn't the unused end")
        name, target_name = nodes_of[source], nodes_of[target]
        role, inverse_role = first(about, "label"), first(inverse, "label")
        rtype = rel_type(role)
        rid = f"{name}_{rtype}_{target_name}"
        while rid in relationships:
            rid += "_2"
        (lower, upper), opposite = bounds(about), bounds(inverse)
        relationships[rid] = {
            "type": rtype,
            "from": {"node": name, **ends(lower, upper)},
            "to": {"node": target_name, **ends(*opposite)},
            "description": describe(
                sentence(primary(about)["comment"]),
                f"Each {name} has {phrase(lower, upper)} {target_name}.",
                f"The inverse role is {target_name}.{inverse_role}: each {target_name} has {phrase(*opposite)} {name}.",
            ),
            "reference": primary(about)["reference"],
            "extensions": {
                "custom": {
                    k: v
                    for k, v in (
                        ("role", f"{name}.{role}"),
                        ("inverseRole", f"{target_name}.{inverse_role}"),
                        ("lower", lower),
                        ("upper", upper),
                        ("inverseLower", opposite[0]),
                        ("inverseUpper", opposite[1]),
                        ("profiles", profiles_of(about)),
                        ("european", about.startswith(BASE + "-European#")),
                        ("deprecated", "deprecated" in stereotypes(about)),
                    )
                    if v is not None and v is not False
                }
            },
        }

    # An association whose ends are both unused would be lost; a supertype no node was built for means a misread.
    for about in declarations:
        if first(about, "used") == "No" and first(first(about, "inverse") or about, "used") != "Yes":
            sys.exit(f"{local(about)}: neither end of the association is used")
    for node in nodes.values():
        for implied in node["labels"].get("implied", []):
            if implied not in nodes:
                sys.exit(f"superclass {implied} of {node['labels']['identifier']} is not a class")

    return {
        "schema": SCHEMA,
        "version": VERSION,
        "id": f"cim-cgmes-{VERSION}",
        "name": "IEC CIM (CGMES 3.0)",
        "description": (
            "The IEC Common Information Model (CIM, IEC 61970 and IEC 61968) for power systems, as profiled by "
            "the Common Grid Model Exchange Standard (CGMES) 3.0, IEC 61970-600, published by ENTSO-E "
            "(https://www.entsoe.eu/digital/cim/cim-for-grid-models-exchange/). CGMES is how European transmission "
            "system operators exchange grid models: the equipment of the network and its boundaries, its topology, "
            "the steady state hypothesis and state variables of a power flow, operational limits and measurements, "
            "short circuit and dynamic models, and diagram layout and geographical location. Generated from the RDFS "
            "vocabularies of the ten CGMES 3.0 profiles (https://github.com/entsoe/application-profiles-library, tag "
            "cgmes3.0), merged into one model: each class is a node, each attribute a property, each association a "
            "relationship from the end that CGMES exchanges, and each superclass an implied label. Profiles: "
            + ", ".join(f"{titles[k]} ({k})" for k in PROFILES)
            + "."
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


# The simplified ontology, which ../../simplify.py builds into simplified/: the grid as substations and voltage
# levels holding equipment, joined through terminals to buses, with the power flow results and the limits on them.
# The equipment classes are a kind rather than labels; connectivity nodes, transformer ends, tap changers, generating
# units, state variables and locations are folded into the properties of the nodes they describe.
SIMPLIFIED = {
    "name": "IEC CIM (CGMES 3.0), simplified",
    "description": (
        "A simplified view of the IEC Common Information Model as profiled by CGMES 3.0 (IEC 61970-600), as a property "
        "graph: the bus-branch view of a transmission grid that a power flow works on. Substations, in regions, hold "
        "VoltageLevels; Equipment — lines, transformers, generators, loads, switches and busbars, told apart by their "
        "kind — sits in a voltage level, a substation or a line, and connects through its Terminals to Buses. The "
        "power flow solution is on the buses (voltage and angle) and the terminals (active and reactive power), and "
        "Limits on equipment are monitored at a terminal. Connectivity nodes, transformer ends, tap changers, "
        "generating units, state variables and locations are folded into properties of the nodes they describe. "
        "Derived from the full CGMES 3.0 ontology in the folder above, which every node, property and relationship "
        "cites."
    ),
    "nodes": {
        "Region": {
            "source": ["GeographicalRegion", "SubGeographicalRegion"],
            "description": "A geographical region of the grid, e.g. the control area of a transmission system operator, or a part of one.",
            "area": "Network",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name", "required": True},
                "kind": {
                    "source": ["GeographicalRegion", "SubGeographicalRegion"],
                    "one_of": ["GeographicalRegion", "SubGeographicalRegion"],
                    "required": True,
                    "description": "Whether the region is a geographical region or a subregion of one.",
                },
            },
        },
        "Substation": {
            "source": ["Substation", "Location", "PositionPoint"],
            "description": "A substation: a site where equipment is switched and transformed, holding voltage levels.",
            "area": "Network",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name", "required": True},
                "shortName": {"source": "IdentifiedObject.shortName"},
                "description": {"source": "IdentifiedObject.description"},
                "address": {"source": "Location.mainAddress", "description": "The address of the substation."},
                "latitude": {
                    "source": "PositionPoint.yPosition",
                    "type": "FLOAT",
                    "description": "The latitude of the substation, in WGS 84 degrees.",
                },
                "longitude": {
                    "source": "PositionPoint.xPosition",
                    "type": "FLOAT",
                    "description": "The longitude of the substation, in WGS 84 degrees.",
                },
            },
        },
        "VoltageLevel": {
            "source": ["VoltageLevel", "BaseVoltage"],
            "area": "Network",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name", "required": True},
                "nominalVoltage": {
                    "source": "BaseVoltage.nominalVoltage",
                    "required": True,
                    "description": "The nominal voltage of the level, in kV, from its base voltage.",
                },
                "lowVoltageLimit": {"source": "VoltageLevel.lowVoltageLimit"},
                "highVoltageLimit": {"source": "VoltageLevel.highVoltageLimit"},
            },
        },
        "Line": {
            "source": ["Line"],
            "description": "A transmission line between substations, holding the line segments that make it up.",
            "area": "Network",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name", "required": True},
                "eic": {"source": "IdentifiedObject.energyIdentCodeEic", "description": "The line's Energy Identification Code."},
            },
        },
        "Equipment": {
            "source": [
                "Equipment", "ConductingEquipment", "ACLineSegment", "PowerTransformer", "PowerTransformerEnd",
                "SynchronousMachine", "GeneratingUnit", "EnergyConsumer", "Switch", "BusbarSection", "TapChanger",
                "TapChangerControl",
            ],
            "description": (
                "A piece of the grid's conducting equipment: a line segment, transformer, generator, load, switch, "
                "busbar or compensator, told apart by its kind. A generator carries its generating unit's data, and a "
                "transformer its windings' rating and its tap changer's position and target voltage."
            ),
            "area": "Equipment",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name", "required": True},
                "kind": {
                    "source": [
                        "ACLineSegment", "PowerTransformer", "SynchronousMachine", "AsynchronousMachine", "ConformLoad",
                        "NonConformLoad", "EnergyConsumer", "Breaker", "Disconnector", "LoadBreakSwitch",
                        "BusbarSection", "LinearShuntCompensator", "NonlinearShuntCompensator",
                        "StaticVarCompensator", "SeriesCompensator", "ExternalNetworkInjection",
                        "EquivalentInjection", "PowerElectronicsConnection",
                    ],
                    "one_of": [
                        "ACLineSegment", "PowerTransformer", "SynchronousMachine", "AsynchronousMachine", "ConformLoad",
                        "NonConformLoad", "EnergyConsumer", "Breaker", "Disconnector", "LoadBreakSwitch",
                        "BusbarSection", "LinearShuntCompensator", "NonlinearShuntCompensator",
                        "StaticVarCompensator", "SeriesCompensator", "ExternalNetworkInjection",
                        "EquivalentInjection", "PowerElectronicsConnection",
                    ],
                    "required": True,
                    "description": "The CIM class of the equipment, e.g. ACLineSegment or SynchronousMachine.",
                },
                "nominalVoltage": {
                    "source": ["BaseVoltage.nominalVoltage", "ConductingEquipment_HAS_BASE_VOLTAGE_BaseVoltage"],
                    "description": "The nominal voltage of the equipment, in kV, from its base voltage; a transformer has one per terminal instead.",
                },
                "inService": {"source": "Equipment.inService"},
                "open": {"source": "Switch.open", "description": "Whether a switch is open."},
                "normalOpen": {"source": "Switch.normalOpen", "description": "Whether a switch is normally open."},
                "ratedCurrent": {"source": "Switch.ratedCurrent", "description": "The rated current of a switch, in A."},
                "length": {"source": "Conductor.length", "description": "The length of a line segment, in km."},
                "r": {"source": "ACLineSegment.r", "description": "The positive sequence series resistance of a line segment, in ohms."},
                "x": {"source": "ACLineSegment.x", "description": "The positive sequence series reactance of a line segment, in ohms."},
                "ratedS": {
                    "source": ["RotatingMachine.ratedS", "PowerTransformerEnd.ratedS"],
                    "description": "The rated apparent power of a machine or transformer, in MVA.",
                },
                "ratedU": {"source": "RotatingMachine.ratedU", "description": "The rated voltage of a machine, in kV."},
                "p": {
                    "source": ["RotatingMachine.p", "EnergyConsumer.p"],
                    "description": "The active power set point of a machine or load, in MW, as a load sees it: negative for generation.",
                },
                "q": {
                    "source": ["RotatingMachine.q", "EnergyConsumer.q"],
                    "description": "The reactive power set point of a machine or load, in Mvar, as a load sees it.",
                },
                "generationType": {
                    "source": [
                        "RotatingMachine_HAS_GENERATING_UNIT_GeneratingUnit", "ThermalGeneratingUnit",
                        "HydroGeneratingUnit", "NuclearGeneratingUnit", "WindGeneratingUnit", "SolarGeneratingUnit",
                    ],
                    "one_of": ["thermal", "hydro", "nuclear", "wind", "solar", "other"],
                    "description": "What a generator's generating unit runs on.",
                },
                "maxP": {"source": "GeneratingUnit.maxOperatingP", "description": "The most active power a generator's unit can produce, in MW."},
                "minP": {"source": "GeneratingUnit.minOperatingP", "description": "The least active power a generator's unit can run at, in MW."},
                "tapStep": {
                    "source": ["TapChanger.step", "TapChanger_HAS_TAP_CHANGER_CONTROL_TapChangerControl"],
                    "description": "The position of a transformer's tap changer.",
                },
                "targetVoltage": {
                    "source": "RegulatingControl.targetValue",
                    "description": "The voltage, in kV, a transformer's tap changer regulates to, at the terminal it regulates.",
                },
            },
        },
        "Terminal": {
            "source": ["Terminal", "ACDCTerminal", "SvPowerFlow", "TransformerEnd"],
            "description": "A point where equipment connects to the network: a line segment or transformer has two, a load or generator one.",
            "area": "Topology and results",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name"},
                "sequenceNumber": {"source": "ACDCTerminal.sequenceNumber", "required": True},
                "connected": {"source": "ACDCTerminal.connected"},
                "phases": {"source": "Terminal.phases"},
                "ratedU": {
                    "source": ["PowerTransformerEnd.ratedU", "TransformerEnd_HAS_TERMINAL_Terminal"],
                    "description": "For a transformer's terminal, the rated voltage of the winding behind it, in kV.",
                },
                "p": {
                    "source": "SvPowerFlow.p",
                    "description": "The active power flowing into the equipment at the terminal, in MW, from the power flow.",
                },
                "q": {
                    "source": "SvPowerFlow.q",
                    "description": "The reactive power flowing into the equipment at the terminal, in Mvar, from the power flow.",
                },
            },
        },
        "Bus": {
            "source": ["TopologicalNode", "ConnectivityNode", "SvVoltage", "TopologicalIsland", "BaseVoltage"],
            "description": (
                "A bus: the electrical node that terminals joined by closed switches make up, as the topology processor "
                "computes it. The power flow solves its voltage."
            ),
            "area": "Topology and results",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name", "required": True},
                "nominalVoltage": {"source": "BaseVoltage.nominalVoltage", "description": "The nominal voltage of the bus, in kV."},
                "v": {"source": "SvVoltage.v", "description": "The voltage at the bus, in kV, from the power flow."},
                "angle": {"source": "SvVoltage.angle", "description": "The voltage angle at the bus, in degrees, from the power flow."},
                "island": {
                    "source": ["TopologicalIsland", "TopologicalIsland_HAS_TOPOLOGICAL_NODES_TopologicalNode"],
                    "description": "The name of the electrically connected island the bus is in.",
                },
            },
        },
        "Limit": {
            "source": [
                "OperationalLimit", "CurrentLimit", "ActivePowerLimit", "ApparentPowerLimit", "VoltageLimit",
                "OperationalLimitSet", "OperationalLimitType",
            ],
            "description": "An operational limit on equipment, e.g. the current a line may carry permanently, or for 20 minutes.",
            "area": "Topology and results",
            "properties": {
                "mRID": {"source": "IdentifiedObject.mRID", "key": True},
                "name": {"source": "IdentifiedObject.name"},
                "quantity": {
                    "source": ["CurrentLimit", "ActivePowerLimit", "ApparentPowerLimit", "VoltageLimit"],
                    "one_of": ["current", "activePower", "apparentPower", "voltage"],
                    "required": True,
                    "description": "What the limit is on: current in A, active power in MW, apparent power in MVA, or voltage in kV.",
                },
                "value": {"source": "CurrentLimit.value", "required": True},
                "kind": {
                    "source": "OperationalLimitType.kind",
                    "description": "The kind of limit, e.g. patl, permanently admissible, or tatl, temporarily admissible.",
                },
                "acceptableDuration": {
                    "source": "OperationalLimitType.acceptableDuration",
                    "description": "How long the limit may be reached, in seconds, for a temporary limit.",
                },
                "direction": {"source": "OperationalLimitType.direction"},
            },
        },
    },
    "relationships": [
        {
            "type": "PART_OF",
            "from": "Region",
            "to": "Region",
            "source": "SubGeographicalRegion_HAS_REGION_GeographicalRegion",
            "description": "The region a subregion is part of.",
        },
        {
            "type": "IN_REGION",
            "from": {"node": "Substation", "count": 1},
            "to": "Region",
            "source": "Substation_HAS_REGION_SubGeographicalRegion",
            "description": "The region the substation is in.",
        },
        {
            "type": "IN_REGION",
            "from": {"node": "Line", "max_count": 1},
            "to": "Region",
            "source": "Line_HAS_REGION_SubGeographicalRegion",
            "description": "The region the line is in.",
        },
        {
            "type": "IN_SUBSTATION",
            "from": {"node": "VoltageLevel", "count": 1},
            "to": "Substation",
            "source": "VoltageLevel_HAS_SUBSTATION_Substation",
            "description": "The substation the voltage level is in.",
        },
        {
            "type": "LOCATED_IN",
            "from": "Equipment",
            "to": "VoltageLevel",
            "source": "Equipment_HAS_EQUIPMENT_CONTAINER_EquipmentContainer",
            "description": "The voltage level the equipment is in, e.g. a breaker, busbar, generator or load.",
        },
        {
            "type": "LOCATED_IN",
            "from": "Equipment",
            "to": "Substation",
            "source": "Equipment_HAS_EQUIPMENT_CONTAINER_EquipmentContainer",
            "description": "The substation the equipment is in, e.g. a transformer between its voltage levels.",
        },
        {
            "type": "LOCATED_IN",
            "from": "Equipment",
            "to": "Line",
            "source": "Equipment_HAS_EQUIPMENT_CONTAINER_EquipmentContainer",
            "description": "The line a line segment is part of.",
        },
        {
            "type": "OF_EQUIPMENT",
            "from": {"node": "Terminal", "count": 1},
            "to": "Equipment",
            "source": "Terminal_HAS_CONDUCTING_EQUIPMENT_ConductingEquipment",
            "description": "The equipment the terminal belongs to.",
        },
        {
            "type": "CONNECTED_TO",
            "from": {"node": "Terminal", "max_count": 1},
            "to": "Bus",
            "source": [
                "Terminal_HAS_TOPOLOGICAL_NODE_TopologicalNode", "Terminal_HAS_CONNECTIVITY_NODE_ConnectivityNode",
                "ConnectivityNode_HAS_TOPOLOGICAL_NODE_TopologicalNode",
            ],
            "description": "The bus the terminal connects to.",
        },
        {
            "type": "IN_VOLTAGE_LEVEL",
            "from": {"node": "Bus", "count": 1},
            "to": "VoltageLevel",
            "source": "TopologicalNode_HAS_CONNECTIVITY_NODE_CONTAINER_ConnectivityNodeContainer",
            "description": "The voltage level the bus is in.",
        },
        {
            "type": "LIMITS",
            "from": {"node": "Limit", "count": 1},
            "to": "Equipment",
            "source": ["OperationalLimit_HAS_OPERATIONAL_LIMIT_SET_OperationalLimitSet", "OperationalLimitSet_HAS_EQUIPMENT_Equipment"],
            "description": "The equipment the limit applies to.",
        },
        {
            "type": "MONITORED_AT",
            "from": {"node": "Limit", "max_count": 1},
            "to": "Terminal",
            "source": "OperationalLimitSet_HAS_TERMINAL_ACDCTerminal",
            "description": "The terminal where the limit is checked, e.g. one end of a line.",
        },
        {
            "type": "REGULATES_AT",
            "from": "Equipment",
            "to": "Terminal",
            "source": "RegulatingControl_HAS_TERMINAL_Terminal",
            "description": "The terminal whose voltage the equipment regulates, e.g. by a transformer's tap changer.",
        },
    ],
}


def main():
    model = build(find_files(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
    out = Path(__file__).parent
    (out / "model.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    (out / "model.yaml").write_text(yaml(model) + "\n")
    print(f"{len(model['nodes'])} nodes, {len(model['relationships'])} relationships")
    sys.path.insert(0, str(out.resolve().parents[1]))  # simplify.py, shared by every standard
    import simplify

    simplify.write(model, SIMPLIFIED, out)


if __name__ == "__main__":
    main()
