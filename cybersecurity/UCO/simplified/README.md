# UCO 1.5.0, simplified

A simplified view of the [UCO 1.5.0 ontology](..) as a property graph, for readers who want to see how UCO records
digital evidence before meeting its 420 classes. An **action**, such as imaging a disk or analysing the image, is
performed by an **identity** with **tools** and **devices**, acts on devices and **files**, finds files,
**messages** and other **observables**, and happens at a **location**. Devices contain devices, files and messages;
messages are sent between **accounts**; accounts belong to people and organisations; and **annotations** record
findings. That is ten nodes and 23 relationships, where the full ontology has 420 nodes and 228 relationships.

| File | Contents |
|---|---|
| [`model.yaml`](model.yaml), [`model.json`](model.json) | The simplified ontology, as YAML and as JSON |
| [`model.svg`](model.svg) | A diagram of it, listing each node's properties |
| [`diagram.json`](diagram.json) | How the diagram colours cards and what they show |
| [`sample.json`](sample.json) | Sample data: the forensic acquisition and analysis of the full model's sample |
| [`model.cypher`](model.cypher) | A Cypher script creating the constraints and loading the sample data |

The `SIMPLIFIED` spec in [`../generate.py`](../generate.py) defines the simplified ontology. The generator builds it
with [`../../../simplify.py`](../../../simplify.py) after it builds the full ontology. To rebuild it from the full
`model.json` without downloading the Turtle files again:

```bash
python3 ../../../simplify.py ..      # from this folder
python3 ../../../cypher.py .         # then the Cypher script
python3 ../../../visualise.py .      # and the diagram
```

## The model

Every node is keyed on its `uri`, the IRI of the UCO object.

| Node | Properties | Stands for, in the full ontology |
|---|---|---|
| `Action` | `kind`, `name`, `status`, `startTime`, `endTime` | `Action`, `Analysis` |
| `Tool` | `name`, `version`, `toolType` | `Tool`, `AnalyticTool`, `ConfiguredTool` |
| `Identity` | `kind`, `name`, `givenName`, `familyName` | `Identity`, `Person`, `Organization`; `SimpleNameFacet` |
| `Location` | `name`, `street`, `locality`, `postalCode`, `country` | `Location`; `SimpleAddressFacet` |
| `Device` | `kind`, `name`, `model`, `serialNumber`, `imei`, `iccid`, `sizeInBytes` | `Device` and its subclasses, e.g. `Laptop`, `AndroidPhone`, `SIMCard`, `WriteBlocker`; `Disk`; `DeviceFacet`, `MobileDeviceFacet`, `SIMCardFacet`, `DiskFacet` |
| `File` | `kind`, `name`, `fileName`, `filePath`, `extension`, `sizeInBytes`, `mimeType`, `md5`, `sha256`, `createdTime`, `modifiedTime` | `File`, `ArchiveFile`, `Directory`, `Image` and the like; `FileFacet`, `ContentDataFacet`, `Hash` |
| `Message` | `kind`, `name`, `subject`, `text`, `sentTime`, `messageID`, `application` | `Message`, `EmailMessage`, `SMSMessage`; `MessageFacet`, `EmailMessageFacet` |
| `Account` | `kind`, `name`, `identifier`, `displayName`, `isActive` | `Account`, `EmailAccount`, `PhoneAccount`, `UserAccount` and the like, `EmailAddress`; `AccountFacet`, `PhoneAccountFacet`, `EmailAddressFacet` |
| `Observable` | `kind`, `name`, `value`, `host` | any other observable, e.g. `URL`, `DomainName`, `IPAddress`, `Application`, `Process` |
| `Annotation` | `name`, `statement` | `Annotation`, `Assertion` |

