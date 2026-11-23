#!/usr/bin/env python3
"""Builds the simplified ontology of a standard: a small property graph of its base entities, for end users.

Usage: python3 simplify.py [FOLDER ...]

Each standard's generate.py writes its full ontology, then the simplified one into simplified/, from the SIMPLIFIED
spec it defines. This script does the same for each folder given, or every folder below it whose generate.py defines
SIMPLIFIED, from the model.json already there, so a simplified model can be rebuilt without downloading the sources.

The full ontology follows its standard closely: every class, every subclass as an implied label, every property. The
simplified one keeps the handful of entities and relationships a user meets first, folds subclass hierarchies into a
property naming the kind, keeps values on the nodes rather than in nodes of their own, and names relationships for
what they mean. Every node, property and relationship records the parts of the full ontology it stands for, which
this script checks exist. The spec:

    SIMPLIFIED = {
      "name": "ODRL 2.2, simplified",                     the model's name; optional
      "description": "...",                                what the simplified model covers, in prose
      "nodes": {
        "Policy": {                                        a node, by its label
          "source": ["Policy", "Set", "Offer"],            the full model's nodes it stands for, by key
          "description": "...",                            optional: the first source node's otherwise
          "area": "Policies",                              optional: extensions.custom.area, for the diagram
          "properties": {
            "uri": {"source": "Policy.uri", "key": True},  a property: its sources, as nodes, relationships, or
            "kind": {                                      Node.property of the full model; type, description,
              "type": "STRING",                            one_of and pattern default to those of the first
              "one_of": ["Set", "Offer", "Agreement"],     Node.property source, and the type to STRING. key
              "source": ["Set", "Offer", "Agreement"],     makes it part of the node key, required makes it
              "required": True,                            exist on every node
              "description": "..."
            }, ...
          }
        }, ...
      },
      "relationships": [
        {
          "type": "PERMITS",                               a relationship, by type
          "from": "Policy",                                its start, or {"node": "Policy", "max_count": 1} with
          "to": "Rule",                                    the counts at that end; and its end, likewise
          "source": ["Policy_PERMISSION_Permission"],      the full model's relationships it stands for, by id,
          "description": "...",                            or nodes and properties; description as for nodes
          "properties": {...}                              optional: its properties, as for nodes
        }, ...
      ]
    }

Uses only the Python standard library.
"""

import importlib.util
import json
import sys
from pathlib import Path

COUNTS = ("count", "min_count", "max_count")


def sources_of(item):
    source = item.get("source", [])
    return [source] if isinstance(source, str) else list(source)


def resolve(full, source):
    """The part of the full model a source names: a node, a relationship, or a node's property."""
    if source in full["nodes"]:
        return full["nodes"][source]
    if source in full["relationships"]:
        return full["relationships"][source]
    node, _, prop = source.partition(".")
    if prop and prop in full["nodes"].get(node, {}).get("properties", {}):
        return full["nodes"][node]["properties"][prop]
    return None


def end(value):
    return {"node": value} if isinstance(value, str) else dict(value)


