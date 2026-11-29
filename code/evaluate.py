"""Score any method on the benchmark with the SAME code. Usage:
  ./.venv/bin/python code/evaluate.py --methods rules gnn gnn_nonames [--split test]
  ./.venv/bin/python code/evaluate.py --methods llm llm_nonames llm_verified --llm-style zero   (Method 3, needs NRP_API_KEY)
Metrics (fix correctness = share of detected errors given the right error type, i.e. the right fix template; per relationship; ground truth = manifest rel_labels, unlisted relationships are correct):
  per error type: precision, recall, F1 of "predicted type == true type"
  detection: is the relationship flagged at all when it truly has an error (recall) / when flagged is it truly wrong (precision)
  diagram YES/NO accuracy: predicted valid == (severity 0)
"""
import argparse, json, os, random, time
from collections import Counter, defaultdict
from erval import model as M, rules, output
from erval.mutate import CORE_TYPES

ap = argparse.ArgumentParser()
ap.add_argument("--methods", nargs="+", default=["rules"])
ap.add_argument("--split", default="test")
ap.add_argument("--gnn", default="models/gnn.pt")
ap.add_argument("--tag", default="", help="suffix for result file names")
ap.add_argument("--sample", type=int, default=0, help="score only this many diagrams, a fixed random subset (0 = all)")
ap.add_argument("--sample-seed", type=int, default=0, help="random seed that picks the subset")
ap.add_argument("--rows", type=int, default=0, help="rules/GNN only: keep at most this many sample rows per table (0 = as stored, up to 50). "
                "Use 20 to give them the same data as the LLM prompt; LLM methods ignore it (they have --llm-rows)")
# Method 3 (LLM) settings, passed to code/erval/llm_method.py (see CFG there)
ap.add_argument("--llm-backend", default="nrp", choices=["nrp", "anthropic", "claude-cli", "codex-cli"],
                help="nrp = open models on NRP; claude-cli / codex-cli = the Claude Code / Codex tool on this computer")
ap.add_argument("--llm-model", default="qwen3")
ap.add_argument("--llm-reasoning", default="off", choices=["off", "low", "default"], help="let the model think first?")
ap.add_argument("--llm-style", default="zero", choices=["zero", "few", "cot"])
ap.add_argument("--llm-verbosity", default="medium", choices=["terse", "medium", "detailed"])
ap.add_argument("--llm-rows", type=int, default=20, help="sample rows shown per table")
ap.add_argument("--llm-run", type=int, default=0, help="repeat number (separate cache entry)")
ap.add_argument("--llm-workers", type=int, default=8, help="parallel API requests (NRP fair use: <= 8 to 16, 2 for kimi/glm-5)")
ap.add_argument("--llm-consistency", action="store_true", help="also run name-blind; report how often names change the verdict")
ap.add_argument("--llm-offline", action="store_true", help="use cached answers only, never call the API")
a = ap.parse_args()


def make(method):
    if method == "rules":
        return lambda d: output.from_rules(d, rules.check(d))
    if method in ("gnn", "gnn_nonames"):
        from erval import gnn
        net = gnn.load(a.gnn)
        return lambda d: gnn.predict_report(net, d, mask_names=(method == "gnn_nonames"))
    if method in ("hybrid", "hybrid_sem"):
        # rules decide first (exact); the GNN only fills gaps. hybrid_sem lets it add ONLY the semantic error
        # FK_WRONG_TARGET, because rules are already exact on the structural types.
        from erval import gnn
        net = gnn.load(a.gnn)
        def hybrid(d):
            r1 = output.from_rules(d, rules.check(d)); r2 = gnn.predict_report(net, d)
            flags = []
            for x, y in zip(r1["relationships"], r2["relationships"]):
                if x["error_type"]:
                    flags.append((x["name"], x["error_type"], x["fix"]))
                elif y["error_type"] and (method == "hybrid" or y["error_type"] == "FK_WRONG_TARGET"):
                    flags.append((y["name"], y["error_type"], y["fix"]))
            return output.standard_report(d, flags)
        return hybrid
    if method in ("llm", "llm_nonames", "llm_verified", "hybrid_llm"):
        from erval import llm_method as L
        L.configure(backend=a.llm_backend, model=a.llm_model, reasoning=a.llm_reasoning, style=a.llm_style, verbosity=a.llm_verbosity, rows=a.llm_rows, run=a.llm_run,
                    workers=a.llm_workers, consistency=a.llm_consistency, offline=a.llm_offline)
        blind = method == "llm_nonames" or a.llm_consistency
        L.prefetch([M.load(f"data/dataset/{m['split']}/{m['id']}.json") for m in man],
                   anonymize=(True,) if method == "llm_nonames" else ((False, True) if blind else (False,)))
        def hybrid_llm(d):
            # like hybrid_sem: rules decide first (exact); the LLM may only add the semantic error FK_WRONG_TARGET
            r1 = output.from_rules(d, rules.check(d)); r2 = L.validate(d)
            flags = [(x["name"], x["error_type"], x["fix"]) if x["error_type"] else (y["name"], y["error_type"], y["fix"])
                     for x, y in zip(r1["relationships"], r2["relationships"])
                     if x["error_type"] or y["error_type"] == "FK_WRONG_TARGET"]
            return output.standard_report(d, flags)
        return {"llm": L.validate, "llm_nonames": L.validate_nonames, "llm_verified": L.validate_verified,
                "hybrid_llm": hybrid_llm}[method]
    raise SystemExit(f"unknown method {method}")


