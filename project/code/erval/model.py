"""ER diagram JSON loading and helpers.

Schema (see README):
  {"name": str,
   "entities": [{"name": str, "attributes": [{"name","type","pk","unique","nullable"}]}],
   "relationships": [{"name","from","from_attr","to","to_attr","cardinality"}],
   "data": {entity: [row dict, ...]}   # optional sample rows
  }
A relationship is a foreign key: from.from_attr REFERENCES to.to_attr.
Cardinality is read from->to: "N:1", "1:N", "1:1", "M:N".
"""
import json


def load(path):
    with open(path) as f:
        return json.load(f)


def save(diagram, path):
    with open(path, "w") as f:
        json.dump(diagram, f, indent=2)


def entity(d, name):
    return next((e for e in d["entities"] if e["name"] == name), None)


def attr(ent, name):
    if ent is None:
        return None
    return next((a for a in ent["attributes"] if a["name"] == name), None)


def is_key(a):
    return bool(a.get("pk") or a.get("unique"))
