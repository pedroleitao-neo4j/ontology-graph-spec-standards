#!/usr/bin/env python3
"""Generates the CASE 1.5.0 ontology from the official CASE and UCO Turtle files.

Usage: python3 generate.py [path/to/CASE-1.5.0.zip | path/to/CASE] [path/to/UCO-1.5.0.zip | path/to/UCO]

CASE extends UCO 1.5.0, so both are read; without paths, the 1.5.0 releases are downloaded from GitHub. Reading and
building reuse the UCO generator in ../UCO. Writes model.json and model.yaml next to this script. Uses only the
Python standard library.
"""

import importlib.util
import sys
from pathlib import Path

SOURCE_URL = "https://github.com/casework/CASE/archive/refs/tags/1.5.0.zip"
CASE = "https://ontology.caseontology.org/case/"

# The UCO generator, which CASE builds on; loaded without leaving a __pycache__ in ../UCO.
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("uco_generate", Path(__file__).resolve().parent.parent / "UCO" / "generate.py")
uco = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uco)

META = {
    "schema": uco.SCHEMA,
    "version": "1.5.0",
    "id": "case-1.5.0",
    "name": "CASE 1.5.0",
    "description": (
        "The Cyber-investigation Analysis Standard Expression (CASE) 1.5.0, published by the CASE Community "
        "(https://caseontology.org/) under the Linux Foundation's Cyber Domain Ontology project. CASE is the "
        "investigation profile of the Unified Cyber Ontology (UCO): it adds what a cyber investigation records "
        "around UCO's observables and actions, namely the investigation itself and its authorizations, the "
        "investigative actions performed and the actions they were informed by, provenance records that track "
        "exhibits through their chain of custody, and the roles of the people involved (investigator, examiner, "
        "attorney, subject). Generated from the 1.5.0 release Turtle files of CASE "
        "(https://github.com/casework/CASE, tag 1.5.0) and UCO 1.5.0, which CASE imports: each CASE class is a "
        "node, along with the UCO classes CASE classes extend or point at, each SHACL property shape a property or, "
        "for an object-valued property, a relationship, and each superclass an implied label."
    ),
}


def closure(onto, classes):
    """The classes, with every superclass of each, transitively."""
    out, todo = set(), list(classes)
    while todo:
        iri = todo.pop()
        if iri not in out:
            out.add(iri)
            todo += onto.supertypes(iri)
    return out


def targets(onto, iri):
    """The classes a class's object-valued property shapes point at, as the UCO generator resolves them."""
    out = set()
    for path, bodies in onto.shapes(iri).items():
        field = onto.field(iri, path, bodies)
        if field["classes"] or field["kinds"] & {"IRI", "BlankNodeOrIRI"}:
            out |= set(field["classes"] or [v[1] for v in onto.values(path, uco.RANGE) if v[1] in onto.classes])
    return out


# The simplified ontology, which ../../simplify.py builds into simplified/: an investigation, authorised by warrants
# and consents, is a chain of actions performed by people in their roles, acting on evidence with tools, and the
# provenance records that carry the evidence's chain of custody. Roles and the kinds of action are properties rather
# than labels, and UCO's generic UcoObject becomes Evidence and Tool.
ROLES = ["Investigator", "Examiner", "Subject", "Attorney"]
ACTIONS = [
    "InvestigativeAction", "Action", "ExaminerActionLifecycle", "SubjectActionLifecycle", "VictimActionLifecycle",
]

