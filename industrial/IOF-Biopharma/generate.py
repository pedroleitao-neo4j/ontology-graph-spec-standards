#!/usr/bin/env python3
"""Generates the IOF Biopharma ontology from the IOF ontology repository.

Usage: python3 generate.py [path/to/iof/ontology]

The entry modules are the Biopharma modules the Industrial Ontologies Foundry (IOF) lists as production in
biopharma/AboutIOFProd.rdf, at the commit of the repository's Release_202603 tag. Their owl:imports, followed to
the full closure, add IOF Core, Supply Chain and Certification, the Basic Formal Ontology (BFO 2020) and the IOF
annotation vocabulary. Reading and building reuse the IOF generator in ../IOF; of the modules Biopharma imports,
the model keeps the classes Biopharma classes extend, point at or require, with theirs. The rest of them is in
../IOF. Writes model.json and model.yaml next to this script. Uses only the Python standard library.
"""

import importlib.util
import json
import sys
from pathlib import Path

# The IOF generator, which Biopharma builds on; loaded without leaving a __pycache__ in ../IOF.
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("iof_generate", Path(__file__).resolve().parent.parent / "IOF" / "generate.py")
iof = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(iof)

# The release's list of the Biopharma modules at production maturity: the owl:imports of this module.
PRODUCTION = "biopharma/AboutIOFProd.rdf"

# The modules Biopharma imports from the rest of the IOF, whose classes are kept only as far as Biopharma needs them.
BASE = {"BFO", "Core", "SupplyChain", "Certification", "AnnotationVocabulary"}

# The area each module places its terms in, for extensions.custom.area and the diagram's four colours.
AREAS = {
    **{module: "BFO and IOF Core" for module in BASE},
    "ReferenceOntologyCandidates": "BFO and IOF Core",
    "BiopharmaMaterial": "Materials and molecular entities",
    "MolecularEntity": "Materials and molecular entities",
    "BiopharmaMaterialProcurementAndStorage": "Materials and molecular entities",
    "BiopharmaEquipment": "Equipment, organization and recipes",
    "ManufacturingSystemOrganization": "Equipment, organization and recipes",
    "Recipe": "Equipment, organization and recipes",
    "BiopharmaAgent": "Equipment, organization and recipes",
    "BiopharmaManufacturingExecution": "Processes, parameters and control",
    "BiopharmaParameter": "Processes, parameters and control",
    "BiopharmaMonitoringAndControl": "Processes, parameters and control",
    "TargetsLimitsRanges": "Processes, parameters and control",
    "BiopharmaReferenceOntologyAttributes": "Processes, parameters and control",
}

META = {
    "schema": iof.SCHEMA,
    "version": "202603",
    "id": "iof-biopharma-202603",
    "name": "IOF Biopharma",
    "description": (
        "The Biopharma reference ontology of the Industrial Ontologies Foundry (IOF), developed by the IOF under the "
        "Open Applications Group (https://spec.industrialontologies.org) and licensed under MIT, from Release "
        "202603: the thirteen modules the release lists at production maturity. They describe the manufacture of "
        "biopharmaceuticals: materials such as culture media, buffers, cell lines and drug substances, and the "
        "molecular entities they're made of; bioreactors, chromatography systems and other equipment, organized "
        "into the ISA-88 and ISA-95 physical hierarchy of sites, areas, process cells, units and modules; general, "
        "master and control recipes; the upstream, downstream and fill-finish processes that execute them; process "
        "parameters, quality attributes and the targets, limits and ranges that bound them; monitoring, sampling "
        "and control; and material procurement and storage. Built on IOF Core and the Basic Formal Ontology (BFO "
        "2020), with Supply Chain and Certification, which the closure of their owl:imports adds; of those, the "
        "classes Biopharma extends, points at or requires are kept. Each class is a node, each object property a "
        "relationship from its domain to its range (one direction per inverse pair), each datatype property a "
        "property, each class restriction a count, and each superclass an implied label."
    ),
}


