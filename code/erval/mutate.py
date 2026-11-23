"""Mutation generator: injects one labeled error. Returns (diagram, label) where
label = {"type", "element"} for localization scoring. `severity` = number of
mutations applied (each a distinct relationship where possible)."""
import copy, random
from .model import entity, attr

# Core = errors in how PK/FK are defined on a relationship (the project's task).
CORE_TYPES = ["FK_TARGET_NOT_KEY", "PK_FK_SWAPPED", "FK_TYPE_MISMATCH", "FK_WRONG_TARGET",
              "PK_MISSING", "MN_NO_JUNCTION", "CARDINALITY_DATA_MISMATCH"]
# Extra = diagram-level hygiene errors, not about a relationship's PK/FK definition.
EXTRA_TYPES = ["CIRCULAR_DEPENDENCY", "NEAR_DUP_ATTR"]
TYPES = CORE_TYPES + EXTRA_TYPES


def _nonkey(e):
    return [a for a in e["attributes"] if not (a.get("pk") or a.get("unique"))]


def mutate(d, etype, rng, used=()):
    d = copy.deepcopy(d)
    rels = [r for r in d["relationships"] if r["name"] not in used]
    if not rels:
        return None
    r = rng.choice(rels)
    fe, te = entity(d, r["from"]), entity(d, r["to"])
    fa, ta = attr(fe, r["from_attr"]), attr(te, r["to_attr"])
    if etype == "FK_TARGET_NOT_KEY":
        c = _nonkey(te)
        if not c: return None
        r["to_attr"] = rng.choice(c)["name"]
    elif etype == "PK_FK_SWAPPED":
        if fa.get("pk") or fa.get("unique"):      # swap would still look valid: not a real error, skip
            return None
        r["from"], r["to"] = r["to"], r["from"]
        r["from_attr"], r["to_attr"] = r["to_attr"], r["from_attr"]
        # non-key side becomes target: make the old FK column the target
    elif etype == "FK_WRONG_TARGET":
        # FK re-pointed to a different entity's PK of the SAME type: structurally valid,
        # only semantics (names/data) reveal it is wrong.
        c = [(e, a) for e in d["entities"] if e["name"] not in (r["from"], r["to"])
             for a in e["attributes"] if a.get("pk") and a["type"].lower() == fa["type"].lower()
             and sum(1 for x in e["attributes"] if x.get("pk")) == 1]
        if not c: return None
        e, a = rng.choice(c)
        r["to"], r["to_attr"] = e["name"], a["name"]
    elif etype == "PK_MISSING":
        if sum(1 for a in te["attributes"] if a.get("pk")) != 1 or ta is None or not ta.get("pk"):
            return None
        for a in te["attributes"]:
            a.pop("pk", None); a.pop("unique", None)
        # removing the PK breaks EVERY relationship pointing at this table: label them all
        also = [x["name"] for x in d["relationships"] if x["to"] == te["name"] and x["name"] != r["name"]]
        return d, {"type": etype, "element": r["name"], "also": also}
    elif etype == "FK_TYPE_MISMATCH":
        fa["type"] = "varchar" if ta["type"].lower() != "varchar" else "int"
    elif etype == "MN_NO_JUNCTION":
        r["cardinality"] = "M:N"
    elif etype == "CARDINALITY_DATA_MISMATCH":
        rows = d.get("data", {}).get(r["from"])
        if not rows or len({x[r["from_attr"]] for x in rows}) == len(rows): return None
        r["cardinality"] = "1:1"
    elif etype == "CIRCULAR_DEPENDENCY":
        # add mandatory back-reference from target to source
        pk = next((a for a in fe["attributes"] if a.get("pk")), None)
        if not pk: return None
        nm = f"{fe['name'].lower()}_ref"
        te["attributes"].append({"name": nm, "type": pk["type"], "nullable": False})
        d["relationships"].append({"name": r["name"] + "_back", "from": te["name"], "from_attr": nm,
                                   "to": fe["name"], "to_attr": pk["name"], "cardinality": "N:1"})
        return d, {"type": etype, "element": r["name"] + "_back"}
    elif etype == "NEAR_DUP_ATTR":
        a = rng.choice(te["attributes"])
        te["attributes"].append({"name": a["name"].upper() + " ", "type": a["type"]})
        return d, {"type": etype, "element": f"{te['name']}.{a['name'].upper()} "}
    return d, {"type": etype, "element": r["name"]}


def corrupt(d, severity=1, seed=0, types=None):
    types = types or CORE_TYPES
    rng = random.Random(seed)
    labels, used, done = [], set(), 0
    for _ in range(severity):
        for _try in range(20):
            res = mutate(d, rng.choice(types), rng, used)
            if res:
                d, lab = res
                names = [lab["element"]] + lab.pop("also", [])
                labels += [{"type": lab["type"], "element": n} for n in names]
                used.update(names); done += 1; break
    return d, labels, done