SIMPLIFIED = {
    "name": "CASE 1.5.0, simplified",
    "description": (
        "A simplified view of CASE 1.5.0, the Cyber-investigation Analysis Standard Expression, as a property graph. "
        "An Investigation is authorised by Authorizations, such as warrants and consents, and includes the Actions "
        "taken in it: each performed by a Person in a role — investigator, examiner, subject or attorney — "
        "acting on Evidence with Tools, producing more evidence, and informed by the actions before it. "
        "ProvenanceRecords give the evidence its exhibit numbers and carry its chain of custody. Roles and the kinds of action are "
        "properties rather than labels, and UCO's generic objects are split into the evidence an investigation "
        "handles and the tools it uses. Derived from the full CASE ontology in the folder above, which every node, "
        "property and relationship cites."
    ),
    "nodes": {
        "Investigation": {
            "source": ["Investigation", "ContextualCompilation"],
            "area": "Investigation",
            "properties": {
                "uri": {"source": "Investigation.uri", "key": True, "description": "The IRI of the investigation."},
                "name": {"source": "UcoObject.name", "required": True, "description": "What it is called."},
                "form": {"source": "Investigation.investigationForm"},
                "status": {"source": "Investigation.investigationStatus"},
                "focus": {"source": "Investigation.focus"},
                "description": {
                    "source": "UcoObject.description",
                    "type": "STRING",
                    "description": "What the investigation is about.",
                },
                "startTime": {"source": "Investigation.startTime"},
                "endTime": {"source": "Investigation.endTime"},
            },
        },
        "Authorization": {
            "source": ["Authorization"],
            "area": "Investigation",
            "properties": {
                "uri": {"source": "Authorization.uri", "key": True, "description": "The IRI of the authorisation."},
                "name": {"source": "UcoObject.name", "description": "What the authorisation is."},
                "type": {"source": "Authorization.authorizationType", "required": True},
                "identifier": {
                    "source": "Authorization.authorizationIdentifier",
                    "type": "STRING",
                    "description": "The identifier of the authorisation, e.g. a warrant number.",
                },
                "startTime": {"source": "Authorization.startTime"},
                "endTime": {"source": "Authorization.endTime"},
            },
        },
        "Person": {
            "source": ["Role", *ROLES],
            "description": (
                "A person taking part in an investigation, in the role CASE gives them: the investigator, a forensic "
                "examiner, the subject or an attorney."
            ),
            "area": "People",
            "properties": {
                "uri": {"source": "Role.uri", "key": True, "description": "The IRI of the person in their role."},
                "name": {"source": "UcoObject.name", "required": True, "description": "Who the person is."},
                "role": {
                    "source": ROLES,
                    "one_of": ROLES,
                    "required": True,
                    "description": "The role the person plays in the investigation.",
                },
            },
        },
        "Action": {
            "source": ["Action", *ACTIONS, "ActionLifecycle"],
            "description": (
                "Something done: an investigative action, such as seizing a device or imaging a disk; an action "
                "under investigation, such as the subject sending an email; or an action lifecycle, which groups "
                "the actions of one party as steps."
            ),
            "area": "Actions",
            "properties": {
                "uri": {"source": "Action.uri", "key": True, "description": "The IRI of the action."},
                "name": {"source": "UcoObject.name", "required": True, "description": "What the action was."},
                "kind": {
                    "source": ACTIONS,
                    "one_of": ACTIONS,
                    "required": True,
                    "description": (
                        "What the action is: InvestigativeAction, an action taken in the investigation; Action, an "
                        "action it investigates; or an action lifecycle, from the examiner's, subject's or victim's "
                        "point of view."
                    ),
                },
                "status": {"source": "Action.actionStatus"},
                "startTime": {"source": "Action.startTime"},
                "endTime": {"source": "Action.endTime"},
                "count": {"source": "Action.actionCount"},
            },
        },
        "ProvenanceRecord": {
            "source": ["ProvenanceRecord"],
            "area": "Evidence",
            "properties": {
                "uri": {"source": "ProvenanceRecord.uri", "key": True, "description": "The IRI of the record."},
                "name": {"source": "UcoObject.name", "description": "What the record is of."},
                "exhibitNumber": {"source": "ProvenanceRecord.exhibitNumber", "required": True},
                "rootExhibitNumber": {"source": "ProvenanceRecord.rootExhibitNumber"},
            },
        },
        "Evidence": {
            "source": ["UcoObject"],
            "description": (
                "Something the investigation handles: a device, a disk image or extraction, a file, a message, a log "
                "or a report. In CASE, any UCO object, usually an observable with its facets."
            ),
            "area": "Evidence",
            "properties": {
                "uri": {"source": "UcoObject.uri", "key": True, "description": "The IRI of the object."},
                "name": {"source": "UcoObject.name", "required": True, "description": "What the object is."},
                "description": {
                    "source": "UcoObject.description",
                    "type": "STRING",
                    "description": "A description of the object.",
                },
            },
        },
        "Tool": {
            "source": ["UcoObject", "Action_INSTRUMENT_UcoObject"],
            "description": "Software or hardware used to perform an action, e.g. a forensic imaging tool.",
            "area": "Evidence",
            "properties": {
                "uri": {"source": "UcoObject.uri", "key": True, "description": "The IRI of the tool."},
                "name": {"source": "UcoObject.name", "required": True, "description": "The tool and its version."},
            },
        },
    },
    "relationships": [
        {
            "type": "AUTHORIZED_BY",
            "from": "Investigation",
            "to": "Authorization",
            "source": "Investigation_RELEVANT_AUTHORIZATION_Authorization",
            "description": "An authorisation the investigation relies on, e.g. a warrant.",
        },
        *(
            {
                "type": "INCLUDES",
                "from": "Investigation",
                "to": node,
                "source": "ContextualCompilation_OBJECT_UcoObject",
                "description": f"{what} that is part of the investigation.",
            }
            for node, what in (
                ("Action", "An action"),
                ("Person", "A person"),
                ("ProvenanceRecord", "A provenance record"),
                ("Evidence", "Evidence"),
            )
        ),
        {
            "type": "PERFORMED_BY",
            "from": "Action",
            "to": "Person",
            "source": "Action_PERFORMER_UcoObject",
            "description": "The person who performed the action.",
        },
        {
            "type": "INVOLVES",
            "from": "Action",
            "to": "Person",
            "source": "Action_PARTICIPANT_UcoObject",
            "description": "Another person who took part in the action.",
        },
        *(
            {
                "type": rtype,
                "from": "Action",
                "to": node,
                "source": source,
                "description": description,
            }
            for node in ("Evidence", "ProvenanceRecord", "Authorization")
            for rtype, source, description in (
                ("ACTED_ON", "Action_OBJECT_UcoObject", "What the action was performed on."),
                ("PRODUCED", "Action_RESULT_UcoObject", "What the action produced."),
            )
        ),
        {
            "type": "USED",
            "from": "Action",
            "to": "Tool",
            "source": "Action_INSTRUMENT_UcoObject",
            "description": "A tool used to perform the action.",
        },
        {
            "type": "REPORTED_ERROR",
            "from": "Action",
            "to": "Evidence",
            "source": "Action_ERROR_UcoObject",
            "description": "A record of an error the action met, e.g. the log of a failed extraction.",
        },
        {
            "type": "INFORMED_BY",
            "from": "Action",
            "to": "Action",
            "source": "InvestigativeAction_WAS_INFORMED_BY_InvestigativeAction",
            "description": "An earlier action that led to this one, e.g. the seizure an examination follows.",
        },
        {
            "type": "HAS_STEP",
            "from": "Action",
            "to": "Action",
            "source": "Action_SUBACTION_Action",
            "description": "An action that is a step of the action or lifecycle.",
        },
        {
            "type": "RECORDS",
            "from": "ProvenanceRecord",
            "to": "Evidence",
            "source": "ContextualCompilation_OBJECT_UcoObject",
            "description": "The evidence the provenance record is for, under its exhibit number.",
        },
    ],
}