def entry_modules(source):
    """The IRIs of the production Biopharma modules, from the release's AboutIOFProd module."""
    graph = iof.parse_rdfxml(source.read(PRODUCTION), "about_")
    ontology = next(s for s, po in graph.items() if ("iri", iof.OWL + "Ontology") in po.get(iof.TYPE, []))
    return sorted(v[1] for v in graph[ontology].get(iof.OWL + "imports", []) if v[0] == "iri" and "/biopharma/" in v[1])


def prune(model):
    """Keeps the Biopharma nodes and, of the imported modules, the nodes they need: their supertypes, the ends of
    their relationships, and, for every kept node, the other end of each relationship it's required to have, with
    the supertypes of each. Relationships are kept where both ends are. Returns the number of nodes left out."""
    nodes, relationships = model["nodes"], model["relationships"]

    def with_supertypes(names):
        out, todo = set(), list(names)
        while todo:
            name = todo.pop()
            if name not in out:
                out.add(name)
                todo += nodes[name]["labels"].get("implied", [])
        return out

    def required(end):
        return bool(end.get("min_count") or end.get("count"))

    own = {name for name, node in nodes.items() if node["extensions"]["custom"]["module"] not in BASE}
    keep = with_supertypes(
        own | {r[e]["node"] for r in relationships.values() if {r["from"]["node"], r["to"]["node"]} & own for e in ("from", "to")}
    )
    while True:
        needed = {r["to"]["node"] for r in relationships.values() if r["from"]["node"] in keep and required(r["from"])}
        needed |= {r["from"]["node"] for r in relationships.values() if r["to"]["node"] in keep and required(r["to"])}
        added = with_supertypes(needed) - keep
        if not added:
            break
        keep |= added

    left_out = len(nodes) - len(keep)
    model["nodes"] = {name: node for name, node in nodes.items() if name in keep}
    model["relationships"] = {
        rid: r for rid, r in relationships.items() if r["from"]["node"] in keep and r["to"]["node"] in keep
    }
    for node in model["nodes"].values():
        custom = node["extensions"]["custom"]
        if "disjointWith" in custom:
            custom["disjointWith"] = [name for name in custom["disjointWith"] if name in keep]
            if not custom["disjointWith"]:
                del custom["disjointWith"]
    return left_out


