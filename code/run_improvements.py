"""Which of the two Method 2 improvements matters? Trains 3 variants x 5 seeds and compares them with the default
(= both improvements on), whose results come from run_ablations.py (run that first).
  plain    : neither improvement
  cal      : only the flagging threshold chosen on validation databases
  alt      : only the extra evidence "does another table explain this FK column better?"
Models are saved in models/. About 4 minutes."""
import json, subprocess, sys, numpy as np
PY = sys.executable
VAR = {"plain": ["--no-alt", "--no-calibrate"], "cal": ["--no-alt"], "alt": ["--no-calibrate"]}
SEEDS = range(5)
for v, extra in VAR.items():
    for s in SEEDS:
        m = f"models/{v}_s{s}.pt"
        subprocess.run([PY, "code/train_gnn.py", "--epochs", "60", "--seed", str(s), "--out", m, *extra], check=True, capture_output=True)
        subprocess.run([PY, "code/evaluate.py", "--methods", "gnn", "gnn_nonames", "--gnn", m, "--tag", f"_{v}_s{s}"], check=True, capture_output=True)
print(f"{'variant':26s} {'diagram acc':>14s} {'clean acc':>14s} {'detection F1':>14s} {'wrong-table F1':>16s}")
J = lambda p: json.load(open(p))
res = {}
def line(label, R):
    g = lambda f: (float(np.mean([f(r) for r in R])), float(np.std([f(r) for r in R])))
    m = dict(acc=g(lambda r: r["diagram_yes_no_accuracy"]), clean=g(lambda r: r["diagram_acc_by_severity"]["0"]),
             det=g(lambda r: r["detection"]["f1"]), wt=g(lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]))
    f = lambda t: f"{t[0]:.3f}±{t[1]:.3f}"
    print(f"{label:26s} {f(m['acc']):>14s} {f(m['clean']):>14s} {f(m['det']):>14s} {f(m['wt']):>16s}")
    return m
for v in ["plain", "cal", "alt", "default"]:
    for meth in ("gnn", "gnn_nonames"):
        res[f"{v} {meth}"] = line(f"{v} {meth}", [J(f"results/{meth}_{v}_s{s}_test.json") for s in SEEDS])
json.dump(res, open("results/improvement_summary.json", "w"), indent=2)