def build(full, spec):
    """The simplified model, from the full model and the spec; exits if a source names nothing in the full model."""
    errors = []

    def first(item, where):
        """The part of the full model the item's first source names, checking all of its sources."""
        found = []
        for source in sources_of(item):
            part = resolve(full, source)
            if part is None:
                errors.append(f"{where}: no {source!r} in the full model")
            else:
                found.append(part)
        return found[0] if found else {}

    def custom(item, extra=()):
        values = {"source": sources_of(item), **dict(extra)}
        return {"extensions": {"custom": {k: v for k, v in values.items() if v not in (None, [], "")}}}

    def properties_of(item, owner):
        """The properties of a node or relationship, and its constraints: a key over the key properties, and an
        existence constraint for each required one."""
        properties, keys, required = {}, [], []
        for prop_name, prop in item.get("properties", {}).items():
            base = first(prop, f"{owner}.{prop_name}")
            if "labels" in base or "from" in base:  # a node or relationship stands behind it, not a property
                base = {}
            properties[prop_name] = {
                "type": prop.get("type", base.get("type", "STRING")),
                "name": prop_name,
                **({"description": d} if (d := prop.get("description", base.get("description"))) else {}),
                **({"reference": r} if (r := prop.get("reference", base.get("reference"))) else {}),
                **{k: prop.get(k, base.get(k)) for k in ("one_of", "pattern") if k in prop or k in base},
                **custom(prop),
            }
            if prop.get("key"):
                keys.append(prop_name)
            elif prop.get("required"):
                required.append(prop_name)
        constraints = {
            **(
                {f"key_{owner}": {"type": "KEY", "properties": keys, "name": f"{'_'.join(keys)}_{owner}_key"}}
                if keys
                else {}
            ),
            **{
                f"exists_{owner}_{p}": {"type": "EXISTS", "properties": [p], "name": f"{p}_{owner}_exists"}
                for p in required
            },
        }
        return properties, constraints

    nodes = {}
    for label, node in spec["nodes"].items():
        if not node.get("source"):
            errors.append(f"{label}: no source")
        origin = first(node, label)
        properties, constraints = properties_of(node, label)
        if f"key_{label}" not in constraints:
            errors.append(f"{label}: no key property")
        nodes[label] = {
            "labels": {"identifier": label},
            **({"description": d} if (d := node.get("description", origin.get("description"))) else {}),
            **({"reference": r} if (r := node.get("reference", origin.get("reference"))) else {}),
            "properties": properties,
            "constraints": constraints,
            **custom(node, [("area", node.get("area"))]),
        }

    relationships = {}
    for rel in spec.get("relationships", []):
        start, finish = end(rel["from"]), end(rel["to"])
        rid = f"{start['node']}_{rel['type']}_{finish['node']}"
        for point in (start, finish):
            if point["node"] not in nodes:
                errors.append(f"{rid}: no node {point['node']}")
            if set(point) - {"node", *COUNTS}:
                errors.append(f"{rid}: unknown keys at an end, {sorted(set(point) - {'node', *COUNTS})}")
        if rid in relationships:
            errors.append(f"{rid}: defined twice")
        origin = first(rel, rid)
        properties, constraints = properties_of(rel, rid)
        relationships[rid] = {
            "type": rel["type"],
            "from": start,
            "to": finish,
            **({"description": d} if (d := rel.get("description", origin.get("description"))) else {}),
            **({"reference": r} if (r := rel.get("reference", origin.get("reference"))) else {}),
            **({"properties": properties} if properties else {}),
            **({"constraints": constraints} if constraints else {}),
            **custom(rel),
        }

    if errors:
        sys.exit("simplified model:\n  " + "\n  ".join(errors))
    meta = {k: full[k] for k in ("schema", "version") if k in full}
    return {
        **meta,
        "id": f"{full['id']}-simplified",
        "name": spec.get("name", f"{full['name']}, simplified"),
        "description": spec["description"],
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


def write(full, spec, folder):
    """Writes the simplified model.json and model.yaml into folder/simplified."""
    model = build(full, spec)
    out = Path(folder) / "simplified"
    out.mkdir(exist_ok=True)
    (out / "model.json").write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    (out / "model.yaml").write_text(yaml(model) + "\n")
    print(f"simplified: {len(model['nodes'])} nodes, {len(model['relationships'])} relationships")
    return model


def spec_of(folder):
    """The SIMPLIFIED spec a folder's generate.py defines, loaded without running it, or None."""
    path = folder / "generate.py"
    if not path.exists():
        return None
    sys.dont_write_bytecode = True
    loaded = importlib.util.spec_from_file_location(f"generate_{folder.name}", path)
    module = importlib.util.module_from_spec(loaded)
    loaded.loader.exec_module(module)
    return module.__dict__.get("SIMPLIFIED")


def main():
    here = Path(__file__).resolve().parent
    folders = [Path(arg).resolve() for arg in sys.argv[1:]] or sorted(p.parent for p in here.glob("*/*/generate.py"))
    for folder in folders:
        spec = spec_of(folder)
        if spec is None:
            if sys.argv[1:]:
                sys.exit(f"{folder.name}: generate.py defines no SIMPLIFIED")
            continue
        print(f"{folder.relative_to(here)}: ", end="")
        write(json.loads((folder / "model.json").read_text()), spec, folder)


if __name__ == "__main__":
    main()
