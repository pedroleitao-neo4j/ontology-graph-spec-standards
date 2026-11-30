#!/usr/bin/env python3
"""Generates the SNOMED CT ontology from the SNOMED CT International Edition, through a FHIR terminology server.

Usage: python3 generate.py [CACHE_DIR]

SNOMED CT is the clinical terminology maintained by SNOMED International (https://www.snomed.org): some 380,000
active concepts, each a clinical idea such as a disorder, a procedure, a body structure, an organism or a medicinal
product, arranged by is-a links into nineteen top-level hierarchies and defined by attribute relationships between
them, e.g. cholera has finding site intestinal structure and causative agent Vibrio cholerae. Its concepts are the
content of a knowledge base rather than a schema, so this generator describes the graph that holds them, as the
DO-KB, MITRE D3FEND and ATT&CK generators do: a Concept label for every concept, a label for each kind of concept
SNOMED CT's concept model constrains, and a relationship for each attribute between the labels of its ends.

The release files themselves, RF2, are licensed to SNOMED International's members and affiliates. This generator
reads the International Edition of 1 July 2026 instead from the public FHIR terminology server that HL7 runs,
tx.fhir.org, with the Expression Constraint Language (ECL). The Machine Readable Concept Model (MRCM) reference sets
name the domains and attributes of the concept model; the server lists their members but not the fields of each
member, such as an attribute's range or cardinality, so which domains an attribute applies to, and which ranges its
values fall in, are read from the concepts' inferred relationships instead.

Querying the server takes some minutes. Given a directory, the generator keeps the server's responses there, so a
second run doesn't query it again. Writes model.json and model.yaml next to this script. Uses only the Python standard
library.
"""

import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCT_VERSION = "2026-07-01"
SCT_MODULE = "900000000000207008"  # the SNOMED CT core module, which identifies the International Edition
SCT_EDITION = f"http://snomed.info/sct/{SCT_MODULE}/version/{SCT_VERSION.replace('-', '')}"
SCT = "http://snomed.info/sct"
SCT_ID = "http://snomed.info/id/"
TX = "https://tx.fhir.org/r4"
SCHEMA = "https://neo4j.com/docs/ontology-graph-spec/1.1.0/schema.json"
SITE = "https://www.snomed.org/"
GUIDE = "https://docs.snomed.org/snomed-ct-specifications/snomed-ct-editorial-guide"
MRCM = "https://docs.snomed.org/snomed-ct-specifications/snomed-ct-machine-readable-concept-model"
MAX_DESCRIPTION = 1024
WORKERS = 6

ROOT = "138875005"  # SNOMED CT Concept
IS_A = "116680003"
MRCM_DOMAINS = "723560006"  # MRCM domain international reference set
MRCM_ATTRIBUTES = "723561005"  # MRCM attribute domain international reference set
DATA_ATTRIBUTE = "762706009"  # Concept model data attribute: the attributes whose values are numbers
PRECISE_INGREDIENT = "762949000"  # Has precise active ingredient

# The areas of the diagram, in its order, with the top-level hierarchies drawn in each. A label below a top-level
# hierarchy is drawn in its hierarchy's area, and Concept in the last.
AREAS = {
    "Findings and procedures": [
        "404684003", "71388002", "243796009", "272379006", "363787002",
    ],
    "Anatomy and organisms": ["123037004", "410607006", "123038009"],
    "Substances, products and objects": ["105590001", "373873005", "260787004", "78621006"],
    "Qualifiers and context": [
        "362981000", "254291000", "48176007", "308916002", "419891008", "370115009", "900000000000441003",
    ],
}

