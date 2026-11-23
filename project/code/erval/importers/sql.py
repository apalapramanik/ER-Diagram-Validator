"""SQL importer: SQLite file or DDL text -> ER JSON (erval.model schema).

DDL text is executed in an in-memory SQLite DB, then read via PRAGMAs, so any
SQLite-compatible DDL works. MySQL/Postgres-only syntax may need light cleanup.
Sample rows are included (capped) when a database file/inserts are available.
"""
import sqlite3
from pathlib import Path


def _q(n):
    return '"' + n.replace('"', '""') + '"'


def from_connection(con, name="db", max_rows=200, with_data=True):
    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    d = {"name": name, "entities": [], "relationships": []}
    info = {}
    for t in tables:
        cols = con.execute(f"PRAGMA table_info({_q(t)})").fetchall()  # cid,name,type,notnull,dflt,pk
        uniq = set()
        for idx in con.execute(f"PRAGMA index_list({_q(t)})").fetchall():  # seq,name,unique,...
            if idx[2]:
                ic = [c[2] for c in con.execute(f"PRAGMA index_info({_q(idx[1])})")]
                if len(ic) == 1:
                    uniq.add(ic[0])
        npk = sum(1 for c in cols if c[5])
        attrs = []
        for c in cols:
            a = {"name": c[1], "type": (c[2] or "").lower() or "unknown"}
            if c[5]:
                a["pk"] = True
            if c[1] in uniq or (c[5] and npk == 1):
                a["unique"] = True
            a["nullable"] = not (c[3] or c[5])
            attrs.append(a)
        d["entities"].append({"name": t, "attributes": attrs})
        info[t] = {a["name"]: a for a in attrs}
    for t in tables:
        for fk in con.execute(f"PRAGMA foreign_key_list({_q(t)})").fetchall():
            _id, _seq, ref, frm, to = fk[:5]
            if to is None:  # implicit reference to target PK
                pks = [n for n, a in info.get(ref, {}).items() if a.get("pk")]
                to = pks[0] if len(pks) == 1 else None
            fa = info[t].get(frm, {})
            card = "1:1" if fa.get("unique") and not (fa.get("pk") and sum(
                1 for a in info[t].values() if a.get("pk")) > 1) else "N:1"
            d["relationships"].append({
                "name": f"{t}.{frm}->{ref}.{to}", "from": t, "from_attr": frm,
                "to": ref, "to_attr": to, "cardinality": card})
    if with_data:
        data, trunc = {}, []
        for t in tables:
            if con.execute(f"SELECT COUNT(*) FROM {_q(t)}").fetchone()[0] > max_rows:
                trunc.append(t)
            cur = con.execute(f"SELECT * FROM {_q(t)} LIMIT {int(max_rows)}")
            cn = [c[0] for c in cur.description]
            rows = [dict(zip(cn, [("<blob>" if isinstance(v, bytes) else v) for v in r])) for r in cur.fetchall()]
            if rows:
                data[t] = rows
        if data:
            d["data"] = data
        if trunc:
            d["data_truncated"] = trunc  # row sample only: completeness checks (orphans) must skip these
    return d


def from_sqlite(path, **kw):
    con = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    con.text_factory = lambda b: b.decode("utf-8", "replace")
    try:
        return from_connection(con, name=Path(path).stem, **kw)
    finally:
        con.close()


def from_ddl(text, name="ddl", **kw):
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(text)
        return from_connection(con, name=name, **kw)
    finally:
        con.close()
