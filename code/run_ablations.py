"""Final experiment: train 3 variants x 5 seeds, evaluate on test, print mean +- std (about 2 minutes).
Variants (all include the extra evidence and the validation-chosen threshold): default (names masked 50%, no consistency loss) | no_mask (never hide names in training) |
with_pairs (matched-pair consistency loss ON, our original idea). All models are kept in models/."""
import json, subprocess, sys, numpy as np
PY = sys.executable
VAR = {"default": [], "no_mask": ["--mask-prob", "0"], "with_pairs": ["--consistency", "1"]}
SEEDS = range(5)
subprocess.run([PY, "code/evaluate.py", "--methods", "rules"], check=True, capture_output=True)
for v, extra in VAR.items():
    for s in SEEDS:
        m = f"models/{v}_s{s}.pt"
        subprocess.run([PY, "code/train_gnn.py", "--epochs", "60", "--seed", str(s), "--out", m, *extra], check=True, capture_output=True)
        meths = ["gnn", "gnn_nonames"] + (["hybrid_sem"] if v == "default" else [])
        subprocess.run([PY, "code/evaluate.py", "--methods", *meths, "--gnn", m, "--tag", f"_{v}_s{s}"], check=True, capture_output=True)
rows = [("rules", "rules", None)] + [(f"{v} {k}", k, v) for v in VAR for k in (["gnn", "gnn_nonames"] + (["hybrid_sem"] if v == "default" else []))]
out = {}
print(f"{'variant':26s} {'diagram acc':>14s} {'detection F1':>14s} {'macro F1':>14s} {'WRONG_TARGET F1':>16s} {'fix correct':>12s}")
for label, meth, v in rows:
    R = [json.load(open(f"results/{meth}_test.json"))] if v is None else \
        [json.load(open(f"results/{meth}_{v}_s{s}_test.json")) for s in SEEDS]
    g = lambda f: (float(np.mean([f(r) for r in R])), float(np.std([f(r) for r in R])))
    m = dict(acc=g(lambda r: r["diagram_yes_no_accuracy"]), det=g(lambda r: r["detection"]["f1"]), macro=g(lambda r: r["macro_f1"]),
             wt=g(lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]), fix=g(lambda r: r["fix_correct_given_detected"]))
    out[label] = m
    f = lambda t: f"{t[0]:.3f}±{t[1]:.3f}"
    print(f"{label:26s} {f(m['acc']):>14s} {f(m['det']):>14s} {f(m['macro']):>14s} {f(m['wt']):>16s} {f(m['fix']):>12s}")
json.dump(out, open("results/ablation_summary.json", "w"), indent=1)
