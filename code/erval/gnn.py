"""Method 2: graph neural network (relational GNN) that judges every relationship.

PLAIN-LANGUAGE IDEA
  Turn the ER diagram into a graph: every table and every column is a dot (node); lines (edges) connect a table
  to its columns and a foreign-key column to the column it points at. Each node starts with simple facts
  (data type, is it a key, how unique are its values, a fingerprint of its name). Then, for a few rounds,
  every node takes a weighted average of its neighbours' facts and mixes it with its own ("message passing"),
  so a node ends up knowing about its surroundings. Finally, for each relationship we look at the four nodes
  involved (FK column, target column, their two tables) plus relationship evidence (e.g. share of FK values found
  in the target) and a small network outputs: valid, or one of the 7 error types.

WHAT IS NEW HERE
  1. Matched-pair training (OPTIONAL, off by default): a clean diagram and its corrupted twin are in the same batch,
     and relationships that did not change must get the same prediction in both (consistency loss). Our ablation
     showed it hurts, so it is kept only as a reported negative result (code/train_gnn.py --consistency 1).
  2. Name masking: in training, names are sometimes hidden, so the model cannot rely on names alone. At test time we
     report results with and without names.
  3. Data evidence (inclusion dependency) as an input.
"""
import difflib, random, re, zlib
import numpy as np
import torch
import torch.nn as nn
from .model import entity, attr
from .mutate import CORE_TYPES
from .rules import norm_type

CLASSES = ["VALID"] + CORE_TYPES                       # class 0 = relationship is correct
TYPES = ["int", "varchar", "real", "decimal", "date", "datetime", "boolean", "blob", "unknown"]
CARD = ["N:1", "1:1", "M:N"]
NAME_DIM = 32
REL_ET = 4                                              # edge types: has_col, col_of, fk, fk_reverse


def name_vec(name):
    """Fingerprint of a name: counts of 3-letter pieces, hashed into NAME_DIM slots, scaled to length 1."""
    s = f"##{re.sub(r'[^a-z0-9]', '', name.lower())}##"
    v = np.zeros(NAME_DIM, dtype=np.float32)
    for i in range(len(s) - 2):
        v[zlib.crc32(s[i:i + 3].encode()) % NAME_DIM] += 1
    n = np.linalg.norm(v)
    return v / n if n else v


def sim(a, b):
    """How alike two names are, 0 to 1 (Python's difflib ratio)."""
    n = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    return difflib.SequenceMatcher(None, n(a), n(b)).ratio()


def _vals(d, ent, col):
    rows = d.get("data", {}).get(ent)
    return None if rows is None else [r.get(col) for r in rows]


def _share(vals, pool):
    vals = [v for v in vals if v is not None]
    return (sum(v in pool for v in vals) / len(vals)) if vals else None


