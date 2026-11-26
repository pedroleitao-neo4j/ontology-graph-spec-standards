# UCO 1.5.0

![UCO 1.5.0 simplified ontology](model.svg)

`Cybersecurity`

Describe digital evidence — devices, files, messages, accounts — together with the actions that acquired and
analysed it, so what was found, where it was stored, who sent it and who found it reads as one network.

## Overview

### Digital forensics and incident response

Digital forensics laboratories and incident response teams work with what is left behind on machines: the files on a
disk, the messages on a phone, the accounts they were sent between, the URLs and processes around them. Examiners
image disks behind write blockers, extract phones, then analyse the results with tools like Autopsy. Each step
produces more objects than it started with, and each object carries a trail of detail — names, paths, hashes, times,
serial numbers.

The hard part is holding the trail together. The interesting file is inside an archive, inside a disk image, inside a
laptop; the email that carried the archive was sent from one account to another; the accounts belong to people and
are issued by organisations. A finding means walking that chain in both directions, and every tool reports only its
own fragment of it.

The fragments only join in a graph. UCO, the Unified Cyber Ontology, standardises the vocabulary: actions that were
performed, observables that were found, identities that own accounts, and the relationships between them. This
simplified model shows its shape — an acquisition acted on a device and produced an image; an analysis acted on the
image and found the archive, the email and the page it went to — as one connected record.

### What it helps with

The model answers the questions an examiner asks of a case.

| Problem | How the reference ontology helps |
|---|---|
| Nothing says which action produced which artefact | Each `Action` names what it worked on with `ACTED_ON` and what it found or produced with `RESULTED_IN` |
| It is unclear who did the work, with what, and where | `PERFORMED_BY` names the identity, `USED` the tools and devices, `AT` the location |
| The interesting file is buried inside images, archives and directories | `CONTAINED_IN` chains a file to the archive, disk image or device that holds it, and `ATTACHED_TO` the message it rode on |
| Messages must be tied to their senders and recipients | `SENT_FROM` and `SENT_TO` link a `Message` to the `Account` at each end |
| Accounts need owners, and issuers | `OWNED_BY` and `ISSUED_BY` tie an `Account` to the person or organisation behind it |
| A finding must be stated and attributed | An `Annotation` holds the `statement`, links to what it is `ABOUT`, and says who `CREATED_BY` it |
| Hardware needs its makers, and devices nest | `MADE_BY` names the manufacturer, and `CONTAINED_IN` puts the disk in the laptop and the SIM in the phone |

The model records what was observed, not that it is complete: a file with no hash recorded, or an account with no
owner found, still happens. Only the two most common UCO relationship kinds — containment and attachment — are kept,
and only the properties people look for first, e.g. a phone's IMEI but not its keypad unlock code. What a tool
reported is evidence of what was there, and every finding still needs an examiner's review.

## Ontology

The model is organised around the `Action`. An action is `PERFORMED_BY` an `Identity`, `USED` its tools and devices,
`ACTED_ON` the devices and files it worked on, `RESULTED_IN` the files, messages and observables it found, and
happened `AT` a `Location`. Around the actions lie the observables themselves: `Device`, `File`, `Message`,
`Account` and `Observable` for the rest, linked to each other by containment, attachment and sending, and to
`Identity` by ownership, issue and manufacture. `Annotation` nodes close the loop, stating findings about files and
messages.

The central design choice is that facets become properties. In UCO, an observable is described by separate facet
objects — a file's `FileFacet` holds its name and path, its `ContentDataFacet` its size, MIME type and hashes — and a
hash is itself an object with a method and a value. Here all of that sits on the observable: a file is one node with
its `fileName`, `mimeType`, `md5` and `sha256`. UCO's three hundred observable classes likewise become five nodes
people recognise, with the UCO class in `kind`, e.g. a `Device` of `kind` `AndroidPhone`.