# What the main attributes mean, from the SNOMED CT Editorial Guide; the server gives no definitions of its own.
MEANINGS = {
    "363698007": "The body site affected by a clinical finding or disorder.",
    "116676008": "The morphologic change seen at the tissue or cellular level that characterises a disorder.",
    "246075003": "The direct cause of a disease, such as an organism, substance or physical force.",
    "370135005": "The underlying process of a disorder, where it is not its morphology, e.g. infectious or "
    "autoimmune process.",
    "42752001": "A clinical finding, event or other cause the finding is a consequence of.",
    "47429007": "A clinical finding, procedure or other concept the finding is linked to, without a causal "
    "sense.",
    "246454002": "The period of life in which a finding or disorder first appears.",
    "263502005": "How a disorder runs over time: its onset and its course.",
    "246112005": "How severe a finding is.",
    "363714003": "The observable entity or procedure a finding's interpretation is an interpretation of.",
    "363713009": "The judgement made of what the finding interprets, e.g. increased or abnormal.",
    "260686004": "The action a procedure performs, e.g. excision or injection.",
    "405813007": "The body site a procedure's method acts on directly.",
    "405814001": "The body site a procedure acts on, where its method acts directly on something else.",
    "363704007": "The body site a procedure acts on, where it is not stated whether directly or indirectly.",
    "363700003": "The morphologic abnormality a procedure's method acts on directly.",
    "363709002": "The morphologic abnormality a procedure acts on, where its method acts directly on something "
    "else.",
    "363699004": "The device a procedure's method acts on directly.",
    "363710007": "The device a procedure acts on, where its method acts directly on something else.",
    "424226004": "The device a procedure is carried out with, rather than on.",
    "363701004": "The substance a procedure's method acts on directly.",
    "424361007": "The substance a procedure is carried out with, rather than on.",
    "363703001": "The purpose a procedure is carried out for, e.g. diagnostic or therapeutic.",
    "260507000": "The route by which a procedure reaches its site, e.g. open or endoscopic.",
    "116686009": "The specimen a procedure is carried out on.",
    "246093002": "The substance or other entity an observation or evaluation measures.",
    "370130000": "The kind of property an observable measures, e.g. mass concentration.",
    "370132008": "The kind of value an observable gives, e.g. quantitative or ordinal.",
    "370134009": "Whether an observable is taken at a point or over a period of time.",
    "704319004": "The entity an observable's property is a property of.",
    "127489000": "An active ingredient of a medicinal product.",
    "762949000": "The precise active ingredient of a clinical drug, as in its strength.",
    "732943007": "The basis of strength substance: what a clinical drug's strength is expressed in terms of.",
    "411116001": "The dose form of a clinical drug as it is manufactured, e.g. oral tablet.",
    "763032000": "The unit a clinical drug is presented in, e.g. tablet or vial.",
    "726542003": "The disposition of a substance, e.g. its mechanism of action.",
    "738774007": "The substance a substance is a modification of, e.g. a salt of its base.",
    "272741003": "The side of the body a lateralised body structure is on, i.e. left or right.",
    "408729009": "The context of a finding in a record, e.g. known present, suspected or absent.",
    "408730004": "The context of a procedure in a record, e.g. planned, done or not done.",
    "408731000": "When a finding or procedure in a record took place, e.g. current or past.",
    "408732007": "Whom a finding or procedure in a record is about, e.g. the subject or a family member.",
    "246090004": "The clinical finding a situation with explicit context is about.",
    "363589002": "The procedure a situation with explicit context is about.",
    "118169006": "The body site a specimen was taken from.",
    "370133003": "The substance a specimen is made of.",
    "118171006": "The procedure a specimen was taken by.",
    "255234002": "A finding or procedure that came before, e.g. the injury a scar is after.",
    "719722006": "The process a disorder or other disposition is realised in.",
}


def words(text):
    """The words of a name, e.g. 'Pharmaceutical / biologic product' → Pharmaceutical, biologic, product."""
    return re.findall(r"[A-Za-z0-9]+", text)


def camel(text):
    """A label from a name: 'Situation with explicit context' → SituationWithExplicitContext."""
    return "".join(w[0].upper() + w[1:] for w in words(text))


def lower_camel(text):
    """A property name from an attribute's name, without a leading 'Has': 'Has pack size' → packSize."""
    name = camel(re.sub(r"^Has ", "", text))
    return name[0].lower() + name[1:]


def rel_type(text):
    return "_".join(w.upper() for w in words(text))


def tidy(text):
    return re.sub(r"\s+", " ", text).strip()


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


#----------------------------------
#   Reading the terminology server
#----------------------------------