def build_graph(d, mask_names=False, use_data=True, alt=False):
    """Diagram dict -> graph tensors + one record per relationship.
    use_data=False hides all sample rows (ablation: no data evidence).
    alt=True adds "would another table explain this FK better?" evidence (see below)."""
    if not use_data:
        d = {k: v for k, v in d.items() if k not in ("data", "data_truncated")}
    trunc = set(d.get("data_truncated", []))
    ents = d["entities"]
    n_in, n_out = {}, {}
    for r in d["relationships"]:
        n_out[r["from"]] = n_out.get(r["from"], 0) + 1
        n_in[r["to"]] = n_in.get(r["to"], 0) + 1
    feats, idx, edges = [], {}, [[] for _ in range(REL_ET)]

    def add(vec):
        feats.append(vec)
        return len(feats) - 1

    F_COL = 2 + len(TYPES) + 6
    for e in ents:
        nv = np.zeros(NAME_DIM, np.float32) if mask_names else name_vec(e["name"])
        npk = sum(1 for a in e["attributes"] if a.get("pk"))
        v = np.zeros(F_COL, np.float32)
        v[0] = 1
        v[-6:] = [len(e["attributes"]) / 10, npk / 3, n_in.get(e["name"], 0) / 5, n_out.get(e["name"], 0) / 5, 0, 0]
        ti = add(np.concatenate([v, nv]))
        idx[(e["name"], None)] = ti
        for a in e["attributes"]:
            v = np.zeros(F_COL, np.float32)
            v[1] = 1
            t = norm_type(a["type"])
            v[2 + (TYPES.index(t) if t in TYPES else TYPES.index("unknown"))] = 1
            vals = _vals(d, e["name"], a["name"])
            u = nl = h = 0.0
            if vals:
                h = 1.0
                nn_ = [x for x in vals if x is not None]
                u = len(set(nn_)) / len(nn_) if nn_ else 0.0
                nl = 1 - len(nn_) / len(vals)
            v[2 + len(TYPES):] = [float(bool(a.get("pk"))), float(bool(a.get("unique"))),
                                  float(a.get("nullable", False)), h, u, nl]
            nv = np.zeros(NAME_DIM, np.float32) if mask_names else name_vec(a["name"])
            ci = add(np.concatenate([v, nv]))
            idx[(e["name"], a["name"])] = ci
            edges[0].append((ti, ci)); edges[1].append((ci, ti))
    rels = []
    for r in d["relationships"]:
        fa = attr(entity(d, r["from"]), r["from_attr"]); ta = attr(entity(d, r["to"]), r["to_attr"])
        if fa is None or ta is None:
            continue                                    # dangling reference: not scored by this model
        fc, tc = idx[(r["from"], r["from_attr"])], idx[(r["to"], r["to_attr"])]
        edges[2].append((fc, tc)); edges[3].append((tc, fc))
        fv, tv = _vals(d, r["from"], r["from_attr"]), _vals(d, r["to"], r["to_attr"])
        inc = _share(fv, set(x for x in tv if x is not None)) if (fv and tv and r["to"] not in trunc) else None
        rev = _share(tv, set(x for x in fv if x is not None)) if (fv and tv and r["from"] not in trunc) else None
        te = entity(d, r["to"]); fe = entity(d, r["from"])
        tm = {True: 1.0, False: 0.0}[norm_type(fa["type"]) == norm_type(ta["type"])]
        card = [float(r["cardinality"] == c) for c in CARD]
        s1 = 0.0 if mask_names else sim(r["from_attr"], r["to"])
        s2 = 0.0 if mask_names else sim(r["from_attr"], r["to_attr"])
        s3 = 0.0 if mask_names else float(r["to"].lower() in r["from_attr"].lower())
        ef = [inc or 0.0, float(inc is not None), rev or 0.0, float(rev is not None), tm,
              *card, float(bool(ta.get("pk") or ta.get("unique"))),
              float(sum(1 for a in fe["attributes"] if a.get("pk")) == 1 and bool(fa.get("pk"))),
              float(any(a.get("pk") for a in te["attributes"])), s1, s2, s3]
        if alt:
            ef += alt_evidence(d, r, fa, inc, trunc, mask_names)
        rels.append({"name": r["name"], "fk": fc, "tc": tc, "st": idx[(r["from"], None)],
                     "tt": idx[(r["to"], None)], "ef": np.array(ef, np.float32)})
    return {"x": np.stack(feats), "edges": edges, "rels": rels}


def alt_evidence(d, r, fa, inc, trunc, mask_names):
    """Five numbers answering: is there ANOTHER table that explains this FK column better than the one it points at?
    name gap  : best name similarity (FK column vs another table's name) minus the same for the actual target
    name rank : 1 if the actual target is the best name match among all tables
    incl gap  : best share of FK values found in another table's single-column PK, minus the share in the actual target
    n full    : how many other tables contain ALL the FK values (small integer ids overlap a lot, so many = weak evidence)
    has alt   : 1 if the data comparison was possible"""
    others = [e for e in d["entities"] if e["name"] not in (r["from"], r["to"])]
    ng = nr = 0.0
    if not mask_names and others:
        base = sim(r["from_attr"], r["to"])
        best = max(sim(r["from_attr"], e["name"]) for e in others)
        ng, nr = best - base, float(base >= best)
    gap = nfull = has = 0.0
    fv = _vals(d, r["from"], r["from_attr"])
    if fv and inc is not None:
        incs = []
        for e in others:
            pks = [a for a in e["attributes"] if a.get("pk")]
            if len(pks) != 1 or e["name"] in trunc or norm_type(pks[0]["type"]) != norm_type(fa["type"]):
                continue
            tv = _vals(d, e["name"], pks[0]["name"])
            if tv:
                incs.append(_share(fv, set(x for x in tv if x is not None)) or 0.0)
        if incs:
            gap, nfull, has = max(incs) - inc, sum(1 for x in incs if x >= 0.999) / 5, 1.0
    return [ng, nr, gap, nfull, has]


