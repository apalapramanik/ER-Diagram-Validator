"""Convert all raw SQLite sources in data/raw -> data/clean/<source>/<db>.json and report
how many pass the Method 1 checker. Usage: python3 code/build_clean.py [--max-rows 50]"""
import argparse, glob, json, os
from erval.importers import sql
from erval import model, rules

ap = argparse.ArgumentParser()
ap.add_argument("--max-rows", type=int, default=50)
ap.add_argument("--min-rel", type=int, default=2, help="min relationships for a usable base diagram")
a = ap.parse_args()

SRC = {"spider_train_dev": "data/raw/spider/spider_data/database/*/*.sqlite",
       "spider_test": "data/raw/spider/spider_data/test_database/*/*.sqlite",
       "chinook": "data/raw/chinook/*.sqlite", "northwind": "data/raw/northwind/*.db",
       "sakila": "data/raw/sakila/*.db"}
stats, report = {}, []
for src, pat in SRC.items():
    os.makedirs(f"data/clean/{src}", exist_ok=True)
    st = stats[src] = dict(found=0, converted=0, too_few_rel=0, error=0, passes_m1=0)
    for path in sorted(glob.glob(pat)):
        st["found"] += 1
        try:
            d = sql.from_sqlite(path, max_rows=a.max_rows)
        except Exception as e:
            st["error"] += 1; report.append((src, path, "ERROR " + str(e)[:80])); continue
        if len(d["relationships"]) < a.min_rel:
            st["too_few_rel"] += 1; continue
        st["converted"] += 1
        v = rules.verdict(d)
        d["m1_clean"] = v["valid"]
        d["source"] = src
        if v["valid"]: st["passes_m1"] += 1
        else: report.append((src, d["name"], sorted({f["rule"] for f in v["findings"]})))
        model.save(d, f"data/clean/{src}/{d['name']}.json")
print(json.dumps(stats, indent=1))
tot = {k: sum(s[k] for s in stats.values()) for k in next(iter(stats.values()))}
print("TOTAL", tot)
from collections import Counter
c = Counter(r for _, _, rs in report if isinstance(rs, list) for r in rs)
print("rules firing on 'clean' source diagrams:", dict(c))
print("errors:", [r for r in report if isinstance(r[2], str)][:5])