class Server:
    """The SNOMED CT International Edition on the FHIR terminology server, queried with ECL."""

    def __init__(self, cache=None):
        self.cache = Path(cache) if cache else None
        if self.cache:
            self.cache.mkdir(parents=True, exist_ok=True)
        self.pool = ThreadPoolExecutor(WORKERS)

    def get(self, url):
        path = self.cache / (hashlib.sha1(url.encode()).hexdigest() + ".json") if self.cache else None
        if path and path.exists():
            return json.loads(path.read_text())
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/fhir+json"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=300) as response:
                    data = json.load(response)
                break
            except Exception as error:
                if attempt == 3:
                    sys.exit(f"could not query {url}: {error}")
                time.sleep(5 * (attempt + 1))
        if path:
            path.write_text(json.dumps(data))
        return data

    def expansion(self, ecl, count=0):
        """The expansion of the concepts an ECL expression matches: their total, and the first `count` of them."""
        url = (
            f"{TX}/ValueSet/$expand?url=" + urllib.parse.quote(f"{SCT}?fhir_vs=ecl/{ecl}", safe="")
            + f"&count={count}&_format=json&system-version=" + urllib.parse.quote(f"{SCT}|{SCT_EDITION}", safe="")
        )
        data = self.get(url)
        if data.get("resourceType") != "ValueSet":
            sys.exit(f"the server could not expand {ecl!r}: {json.dumps(data)[:300]}")
        return data["expansion"]

    def total(self, ecl):
        return self.expansion(ecl).get("total", 0)

    def totals(self, expressions):
        return dict(zip(expressions, self.pool.map(self.total, expressions)))

    def members(self, ecl, count=1000):
        return [(c["code"], tidy(c.get("display", ""))) for c in self.expansion(ecl, count).get("contains", [])]

    def lookup(self, code):
        """A concept's designations and properties: its parents, attributes, semantic tag and so on."""
        url = (
            f"{TX}/CodeSystem/$lookup?system={SCT}&code={code}&version=" + urllib.parse.quote(SCT_EDITION, safe="")
            + "&property=*&_format=json"
        )
        concept = {"code": code, "attributes": [], "parents": [], "synonyms": []}
        for parameter in self.get(url).get("parameter", []):
            parts = {p["name"]: p for p in parameter.get("part", [])}
            if parameter["name"] == "display":
                concept["preferredTerm"] = parameter["valueString"]
            elif parameter["name"] == "version":
                concept["version"] = parameter["valueString"]
            elif parameter["name"] == "designation" and parts.get("status", {}).get("valueCode") != "inactive":
                use = parts.get("use", {}).get("valueCoding", {}).get("code")
                key = "fsn" if use == "900000000000003001" else "synonyms"
                value = parts["value"]["valueString"]
                if key == "fsn":
                    concept["fsn"] = value
                else:
                    concept["synonyms"].append(value)
            elif parameter["name"] == "property":
                code_ = parts["code"]["valueCode"]
                value = next((v for k, v in parts["value"].items() if k.startswith("value")), None)
                if code_ == "parent":
                    concept["parents"].append(value)
                elif code_.isdigit():
                    concept["attributes"].append((code_, value))
                elif code_ != "child":
                    concept[code_] = value
        return concept


#----------------------------------
#   The concept model as data
#----------------------------------


