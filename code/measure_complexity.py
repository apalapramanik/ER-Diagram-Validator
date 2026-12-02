"""Time and computational complexity of the three methods, measured on the test diagrams. Usage:
  PYTHONPATH=code ./.venv/bin/python code/measure_complexity.py [--repeats 5] [--train-epochs 10]
Writes results/complexity.json. Per test diagram it records the size (tables T, columns C, relationships R, sample rows) and
  - Method 1 (rules): wall time of the whole check (median of --repeats runs);
  - Method 2 (GNN): wall time of graph building and of the forward pass (median), floating-point operations of one forward
    pass (torch FlopCounterMode), number of parameters, model file size, training time per epoch;
  - Method 3 (LLM): input tokens, output tokens and request seconds taken from the stored answers (results/llm_cache.jsonl).
Then it fits  time = a * size^b  on a log-log scale (b is the empirical exponent: 1 = linear, 2 = quadratic) for each method.
Single CPU thread, models in evaluation mode, no GPU."""
import argparse, json, os, statistics as S, subprocess, sys, time
import numpy as np
import torch
from torch.utils.flop_counter import FlopCounterMode
from erval import model as M, rules, output, gnn

torch.set_num_threads(1)
ap = argparse.ArgumentParser()
ap.add_argument("--repeats", type=int, default=5)
ap.add_argument("--gnn", default="models/default_s0.pt")
ap.add_argument("--train-epochs", type=int, default=10, help="epochs of a timing run of train_gnn.py (0 = skip)")
a = ap.parse_args()

man = [json.loads(l) for l in open("data/dataset/manifest.jsonl") if json.loads(l)["split"] == "test"]
net = gnn.load(a.gnn); net.eval()


def med(f, n):
    ts = []
    for _ in range(n):
        t0 = time.perf_counter(); f(); ts.append(time.perf_counter() - t0)
    return S.median(ts) * 1000                          # milliseconds


# --- LLM numbers from the answer cache (haiku, few-shot / medium, run 0, names visible)
llm = {}
for line in open("results/llm_cache.jsonl"):
    if not line.strip():
        continue
    x = json.loads(line)
    if x.get("model") == "haiku" and x.get("style") == "few" and x.get("verbosity") == "medium" and x.get("run") == 0 and not x.get("anonymized"):
        llm[x["diagram"]] = (x.get("seconds"), x.get("input_tokens"), x.get("output_tokens"))

rows = []
for m in man:
    d = M.load(f"data/dataset/{m['split']}/{m['id']}.json")
    T, C, R_ = len(d["entities"]), sum(len(e["attributes"]) for e in d["entities"]), len(d["relationships"])
    nrow = sum(len(v) for v in d.get("data", {}).values())
    rules_ms = med(lambda: output.from_rules(d, rules.check(d)), a.repeats)
    g = gnn.build_graph(d, False, net.use_data, net.alt)
    build_ms = med(lambda: gnn.build_graph(d, False, net.use_data, net.alt), a.repeats)
    b = gnn.batch([g])
    def fwd():
        with torch.no_grad():
            net(b)
    fwd_ms = med(fwd, a.repeats)
    with FlopCounterMode(display=False) as fc, torch.no_grad():
        net(b)
    row = {"id": m["id"], "T": T, "C": C, "R": R_, "rows": nrow, "rules_ms": rules_ms, "gnn_build_ms": build_ms, "gnn_fwd_ms": fwd_ms,
           "gnn_flops": fc.get_total_flops()}
    if m["id"] in llm and llm[m["id"]][0] is not None:
        row["llm_s"], row["llm_in"], row["llm_out"] = llm[m["id"]]
    rows.append(row)
print(len(rows), "diagrams measured;", sum("llm_s" in r for r in rows), "with stored LLM timing")


def fit(xs, ys):
    """log-log least squares: y = a * x^b; returns b and R^2."""
    lx, ly = np.log(np.array(xs, float)), np.log(np.array(ys, float))
    b, a0 = np.polyfit(lx, ly, 1)
    pred = a0 + b * lx
    r2 = 1 - ((ly - pred) ** 2).sum() / ((ly - ly.mean()) ** 2).sum()
    return float(b), float(r2)