def cap_rows(d, n):
    """Keep at most n sample rows per table and mark the cut tables as truncated (so the orphan check skips them)."""
    cut = set(d.get("data_truncated", []))
    for t, R in d.get("data", {}).items():
        if len(R) > n:
            d["data"][t] = R[:n]; cut.add(t)
    d["data_truncated"] = sorted(cut)


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


man = [json.loads(l) for l in open("data/dataset/manifest.jsonl") if json.loads(l)["split"] == a.split]
if a.sample and a.sample < len(man):                     # fixed random subset, kept in manifest order
    keep = set(random.Random(a.sample_seed).sample(range(len(man)), a.sample))
    man = [m for i, m in enumerate(man) if i in keep]
os.makedirs("results", exist_ok=True)
summary = {}
for method in a.methods:
    predict = make(method)
    tp, fp, fn = Counter(), Counter(), Counter()
    det = Counter(); dia_ok = dia_n = 0; typed_ok = 0
    sev_dia = defaultdict(lambda: [0, 0])
    by_sev = defaultdict(lambda: [0, 0])                 # severity -> [error relationships found, total errors]
    t0 = time.time(); flips = n_rels = 0
    for m in man:
        d = M.load(f"data/dataset/{m['split']}/{m['id']}.json")
        if a.rows and not method.startswith(("llm", "hybrid_llm")):
            cap_rows(d, a.rows)
        rep = predict(d)
        for r in rep["relationships"]:
            n_rels += 1; flips += bool(r.get("prior_driven"))
            true = m["rel_labels"].get(r["name"])
            pred = r["error_type"]
            if true:
                det["err"] += 1; by_sev[m["severity"]][1] += 1
                if pred:
                    det["tp"] += 1; by_sev[m["severity"]][0] += 1; typed_ok += (pred == true)
            elif pred:
                det["fp"] += 1
            if true and pred == true: tp[true] += 1
            if pred and pred != true: fp[pred] += 1
            if true and pred != true: fn[true] += 1
        ok_ = rep["valid"] == (m["severity"] == 0)
        dia_n += 1; dia_ok += ok_; sev_dia[m["severity"]][0] += ok_; sev_dia[m["severity"]][1] += 1
    secs = time.time() - t0
    extra = {}
    if method.startswith("llm"):
        from erval import llm_method as L
        secs = round(L.STATS["api_seconds"], 2) or secs          # time spent waiting for the API (0 if all cached)
        extra = {"llm": {k: L.CFG[k] for k in ("backend", "model", "reasoning", "style", "verbosity", "rows", "temperature", "run")},
                 "llm_stats": dict(L.STATS), "verify": dict(L.VERIFY) if method == "llm_verified" else None}
        if a.llm_consistency and method == "llm":
            extra["prior_driven_share"] = round(flips / max(1, n_rels), 4)
    dp, dr, df = prf(det["tp"], det["fp"], det["err"] - det["tp"])
    res = {"method": method, "split": a.split, "diagrams": dia_n, "seconds": round(secs, 2),
           "diagram_yes_no_accuracy": round(dia_ok / dia_n, 4),
           "diagram_acc_by_severity": {str(k): round(v[0] / v[1], 3) for k, v in sorted(sev_dia.items())},
           "fix_correct_given_detected": round(typed_ok / max(1, det["tp"]), 4),
           "macro_f1": round(sum(prf(tp[t], fp[t], fn[t])[2] for t in CORE_TYPES) / len(CORE_TYPES), 4),
           "detection": {"precision": round(dp, 4), "recall": round(dr, 4), "f1": round(df, 4)},
           "per_type": {t: dict(zip(("precision", "recall", "f1"), [round(x, 3) for x in prf(tp[t], fp[t], fn[t])]),
                                support=tp[t] + fn[t]) for t in CORE_TYPES},
           "detection_recall_by_severity": {str(s): round(v[0] / v[1], 3) for s, v in sorted(by_sev.items())},
           "sample": a.sample or None, **extra}
    json.dump(res, open(f"results/{method}{a.tag}_{a.split}.json", "w"), indent=1)
    summary[method] = res
for method, r in summary.items():
    print(f"\n== {method} on {r['split']} ({r['diagrams']} diagrams, {r['seconds']}s) | diagram YES/NO acc {r['diagram_yes_no_accuracy']}"
          f" | detection P/R/F1 {r['detection']['precision']}/{r['detection']['recall']}/{r['detection']['f1']}")
    for t, v in r["per_type"].items():
        print(f"   {t:28s} P {v['precision']:.3f} R {v['recall']:.3f} F1 {v['f1']:.3f}  (n={v['support']})")