Relationships are simplified the same way. UCO records that a disk is inside a laptop as a relationship object with
a kind, a source and a target; here the two common kinds are the relationships `CONTAINED_IN` and `ATTACHED_TO`. And
an email address, which is an observable of its own in UCO, becomes an `Account` whose `identifier` is the address.
What is left out is substantial but peripheral: partitions, bundles, markings, patterns, and the deep facets of
operating systems, networks and processes.

### Entities

| Entity | What it represents |
|---|---|
| `Action` | Something done, e.g. acquiring a disk image or analysing it |
| `Tool` | Software used to perform an action, e.g. a forensic imager or an analysis suite |
| `Identity` | A person or organisation: an examiner, a suspect, a laboratory, a manufacturer |
| `Location` | A geospatial place, site or position, e.g. a laboratory's address |
| `Device` | A piece of hardware: a computer, a phone, a disk, a SIM card, a write blocker |
| `File` | A file, archive, directory or disk image, with its content's size, type and hashes |
| `Message` | An email, SMS or other message |
| `Account` | An account, or an address messages are sent from and to: an email account or address, a phone number, a user account |
| `Observable` | Any other observable: a URL, a domain name, an IP address, an application, a process |
| `Annotation` | A statement about objects, e.g. an examiner's finding |

### Properties

| Entity | Property | Type | What it holds |
|---|---|---|---|
| `Action` | `uri` | String | The IRI of the action |
| `Action` | `kind` | String | Whether the action is an `Action` or an `Analysis` |
| `Action` | `name` | String | What the action is called |
| `Action` | `status` | String | How the action ended, e.g. Success or Fail |
| `Action` | `startTime` | Zoned datetime | When performance of the action began |
| `Action` | `endTime` | Zoned datetime | When performance of the action ended |
| `Tool` | `uri` | String | The IRI of the tool |
| `Tool` | `name` | String | What the tool is called |
| `Tool` | `version` | String | The tool's version |
| `Tool` | `toolType` | String | The type of tool, e.g. Acquisition or Analysis |
| `Identity` | `uri` | String | The IRI of the identity |
| `Identity` | `kind` | String | Whether the identity is a `Person` or an `Organization` |
| `Identity` | `name` | String | The name of the person or organisation |
| `Identity` | `givenName` | String | A person's given name |
| `Identity` | `familyName` | String | A person's family name |
| `Location` | `uri` | String | The IRI of the location |
| `Location` | `name` | String | What the location is called |
| `Location` | `street` | String | The name of the street |
| `Location` | `locality` | String | The locality, e.g. the city |
| `Location` | `postalCode` | String | The post code |
| `Location` | `country` | String | The country |
| `Device` | `uri` | String | The IRI of the device |
| `Device` | `kind` | String | The UCO class of the device, e.g. `Laptop`, `AndroidPhone`, `Disk`, `SIMCard` or `WriteBlocker` |
| `Device` | `name` | String | What the device is called |
| `Device` | `model` | String | The device's model |
| `Device` | `serialNumber` | String | The device's serial number |
| `Device` | `imei` | String | The IMEI of a phone |
| `Device` | `iccid` | String | The ICCID of a SIM card |
| `Device` | `sizeInBytes` | Integer | The capacity of a disk or a device's storage, in bytes |
| `File` | `uri` | String | The IRI of the file |
| `File` | `kind` | String | The UCO class of the file, e.g. `File`, `ArchiveFile`, `Directory` or `Image` |
| `File` | `name` | String | What the file is called in the investigation |
| `File` | `fileName` | String | The file's name in its file system |
| `File` | `filePath` | String | The file's path within the file system |
| `File` | `extension` | String | The file name extension: everything after the last dot |
| `File` | `sizeInBytes` | Integer | The size of the data, in bytes |
| `File` | `mimeType` | String | The MIME type of the data, e.g. `application/zip` |
| `File` | `md5` | String | The MD5 hash of the file's content |
| `File` | `sha256` | String | The SHA-256 hash of the file's content |
| `File` | `createdTime` | Zoned datetime | When the file was created |
| `File` | `modifiedTime` | Zoned datetime | When the file was last modified |
| `Message` | `uri` | String | The IRI of the message |
| `Message` | `kind` | String | The UCO class of the message: `Message`, `EmailMessage` or `SMSMessage` |
| `Message` | `name` | String | What the message is called in the investigation |
| `Message` | `subject` | String | The subject of the email |
| `Message` | `text` | String | The text of the message, or the body of an email |
| `Message` | `sentTime` | Zoned datetime | When the message was sent |
| `Message` | `messageID` | String | A unique identifier for the message |
| `Message` | `application` | String | The application the message was sent with, e.g. Microsoft Outlook 16.0 |
| `Account` | `uri` | String | The IRI of the account |
| `Account` | `kind` | String | The UCO class of the account, e.g. `EmailAccount`, `EmailAddress` or `PhoneAccount` |
| `Account` | `name` | String | What the account is called |
| `Account` | `identifier` | String | What identifies the account: its login, email address or phone number |
| `Account` | `displayName` | String | The name displayed for the account in a user interface |
| `Account` | `isActive` | Boolean | Whether the account is still active |
| `Observable` | `uri` | String | The IRI of the observable |
| `Observable` | `kind` | String | The UCO class of the observable, e.g. `URL`, `DomainName` or `Application` |
| `Observable` | `name` | String | What the observable is called |
| `Observable` | `value` | String | What identifies it: the full URL, the domain name, the address, the application |
| `Observable` | `host` | String | The domain name of a URL's host |
| `Annotation` | `uri` | String | The IRI of the annotation |
| `Annotation` | `name` | String | What the annotation is called |
| `Annotation` | `statement` | String | The assertion the annotation makes |

