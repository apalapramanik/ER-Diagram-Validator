"""Text-diagram importers: PlantUML (IE notation) and Mermaid erDiagram -> ER JSON.

These formats do not say WHICH column a relationship references, so we resolve it:
FK column = attribute tagged FK on the 'many' side whose name mentions the target
entity; referenced column = the target's PK. Anything unresolved is reported in
d["warnings"] (never guessed silently) and the checker then flags it as DANGLING_REF.
"""
import re

REL = re.compile(r'^(\S+)\s+([|}o{]+)(--|\.\.)([|}o{]+)\s+(\S+)(?:\s*:\s*(.*))?$')


def _many(tok):
    return "{" in tok or "}" in tok


def _new_entity(d, name):
    e = {"name": name, "attributes": []}
    d["entities"].append(e)
    return e


def _attr(name, typ, keys, mandatory=None):
    a = {"name": name, "type": (typ or "unknown").strip().lower()}
    keys = {k.upper() for k in keys}
    if "PK" in keys:
        a["pk"] = True
    if keys & {"UK", "UNIQUE"}:
        a["unique"] = True
    if "FK" in keys:
        a["_fk"] = True
    a["nullable"] = False if ("PK" in keys or mandatory) else True
    return a


def _resolve(d, rels, warnings):
    ents = {e["name"]: e for e in d["entities"]}
    pk_of = lambda e: next((a["name"] for a in e["attributes"] if a.get("pk")), None)
    for e in d["entities"]:  # single-column PK implies unique
        if sum(1 for a in e["attributes"] if a.get("pk")) == 1:
            for a in e["attributes"]:
                if a.get("pk"):
                    a["unique"] = True

    def fk_cand(holder, target):
        t = target["name"].lower()
        c = [a for a in holder["attributes"] if a.get("_fk") and t in a["name"].lower()]
        if not c:
            c = [a for a in holder["attributes"] if t in a["name"].lower() and not a.get("pk")
                 and a["name"].lower() != t]
        if not c:
            c = [a for a in holder["attributes"] if a.get("_fk")]
        return c[0] if len(c) == 1 else None

    for (A, lm, rm, B, label) in rels:
        if A not in ents: ents[A] = _new_entity(d, A)
        if B not in ents: ents[B] = _new_entity(d, B)
        ea, eb = ents[A], ents[B]
        ma, mb = _many(lm), _many(rm)
        nm = f"{A}-{label or 'rel'}-{B}"
        if ma and mb:
            d["relationships"].append({"name": nm, "from": A, "from_attr": pk_of(ea), "to": B,
                                       "to_attr": pk_of(eb), "cardinality": "M:N"})
            continue
        if ma:      holder, target, tmark = ea, eb, rm
        elif mb:    holder, target, tmark = eb, ea, lm
        else:       # 1:1 -> holder is the side that has a FK candidate, else right side
            holder, target, tmark = (ea, eb, rm) if fk_cand(ea, eb) and not fk_cand(eb, ea) else (eb, ea, lm)
        fk = fk_cand(holder, target)
        tpk = pk_of(target)
        card = "N:1" if (ma or mb) else "1:1"
        if fk is None or tpk is None:
            warnings.append(f"{nm}: could not resolve FK column/target key "
                            f"(holder={holder['name']}, target={target['name']}); tag FK columns")
        else:
            fk["nullable"] = "o" in tmark
            if card == "1:1":
                fk["unique"] = True
        d["relationships"].append({"name": nm, "from": holder["name"], "from_attr": fk["name"] if fk else None,
                                   "to": target["name"], "to_attr": tpk, "cardinality": card})
    for e in d["entities"]:
        for a in e["attributes"]:
            a.pop("_fk", None)
    d["warnings"] = warnings
    return d


def from_plantuml(text, name="plantuml"):
    d = {"name": name, "entities": [], "relationships": []}
    alias, rels, cur = {}, [], None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("'", "@", "!", "skinparam", "hide", "title")):
            continue
        m = re.match(r'^(?:entity|class|object)\s+(?:"([^"]+)"|(\S+?))(?:\s+as\s+(\S+))?\s*(\{)?\s*$', line)
        if m:
            nm = m.group(1) or m.group(2)
            cur = _new_entity(d, nm)
            alias[m.group(3) or nm] = nm
            if not m.group(4):
                cur = None
            continue
        if line == "}":
            cur = None
            continue
        if cur is not None:
            if re.match(r'^[-=.]{2,}$', line):
                continue
            m = re.match(r'^([*+#~-]*)\s*([^:<\s][^:<]*?)\s*(?::\s*([^<]*?))?\s*((?:<<[^>]*>>\s*)*)$', line)
            if m:
                keys = [k.strip() for g in re.findall(r'<<([^>]*)>>', m.group(4)) for k in g.split(",")]
                keys = [re.sub(r'\(.*\)', '', k) for k in keys]
                cur["attributes"].append(_attr(m.group(2).strip(), m.group(3), keys, mandatory="*" in m.group(1)))
            continue
        m = REL.match(line)
        if m:
            A, lm, _, rm, B, lab = m.groups()
            rels.append((alias.get(A, A), lm, rm, alias.get(B, B), (lab or "").strip().strip('"')))
    return _resolve(d, rels, [])


def from_mermaid(text, name="mermaid"):
    d = {"name": name, "entities": [], "relationships": []}
    rels, cur, ents = [], None, {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("%%", "erDiagram")):
            continue
        if cur is not None:
            if line == "}":
                cur = None
                continue
            m = re.match(r'^(\S+)\s+(\S+)(?:\s+([A-Za-z, ]+?))?(?:\s+"[^"]*")?$', line)
            if m:
                keys = [k.strip() for k in (m.group(3) or "").split(",") if k.strip()]
                cur["attributes"].append(_attr(m.group(2), m.group(1), keys))
            continue
        m = re.match(r'^(\S+)\s*\{$', line)
        if m:
            nm = m.group(1)
            cur = ents.get(nm) or _new_entity(d, nm)
            ents[nm] = cur
            continue
        m = REL.match(line)
        if m:
            A, lm, _, rm, B, lab = m.groups()
            rels.append((A, lm, rm, B, (lab or "").strip().strip('"')))
    return _resolve(d, rels, [])
