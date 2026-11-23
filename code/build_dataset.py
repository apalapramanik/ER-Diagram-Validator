"""Build the labeled benchmark: clean bases (passing Method 1) + injected-error variants.
Split is BY DATABASE (a schema and its corruptions never straddle train/test):
  train = Spider train/dev databases;  test = Spider test databases + Chinook/Northwind/Sakila.
Usage: python3 code/build_dataset.py [--severities 1 2 3] [--variants 2] [--seed 0]"""
import argparse, glob, json, os, shutil
from collections import Counter
from erval import model, mutate, rules

ap = argparse.ArgumentParser()
ap.add_argument("--severities", type=int, nargs="+", default=[1, 2, 3])
ap.add_argument("--variants", type=int, default=2, help="corrupted variants per base per severity")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--types", nargs="+", default=mutate.CORE_TYPES, help="error types to inject (default: PK/FK core set)")
ap.add_argument("--out", default="data/dataset")
a = ap.parse_args()

SPLIT = {"spider_train_dev": "train", "spider_test": "test",
         "chinook": "test", "northwind": "test", "sakila": "test"}
shutil.rmtree(a.out, ignore_errors=True)
manifest, skipped = [], Counter()
for src, split in SPLIT.items():
    os.makedirs(f"{a.out}/{split}", exist_ok=True)
    for path in sorted(glob.glob(f"data/clean/{src}/*.json")):
        base = model.load(path)
        if not base.pop("m1_clean", False):
            skipped["base_flawed"] += 1; continue
        base.pop("source", None)
        items = [("clean", 0, 0, base, [])]
        for sev in a.severities:
            for k in range(a.variants):
                seed = int.from_bytes(f"{src}{base['name']}{sev}{k}{a.seed}".encode(), "big") % (2**31)
                d, labels, done = mutate.corrupt(base, severity=sev, seed=seed, types=a.types)
                if done < sev:
                    skipped["mutation_not_applicable"] += 1; continue
                items.append(("corrupt", sev, k, d, labels))
        for kind, sev, k, d, labels in items:
            did = f"{src}__{base['name']}__" + ("clean" if kind == "clean" else f"s{sev}v{k}")
            d["name"] = did
            model.save(d, f"{a.out}/{split}/{did}.json")
            manifest.append({"id": did, "split": split, "source": src, "base": base["name"],
                             "severity": sev, "labels": labels,
                             "n_relationships": len(d["relationships"]),
                             "rel_labels": {l["element"]: l["type"] for l in labels}})
with open(f"{a.out}/manifest.jsonl", "w") as f:
    for m in manifest:
        f.write(json.dumps(m) + "\n")
json.dump(vars(a), open(f"{a.out}/config.json", "w"), indent=1)

print("diagrams:", len(manifest), dict(Counter(m["split"] for m in manifest)))
print("bases per split:", {s: len({m['base'] for m in manifest if m['split'] == s}) for s in ("train", "test")})
print("by severity:", dict(sorted(Counter(m["severity"] for m in manifest).items())))
print("injected errors by type:", dict(Counter(l["type"] for m in manifest for l in m["labels"])))
print("skipped:", dict(skipped))

# sanity: Method 1 on the benchmark (clean should pass; corrupted should be flagged)
fp = tp = n_clean = n_bad = 0; miss = Counter(); tot = Counter()
for m in manifest:
    d = model.load(f"{a.out}/{m['split']}/{m['id']}.json")
    found = {f["rule"] for f in rules.check(d)}
    if m["severity"] == 0:
        n_clean += 1; fp += bool(found)
    else:
        n_bad += 1; tp += bool(found)
        for l in m["labels"]:
            tot[l["type"]] += 1; miss[l["type"]] += l["type"] not in found
print(f"M1 sanity: false-positive on clean {fp}/{n_clean}; corrupted flagged {tp}/{n_bad}")
print("M1 missed injected types:", {t: f"{miss[t]}/{tot[t]}" for t in tot})
print("size MB:", round(sum(os.path.getsize(p) for p in glob.glob(a.out + '/*/*.json')) / 1e6, 1))
