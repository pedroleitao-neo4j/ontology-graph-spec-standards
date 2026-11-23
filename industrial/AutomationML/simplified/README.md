# AutomationML Edition 2.1 (CAEX 3.0), simplified

A simplified view of the [AutomationML ontology](..) as a property graph, for readers who want to see how
AutomationML describes a plant before meeting the whole CAEX schema and its libraries. A CAEX **file** holds an
**instance hierarchy** of plant **elements**: a work cell, the robot in it, the gripper on the robot. Each element has
**attributes**, such as a cycle time in seconds, and **interfaces**, such as ports and signals, and internal links join
the interfaces. Each element plays a **role class**, e.g. `Robot` or `PLC`, and may be an instance of a reusable
**system unit class**; each interface is an instance of an **interface class**. That is the whole model: eight nodes
and eighteen relationships, where the full ontology has 133 nodes and 62 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the robot assembly cell of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the sources again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `File` | `id` | `fileName`, `schemaVersion`, `version`, `originTool`, `originVendor`, `lastRevised`, `lastRevisedBy`, `externalReferences` | `CAEXFile`, `SourceDocumentInformation`, `Revision`, `ExternalReference` |
| `InstanceHierarchy` | `id` | `name` | `InstanceHierarchy` |
| `Element` | `id` | `name`, `description`, `sourceId` | `InternalElement` and the role class labels it carries, e.g. `Robot`; `SourceObjectInformation` |
| `Attribute` | `id` | `name`, `value`, `defaultValue`, `unit`, `dataType`, `semantic`, `nominalValue` | `Attribute`, `RefSemantic`, `Constraint` |
| `Interface` | `id` | `name`, `kind`, `direction`, `mimeType`, `refURI` | `ExternalInterface` and the interface class labels it carries, e.g. `Port`; the `Direction`, `MIMEType` and `refURI` attributes |
| `SystemUnitClass` | `id` | `name`, `description`, `library` | `SystemUnitClass`, `SystemUnitClassLib` |
| `RoleClass` | `id` | `name`, `library` | `RoleClass`, `RoleClassLib`, and the AutomationML role classes, e.g. `Robot` |
| `InterfaceClass` | `id` | `name`, `library` | `InterfaceClass`, `InterfaceClassLib`, and the AutomationML interface classes, e.g. `Port` |

| Relationship | Stands for |
|---|---|
| `(File)-[:HAS_HIERARCHY]->(InstanceHierarchy)` | `HAS_INSTANCE_HIERARCHY` |
| `(InstanceHierarchy)-[:HAS_ELEMENT]->(Element)` | `HAS_INTERNAL_ELEMENT` |
| `(Element)-[:HAS_PART]->(Element)` | `HAS_INTERNAL_ELEMENT` |
| `(Element\|SystemUnitClass\|Attribute)-[:HAS_ATTRIBUTE]->(Attribute)` | `HAS_ATTRIBUTE` |
| `(Element\|SystemUnitClass)-[:HAS_INTERFACE]->(Interface)` | `HAS_EXTERNAL_INTERFACE` |
| `(Interface)-[:LINKED_TO {id, name}]->(Interface)` | an `InternalLink`, its `PARTNER_SIDE_A` and `PARTNER_SIDE_B` |
| `(Element)-[:HAS_ROLE]->(RoleClass)` | `HAS_ROLE_REQUIREMENTS` and `BASE_ROLE_CLASS` |
| `(Element)-[:INSTANCE_OF]->(SystemUnitClass)` | `BASE_SYSTEM_UNIT` |
| `(Interface)-[:INSTANCE_OF]->(InterfaceClass)` | `BASE_CLASS` |
| `(SystemUnitClass)-[:SUPPORTS_ROLE {attributeMapping}]->(RoleClass)` | `HAS_SUPPORTED_ROLE_CLASS`, `ROLE_CLASS`, and the mapping object's attribute name mappings |
| `(RoleClass)-[:SPECIALISES]->(RoleClass)`, `(InterfaceClass)-[:SPECIALISES]->(InterfaceClass)` | `BASE_CLASS` |
| `(File)-[:DEFINES]->(SystemUnitClass\|RoleClass\|InterfaceClass)` | a library of the file, and the classes in it |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Roles are nodes, not labels.** In the full model, an element whose role requirements refer to `Robot` carries the
  `Robot` label and the labels of its ancestors, `DiscManufacturingEquipment`, `Resource`, `AutomationMLBaseRole`
  and `InternalElement`. Here, an element has one label,
  `Element`, and a `HAS_ROLE` relationship to a `RoleClass` node; the class hierarchy is `SPECIALISES` between role
  classes. Interfaces and their interface classes work the same way, with the AutomationML interface class also in
  `kind`.
- **No libraries.** A class's library is its `library` property, and the file `DEFINES` the classes in its libraries
  directly. External references are a list of paths on the file.
- **Links are relationships.** An internal link is a `LINKED_TO` relationship from its side A to its side B, with its
  name, where the full model has a node with a relationship to each side. The element that holds the link is left
  out.
- **Standard attributes are properties.** An interface's `Direction`, `MIMEType` and `refURI` attributes are its
  properties. A reference to a semantic definition and a nominal value constraint are properties of the attribute.
  Ordinal and unknown constraints are left out.
- **Header information is flattened.** The source document information and the latest revision are properties of the
  file. Earlier revisions, change modes, copyright and additional information are left out.
- **Left out**: attribute type libraries and attribute types, role requirements' own attributes and interfaces, the
  interface ID mappings of a supported role class, elements nested in system unit classes, and the abstract
  `CAEXBasicObject` and `CAEXObject` bases.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: assembly cell AC-1 of Kellerman
Automation GmbH, a fictional plant builder, with a welding robot and its vacuum gripper, a belt conveyor and a PLC.
`cypher.py` checks it against the model before writing [`model.cypher`](model.cypher). E.g. every element of the cell,
its role, and what its interfaces are linked to:

```cypher
MATCH (:Element {name: 'AC-1'})-[:HAS_PART*]->(e:Element)-[:HAS_ROLE]->(role:RoleClass)
OPTIONAL MATCH (e)-[:HAS_INTERFACE]->(i:Interface)-[:LINKED_TO]-(other:Interface)<-[:HAS_INTERFACE]-(peer:Element)
RETURN e.name, role.name, collect(i.name + ' to ' + peer.name + '.' + other.name) AS links
```