class Edition:
    """The hierarchies, domains and attributes of the International Edition, read from the server."""

    def __init__(self, server):
        self.server = server
        root = server.lookup(ROOT)
        self.version = SCT_VERSION
        self.edition = root.get("version", SCT_EDITION)
        self.concepts = server.total(f"<< {ROOT}")

        # The labels: one per top-level hierarchy, and one per MRCM domain below one, which implies its hierarchy's.
        self.labels = {}  # code → {label, name, ecl, top, count}
        for code, name in server.members(f"<! {ROOT}"):
            self.labels[code] = {"label": camel(name), "name": name, "ecl": f"<< {code}", "top": None}
        tops = list(self.labels)
        self.domains = server.members(f"^ {MRCM_DOMAINS}")
        for code, name in self.domains:
            if code in self.labels:
                continue
            # A domain that is a reference set holds its members, e.g. the lateralizable body structures.
            refset = name.endswith(" reference set")
            ecl = f"^ {code}" if refset else f"<< {code}"
            name = name.removesuffix(" reference set")
            top = next(t for t in tops if server.total(f"({ecl}) AND << {t}"))
            self.labels[code] = {"label": camel(name), "name": name, "ecl": ecl, "top": top, "refset": refset}
        counts = server.totals([meta["ecl"] for meta in self.labels.values()])
        for meta in self.labels.values():
            meta["count"] = counts[meta["ecl"]]
        self.below = {t: [c for c, m in self.labels.items() if m["top"] == t] for t in tops}
        self.tops = tops

        # The attributes of the MRCM, with the concepts that use each.
        self.attributes = dict(server.members(f"^ {MRCM_ATTRIBUTES}"))
        self.data_attributes = {c for c, _ in server.members(f"<< {DATA_ATTRIBUTE}")}
        self.used = {}
        exprs = {c: (f"* : {c} >= #0" if c in self.data_attributes else f"* : {c} = *") for c in self.attributes}
        counts = server.totals(list(exprs.values()))
        for code, expr in exprs.items():
            self.used[code] = counts[expr]
        # Attributes concepts use that the MRCM doesn't list, which the model can't place.
        self.unlisted = {
            code: name
            for code, name in server.members(f"<< 410662002")
            if code not in self.attributes and code not in self.data_attributes
            and code != "410662002" and server.total(f"* : {code} = *")
        }

        self.links = self.read_links()
        self.values = self.read_values()

    def narrowest(self, counts):
        """For each top-level hierarchy that holds some of what is counted, the label whose concepts hold all of
        it there: the smallest domain below the hierarchy with the same count, or the hierarchy itself."""
        found = []
        for top in self.tops:
            if counts.get(top):
                same = [c for c in self.below[top] if counts.get(c) == counts[top]]
                found.append(min(same, key=lambda c: self.labels[c]["count"]) if same else top)
        return found

    def spread(self, expressions):
        """The counts of what an expression of a label matches, for each label: every top-level hierarchy first,
        then the labels below those that match anything."""
        tops = self.server.totals({t: expressions(t) for t in self.tops}.values())
        counts = {t: tops[expressions(t)] for t in self.tops}
        below = [c for t in self.tops if counts[t] for c in self.below[t]]
        found = self.server.totals([expressions(c) for c in below])
        counts.update({c: found[expressions(c)] for c in below})
        return counts

    def read_links(self):
        """For each concept-valued attribute in use: its domains, and for each the range labels of its values."""
        server = self.server
        attributes = [c for c in self.attributes if self.used[c] and c not in self.data_attributes]
        links = {}
        for a in attributes:
            concepts = self.spread(lambda l: f"({self.labels[l]['ecl']}) : {a} = *")
            for d in self.narrowest(concepts):
                values = f"(({self.labels[d]['ecl']}) : {a} = *) . {a}"
                ranges = self.spread(lambda l: f"({values}) AND ({self.labels[l]['ecl']})")
                for r in self.narrowest(ranges):
                    links[(d, a, r)] = {
                        "concepts": concepts[d],
                        "values": ranges[r],
                        "ecl": f"({values}) AND ({self.labels[r]['ecl']})",
                    }

        def examples(key):
            """Two concepts of a link's domain, each with a value of the attribute in the link's range."""
            (d, a, r), found = key, []
            for code, name in server.members(links[key]["ecl"], 2):
                source = server.members(f"({self.labels[d]['ecl']}) : {a} = {code}", 1)
                found += [(source[0][1], name)] if source else []
            return found

        for key, found in zip(links, server.pool.map(examples, list(links))):
            links[key]["examples"] = found
        return links

    def read_values(self):
        """For each data attribute in use: the domain whose concepts hold it, its type, and whether it shares a
        role group with each precise active ingredient, so that it is a value of that ingredient's link."""
        server = self.server
        values = {}
        for a in sorted(c for c in self.data_attributes if c in self.attributes and self.used[c]):
            domains = self.narrowest(self.spread(lambda l: f"({self.labels[l]['ecl']}) : {a} >= #0"))
            example = server.members(f"* : {a} >= #0", 1)[0][0]
            value = dict(server.lookup(example)["attributes"]).get(a)
            grouped = server.total(f"* : {{ {PRECISE_INGREDIENT} = *, {a} >= #0 }}")
            values[a] = {
                "domains": domains,
                "type": "INTEGER" if isinstance(value, int) else "FLOAT",
                "with_ingredient": grouped == self.used[a],
            }
        return values