def batch(graphs):
    """Stack several graphs into one big graph by shifting node numbers."""
    xs, es, off = [], [[] for _ in range(REL_ET)], 0
    R = {k: [] for k in ("fk", "tc", "st", "tt")}
    EF, owner = [], []
    for gi, g in enumerate(graphs):
        xs.append(g["x"])
        for t in range(REL_ET):
            es[t] += [(a + off, b + off) for a, b in g["edges"][t]]
        for r in g["rels"]:
            for k in R:
                R[k].append(r[k] + off)
            EF.append(r["ef"]); owner.append(gi)
        off += len(g["x"])
    T = lambda a: torch.tensor(a, dtype=torch.long)
    edge_t = [(T([a for a, _ in e]), T([b for _, b in e])) if e else (T([]), T([])) for e in es]
    return {"x": torch.tensor(np.concatenate(xs)), "edges": edge_t,
            "R": {k: T(v) for k, v in R.items()},
            "ef": torch.tensor(np.stack(EF)) if EF else torch.zeros(0, 1), "owner": owner, "n": off}


class RGCN(nn.Module):
    """Relational graph convolution: one weight matrix per edge type; neighbour messages are averaged."""
    def __init__(self, hid):
        super().__init__()
        self.self_w = nn.Linear(hid, hid)
        self.rel_w = nn.ModuleList([nn.Linear(hid, hid, bias=False) for _ in range(REL_ET)])

    def forward(self, h, edges):
        out = self.self_w(h)
        for w, (src, dst) in zip(self.rel_w, edges):
            if len(src) == 0:
                continue
            m = w(h)[src]
            agg = torch.zeros_like(h).index_add_(0, dst, m)
            deg = torch.zeros(h.shape[0]).index_add_(0, dst, torch.ones(len(dst))).clamp(min=1)
            out = out + agg / deg[:, None]
        return torch.relu(out)


class RelGNN(nn.Module):
    def __init__(self, in_dim, ef_dim, hid=64, layers=2, drop=0.1):
        super().__init__()
        self.inp = nn.Linear(in_dim, hid)
        self.layers = nn.ModuleList([RGCN(hid) for _ in range(layers)])
        self.drop = nn.Dropout(drop)
        self.head = nn.Sequential(nn.Linear(4 * hid + ef_dim, hid), nn.ReLU(), nn.Dropout(drop),
                                  nn.Linear(hid, len(CLASSES)))

    def forward(self, b):
        h = torch.relu(self.inp(b["x"]))
        for layer in self.layers:
            h = self.drop(layer(h, b["edges"]))
        R = b["R"]
        z = torch.cat([h[R["fk"]], h[R["tc"]], h[R["st"]], h[R["tt"]], b["ef"]], dim=1)
        return self.head(z)                              # one row of class scores per relationship


FIX = {
    "FK_TARGET_NOT_KEY": "make the FK reference the primary key of the target table",
    "PK_MISSING": "declare a primary key on the referenced table",
    "PK_FK_SWAPPED": "reverse the relationship: the FK must be on the many side, pointing at the PK",
    "FK_TYPE_MISMATCH": "give the FK column the same data type as the referenced key",
    "FK_WRONG_TARGET": "re-point the FK to the table it actually describes",
    "MN_NO_JUNCTION": "add a junction table with one FK to each side",
    "CARDINALITY_DATA_MISMATCH": "change the declared cardinality to match the data",
}


def predict_report(model, d, mask_names=False):
    """Run the trained model on one diagram and return the standard report (code/erval/output.py)."""
    from .output import standard_report
    g = build_graph(d, mask_names, getattr(model, "use_data", True), getattr(model, "alt", False))
    flags = []
    if g["rels"]:
        model.eval()
        with torch.no_grad():
            prob = torch.softmax(model(batch([g])), 1)
        tau = getattr(model, "tau", None)
        if tau is None:
            pred = prob.argmax(1).tolist()
        else:                                    # flag only if P(error) > tau, then pick the most likely error type
            pred = [(1 + int(p[1:].argmax())) if float(1 - p[0]) > tau else 0 for p in prob]
        flags = [(r["name"], CLASSES[p], FIX[CLASSES[p]]) for r, p in zip(g["rels"], pred) if p != 0]
    return standard_report(d, flags)


def save(model, path, cfg, opts=None):
    torch.save({"state": model.state_dict(), "cfg": cfg, "opts": opts or {}}, path)


def load(path):
    ck = torch.load(path, weights_only=False)
    m = RelGNN(**ck["cfg"]); m.load_state_dict(ck["state"]); m.eval()
    o = ck.get("opts", {})
    m.use_data, m.alt, m.tau = o.get("use_data", True), o.get("alt", False), o.get("tau")
    return m