# The simplified ontology, which ../../simplify.py builds into simplified/: a batch follows a recipe, runs as process
# steps in the plant's equipment, turns materials into others, and is controlled by the parameters and quality
# attributes a control strategy specifies. The kinds of equipment, step and material are properties rather than
# labels; identifiers, catalog and lot numbers, functions, operating modes, setpoints and limits are values on the
# nodes; and the BFO roles, functions and value expressions in between are left out.
SIMPLIFIED = {
    "name": "IOF Biopharma, simplified",
    "description": (
        "A simplified view of the IOF Biopharma ontology as a property graph: the manufacture of a biopharmaceutical "
        "batch as a process engineer describes it. An Organization owns the plant's Equipment, arranged in the "
        "ISA-95 hierarchy of site, area, process cell and unit, and employs the People who operate it. A Batch "
        "follows a Recipe and runs as ProcessSteps, from seed train to capture, that use the equipment, consume and "
        "produce Materials such as cell lines, culture media and harvested fluid, and measure Attributes. A Plan, "
        "e.g. a control strategy, specifies the critical process parameters and quality attributes, with their "
        "setpoints and limits, and a Certificate attests to the quality of a material lot. Kinds are properties "
        "rather than labels, identifiers and values sit on the nodes, and the BFO roles, functions, value expressions "
        "and specifications between them are left out. Derived from the full IOF Biopharma ontology in the folder "
        "above, which every node, property and relationship cites."
    ),
    "nodes": {
        "Organization": {
            "source": ["Organization", "BusinessOrganization", "Enterprise", "OrganizationIdentifier"],
            "description": "A company or other organization that owns a plant and employs its people.",
            "area": "Organization and plant",
            "properties": {
                "uri": {"source": "Organization.uri", "key": True, "description": "The IRI of the organization."},
                "name": {"required": True, "description": "What the organization is called."},
                "identifier": {
                    "source": ["OrganizationIdentifier_DESIGNATES_Organization", "OrganizationIdentifier"],
                    "description": "An identifier of the organization, e.g. its LEI.",
                },
            },
        },
        "Person": {
            "source": ["Person", "ManufacturingOperator", "ManufacturingOperatorRole"],
            "description": "A person who works for an organization, e.g. a manufacturing operator.",
            "area": "Organization and plant",
            "properties": {
                "uri": {"source": "Person.uri", "key": True, "description": "The IRI of the person."},
                "name": {"required": True, "description": "The person's name."},
                "role": {
                    "source": ["Person_HAS_ROLE_ManufacturingOperatorRole", "ManufacturingOperatorRole"],
                    "description": "The part the person plays in manufacturing, e.g. manufacturing operator.",
                },
            },
        },
        "Equipment": {
            "source": [
                "PhysicalSite", "PhysicalArea", "WorkCenter", "ProcessCell", "ProductionUnit", "WorkUnit",
                "PhysicalUnit", "PieceOfEquipment", "Bioreactor", "ProductionBioreactor", "BioreactorVessel",
            ],
            "description": (
                "A level of the plant's physical hierarchy, in the terms of ISA-95 and ISA-88: a site, an area, a "
                "process cell, a unit, or a piece of equipment such as a bioreactor, its vessel or a probe."
            ),
            "area": "Organization and plant",
            "properties": {
                "uri": {"source": "PieceOfEquipment.uri", "key": True, "description": "The IRI of the equipment."},
                "name": {"required": True, "description": "What the equipment is called, e.g. its tag."},
                "level": {
                    "source": ["PhysicalSite", "PhysicalArea", "ProcessCell", "PhysicalUnit", "PieceOfEquipment"],
                    "one_of": ["Site", "Area", "ProcessCell", "Unit", "Equipment"],
                    "required": True,
                    "description": "The level of the hierarchy it is at: Site, Area, ProcessCell, Unit or Equipment.",
                },
                "equipmentType": {
                    "source": ["ProductionBioreactor", "BioreactorVessel", "ProductionUnit"],
                    "description": "What kind of equipment it is, e.g. production bioreactor or pH probe.",
                },
                "workingVolumeLitres": {
                    "type": "FLOAT",
                    "description": "The working volume of a vessel or bioreactor, in litres.",
                },
                "capabilities": {
                    "source": [
                        "IndependentContinuant_HAS_CAPABILITY_Capability", "IndependentContinuant_HAS_FUNCTION_Function",
                    ],
                    "type": "LIST<STRING>",
                    "description": (
                        "What the equipment is designed or able to do, e.g. cell culture holding or cultivation "
                        "environment: its IOF functions and capabilities, by name."
                    ),
                },
            },
        },
        "Recipe": {
            "source": [
                "Recipe", "MasterRecipe", "ControlRecipe", "RecipeProceduralElement", "RecipeProcedure",
                "RecipeUnitProcedure", "RecipeOperation", "RecipePhase",
            ],
            "description": (
                "An ISA-88 recipe, or a procedural element of one: a master recipe for a product, the control recipe "
                "a batch is run by, and its procedure, unit procedures, operations and phases."
            ),
            "area": "Recipes and plans",
            "properties": {
                "uri": {"source": "Recipe.uri", "key": True, "description": "The IRI of the recipe or element."},
                "name": {"required": True, "description": "What the recipe or element is called."},
                "kind": {
                    "source": [
                        "MasterRecipe", "ControlRecipe", "RecipeProcedure", "RecipeUnitProcedure", "RecipeOperation",
                        "RecipePhase",
                    ],
                    "one_of": ["MasterRecipe", "ControlRecipe", "Procedure", "UnitProcedure", "Operation", "Phase"],
                    "required": True,
                    "description": "Whether it is a master or control recipe, or a procedure, unit procedure, operation or phase.",
                },
            },
        },
        "Plan": {
            "source": ["PlanSpecification", "ControlStrategy", "MonitoringPlan", "MaterialSamplingPlan"],
            "description": (
                "A plan the process follows other than a recipe: a control strategy, a monitoring or sampling plan, "
                "or a quality control plan."
            ),
            "area": "Recipes and plans",
            "properties": {
                "uri": {"source": "PlanSpecification.uri", "key": True, "description": "The IRI of the plan."},
                "name": {"required": True, "description": "What the plan is called."},
                "kind": {
                    "source": ["ControlStrategy", "MonitoringPlan", "MaterialSamplingPlan", "PlanSpecification"],
                    "one_of": ["ControlStrategy", "MonitoringPlan", "SamplingPlan", "QualityControlPlan"],
                    "required": True,
                    "description": "The kind of plan.",
                },
            },
        },
        "Batch": {
            "source": ["BatchRun", "BatchRunIdentification"],
            "description": "A batch run: one execution of a control recipe, making one batch of product.",
            "area": "Batches and process steps",
            "properties": {
                "uri": {"source": "BatchRun.uri", "key": True, "description": "The IRI of the batch run."},
                "batchId": {
                    "source": ["BatchRunIdentification_DESIGNATES_BatchRun", "BatchRunIdentification"],
                    "required": True,
                    "description": "The identifier of the batch, e.g. AB101-24-017.",
                },
                "product": {"description": "The product the batch makes, e.g. a monoclonal antibody."},
            },
        },
        "ProcessStep": {
            "source": [
                "PlannedProcess", "SeedTrain", "CellCultureExpansionProcess", "ProductionCultureProcess",
                "HarvestingProcess", "CaptureStep", "MonitoringProcess", "OfflineMonitoringProcess",
                "MaterialSamplingProcess", "MeasurementProcess", "AttestingProcess", "CertificateGrantingProcess",
            ],
            "description": (
                "A step of the process, upstream or downstream, e.g. the seed train, the production culture, the "
                "harvest or the capture step; or a monitoring, sampling, measurement or quality control step."
            ),
            "area": "Batches and process steps",
            "properties": {
                "uri": {"source": "PlannedProcess.uri", "key": True, "description": "The IRI of the step."},
                "name": {"required": True, "description": "What the step is called."},
                "kind": {
                    "source": [
                        "SeedTrain", "CellCultureExpansionProcess", "ProductionCultureProcess", "HarvestingProcess",
                        "CaptureStep", "MonitoringProcess", "MaterialSamplingProcess", "MeasurementProcess",
                        "AttestingProcess", "CertificateGrantingProcess",
                    ],
                    "one_of": [
                        "SeedTrain", "CellCultureExpansion", "ProductionCulture", "Harvest", "Capture", "Monitoring",
                        "Sampling", "Measurement", "Attesting", "CertificateGranting",
                    ],
                    "required": True,
                    "description": "The kind of step.",
                },
                "operatingMode": {
                    "source": [
                        "PlannedProcess_HAS_PROCESS_CHARACTERISTIC_FedBatchProcessOperatingMode",
                        "PlannedProcess_HAS_PROCESS_CHARACTERISTIC_PerfusionCultureProcessOperatingMode",
                        "PlannedProcess_HAS_PROCESS_CHARACTERISTIC_ContinuousProcessOperatingMode",
                    ],
                    "one_of": ["Batch", "FedBatch", "Perfusion", "Continuous"],
                    "description": "How a culture step is operated, e.g. FedBatch.",
                },
            },
        },
        "Material": {
            "source": [
                "MaterialEntity", "MaterialProduct", "ProductionCultureMedium", "CellLine", "CellBank",
                "WorkingCellBank", "CellCulture", "ProcessIntermediateMaterial", "ProteinAChromatographyMedium",
                "ChemicalSubstanceMaterial", "Antibody", "MaterialSample", "Lot",
            ],
            "description": (
                "A material of the process: a cell line or cell bank, a culture medium or one of its components, a "
                "cell culture, an intermediate such as harvested fluid, a chromatography resin, the product, or a "
                "sample. A material bought in carries its catalog and lot numbers."
            ),
            "area": "Materials and quality",
            "properties": {
                "uri": {"source": "MaterialEntity.uri", "key": True, "description": "The IRI of the material."},
                "name": {"required": True, "description": "What the material is called."},
                "kind": {
                    "source": [
                        "CellLine", "CellBank", "ProductionCultureMedium", "ChemicalSubstanceMaterial", "CellCulture",
                        "ProcessIntermediateMaterial", "ProteinAChromatographyMedium", "Antibody", "MaterialSample",
                    ],
                    "one_of": [
                        "CellLine", "CellBank", "CultureMedium", "ChemicalSubstance", "CellCulture",
                        "IntermediateMaterial", "ChromatographyMedium", "Product", "Sample",
                    ],
                    "required": True,
                    "description": "The kind of material.",
                },
                "catalogNumber": {
                    "source": ["CatalogNumber_CLASSIFIES_MaterialProduct", "CatalogNumber"],
                    "description": "The supplier's catalog number of a material product.",
                },
                "lotNumber": {
                    "source": ["LotIdentifier_DESIGNATES_Lot", "LotIdentifier"],
                    "description": "The number of the lot the material comes from.",
                },
            },
        },
        "Attribute": {
            "source": [
                "ProcessParameter", "CriticalProcessParameter", "QualityAttribute", "CriticalQualityAttribute", "PH",
                "ViableCellDensity", "CriticalProcessParameterSpecification", "CriticalQualityAttributeSpecification",
                "SetpointValueExpression", "NormalOperatingRangeValueExpression", "SpecificationLimitValueExpression",
            ],
            "description": (
                "Something of the process or a material that is controlled or measured: a process parameter such as "
                "culture pH, a quality attribute such as aggregate content, or a monitored attribute such as viable "
                "cell density; with its setpoint and limits."
            ),
            "area": "Materials and quality",
            "properties": {
                "uri": {"source": "ProcessParameter.uri", "key": True, "description": "The IRI of the attribute."},
                "name": {"required": True, "description": "What the attribute is, e.g. culture pH."},
                "kind": {
                    "source": ["CriticalProcessParameter", "ProcessParameter", "CriticalQualityAttribute", "QualityAttribute"],
                    "one_of": [
                        "CriticalProcessParameter", "ProcessParameter", "CriticalQualityAttribute", "QualityAttribute",
                        "MonitoredAttribute",
                    ],
                    "required": True,
                    "description": "Whether it is a (critical) process parameter, a (critical) quality attribute, or monitored only.",
                },
                "unit": {"description": "The unit its values are in, e.g. % or cells/mL."},
                "setpoint": {
                    "source": "SetpointValueExpression",
                    "type": "FLOAT",
                    "description": "The value the process is controlled to.",
                },
                "lowerLimit": {
                    "source": ["NormalOperatingRangeValueExpression", "SpecificationLimitValueExpression"],
                    "type": "FLOAT",
                    "description": "The lowest acceptable value: the bottom of the normal operating range, or a specification limit.",
                },
                "upperLimit": {
                    "source": ["NormalOperatingRangeValueExpression", "SpecificationLimitValueExpression"],
                    "type": "FLOAT",
                    "description": "The highest acceptable value: the top of the normal operating range, or a specification limit.",
                },
            },
        },
        "Certificate": {
            "source": ["Certificate", "CertificateOfAnalysis"],
            "description": "A certificate attesting to a material, e.g. a supplier's certificate of analysis for a lot.",
            "area": "Materials and quality",
            "properties": {
                "uri": {"source": "Certificate.uri", "key": True, "description": "The IRI of the certificate."},
                "name": {"required": True, "description": "What the certificate is called, e.g. its number."},
                "kind": {
                    "source": ["CertificateOfAnalysis", "CertificateOfConformance"],
                    "one_of": ["CertificateOfAnalysis", "CertificateOfConformance"],
                    "required": True,
                    "description": "The kind of certificate.",
                },
                "issued": {"type": "DATE", "description": "When the certificate was issued."},
            },
        },
    },
    "relationships": [
        {
            "type": "WORKS_FOR",
            "from": "Person",
            "to": "Organization",
            "source": [
                "Organization_HAS_MEMBER_PART_AT_SOME_TIME_Person", "MaterialEntity_ACTS_ON_BEHALF_OF_AT_SOME_TIME_GroupOfAgents",
            ],
            "description": "The organization the person works for, and acts on behalf of.",
        },
        {
            "type": "OWNS",
            "from": "Organization",
            "to": "Equipment",
            "source": "BusinessOrganization_OWNS_IndependentContinuant",
            "description": "A site, or other equipment, the organization owns.",
        },
        {
            "type": "HAS_PART",
            "from": "Equipment",
            "to": "Equipment",
            "source": [
                "PhysicalSite_HAS_MEMBER_PART_AT_SOME_TIME_PhysicalArea", "PhysicalArea_HAS_MEMBER_PART_AT_SOME_TIME_WorkCenter",
                "WorkCenter_HAS_MEMBER_PART_AT_SOME_TIME_PieceOfEquipment", "WorkUnit_MEMBER_PART_OF_AT_ALL_TIMES_WorkCenter",
                "Bioreactor_HAS_MEMBER_PART_AT_SOME_TIME_BioreactorVessel",
            ],
            "description": "The next level down the plant hierarchy, e.g. an area of a site, or the vessel of a bioreactor.",
        },
        {
            "type": "HAS_PART",
            "from": "Recipe",
            "to": "Recipe",
            "source": [
                "Continuant_HAS_CONTINUANT_PART_AT_ALL_TIMES_Continuant",
                "RecipeProcedure_HAS_CONTINUANT_PART_AT_ALL_TIMES_RecipeUnitProcedure",
                "RecipeUnitProcedure_HAS_CONTINUANT_PART_AT_ALL_TIMES_RecipeOperation",
                "RecipeOperation_HAS_CONTINUANT_PART_AT_ALL_TIMES_RecipePhase",
            ],
            "description": "A procedural element of the recipe, e.g. a unit procedure of a procedure.",
        },
        {
            "type": "PRESCRIBES",
            "from": "Recipe",
            "to": "Batch",
            "source": "Recipe_PRESCRIBES_BatchRun",
            "description": "The batch run the recipe prescribes.",
        },
        {
            "type": "PRESCRIBES",
            "from": "Recipe",
            "to": "ProcessStep",
            "source": "RecipeProceduralElement_PRESCRIBES_PlannedProcess",
            "description": "A step the recipe, or one of its elements, prescribes.",
        },
        {
            "type": "PRESCRIBES",
            "from": "Plan",
            "to": "ProcessStep",
            "source": ["PlanSpecification_PRESCRIBES_PlannedProcess", "MonitoringPlan_PRESCRIBES_MonitoringProcess"],
            "description": "A step the plan prescribes, e.g. the monitoring a monitoring plan calls for.",
        },
        {
            "type": "SPECIFIES",
            "from": "Plan",
            "to": "Attribute",
            "source": [
                "ControlStrategy_HAS_CONTINUANT_PART_AT_ALL_TIMES_ProcessParameterSpecification",
                "ControlStrategy_HAS_CONTINUANT_PART_AT_ALL_TIMES_QualityAttributeSpecification",
                "CriticalProcessParameterSpecification_PRESCRIBES_CriticalProcessParameter",
                "CriticalQualityAttributeSpecification_PRESCRIBES_CriticalQualityAttribute",
            ],
            "description": "A parameter or quality attribute the control strategy specifies, with its setpoint and limits.",
        },
        {
            "type": "HAS_STEP",
            "from": "Batch",
            "to": "ProcessStep",
            "source": "Process_HAS_OCCURRENT_PART_Process",
            "description": "A step of the batch run.",
        },
        {
            "type": "HAS_STEP",
            "from": "ProcessStep",
            "to": "ProcessStep",
            "source": [
                "Process_HAS_OCCURRENT_PART_Process", "PlannedProcess_HAS_OCCURRENT_PART_MonitoringProcess",
                "OfflineMonitoringProcess_HAS_OCCURRENT_PART_MaterialSamplingProcess",
                "MonitoringProcess_HAS_OCCURRENT_PART_MeasurementProcess",
                "SeedTrain_HAS_OCCURRENT_PART_CellCultureExpansionProcess",
            ],
            "description": "A part of the step, e.g. the expansion of a seed train, or the daily monitoring of a culture.",
        },
        {
            "type": "PRECEDES",
            "from": "ProcessStep",
            "to": "ProcessStep",
            "source": ["SeedTrain_PRECEDES_ProductionCultureProcess", "Occurrent_PRECEDES_Occurrent"],
            "description": "The step comes before the other.",
        },
        {
            "type": "PERFORMED_BY",
            "from": "Batch",
            "to": "Person",
            "source": "ManufacturingProcess_HAS_PARTICIPANT_AT_SOME_TIME_Agent",
            "description": "A person who takes part in the batch run.",
        },
        {
            "type": "PERFORMED_BY",
            "from": "ProcessStep",
            "to": "Person",
            "source": "ManufacturingProcess_HAS_PARTICIPANT_AT_SOME_TIME_Agent",
            "description": "A person who carries out the step.",
        },
        {
            "type": "USES_EQUIPMENT",
            "from": "Batch",
            "to": "Equipment",
            "source": "BatchRun_HAS_PARTICIPANT_AT_SOME_TIME_PieceOfEquipment",
            "description": "Equipment the batch run uses.",
        },
        {
            "type": "USES_EQUIPMENT",
            "from": "ProcessStep",
            "to": "Equipment",
            "source": [
                "ProductionCultureProcess_HAS_PARTICIPANT_AT_SOME_TIME_Bioreactor",
                "MeasurementProcess_HAS_PARTICIPANT_AT_SOME_TIME_IndependentContinuant",
            ],
            "description": "Equipment the step uses, e.g. the bioreactor of a production culture.",
        },
        {
            "type": "CONSUMES",
            "from": "Batch",
            "to": "Material",
            "source": "ManufacturingProcess_HAS_INPUT_MaterialEntity",
            "description": "A material that goes into the batch run.",
        },
        {
            "type": "CONSUMES",
            "from": "ProcessStep",
            "to": "Material",
            "source": [
                "Process_HAS_INPUT_Continuant", "SeedTrain_HAS_INPUT_CellCulture",
                "HarvestingProcess_HAS_INPUT_ProcessIntermediateMaterial", "MaterialSamplingProcess_HAS_INPUT_MaterialEntity",
            ],
            "description": "A material that goes into the step.",
        },
        {
            "type": "PRODUCES",
            "from": "ProcessStep",
            "to": "Material",
            "source": [
                "PlannedProcess_HAS_SPECIFIED_OUTPUT_Continuant", "SeedTrain_HAS_SPECIFIED_OUTPUT_CellCulture",
                "MaterialSamplingProcess_HAS_SPECIFIED_OUTPUT_MaterialEntity",
            ],
            "description": "A material the step is meant to produce.",
        },
        {
            "type": "INVOLVES",
            "from": "ProcessStep",
            "to": "Material",
            "source": [
                "CellCultureExpansionProcess_HAS_PARTICIPANT_AT_SOME_TIME_CellCulture",
                "ProductionCultureProcess_HAS_PARTICIPANT_AT_SOME_TIME_CellCulture",
                "ChromatographyProcess_HAS_PARTICIPANT_AT_SOME_TIME_StationaryPhase",
            ],
            "description": "A material that takes part in the step without being its input or output, e.g. the culture in a bioreactor or a chromatography resin.",
        },
        {
            "type": "CONTAINS",
            "from": "Material",
            "to": "Material",
            "source": [
                "CellCulture_HAS_CONTINUANT_PART_AT_ALL_TIMES_CultureMedium",
                "CellCulture_HAS_CONTINUANT_PART_AT_ALL_TIMES_CulturedCellPopulation",
                "MaterialEntity_HAS_MEMBER_PART_AT_SOME_TIME_MaterialEntity",
                "MaterialEntity_IS_MADE_OF_AT_ALL_TIMES_MaterialEntity",
                "MaterialEntity_HAS_CONTINUANT_PART_AT_SOME_TIME_MaterialEntity",
            ],
            "description": "A material the other is made of or holds, e.g. the cells and medium of a culture, or the product in harvested fluid.",
        },
        {
            "type": "HAS_PARAMETER",
            "from": "ProcessStep",
            "to": "Attribute",
            "source": "PlannedProcess_HAS_PROCESS_PARAMETER_ProcessParameter",
            "description": "A process parameter of the step.",
        },
        {
            "type": "HAS_ATTRIBUTE",
            "from": "Material",
            "to": "Attribute",
            "source": "IndependentContinuant_HAS_QUALITY_Quality",
            "description": "A quality of the material, e.g. the pH or viable cell density of a culture.",
        },
        {
            "type": "MEASURES",
            "from": "ProcessStep",
            "to": "Attribute",
            "source": [
                "MonitoringProcess_HAS_MONITORED_ATTRIBUTE_SpecificallyDependentContinuant",
                "Entity_HAS_VALUE_EXPRESSION_AT_SOME_TIME_ValueExpression",
            ],
            "description": "An attribute the step monitors or measures, with the value it found, if one is recorded.",
            "properties": {
                "value": {
                    "source": "ValueExpression.hasSimpleExpressionValue",
                    "type": "FLOAT",
                    "description": "The value measured, in the attribute's unit.",
                },
            },
        },
        {
            "type": "IMPACTS",
            "from": "Attribute",
            "to": "Attribute",
            "source": "CriticalProcessParameterSpecification_IS_ABOUT_CriticalQualityAttributeSpecification",
            "description": "The critical quality attribute a critical process parameter is controlled to protect.",
        },
        {
            "type": "HAS_CERTIFICATE",
            "from": "Material",
            "to": "Certificate",
            "source": ["Lot_HAS_CERTIFICATE_CertificateOfAnalysis", "MaterialProduct_HAS_CERTIFICATE_CertificateOfAnalysis"],
            "description": "A certificate for the material's lot.",
        },
        {
            "type": "ISSUES",
            "from": "ProcessStep",
            "to": "Certificate",
            "source": ["CertificateGrantingProcess_HAS_SPECIFIED_OUTPUT_Certificate", "AttestingProcess_ATTESTS_TO_Certificate"],
            "description": "A certificate the step grants, or attests to.",
        },
    ],
}


