# AutomationML Edition 2.1 (CAEX 3.0)

![AutomationML Edition 2.1 (CAEX 3.0) simplified ontology](model.svg)

`Industrial`

See a plant as engineering tools exchange it — cells, robots and conveyors with their ports and signals, the roles
they play and the classes they come from — so a CAEX file becomes one connected model instead of a tree of XML.

## Overview

### Plant engineering data exchange in manufacturing automation

A modern production line is designed across several tools: a plant engineering tool lays out the cells and their
equipment, a control engineering tool programs the PLCs, a simulation tool checks the cycle times, a geometry tool
holds the shapes. Each tool keeps its own view of the same robot, and every hand-off between tools is a chance for the
views to drift apart. AutomationML, standardised as IEC 62714, is the neutral format for those hand-offs: an XML file
that carries the plant's hierarchy of objects, the classes they are instances of, the roles they play, their
interfaces and the links between them, and their attributes.

The hard part is that what a tool needs to know about a plant is mostly relational. The robot's tool flange connects to
the conveyor's outlet; the PLC's fieldbus output feeds the robot; a gripper is a part of the robot and plays the
gripper role; the whole cell is an instance of a vendor's cell class. CAEX stores all of that as paths and IDs inside
nested XML, and its schema — together with AutomationML's libraries of role classes, interface classes and attribute
types — is large enough that the shape of the plant is easily lost in the shape of the file.

Read as a graph, the plant itself comes forward: elements nested in a hierarchy, interfaces linked across the
hierarchy, and every element tied to the role it plays and the class it instantiates. The sample data is a small
instance of that: assembly cell AC-1 of a fictional plant builder, holding a welding robot with a vacuum gripper, a
belt conveyor and a PLC, with ports and signals linked between them and geometry held out to a COLLADA file.

### What it helps with

| Problem | How the reference ontology helps |
|---|---|
| What is in the plant, and what is part of what | `HAS_HIERARCHY`, `HAS_ELEMENT` and `HAS_PART` build the instance hierarchy: the cell, the robot in it, the gripper on the robot |
| How the parts of a cell are physically connected | `HAS_INTERFACE` gives each `Element` its ports and signals, and `LINKED_TO` joins them, from the robot's tool flange to the conveyor's outlet |
| Which signals a controller exchanges with the field | A `SignalInterface` on the PLC element, `LINKED_TO` the interfaces it drives, with `direction` `In`, `Out` or `InOut` |
| What kind of thing each element is | `HAS_ROLE` points to a `RoleClass` such as `Robot`, `BeltConveyor` or `PLC`, and `SPECIALISES` carries the class hierarchy behind it |
| Two instances of the same vendor catalogue item | `INSTANCE_OF` links each `Element` to the `SystemUnitClass` it is an instance of, which holds the shared `Attribute` defaults |
| Which of an element's attributes mean what | An `Attribute`'s `semantic` names the dictionary definition it corresponds to, and `unit` and `dataType` qualify the value |
| Which files a file depends on | `externalReferences` on the `File` lists the other CAEX files whose libraries it uses, and `DEFINES` the classes in its own libraries |

This is a simplified view, not the whole CAEX schema. A class's library is a property rather than a library node;
earlier revisions, change modes and copyright notes are left out; attribute values stay strings, as CAEX stores them,
with the XML data type alongside. Attribute type libraries, role requirements' own attributes and interfaces, and
elements nested inside system unit classes are left out; the full ontology in the folder above has them.

## Ontology

The model has two areas. The instance side is what a file describes: a `File` holds an `InstanceHierarchy` of plant
`Element`s, each of which may have `Attribute`s — a cycle time, a gripping force, with its value, unit and data type —
and `Interface`s, its connection points: ports, signals, and links to external files such as a COLLADA geometry. The
class side is what the file defines: `RoleClass`es an element can play, `SystemUnitClass`es it can be an instance of,
and `InterfaceClass`es its interfaces instantiate, each tied to its library by a property and `DEFINES`d by the file.

