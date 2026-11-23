# Asset Administration Shell 3.2, simplified

A simplified view of the [Asset Administration Shell 3.2 ontology](..) as a property graph, for readers who want to
see how an Industrie 4.0 digital twin is put together before meeting the whole metamodel. An **asset administration
shell** describes one **asset** through **submodels**, e.g. a digital nameplate or technical data. Each submodel
holds **submodel elements**: properties with values, files, ranges, and collections and lists of other elements.
**Concept descriptions** say what an element means: its name, definition, unit and allowed values. That is the whole
model: five nodes and eight relationships, where the full ontology has 53 nodes and 61 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the digital twin of a servo motor, as in the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the metamodel again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

| Node | Key | Properties | Stands for, in the full ontology |
|---|---|---|---|
| `AssetAdministrationShell` | `id` | `idShort`, `description`, `version`, `revision` | `AssetAdministrationShell`, with its `AdministrativeInformation` and English description |
| `Asset` | `globalAssetId` | `assetKind`, `assetType`, `serialNumber`, `partNumber`, `thumbnail` | `AssetInformation`, its `SpecificAssetId`s and thumbnail `Resource` |
| `Submodel` | `id` | `idShort`, `kind`, `semanticId`, `version`, `revision` | `Submodel`, with its `AdministrativeInformation` and semantic ID |
| `SubmodelElement` | `uid` | `idShort`, `kind`, `value`, `valueType`, `min`, `max`, `contentType`, `semanticId` | `SubmodelElement` and its 14 concrete subclasses, e.g. `Property`, `MultiLanguageProperty`, `Range`, `File`, `SubmodelElementCollection`, `SubmodelElementList` |
| `ConceptDescription` | `id` | `idShort`, `category`, `preferredName`, `shortName`, `definition`, `dataType`, `unit`, `symbol`, `sourceOfDefinition`, `allowedValues` | `ConceptDescription`, with its `EmbeddedDataSpecification`, `DataSpecificationIec61360` or `DataSpecificationUom`, and `ValueList` |

| Relationship | Stands for |
|---|---|
| `(AssetAdministrationShell)-[:DESCRIBES]->(Asset)` | `HAS_ASSET_INFORMATION`; every shell has exactly one |
| `(AssetAdministrationShell)-[:DERIVED_FROM]->(AssetAdministrationShell)` | `HAS_DERIVED_FROM`, resolved to the shell it refers to |
| `(AssetAdministrationShell)-[:HAS_SUBMODEL]->(Submodel)` | `HAS_SUBMODELS`, and the reference's `RESOLVES_TO` |
| `(Submodel)-[:HAS_ELEMENT]->(SubmodelElement)` | `HAS_SUBMODEL_ELEMENTS` |
| `(SubmodelElement)-[:HAS_ELEMENT {index}]->(SubmodelElement)` | `HAS_VALUE` of a collection or list, with a list's `index`; an entity's `HAS_STATEMENTS` |
| `(SubmodelElement)-[:REFERS_TO]->(SubmodelElement)` | `HAS_VALUE` of a reference element, `HAS_FIRST` and `HAS_SECOND` of a relationship element, resolved |
| `(SubmodelElement)-[:DEFINED_BY]->(ConceptDescription)` | `HAS_SEMANTIC_ID`, resolved to a concept description in the data |
| `(ConceptDescription)-[:HAS_UNIT]->(ConceptDescription)` | `HAS_UNIT_ID` of an IEC 61360 data specification, resolved |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **References are relationships or identifiers.** In the metamodel, a reference is an object with a list of keys.
  In the full ontology, it is a `Reference` node with `Key` nodes, and `RESOLVES_TO` the element it identifies, if
  the data holds it. Here, a reference to something in the data is a relationship straight to it, e.g.
  `HAS_SUBMODEL` and `DEFINED_BY`. A reference to something outside it, e.g. an ECLASS IRDI, is the identifier its
  last key holds, in `semanticId`. Supplemental semantic IDs, creators and external subject IDs are left out.
- **Element kinds are a property.** The 14 kinds of submodel element are one `SubmodelElement` node with a `kind`,
  and the properties of the common kinds: `value` and `valueType`, `min` and `max`, `contentType`. The properties of
  the rarer kinds, e.g. a blob's content, an entity's type and global asset ID, an event's broker and topic, and an
  operation's variables, are left out.
- **Language strings are single values.** A multi-language property, a description, and a concept's preferred name
  and definition hold one text, in English where the full model has several languages. Display names are left out.
- **Data specifications are properties of the concept.** A concept description's embedded IEC 61360 or
  unit-of-measure data specification is folded into it: `preferredName`, `definition`, `dataType`, `unit`, `symbol`
  and so on, with the values of its value list in `allowedValues`. Level types, value IDs and the unit's
  classification system are left out.
- **Administrative information is properties.** A shell's and a submodel's `version` and `revision` are properties;
  creation and update times and the template ID are left out, as are extensions, qualifiers and categories of
  elements.
- **Specific asset IDs are named properties.** The metamodel keeps them as name-value pairs. Here, the two IDTA
  conventions every nameplate uses are properties, `serialNumber` and `partNumber`; others are left out.
- **There is no environment.** The `Environment` that groups shells, submodels and concept descriptions in an AASX
  file isn't a node; the database is the environment.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: the shell of a Halden HSM 140
servo motor, serial number 2407-00381, with its Digital Nameplate and Technical Data submodels and the concept
descriptions of rated torque, degree of protection and the newton metre. The full sample's qualifier on the rated
torque, and the reference to the shell of the motor's type, which isn't in the data, are left out. `cypher.py` checks
it against the model before writing [`model.cypher`](model.cypher). E.g. the motor's technical properties, with their
meaning and unit where a concept description gives them:

```cypher
MATCH (:AssetAdministrationShell)-[:DESCRIBES]->(asset:Asset {serialNumber: '2407-00381'})
MATCH (asset)<-[:DESCRIBES]-(:AssetAdministrationShell)-[:HAS_SUBMODEL]->(:Submodel {idShort: 'TechnicalData'})
      -[:HAS_ELEMENT*]->(element:SubmodelElement)
WHERE element.kind IN ['Property', 'Range']
OPTIONAL MATCH (element)-[:DEFINED_BY]->(concept:ConceptDescription)
RETURN element.idShort, coalesce(element.value, element.min + '–' + element.max) AS value,
       concept.preferredName, concept.unit
```