def main():
    source = iof.Source(sys.argv[1] if len(sys.argv) > 1 else None)
    iof.ENTRY = entry_modules(source)
    for iri in iof.ENTRY:
        tail = iof.re.sub(r"^\d{6}/", "", iri[len(iof.IOF):]).rstrip("/")
        iof.MODULES[tail] = tail.split("/")[-1]
    iof.AREAS = AREAS
    iof.META = META

    modules = iof.closure(source)
    unknown = [module for module in modules if module not in AREAS]
    if unknown:
        sys.exit(f"modules without an area: {', '.join(unknown)}")
    onto = iof.Ontology(modules)
    model, _ = iof.build(onto)
    left_out = prune(model)
    node_properties = sum(len(node["properties"]) - 1 for node in model["nodes"].values())

    out = Path(__file__).parent
    (out / "model.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    (out / "model.yaml").write_text(iof.yaml(model) + "\n")
    print(f"{len(modules)} modules: {', '.join(onto.modules)}")
    print(f"{len(model['nodes'])} nodes, {len(model['relationships'])} relationships, {node_properties} node properties")
    print(f"{left_out} classes of {', '.join(sorted(BASE - {'AnnotationVocabulary'}))} not needed by Biopharma, left out")
    sys.path.insert(0, str(out.resolve().parents[1]))  # simplify.py, shared by every standard
    import simplify

    simplify.write(model, SIMPLIFIED, out)
    if onto.deprecated:
        print(f"deprecated, not kept: {', '.join(iof.local(p) for p in onto.deprecated)}")
    for construct, where in sorted(onto.dropped.items()):
        print(f"not kept, {construct}: {', '.join(sorted(set(where)))}")


if __name__ == "__main__":
    main()
