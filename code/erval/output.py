"""The ONE output format every method (rules, learned model, LLM) must produce.

standard_report(diagram, flags) -> {
  "diagram": str, "valid": bool,
  "relationships": [{"name", "valid", "error_type", "fix"}]   # one entry per relationship
}
`flags` is a list of (relationship_name, error_type, fix) chosen by the method.
Having one format lets a single evaluation script score all methods the same way.
"""
from .mutate import CORE_TYPES

# Method 1 reports its own rule names; this table maps them onto the core error types.
RULE_TO_TYPE = {
    "FK_TARGET_NOT_KEY": "FK_TARGET_NOT_KEY", "DATA_TARGET_DUPLICATES": "FK_TARGET_NOT_KEY",
    "PK_FK_SWAPPED": "PK_FK_SWAPPED", "FK_TYPE_MISMATCH": "FK_TYPE_MISMATCH",
    "ORPHAN_FK_VALUES": "FK_WRONG_TARGET",       # FK values that exist nowhere in the target: wrong table
    "MN_NO_JUNCTION": "MN_NO_JUNCTION", "CARDINALITY_DATA_MISMATCH": "CARDINALITY_DATA_MISMATCH",
}


def standard_report(d, flags):
    hit = {}
    for name, etype, fix in flags:
        hit.setdefault(name, (etype, fix))          # first flag per relationship wins
    rels = []
    for r in d["relationships"]:
        etype, fix = hit.get(r["name"], (None, None))
        rels.append({"name": r["name"], "valid": etype is None, "error_type": etype, "fix": fix})
    return {"diagram": d["name"], "valid": all(x["valid"] for x in rels), "relationships": rels}


def from_rules(d, findings):
    """Convert Method 1 findings into the standard report."""
    flags = []
    for f in findings:
        if f["rule"] == "PK_MISSING":               # entity-level finding: affects relationships pointing at it
            flags += [(r["name"], "PK_MISSING", f["fix"]) for r in d["relationships"] if r["to"] == f["element"]]
        elif f["rule"] in RULE_TO_TYPE:
            flags.append((f["element"], RULE_TO_TYPE[f["rule"]], f["fix"]))
    return standard_report(d, flags)