The central design choice is that roles and interface classes are nodes, not labels. In the full model, an element
playing the `Robot` role carries the `Robot` label and the labels of every class above it. Here every element is an
`Element`, joined to its `RoleClass` by `HAS_ROLE`, and the class hierarchy lives in `SPECIALISES` between role classes
— so "everything that plays a role derived from `Resource`" is a short traversal rather than a label list. Interfaces
work the same way, with the AutomationML interface class also kept in `kind`.

The second choice is that CAEX's linking objects become relationships. An internal link, which in CAEX is an object
with a side A and a side B, is one `LINKED_TO` relationship carrying its name; a supported role class with its
attribute mappings is one `SUPPORTS_ROLE` relationship carrying the mappings. Equally, the standard attributes of an
interface — direction, MIME type, URI — are properties of the interface rather than `Attribute` nodes. The scope is
one file and the libraries it defines or references; user-defined libraries load the same way as the standard ones.

### Entities

| Entity | What it represents |
|---|---|
| `File` | A CAEX file, as an engineering tool exports it: the unit AutomationML data is exchanged in |
| `InstanceHierarchy` | A tree of the plant elements of a project, e.g. one cell or one production line |
| `Element` | A plant element — a piece of equipment, a device or a structure such as a work cell — in the instance hierarchy. Its role says what kind of thing it is |
| `Attribute` | A property of an element, class or interface, e.g. a cycle time of 6.5 s; it may hold attributes of its own |
| `Interface` | A connection point of an element or class: a port, a signal, or a link to an external file such as its geometry |
| `SystemUnitClass` | A reusable type of plant element, e.g. a vendor's welding robot, that elements are instances of |
| `RoleClass` | A role a plant element plays, e.g. `Robot`, `BeltConveyor` or `PLC`, from AutomationML's standard libraries or a user-defined one |
| `InterfaceClass` | A type of interface, e.g. AutomationML's `Port`, or a user-defined one |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `File` | `id` | String | The identifier of the file |
| `File` | `fileName` | String | The name of the CAEX file |
| `File` | `schemaVersion` | String | The CAEX version the file requires: `3.0` |
| `File` | `version` | String | The version of the file's content |
| `File` | `originTool` | String | The engineering tool that wrote the file |
| `File` | `originVendor` | String | The vendor of the tool that wrote the file |
| `File` | `lastRevised` | Zoned datetime | When the file was last revised |
| `File` | `lastRevisedBy` | String | Who last revised the file |
| `File` | `externalReferences` | List of strings | The paths of the other CAEX files whose libraries the file uses, e.g. the AutomationML standard libraries |
| `InstanceHierarchy` | `id` | String | The identifier of the hierarchy |
| `InstanceHierarchy` | `name` | String | The name of the hierarchy |
| `Element` | `id` | String | The identifier of the element, typically a UUID |
| `Element` | `name` | String | The name of the element, e.g. `WeldingRobot1` |
| `Element` | `description` | String | What the element is |
| `Element` | `sourceId` | String | The identifier of the element in the tool that created it |
| `Attribute` | `id` | String | The identifier of the attribute |
| `Attribute` | `name` | String | The name of the attribute, e.g. `CycleTime` |
| `Attribute` | `value` | String | The value of the attribute |
| `Attribute` | `defaultValue` | String | A predefined default value for the attribute |
| `Attribute` | `unit` | String | The unit of the attribute |
| `Attribute` | `dataType` | String | The data type of the attribute in XML notation |
| `Attribute` | `semantic` | String | The IRI or path of the definition the attribute corresponds to, e.g. in a dictionary such as ECLASS |
| `Attribute` | `nominalValue` | String | The value the attribute is required to have, if a constraint sets one |
| `Interface` | `id` | String | The identifier of the interface |
| `Interface` | `name` | String | The name of the interface, e.g. `ToolFlange` |
| `Interface` | `kind` | String | The AutomationML interface class the interface is, if it is one: `Port`, `SignalInterface`, `COLLADAInterface`, `PLCopenXMLInterface`, `ExternalDataReference`, `PPRConnector`, `Order`, `CommunicationInterface` or `ExternalDataConnector` |
| `Interface` | `direction` | String | Whether the interface is an input, an output or both: `In`, `Out` or `InOut` |
| `Interface` | `mimeType` | String | The MIME type of the external file the interface refers to |
| `Interface` | `refURI` | String | The URI of the external file the interface refers to, e.g. a COLLADA geometry |
| `SystemUnitClass` | `id` | String | The path of the class, e.g. `CellSUCL/WeldingRobot` |
| `SystemUnitClass` | `name` | String | The name of the class |
| `SystemUnitClass` | `description` | String | What the class is |
| `SystemUnitClass` | `library` | String | The name of the system unit class library the class is in |
| `RoleClass` | `id` | String | The path of the role class, e.g. `AutomationMLDMIRoleClassLib/DiscManufacturingEquipment/Robot` |
| `RoleClass` | `name` | String | The name of the role class |
| `RoleClass` | `library` | String | The name of the role class library the class is in |
| `InterfaceClass` | `id` | String | The path of the interface class |
| `InterfaceClass` | `name` | String | The name of the interface class |
| `InterfaceClass` | `library` | String | The name of the interface class library the class is in |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `HAS_HIERARCHY` | `File` → `InstanceHierarchy` | An instance hierarchy of the file |
| `HAS_ELEMENT` | `InstanceHierarchy` → `Element` | A top-level element of the hierarchy |
| `HAS_PART` | `Element` → `Element` | An element contained in the element, e.g. the robot in a cell |
| `HAS_ATTRIBUTE` | `Element` → `Attribute` | An attribute of the element |
| `HAS_INTERFACE` | `Element` → `Interface` | An interface of the element |
| `LINKED_TO` | `Interface` → `Interface` | An internal link between two interfaces, from its side A to its side B |
| `HAS_ROLE` | `Element` → `RoleClass` | A role the element plays, from its role requirements |
| `INSTANCE_OF` | `Element` → `SystemUnitClass` | The system unit class the element is an instance of |
| `INSTANCE_OF` | `Interface` → `InterfaceClass` | The interface class the interface is an instance of |
| `HAS_ATTRIBUTE` | `SystemUnitClass` → `Attribute` | An attribute every instance of the class has, with its default value |
| `HAS_INTERFACE` | `SystemUnitClass` → `Interface` | An interface every instance of the class has |
| `SUPPORTS_ROLE` | `SystemUnitClass` → `RoleClass` | A role the class can play |
| `HAS_ATTRIBUTE` | `Attribute` → `Attribute` | An attribute nested in the attribute, e.g. the tolerance of a cycle time |
| `SPECIALISES` | `RoleClass` → `RoleClass` | The role class this one derives from, e.g. `Robot` from `DiscManufacturingEquipment` |
| `SPECIALISES` | `InterfaceClass` → `InterfaceClass` | The interface class this one derives from |
| `DEFINES` | `File` → `SystemUnitClass` | A system unit class in one of the file's libraries |
| `DEFINES` | `File` → `RoleClass` | A role class in one of the file's libraries |
| `DEFINES` | `File` → `InterfaceClass` | An interface class in one of the file's libraries |

### Relationship properties

| Relationship | Property | Type | What it holds |
|---|---|---|---|
| `LINKED_TO` | `name` | String | The name of the link |
| `LINKED_TO` | `id` | String | The identifier of the link |
| `SUPPORTS_ROLE` | `attributeMapping` | List of strings | Which attribute of the class stands for which attribute of the role, each as class=role, e.g. `GrippingForce=ToolForce` |