def build(edition):
    labels = edition.labels
    concept_properties = {
        "uri": {
            "type": "STRING",
            "name": "uri",
            "description": "The URI of the concept, `http://snomed.info/id/` followed by its identifier, e.g. "
            "`http://snomed.info/id/63650001`. Unique within a data set.",
            "reference": "https://docs.snomed.org/snomed-ct-specifications/snomed-ct-uri-standard",
            "pattern": r"^http://snomed\.info/id/\d{6,18}$",
        },
        "sctid": {
            "type": "STRING",
            "name": "sctid",
            "description": "The SNOMED CT identifier of the concept, e.g. `63650001` for cholera, matching "
            "`^\\d{6,18}$`.",
            "reference": "https://docs.snomed.org/snomed-ct-specifications/snomed-ct-technical-implementation-guide",
            "pattern": r"^\d{6,18}$",
        },
        "fsn": {
            "type": "STRING",
            "name": "fsn",
            "description": "The fully specified name of the concept, which ends in its semantic tag, e.g. `Cholera "
            "(disorder)`.",
            "reference": GUIDE,
        },
        "preferredTerm": {
            "type": "STRING",
            "name": "preferredTerm",
            "description": "The term the edition's US English language reference set prefers for the concept, e.g. "
            "`Cholera`.",
            "reference": GUIDE,
        },
        "synonyms": {
            "type": "LIST<STRING>",
            "name": "synonyms",
            "description": "The other active terms of the concept, e.g. `Vibrio cholerae infection`.",
            "reference": GUIDE,
        },
        "semanticTag": {
            "type": "STRING",
            "name": "semanticTag",
            "description": "The semantic tag of the fully specified name, which says what kind of concept it is "
            "within its hierarchy, e.g. `disorder`, `morphologic abnormality` or `clinical drug`.",
            "reference": GUIDE,
        },
        "fullyDefined": {
            "type": "BOOLEAN",
            "name": "fullyDefined",
            "description": "Whether the concept's parents and attributes are sufficient to define it, rather "
            "than only necessary, i.e. its definition status is fully defined rather than primitive.",
            "reference": GUIDE,
        },
        "effectiveTime": {
            "type": "DATE",
            "name": "effectiveTime",
            "description": "The date of the release in which the concept's current state took effect, e.g. "
            "`2005-01-31`.",
            "reference": "https://docs.snomed.org/snomed-ct-specifications/snomed-ct-release-file-specification",
        },
    }

    nodes = {
        "Concept": {
            "labels": {"identifier": "Concept"},
            "description": describe(
                "A concept of SNOMED CT: a clinical idea with a unique identifier, e.g. cholera, appendectomy or "
                "the intestinal structure. Every node that stands for a SNOMED CT concept carries this label; the "
                "label of its top-level hierarchy, e.g. ClinicalFinding or Procedure, says what kind of concept it "
                "is.",
                f"Holds the {edition.concepts:,} active concepts of the International Edition {edition.version}, "
                "SNOMED CT Concept, the root, among them.",
            ),
            "reference": SCT_ID + ROOT,
            "properties": concept_properties,
            "constraints": {
                "key_Concept": {"type": "KEY", "properties": ["uri"], "name": "uri_Concept_key"},
                "exists_Concept_sctid": {"type": "EXISTS", "properties": ["sctid"], "name": "sctid_Concept_exists"},
                "exists_Concept_fsn": {"type": "EXISTS", "properties": ["fsn"], "name": "fsn_Concept_exists"},
            },
            "extensions": {"custom": {"sctid": ROOT, "area": list(AREAS)[-1], "count": edition.concepts}},
        }
    }

    def area_of(code):
        top = labels[code]["top"] or code
        return next(area for area, codes in AREAS.items() if top in codes)

    for code, meta in labels.items():
        top = meta["top"]
        kind = (
            f"A concept of the {meta['name']} top-level hierarchy of SNOMED CT."
            if top is None
            else (
                f"A concept of the {meta['name']} reference set, a domain of the concept model within "
                f"{labels[top]['name']}."
                if meta.get("refset")
                else f"A concept of the {meta['name']} sub-hierarchy, a domain of the concept model within "
                f"{labels[top]['name']}."
            )
        )
        # A hierarchy is shown by the concepts directly below it, a reference set by some of its members.
        examples = edition.server.members(f"^ {code}" if meta.get("refset") else f"<! {code}", 4)
        below = "including" if meta.get("refset") else "with children such as"
        node = {
            "labels": {"identifier": meta["label"], "implied": ["Concept" if top is None else labels[top]["label"]]},
            "description": describe(
                kind,
                f"Holds {meta['count']:,} concepts"
                + (f", {below} {', '.join(name for _, name in examples)}." if examples else "."),
            ),
            "reference": SCT_ID + code,
            "properties": {"uri": concept_properties["uri"]},
            "constraints": {f"key_{meta['label']}": {
                "type": "KEY", "properties": ["uri"], "name": f"uri_{meta['label']}_key"}},
            "extensions": {"custom": {
                "sctid": code,
                "area": area_of(code),
                "count": meta["count"],
                **({"domain": True} if code in dict(edition.domains) else {}),
            }},
        }
        nodes[meta["label"]] = node

    # The data attributes held on the nodes of their domain, rather than in a role group with an ingredient.
    for a, value in edition.values.items():
        if value["with_ingredient"]:
            continue
        for d in value["domains"]:
            nodes[labels[d]["label"]]["properties"][lower_camel(edition.attributes[a])] = {
                "type": value["type"],
                "name": lower_camel(edition.attributes[a]),
                "description": f"The {re.sub(r'^has ', '', edition.attributes[a].lower())} of the "
                f"{labels[d]['name'].lower()}, a "
                f"concrete value held by {edition.used[a]:,} concepts.",
                "reference": SCT_ID + a,
            }

    relationships = {
        "Concept_IS_A_Concept": {
            "type": "IS_A",
            "from": {"node": "Concept"},
            "to": {"node": "Concept"},
            "description": describe(
                "A more general concept the concept is a kind of, from the edition's inferred is-a relationships.",
                "Every concept but the root has at least one parent, and many have more than one, so each top-level "
                "hierarchy is a graph rather than a tree, e.g. an appendectomy is both an operation on the appendix "
                "and a partial excision of the large intestine.",
            ),
            "reference": SCT_ID + IS_A,
            "extensions": {"custom": {"sctid": IS_A, "hierarchy": True, "links": edition.concepts - 1}},
        }
    }

    group = {
        "type": "INTEGER",
        "name": "group",
        "description": "The role group of the attribute in the concept's definition: 0 when it stands alone, and "
        "otherwise a number the attributes grouped with it share, e.g. a finding site and the morphology found "
        "there.",
        "reference": GUIDE,
    }
    strengths = {
        lower_camel(edition.attributes[a]): {
            "type": value["type"],
            "name": lower_camel(edition.attributes[a]),
            "description": f"The {re.sub(r'^has ', '', edition.attributes[a].lower())} of the ingredient: a "
            "concrete value of the role group the clinical drug's precise active ingredient is in, read with the "
            "unit of the same group.",
            "reference": SCT_ID + a,
        }
        for a, value in edition.values.items()
        if value["with_ingredient"]
    }
    for (d, a, r), link in sorted(edition.links.items(), key=lambda x: (edition.attributes[x[0][1]], x[0])):
        kind = rel_type(edition.attributes[a])
        source, target = labels[d]["label"], labels[r]["label"]
        examples = "; ".join(f"{source} → {value}" for source, value in link["examples"])
        properties = {"group": group}
        if a == PRECISE_INGREDIENT:
            properties.update(strengths)
        relationships[f"{source}_{kind}_{target}"] = {
            "type": kind,
            "from": {"node": source},
            "to": {"node": target},
            "description": describe(
                MEANINGS.get(a, f"The concept model attribute '{edition.attributes[a]}', from a {labels[d]['name']} "
                f"concept to a {labels[r]['name']} concept."),
                f"Held by {link['concepts']:,} {labels[d]['name']} concepts, with {link['values']:,} distinct values "
                f"in {labels[r]['name']}" + (f", e.g. {examples}." if examples else "."),
            ),
            "reference": SCT_ID + a,
            "properties": properties,
            "extensions": {"custom": {"sctid": a, "concepts": link["concepts"], "values": link["values"]}},
        }

    return {
        "schema": SCHEMA,
        "version": edition.version,
        "id": "snomed-ct",
        "name": f"SNOMED CT International Edition {edition.version}",
        "description": (
            "SNOMED CT, the clinical terminology maintained by SNOMED International (https://www.snomed.org), from "
            f"its International Edition of {edition.version}. Its {edition.concepts:,} active concepts describe "
            "clinical ideas: findings and disorders, procedures, body structures, organisms, substances, products "
            "and the qualifiers that refine them, arranged by is-a links into nineteen top-level hierarchies and "
            "defined by attribute relationships to one another. As each concept is data of a knowledge base rather "
            "than a schema, the model describes the graph that holds them: a Concept node for every concept, a "
            "label for each top-level hierarchy and for each domain of the Machine Readable Concept Model (MRCM) "
            "below one, IS_A for the hierarchy, and a relationship for each attribute of the MRCM, e.g. "
            "FINDING_SITE or CAUSATIVE_AGENT, between the labels its concepts and values fall in. Generated from "
            "the International Edition on the FHIR terminology server tx.fhir.org, queried with the Expression "
            "Constraint Language, with the domains and ranges of the attributes read from the concepts' inferred "
            "relationships. Inactive concepts are left out."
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


def simplified_properties(source, name, examples):
    """The properties every node of the simplified ontology has, from the full model's Concept."""
    return {
        "uri": {"source": "Concept.uri", "key": True, "description": f"The URI of the {name}."},
        "sctid": {
            "source": "Concept.sctid",
            "required": True,
            "description": f"The SNOMED CT identifier of the {name}, e.g. {examples}.",
        },
        "name": {
            "source": "Concept.preferredTerm",
            "required": True,
            "description": f"The preferred term of the {name}.",
        },
        "fsn": {"source": "Concept.fsn", "description": "The fully specified name, ending in its semantic tag."},
        "kind": {
            "source": ["Concept.semanticTag", *source],
            "description": f"The semantic tag of the {name}, which says what kind it is.",
        },
    }


# The simplified ontology, which ../../simplify.py builds into simplified/: the findings, procedures and products a
# clinical record codes, and the body structures, organisms, substances and qualifiers that define them. The
# top-level hierarchies a user meets first become nodes, their sub-hierarchies a kind, and the attributes the few
# relationships that carry most of SNOMED CT's definitions.
SIMPLIFIED = {
    "name": "SNOMED CT International Edition, simplified",
    "description": (
        "A simplified view of SNOMED CT as a property graph: the findings and disorders, procedures and medicinal "
        "products a clinical record codes, each a kind of more general ones, and what defines them: the body "
        "structures findings are at and procedures act on, the organisms and substances that cause findings, "
        "the substances products contain and at what strength, and the qualifiers such as methods, processes and "
        "dose forms that refine them. Sub-hierarchies become a kind, and the strength and unit of an ingredient "
        "are values on its link rather than nodes of their own. Derived from the full SNOMED CT ontology in the "
        "folder above, which every node, property and relationship cites."
    ),
    "nodes": {
        "Finding": {
            "source": ["ClinicalFinding", "Disease"],
            "description": "A clinical finding or disorder, e.g. cholera, fever or a fracture of the femur.",
            "area": "Findings and procedures",
            "properties": simplified_properties(["ClinicalFinding", "Disease"], "finding", "63650001 for cholera"),
        },
        "Procedure": {
            "source": ["Procedure", "EvaluationProcedure"],
            "description": "An activity performed in providing health care, e.g. an appendectomy or a blood test.",
            "area": "Findings and procedures",
            "properties": simplified_properties(
                ["Procedure", "EvaluationProcedure"], "procedure", "80146002 for appendectomy"
            ),
        },
        "Product": {
            "source": "PharmaceuticalBiologicProduct",
            "description": (
                "A medicinal or other pharmaceutical product, from what it contains, e.g. irbesartan-containing "
                "product, to a clinical drug of a precise strength and dose form, e.g. irbesartan 300 mg oral "
                "tablet."
            ),
            "area": "Products and substances",
            "properties": {
                **simplified_properties(
                    ["PharmaceuticalBiologicProduct"], "product", "318970006 for irbesartan 300 mg oral tablet"
                ),
                "unitOfPresentation": {
                    "source": "PharmaceuticalBiologicProduct_HAS_UNIT_OF_PRESENTATION_QualifierValue",
                    "description": "The unit the product is presented in, e.g. tablet or vial.",
                },
            },
        },
        "Substance": {
            "source": "Substance",
            "description": "A chemical or biological substance, e.g. irbesartan, a toxin or an allergen.",
            "area": "Products and substances",
            "properties": simplified_properties(["Substance"], "substance", "386877005 for irbesartan"),
        },
        "BodyStructure": {
            "source": ["BodyStructure", "AnatomicalStructure", "LateralizableBodyStructure"],
            "description": (
                "A normal or abnormal structure of the body, e.g. the appendix, the intestine, or a morphologic "
                "abnormality such as an ulcer or a transudate."
            ),
            "area": "Anatomy and organisms",
            "properties": simplified_properties(
                ["BodyStructure", "AnatomicalStructure", "LateralizableBodyStructure"],
                "body structure",
                "66754008 for the appendix",
            ),
        },
        "Organism": {
            "source": "Organism",
            "description": "An organism, e.g. Vibrio cholerae, a virus or a parasite.",
            "area": "Anatomy and organisms",
            "properties": simplified_properties(["Organism"], "organism", "75953000 for Vibrio cholerae"),
        },
        "Qualifier": {
            "source": ["QualifierValue", "PharmaceuticalDoseForm", "BasicDoseForm"],
            "description": (
                "A value that refines a definition, e.g. an action such as excision, a process such as an "
                "infectious process, or a dose form such as oral tablet."
            ),
            "area": "Qualifiers",
            "properties": simplified_properties(
                ["QualifierValue", "PharmaceuticalDoseForm", "BasicDoseForm"],
                "qualifier",
                "129304002 for excision",
            ),
        },
    },
    "relationships": [
        {
            "type": "IS_A",
            "from": "Finding",
            "to": "Finding",
            "source": "Concept_IS_A_Concept",
            "description": "A more general finding this finding is a kind of.",
        },
        {
            "type": "IS_A",
            "from": "Procedure",
            "to": "Procedure",
            "source": "Concept_IS_A_Concept",
            "description": "A more general procedure this procedure is a kind of.",
        },
        {
            "type": "IS_A",
            "from": "Product",
            "to": "Product",
            "source": "Concept_IS_A_Concept",
            "description": "A more general product this product is a kind of.",
        },
        {
            "type": "FINDING_SITE",
            "from": "Finding",
            "to": "BodyStructure",
            "source": "ClinicalFinding_FINDING_SITE_BodyStructure",
            "description": "The body structure the finding is at, e.g. the intestine for cholera.",
        },
        {
            "type": "MORPHOLOGY",
            "from": "Finding",
            "to": "BodyStructure",
            "source": "ClinicalFinding_ASSOCIATED_MORPHOLOGY_BodyStructure",
            "description": "The structural change that characterises the finding, e.g. a transudate or an ulcer.",
        },
        {
            "type": "CAUSED_BY",
            "from": "Finding",
            "to": "Organism",
            "source": "ClinicalFinding_CAUSATIVE_AGENT_Organism",
            "description": "The organism that causes the finding, e.g. Vibrio cholerae for cholera.",
        },
        {
            "type": "CAUSED_BY",
            "from": "Finding",
            "to": "Substance",
            "source": "ClinicalFinding_CAUSATIVE_AGENT_Substance",
            "description": "The substance that causes the finding, e.g. a toxin or an allergen.",
        },
        {
            "type": "DUE_TO",
            "from": "Finding",
            "to": "Finding",
            "source": "ClinicalFinding_DUE_TO_ClinicalFinding",
            "description": "Another finding this finding is a consequence of.",
        },
        {
            "type": "PROCESS",
            "from": "Finding",
            "to": "Qualifier",
            "source": "ClinicalFinding_PATHOLOGICAL_PROCESS_QualifierValue",
            "description": "The pathological process underlying the finding, e.g. an infectious process.",
        },
        {
            "type": "SITE",
            "from": "Procedure",
            "to": "BodyStructure",
            "source": [
                "Procedure_PROCEDURE_SITE_DIRECT_BodyStructure",
                "Procedure_PROCEDURE_SITE_INDIRECT_BodyStructure",
                "Procedure_PROCEDURE_SITE_BodyStructure",
            ],
            "description": "The body structure the procedure acts on, e.g. the appendix for an appendectomy.",
        },
        {
            "type": "METHOD",
            "from": "Procedure",
            "to": "Qualifier",
            "source": "Procedure_METHOD_QualifierValue",
            "description": "The action the procedure performs, e.g. excision.",
        },
        {
            "type": "SUBSTANCE",
            "from": "Procedure",
            "to": "Substance",
            "source": ["Procedure_DIRECT_SUBSTANCE_Substance", "Procedure_USING_SUBSTANCE_Substance"],
            "description": "A substance the procedure acts on or uses, e.g. the drug an injection administers.",
        },
        {
            "type": "HAS_INGREDIENT",
            "from": "Product",
            "to": "Substance",
            "source": [
                "PharmaceuticalBiologicProduct_HAS_ACTIVE_INGREDIENT_Substance",
                "PharmaceuticalBiologicProduct_HAS_PRECISE_ACTIVE_INGREDIENT_Substance",
            ],
            "description": "An active ingredient of the product, with its strength where the product is a clinical "
            "drug.",
            "properties": {
                "strength": {
                    "source": "PharmaceuticalBiologicProduct_HAS_PRECISE_ACTIVE_INGREDIENT_Substance",
                    "type": "FLOAT",
                    "description": "The amount of the ingredient per unit, e.g. 300 for 300 mg per tablet.",
                },
                "strengthUnit": {
                    "source": [
                        "PharmaceuticalBiologicProduct_HAS_PRESENTATION_STRENGTH_NUMERATOR_UNIT_QualifierValue",
                        "PharmaceuticalBiologicProduct_HAS_PRESENTATION_STRENGTH_DENOMINATOR_UNIT_QualifierValue",
                        "PharmaceuticalBiologicProduct_HAS_CONCENTRATION_STRENGTH_NUMERATOR_UNIT_QualifierValue",
                        "PharmaceuticalBiologicProduct_HAS_CONCENTRATION_STRENGTH_DENOMINATOR_UNIT_QualifierValue",
                    ],
                    "description": "The unit of the strength, e.g. mg/tablet or mg/mL.",
                },
            },
        },
        {
            "type": "DOSE_FORM",
            "from": "Product",
            "to": "Qualifier",
            "source": "PharmaceuticalBiologicProduct_HAS_MANUFACTURED_DOSE_FORM_PharmaceuticalDoseForm",
            "description": "The dose form the product is manufactured in, e.g. oral tablet.",
        },
    ],
}


def main():
    edition = Edition(Server(sys.argv[1] if len(sys.argv) > 1 else None))
    model = build(edition)
    out = Path(__file__).parent
    (out / "model.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    (out / "model.yaml").write_text(yaml(model) + "\n")
    print(f"SNOMED CT {edition.edition}: {edition.concepts:,} active concepts")
    print(f"{len(model['nodes'])} nodes, {len(model['relationships'])} relationships")
    if SIMPLIFIED:
        sys.path.insert(0, str(out.resolve().parents[1]))  # simplify.py, shared by every standard
        import simplify

        simplify.write(model, SIMPLIFIED, out)
    unused = sorted(name for code, name in edition.attributes.items() if not edition.used[code])
    print(f"not kept, MRCM attributes no concept uses: {len(unused)} ({', '.join(unused[:8])}…)")
    if edition.unlisted:
        print(f"not kept, attributes the MRCM doesn't list: {', '.join(sorted(edition.unlisted.values()))}")


if __name__ == "__main__":
    main()