| Relationship | Stands for |
|---|---|
| `(Action)-[:PERFORMED_BY]->(Identity)` | `performer` |
| `(Action)-[:USED]->(Tool\|Device)` | `instrument` |
| `(Action)-[:ACTED_ON]->(Device\|File)` | `object` |
| `(Action)-[:RESULTED_IN]->(File\|Message\|Observable)` | `result` |
| `(Action)-[:AT]->(Location)` | `location` |
| `(Tool\|Device)-[:MADE_BY]->(Identity)` | a tool's `creator`, a device facet's `manufacturer` |
| `(Device\|File\|Message)-[:CONTAINED_IN]->(Device\|File)` | an `ObservableRelationship` whose `kindOfRelationship` is `Contained_Within`, from its `source` to its `target` |
| `(File)-[:ATTACHED_TO]->(Message)` | an `ObservableRelationship` of kind `Attached_To` |
| `(Message)-[:SENT_FROM]->(Account)`, `(Message)-[:SENT_TO]->(Account)` | a message facet's `from`, and its `to` and `cc` |
| `(Account)-[:OWNED_BY]->(Identity)`, `(Account)-[:ISSUED_BY]->(Identity)` | an account facet's `owner` and `accountIssuer` |
| `(Annotation)-[:ABOUT]->(File\|Message)`, `(Annotation)-[:CREATED_BY]->(Identity)` | `object`, `createdBy` |

Every node, property and relationship records the parts of the full ontology it stands for in
`extensions.custom.source`. `simplify.py` checks that each one exists.

## What is simplified

- **Facets are properties.** UCO describes an observable through facets, separate objects that each hold one aspect
  of it: a file's `FileFacet` holds its name and path, its `ContentDataFacet` its size, MIME type and hashes. Here the
  facets' properties are on the observable itself, so a file is one node. Only the properties people look for
  first are kept, e.g. a phone's IMEI but not its keypad unlock code.
- **Hashes are properties.** A hash is an object of its own in UCO, with a method and a value. Here a file has `md5`
  and `sha256`; other hash methods are left out.
- **Classes are kinds.** UCO has over three hundred observable classes. Here they are grouped into five nodes that
  people recognise, `Device`, `File`, `Message`, `Account` and `Observable` for the rest, with the UCO class in
  `kind`, e.g. a `Device` of `kind` `AndroidPhone`.
- **Relationship objects are relationships.** UCO records that a disk is inside a laptop as an
  `ObservableRelationship` object with a `kindOfRelationship`, a `source` and a `target`. Here the two most common
  kinds, `Contained_Within` and `Attached_To`, are the relationships `CONTAINED_IN` and `ATTACHED_TO`; the other
  kinds are left out.
- **Addresses are accounts.** An email address is an observable of its own in UCO, which an email account points
  to. Here an address is an `Account` whose `identifier` is the address, and an email account holds its own address
  as its `identifier`. A URL's host is its `host` property, and an email's application is its `application`
  property, rather than observables of their own.
- **Left out:** disk partitions, so files are stored on the disk; bundles and other compilations; markings,
  external references and provenance records; patterns, victims, roles and types; the inherent and configuration
  classes of tools; and the many facets of operating systems, networks, processes and applications.

## Sample data

[`sample.json`](sample.json) is the full model's scenario, in the simplified model: a forensics lab acquires the
laptop and phone of an engineer suspected of leaking gearbox designs, and its analysis finds the archive, the email
that sent it to a personal address, an upload page and an SMS about it. `cypher.py` checks it against the model
before writing [`model.cypher`](model.cypher). E.g. the chain from the device to the email the archive left in:

```cypher
MATCH (acquisition:Action)-[:ACTED_ON]->(device:Device), (acquisition)-[:RESULTED_IN]->(image:File)
MATCH (analysis:Action)-[:ACTED_ON]->(image), (analysis)-[:RESULTED_IN]->(file:File)-[:ATTACHED_TO]->(email:Message)
MATCH (email)-[:SENT_FROM]->(sender:Account), (email)-[:SENT_TO]->(recipient:Account)
RETURN device.name, image.fileName, file.fileName, file.sha256, email.sentTime, sender.identifier, recipient.identifier
```