### Relationships

| Relationship | Direction | What it means |
|---|---|---|
| `PERFORMED_BY` | `Action` → `Identity` | The person or organisation that performed the action. At most one per action |
| `USED` | `Action` → `Tool` | A tool the action was performed with |
| `USED` | `Action` → `Device` | A device the action was performed with, e.g. a write blocker |
| `ACTED_ON` | `Action` → `Device` | A device the action was performed on, e.g. the disk that was imaged |
| `ACTED_ON` | `Action` → `File` | A file the action was performed on, e.g. the image that was analysed |
| `RESULTED_IN` | `Action` → `File` | A file the action produced or found |
| `RESULTED_IN` | `Action` → `Message` | A message the action found |
| `RESULTED_IN` | `Action` → `Observable` | Another observable the action found |
| `AT` | `Action` → `Location` | Where the action was performed |
| `MADE_BY` | `Tool` → `Identity` | The organisation that makes the tool. At most one per tool |
| `MADE_BY` | `Device` → `Identity` | The manufacturer of the device. At most one per device |
| `CONTAINED_IN` | `Device` → `Device` | The device is inside another, e.g. a disk in a laptop or a SIM card in a phone |
| `CONTAINED_IN` | `File` → `Device` | The file is stored on the device |
| `CONTAINED_IN` | `File` → `File` | The file is inside another, e.g. an archive or a directory |
| `CONTAINED_IN` | `Message` → `Device` | The message is stored on the device |
| `ATTACHED_TO` | `File` → `Message` | The file is an attachment of the message |
| `SENT_FROM` | `Message` → `Account` | The account or address the message was sent from. At most one per message |
| `SENT_TO` | `Message` → `Account` | An account or address the message was sent to |
| `OWNED_BY` | `Account` → `Identity` | The person or organisation the account belongs to. At most one per account |
| `ISSUED_BY` | `Account` → `Identity` | The organisation that issued the account, e.g. an employer. At most one per account |
| `ABOUT` | `Annotation` → `File` | A file the annotation is about |
| `ABOUT` | `Annotation` → `Message` | A message the annotation is about |
| `CREATED_BY` | `Annotation` → `Identity` | Who made the annotation. At most one per annotation |