def main():
    case_source = Path(sys.argv[1]) if len(sys.argv) > 1 else uco.download(SOURCE_URL, "CASE-1.5.0.zip")
    uco_source = Path(sys.argv[2]) if len(sys.argv) > 2 else uco.download(uco.SOURCE_URL, "UCO-1.5.0.zip")
    files = [
        *uco.ontology_files(case_source, "investigation"),
        *uco.ontology_files(case_source, "vocabulary"),
        *uco.ontology_files(uco_source, "uco"),
        *uco.ontology_files(uco_source, "co"),
    ]
    onto = uco.Ontology(uco.read_graph(files), (uco.UCO, CASE))

    # The CASE classes, the UCO classes they extend, and the UCO classes their relationships point at, with
    # theirs. UCO classes keep their properties, and their relationships to classes in the model; the rest of UCO
    # is in ../UCO.
    own = {iri for iri in onto.classes if iri.startswith(CASE)}
    include = closure(onto, own)
    include |= closure(onto, {t for iri in own for t in targets(onto, iri)})
    onto.dropped.clear()  # reported once, by build

    model, left_out = uco.build(onto, include, META, lambda iri: "CASE" if iri.startswith(CASE) else "UCO")
    out = Path(__file__).parent
    uco.write(model, out)
    uco.report(onto, left_out)
    sys.path.insert(0, str(out.resolve().parents[1]))  # simplify.py, shared by every standard
    import simplify

    simplify.write(model, SIMPLIFIED, out)


if __name__ == "__main__":
    main()
