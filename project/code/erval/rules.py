"""Method 1: rule-based checker. Each finding = (rule, element, message, fix)."""
from .model import entity, attr, is_key


_SYN = {"integer": "int", "bigint": "int", "smallint": "int", "tinyint": "int", "serial": "int",
        "text": "varchar", "char": "varchar", "string": "varchar", "nvarchar": "varchar",
        "float": "real", "double": "real", "numeric": "decimal", "bool": "boolean"}


def norm_type(t):
    t = t.strip().lower().split("(")[0].strip()
    return _SYN.get(t, t)


def F(rule, element, msg, fix):
    return {"rule": rule, "element": element, "message": msg, "fix": fix}


def check(d):
    out = []
    # R6 near-duplicate attribute / entity names
    seen = {}
    for e in d["entities"]:
        k = e["name"].strip().lower()
        if k in seen:
            out.append(F("NEAR_DUP_ENTITY", e["name"], f"'{e['name']}' ~ '{seen[k]}'", "merge or rename"))
        seen[k] = e["name"]
        s = {}
        for a in e["attributes"]:
            k = a["name"].strip().lower()
            if k in s:
                out.append(F("NEAR_DUP_ATTR", f"{e['name']}.{a['name']}",
                             f"'{a['name']}' ~ '{s[k]}'", "merge or rename"))
            s[k] = a["name"]
    for e in d["entities"]:
        if not any(a.get("pk") for a in e["attributes"]):
            out.append(F("PK_MISSING", e["name"], f"entity '{e['name']}' has no primary key",
                         "declare a primary key"))
    for r in d["relationships"]:
        el = r["name"]
        fe, te = entity(d, r["from"]), entity(d, r["to"])
        fa, ta = attr(fe, r["from_attr"]), attr(te, r["to_attr"])
        # R4 dangling reference
        if not (fa and ta):
            out.append(F("DANGLING_REF", el, "relationship references a missing entity/attribute",
                         "point it at an existing attribute"))
            continue
        # R3 M:N without junction
        if r["cardinality"] == "M:N":
            out.append(F("MN_NO_JUNCTION", el, "M:N relationship modeled directly",
                         f"add junction table with FKs to {r['from']} and {r['to']}"))
        # R1 FK target must be a key (+ R8 swap detection)
        if not is_key(ta):
            single = sum(1 for x in fe["attributes"] if x.get("pk")) == 1
            if single and is_key(fa):
                out.append(F("PK_FK_SWAPPED", el,
                             f"{r['to']}.{r['to_attr']} is not a key but {r['from']}.{r['from_attr']} is",
                             f"reverse: {r['to']}.{r['to_attr']} REFERENCES {r['from']}.{r['from_attr']}"))
            else:
                out.append(F("FK_TARGET_NOT_KEY", el,
                             f"{r['to']}.{r['to_attr']} is neither PK nor unique",
                             f"reference the PK of {r['to']} or mark column unique"))
        # R2 type mismatch
        if "unknown" not in (norm_type(fa["type"]), norm_type(ta["type"])) \
                and norm_type(fa["type"]) != norm_type(ta["type"]):
            out.append(F("FK_TYPE_MISMATCH", el, f"{fa['type']} vs {ta['type']}",
                         f"change {r['from']}.{r['from_attr']} to {ta['type']}"))
        # R7 cardinality vs data
        rows = d.get("data", {})
        tr, fr = rows.get(r["to"]), rows.get(r["from"])
        if tr is not None:
            vals = [x.get(r["to_attr"]) for x in tr]
            if len(vals) != len(set(vals)):
                out.append(F("DATA_TARGET_DUPLICATES", el,
                             f"{r['to']}.{r['to_attr']} has duplicate values in data",
                             "do not reference it, or deduplicate"))
        if fr is not None and r["cardinality"] == "1:1":
            vals = [x.get(r["from_attr"]) for x in fr if x.get(r["from_attr"]) is not None]
            if len(vals) != len(set(vals)):
                out.append(F("CARDINALITY_DATA_MISMATCH", el,
                             "declared 1:1 but data shows many-to-one", "change cardinality to N:1"))
        trunc = set(d.get("data_truncated", []))
        if fr is not None and tr is not None and not ({r["from"], r["to"]} & trunc):
            tv = {x.get(r["to_attr"]) for x in tr}
            bad = [x.get(r["from_attr"]) for x in fr
                   if x.get(r["from_attr"]) is not None and x.get(r["from_attr"]) not in tv]
            if bad:
                out.append(F("ORPHAN_FK_VALUES", el, f"{len(bad)} FK values have no target", "fix data or FK"))
    # R5 cycle of mandatory FKs
    g = {}
    for r in d["relationships"]:
        fa = attr(entity(d, r["from"]), r["from_attr"])
        if fa and not fa.get("nullable", False) and r["from"] != r["to"]:
            g.setdefault(r["from"], []).append((r["to"], r["name"]))
    state = {}

    def dfs(u, path):
        state[u] = 1
        for v, rn in g.get(u, []):
            if state.get(v) == 1:
                out.append(F("CIRCULAR_DEPENDENCY", rn, f"cycle through {v}", "make one FK nullable"))
            elif v not in state:
                dfs(v, path + [u])
        state[u] = 2
    for u in list(g):
        if u not in state:
            dfs(u, [])
    return out


def verdict(d):
    f = check(d)
    return {"valid": not f, "score": max(0.0, 1 - len(f) / max(1, len(d["relationships"]) + 1)), "findings": f}