def lin(xs, ys):
    """straight line y = c0 + c1 * x; returns c0, c1, R^2."""
    x, y = np.array(xs, float), np.array(ys, float)
    c1, c0 = np.polyfit(x, y, 1)
    r2 = 1 - ((y - (c0 + c1 * x)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return float(c0), float(c1), float(r2)


size = lambda k: [r[k] for r in rows]
res = {"diagrams": len(rows), "repeats": a.repeats,
       "size": {k: {"median": S.median(size(k)), "max": max(size(k)), "min": min(size(k))} for k in ("T", "C", "R", "rows")},
       "rules_ms": {"median": S.median(size("rules_ms")), "mean": S.fmean(size("rules_ms")), "p95": float(np.percentile(size("rules_ms"), 95)),
                    "total_s": sum(size("rules_ms")) / 1000},
       "gnn_ms": {"median": S.median([r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows]),
                  "mean": S.fmean([r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows]),
                  "p95": float(np.percentile([r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows], 95)),
                  "build_share": sum(size("gnn_build_ms")) / sum(r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows),
                  "total_s": sum(r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows) / 1000},
       "gnn_params": sum(p.numel() for p in net.parameters()), "gnn_file_kb": os.path.getsize(a.gnn) / 1024,
       "gnn_flops": {"median": S.median(size("gnn_flops")), "mean": S.fmean(size("gnn_flops")), "max": max(size("gnn_flops"))}}
res["fits"] = {
    "rules_time_vs_C": fit(size("C"), size("rules_ms")), "rules_time_vs_R": fit(size("R"), size("rules_ms")), "rules_time_vs_rows": fit([max(1, x) for x in size("rows")], size("rules_ms")),
    "gnn_time_vs_C": fit(size("C"), [r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows]),
    "gnn_time_vs_R": fit(size("R"), [r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in rows]),
    "gnn_build_vs_C": fit(size("C"), size("gnn_build_ms")), "gnn_fwd_vs_C": fit(size("C"), size("gnn_fwd_ms")),
    "gnn_flops_vs_C": fit(size("C"), size("gnn_flops")),
}
L = [r for r in rows if "llm_s" in r]
if L:
    res["llm"] = {"n": len(L), "seconds": {"median": S.median(r["llm_s"] for r in L), "mean": S.fmean(r["llm_s"] for r in L), "total": sum(r["llm_s"] for r in L)},
                  "input_tokens": {"median": S.median(r["llm_in"] for r in L), "mean": S.fmean(r["llm_in"] for r in L), "max": max(r["llm_in"] for r in L)},
                  "output_tokens": {"median": S.median(r["llm_out"] for r in L), "mean": S.fmean(r["llm_out"] for r in L), "max": max(r["llm_out"] for r in L)}}
    res["fits"]["llm_seconds_vs_C"] = fit([r["C"] for r in L], [r["llm_s"] for r in L])
    res["fits"]["llm_in_tokens_vs_C"] = fit([r["C"] for r in L], [r["llm_in"] for r in L])
    res["fits"]["llm_in_tokens_vs_C_linear"] = lin([r["C"] for r in L], [r["llm_in"] for r in L])
    res["fits"]["llm_seconds_vs_in_tokens"] = lin([r["llm_in"] for r in L], [r["llm_s"] for r in L])
    res["fits"]["llm_out_tokens_vs_R_linear"] = lin([r["R"] for r in L], [r["llm_out"] for r in L])

# training time: a short run of train_gnn.py into a scratch file (epochs measured, 60 extrapolated)
if a.train_epochs:
    t0 = time.time()
    subprocess.run([sys.executable, "code/train_gnn.py", "--epochs", str(a.train_epochs), "--seed", "0", "--out", "/tmp/complexity_probe.pt"],
                   check=True, stdout=subprocess.DEVNULL, env={**os.environ, "PYTHONPATH": "code"})
    dt = time.time() - t0
    res["training"] = {"epochs_timed": a.train_epochs, "seconds": dt, "seconds_per_epoch": dt / a.train_epochs, "seconds_60_epochs": dt / a.train_epochs * 60,
                       "note": "includes graph building and start-up; train_gnn.py runs on one CPU thread"}
    for f in ("/tmp/complexity_probe.pt", "/tmp/complexity_probe_config.json", "/tmp/complexity_probe_history.json"):
        if os.path.exists(f):
            os.remove(f)
res["per_diagram"] = rows
json.dump(res, open("results/complexity.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "per_diagram"}, indent=1))
