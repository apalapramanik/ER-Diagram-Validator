"""Build every table and figure for the paper from results/ and data/ (no numbers typed by hand).
Usage: ./.venv/bin/python code/make_paper_assets.py      -> paper/tables.md, paper/tables/*.csv, paper/figures/*.png
Colors: validated categorical slots 1-3 (blue, orange, aqua) with scripts/validate_palette.js (all-pairs pass);
aqua is below 3:1 contrast on white, so every bar carries a printed value (the relief rule)."""
import csv, glob, json, os
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
from erval.mutate import CORE_TYPES

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID, FILL = "#0b0b0b", "#52514e", "#d9d8d4", "#f1f0ec"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12, "axes.labelsize": 13, "axes.titlesize": 13, "xtick.labelsize": 12, "ytick.labelsize": 12, "legend.fontsize": 12, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "text.color": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
os.makedirs("paper/figures", exist_ok=True); os.makedirs("paper/tables", exist_ok=True)
SEEDS = range(5)
J = lambda p: json.load(open(p))
rules = J("results/rules_test.json")
runs = lambda meth, v: [J(f"results/{meth}_{v}_s{s}_test.json") for s in SEEDS]
R = {"gnn": runs("gnn", "default"), "gnn_nn": runs("gnn_nonames", "default"), "hyb": runs("hybrid_sem", "default"),
     "nm": runs("gnn", "no_mask"), "nm_nn": runs("gnn_nonames", "no_mask"),
     "wp": runs("gnn", "with_pairs"), "wp_nn": runs("gnn_nonames", "with_pairs")}
LLM = {k: J(f"results/{k}_test.json") for k in ("llm", "llm_nonames", "llm_verified", "hybrid_llm")}   # Method 3 (code/run_llm.py)
LLM_SUM = J("results/llm_summary.json")
ms = lambda L, f: (float(np.mean([f(r) for r in L])), float(np.std([f(r) for r in L])))
fmt = lambda t: f"{t[0]:.3f} ± {t[1]:.3f}" if t[1] > 0 else f"{t[0]:.3f}"
SHORT = {"FK_TARGET_NOT_KEY": "FK target\nnot a key", "PK_FK_SWAPPED": "PK/FK\nswapped", "FK_TYPE_MISMATCH": "FK type\nmismatch",
         "FK_WRONG_TARGET": "FK wrong\ntable", "PK_MISSING": "PK\nmissing", "MN_NO_JUNCTION": "M:N, no\njunction",
         "CARDINALITY_DATA_MISMATCH": "Cardinality\nvs data"}

# ---------------------------------------------------------------- tables
man = [json.loads(l) for l in open("data/dataset/manifest.jsonl")]
tabs = {}
src = [("Spider train/dev", "spider_train_dev", "data/raw/spider/spider_data/database/*/*.sqlite"),
       ("Spider test", "spider_test", "data/raw/spider/spider_data/test_database/*/*.sqlite"),
       ("Chinook", "chinook", "data/raw/chinook/*.sqlite"), ("Northwind", "northwind", "data/raw/northwind/*.db"),
       ("Sakila", "sakila", "data/raw/sakila/*.db")]
rows = [["Source", "Databases found", ">= 2 FKs", "Clean bases (pass Method 1)"]]
for name, key, pat in src:
    fs = [J(f) for f in glob.glob(f"data/clean/{key}/*.json")]
    rows.append([name, len(glob.glob(pat)), len(fs), sum(1 for d in fs if d.get("m1_clean"))])
rows.append(["Total"] + [sum(r[i] for r in rows[1:]) for i in (1, 2, 3)])
tabs["table1_sources"] = ("Table 1. Source databases and the clean base diagrams kept.", rows)
rows = [["Split", "Base databases", "Diagrams", "Clean", "1 error", "2 errors", "3 errors", "Erroneous relationships"]]
for sp in ("train", "test"):
    M = [m for m in man if m["split"] == sp]; sv = Counter(m["severity"] for m in M)
    rows.append([sp, len({(m["source"], m["base"]) for m in M}), len(M), sv[0], sv[1], sv[2], sv[3], sum(len(m["rel_labels"]) for m in M)])
rows.append(["Total"] + [sum(r[i] for r in rows[1:]) for i in range(1, 8)])
tabs["table2_benchmark"] = ("Table 2. Benchmark composition (split by database).", rows)
cnt = {sp: Counter(t for m in man if m["split"] == sp for t in m["rel_labels"].values()) for sp in ("train", "test")}
rows = [["Error type", "Meaning", "Train", "Test"]]
MEAN = {"FK_TARGET_NOT_KEY": "FK points at a column that is not a key", "PK_MISSING": "referenced table has no primary key",
        "PK_FK_SWAPPED": "PK side and FK side reversed", "FK_TYPE_MISMATCH": "FK and referenced column differ in data type",
        "FK_WRONG_TARGET": "FK points at the wrong table (structurally valid)", "MN_NO_JUNCTION": "many-to-many drawn without a junction table",
        "CARDINALITY_DATA_MISMATCH": "declared cardinality contradicts sample rows"}
for t in CORE_TYPES:
    rows.append([t, MEAN[t], cnt["train"][t], cnt["test"][t]])
tabs["table3_error_types"] = ("Table 3. The seven PK/FK error types and how many erroneous relationships each has.", rows)
rows = [["Method", "Diagram YES/NO acc.", "Detection precision", "Detection recall", "Detection F1", "Macro F1 (7 types)", "FK wrong-table F1", "Fix correct", "Time, 569 diagrams (s)"]]
def mrow(name, L):
    g = lambda f: ms(L, f)
    return [name, fmt(g(lambda r: r["diagram_yes_no_accuracy"])), fmt(g(lambda r: r["detection"]["precision"])),
            fmt(g(lambda r: r["detection"]["recall"])), fmt(g(lambda r: r["detection"]["f1"])), fmt(g(lambda r: r["macro_f1"])),
            fmt(g(lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"])), fmt(g(lambda r: r["fix_correct_given_detected"])),
            f"{g(lambda r: r['seconds'])[0]:.2f}"]
rows += [mrow("Method 1: rules", [rules]), mrow("Method 2: GNN", R["gnn"]), mrow("Method 2: GNN, names hidden at test", R["gnn_nn"]),
         mrow("Rules + GNN (wrong-table only)", R["hyb"]), mrow("Method 3: LLM (Claude Haiku, few-shot)", [LLM["llm"]]),
         mrow("Method 3: LLM, names hidden", [LLM["llm_nonames"]]), mrow("LLM, structural claims checked by rules", [LLM["llm_verified"]]),
         mrow("Rules + LLM (wrong-table only)", [LLM["hybrid_llm"]])]
tabs["table4_main_results"] = ("Table 4. Main results on the test split (GNN rows: mean ± std over 5 seeds; LLM rows: one run of Claude "
                               "Haiku through Claude Code. Time of the first LLM row = model time for all 1,138 LLM requests, names "
                               "visible and hidden, 4 at a time; the other LLM rows reuse those stored answers).", rows)
rows = [["Type"] + ["Rules", "GNN", "Rules + GNN", "LLM", "LLM + rules check", "Rules + LLM"] + ["Test cases"]]
for t in CORE_TYPES:
    rows.append([t, f"{rules['per_type'][t]['f1']:.3f}", fmt(ms(R['gnn'], lambda r: r['per_type'][t]['f1'])),
                 fmt(ms(R['hyb'], lambda r: r['per_type'][t]['f1'])), f"{LLM['llm']['per_type'][t]['f1']:.3f}",
                 f"{LLM['llm_verified']['per_type'][t]['f1']:.3f}", f"{LLM['hybrid_llm']['per_type'][t]['f1']:.3f}",
                 rules["per_type"][t]["support"]])
tabs["table5_per_type_f1"] = ("Table 5. F1 per error type on the test split.", rows)
rows = [["Variant", "Names at test", "Diagram acc.", "Detection F1", "FK wrong-table F1"]]
for lab, a, b in (("Default (names masked in 50% of training)", "gnn", "gnn_nn"), ("A: names never masked in training", "nm", "nm_nn"),
                  ("B: consistency loss on", "wp", "wp_nn")):
    for tag, k in (("visible", a), ("hidden", b)):
        rows.append([lab, tag, fmt(ms(R[k], lambda r: r["diagram_yes_no_accuracy"])), fmt(ms(R[k], lambda r: r["detection"]["f1"])),
                     fmt(ms(R[k], lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]))])
tabs["table6_ablation"] = ("Table 6. Ablations (mean ± std over 5 seeds, test split).", rows)
IMP = J("results/improvement_summary.json")
rows = [["Variant", "Names at test", "Diagram acc.", "Clean-diagram acc.", "Detection F1", "FK wrong-table F1"]]
for lab, k in (("Plain GNN (neither extra)", "plain"), ("+ threshold set on validation data", "cal"), ("+ 'another table fits better' evidence", "alt"), ("Both (the default)", "default")):
    for tag, m in (("visible", "gnn"), ("hidden", "gnn_nonames")):
        v = IMP[f"{k} {m}"]
        rows.append([lab, tag] + [f"{v[x][0]:.3f} ± {v[x][1]:.3f}" for x in ("acc", "clean", "det", "wt")])
tabs["table7_improvements"] = ("Table 7. The two Method 2 improvements, added one at a time (mean ± std over 5 seeds, test split).", rows)
rows = [["Prompt (style / verbosity)", "Diagram acc.", "Detection F1", "Macro F1 (7 types)", "FK wrong-table F1"]]
NAMES = {"zero": "zero-shot", "few": "few-shot (3 examples)", "cot": "checklist (chain-of-thought)"}
for k, v in LLM_SUM["selection_train"].items():
    st_, vb_ = k.split("/")
    rows.append([f"{NAMES[st_]} / {vb_}" + (" (chosen)" if [st_, vb_] == LLM_SUM["chosen_prompt"] else "")] +
                [fmt(v[x]) for x in ("diagram_acc", "detection_f1", "macro_f1", "wrong_table_f1")])
tabs["table8_llm_prompts"] = (f"Table 8. Method 3 prompt choice on {LLM_SUM['select_n']} TRAIN diagrams (Claude Haiku, mean ± std over "
                              f"{LLM_SUM['runs']} runs). The prompt with the best detection F1 is used on the test split.", rows)
N = LLM_SUM.get("strong_n", 100)
SUB = {"rules": [J(f"results/rules_n{N}_test.json")], "gnn": [J(f"results/gnn_n{N}_s{s}_test.json") for s in SEEDS],
       "haiku": [J(f"results/llm_cheap_n{N}_test.json")], "sonnet": [J(f"results/llm_strong_n{N}_test.json")],
       "sonnet_nn": [J(f"results/llm_nonames_strong_n{N}_test.json")]}
rows = [["Method", "Diagram acc.", "Detection F1", "Macro F1 (7 types)", "FK wrong-table F1"]]
for lab, k in (("Method 1: rules", "rules"), ("Method 2: GNN (5 seeds)", "gnn"), ("Method 3: LLM, Claude Haiku", "haiku"),
               ("Method 3: LLM, Claude Sonnet (larger)", "sonnet"), ("Method 3: Claude Sonnet, names hidden", "sonnet_nn")):
    L_ = SUB[k]
    rows.append([lab] + [fmt(ms(L_, f_)) for f_ in (lambda r: r["diagram_yes_no_accuracy"], lambda r: r["detection"]["f1"],
                                                    lambda r: r["macro_f1"], lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"])])
tabs["table9_llm_subset"] = (f"Table 9. A smaller and a larger LLM on the same fixed {N}-diagram test subset, with rules and GNN on that "
                             f"subset ({SUB['rules'][0]['per_type']['FK_WRONG_TARGET']['support']} wrong-table cases, so that column is noisy).", rows)
with open("paper/tables.md", "w") as f:
    f.write("# Paper tables (generated by code/make_paper_assets.py; do not edit by hand)\n\n")
    for k, (cap, rows) in tabs.items():
        f.write(f"**{cap}**\n\n| " + " | ".join(map(str, rows[0])) + " |\n|" + "---|" * len(rows[0]) + "\n")
        for r in rows[1:]:
            f.write("| " + " | ".join(map(str, r)) + " |\n")
        f.write("\n")
        csv.writer(open(f"paper/tables/{k}.csv", "w")).writerows(rows)

# ---------------------------------------------------------------- figure helpers (no captions: they are written in the report)
def box(ax, x, y, w, h, text, fc=FILL, ec=INK2, fs=11, dashed=False, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.8", fc=fc, ec=ec, lw=1.2,
                                ls="--" if dashed else "-"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK, fontweight="bold" if bold else "normal")

def arrow(ax, p, q, color=INK2, lw=1.5, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=color, lw=lw, connectionstyle=f"arc3,rad={rad}"))

def hgrid(ax, axis="y"):
    (ax.yaxis if axis == "y" else ax.xaxis).grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)

# ---------------------------------------------------------------- Fig 1: pipeline
n_clean = sum(1 for m in man if m["severity"] == 0); n_all = len(man)
fig, ax = plt.subplots(figsize=(6.5, 4.4)); ax.set_xlim(-1, 69); ax.set_ylim(0, 44); ax.axis("off")
for x_, t_ in ((0, "Real\ndatabases"), (18, "Import to\nER JSON"), (36, f"{n_clean} clean\ndiagrams"), (54, "Inject\nerrors")):
    box(ax, x_, 33, 13.5, 10, t_, fs=12)
for x_ in (13.7, 31.7, 49.7):
    arrow(ax, (x_, 38), (x_ + 4.1, 38))
box(ax, 54, 17.5, 13.5, 10, f"{n_all}\ndiagrams", fc="#e3edf9", ec=BLUE, fs=12)
arrow(ax, (60.75, 33), (60.75, 27.7))
box(ax, 30, 22.5, 15, 7.5, "1 Rules", ec=BLUE, fs=12)
box(ax, 30, 12.5, 15, 7.5, "2 GNN", ec=ORANGE, fs=12, bold=True)
box(ax, 30, 2.5, 15, 7.5, "3 LLM", ec=AQUA, fs=12)
for y_ in (26.2, 16.2, 6.2):
    arrow(ax, (54, 22.5), (45.2, y_))
box(ax, 0, 12, 22, 12, "Report:\nvalid? error?\nfix", fc="#fdf0ea", ec=ORANGE, fs=12)
for y_ in (26.2, 16.2, 6.2):
    arrow(ax, (30, y_), (22.2, 18))
fig.savefig("paper/figures/fig1_pipeline.png"); plt.close(fig)

# ---------------------------------------------------------------- Fig 2: GNN
fig, ax = plt.subplots(figsize=(6.5, 4.0)); ax.set_xlim(0, 72); ax.set_ylim(0, 40); ax.axis("off")
for x_, t_ in ((0, "1  Diagram → graph"), (25.5, "2  Pass messages"), (50, "3  Judge")):
    ax.text(x_, 39.5, t_, fontsize=13, fontweight="bold", va="top")
def node(x, y, label, kind, r=2.0):
    if kind == "table":
        ax.add_patch(FancyBboxPatch((x - 5, y - 2.2), 10, 4.4, boxstyle="round,pad=0.02,rounding_size=0.6", fc=INK2, ec=INK, lw=1))
        ax.text(x, y, label, ha="center", va="center", fontsize=11, color="white", fontweight="bold")
    else:
        c = {"pk": "#e3edf9", "col": "white", "fk": "#fdf0ea"}[kind]
        ax.add_patch(Circle((x, y), r, fc=c, ec={"pk": BLUE, "col": INK2, "fk": ORANGE}[kind], lw=1.6))
        ax.text(x, y - r - 1.0, label, ha="center", va="top", fontsize=11)
node(6, 30, "Customer", "table"); node(19, 30, "Order", "table")
node(3, 18, "id", "pk"); node(9.5, 18, "name", "col"); node(16, 18, "id", "pk"); node(22.5, 18, "cust_id", "fk")
for a_, b_ in (((6, 27.8), (3, 20)), ((6, 27.8), (9.5, 20)), ((19, 27.8), (16, 20)), ((19, 27.8), (22.5, 20))):
    ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color=GRID, lw=1.6, zorder=0)
arrow(ax, (20.8, 16.6), (4.2, 16.6), color=ORANGE, lw=2.2, rad=0.45)
ax.text(12.5, 6, "FK link", ha="center", fontsize=12, color=ORANGE, fontweight="bold")
cx, cy = 37, 22
for dx, dy in ((-7, 8), (7, 8), (-7, -8), (7, -8)):
    ax.add_patch(Circle((cx + dx, cy + dy), 2.0, fc="white", ec=INK2, lw=1.6))
    arrow(ax, (cx + dx * 0.82, cy + dy * 0.82), (cx + dx * 0.25, cy + dy * 0.25))
ax.add_patch(Circle((cx, cy), 2.8, fc=ORANGE, ec=INK, lw=1.6))
ax.text(cx, 6, "2 rounds", ha="center", fontsize=12, fontweight="bold")
for i, t_ in enumerate(("FK column", "Target column", "FK table", "Target table", "Evidence")):
    box(ax, 48.5, 31 - i * 6.6, 12.5, 5, t_, fs=10, fc="#fdf0ea" if i == 4 else FILL, ec=ORANGE if i == 4 else INK2)
    arrow(ax, (61.2, 33.5 - i * 6.6), (63.3, 21), lw=1)
box(ax, 63.5, 17, 8.5, 8, "Net", fc="#e3edf9", ec=BLUE, fs=11, bold=True)
arrow(ax, (67.75, 17), (67.75, 11.7))
box(ax, 62.5, 2, 9.5, 9.5, "Valid\nor error", fc="white", ec=INK, fs=11)
for x_ in (25.6, 45.6):
    arrow(ax, (x_, 20), (x_ + 2.4, 20), lw=2.0)
fig.savefig("paper/figures/fig2_gnn.png"); plt.close(fig)

# ---------------------------------------------------------------- Fig 3: per-type F1 (horizontal bars)
fig, ax = plt.subplots(figsize=(6.5, 5.6))
LAB = {"FK_TARGET_NOT_KEY": "FK target not a key", "PK_FK_SWAPPED": "PK/FK swapped", "FK_TYPE_MISMATCH": "FK type mismatch",
       "FK_WRONG_TARGET": "FK wrong table", "PK_MISSING": "PK missing", "MN_NO_JUNCTION": "M:N, no junction",
       "CARDINALITY_DATA_MISMATCH": "Cardinality vs data"}
yy = np.arange(len(CORE_TYPES))[::-1]; w = 0.26
series = [("Rules", BLUE, [rules["per_type"][t]["f1"] for t in CORE_TYPES], None),
          ("GNN", ORANGE, [ms(R["gnn"], lambda r, t=t: r["per_type"][t]["f1"])[0] for t in CORE_TYPES],
           [ms(R["gnn"], lambda r, t=t: r["per_type"][t]["f1"])[1] for t in CORE_TYPES]),
          ("LLM", AQUA, [LLM["llm"]["per_type"][t]["f1"] for t in CORE_TYPES], None)]   # the three methods (hybrid: Table 5)
for i, (lab, col, vals, err) in enumerate(series):
    ys = yy + (1 - i) * (w + 0.02)
    ax.barh(ys, vals, w, color=col, label=lab, edgecolor="white", linewidth=1)
    if err: ax.errorbar(vals, ys, xerr=err, fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
    for k_, (y_, v_) in enumerate(zip(ys, vals)):
        ax.text(v_ + (err[k_] if err else 0) + 0.012, y_, f"{v_:.2f}", va="center", fontsize=10)
ax.set_yticks(yy); ax.set_yticklabels([LAB[t] for t in CORE_TYPES])
ax.set_xlabel("F1 on the test split"); ax.set_xlim(0, 1.16); ax.set_xticks([0, .25, .5, .75, 1]); hgrid(ax, "x")
ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.4, 1.0), fontsize=12, columnspacing=1.0, handlelength=1.2)
fig.savefig("paper/figures/fig3_per_type_f1.png"); plt.close(fig)

# ---------------------------------------------------------------- Fig 4: name reliance
fig, axs = plt.subplots(1, 2, figsize=(6.5, 4.4), sharey=True); fig.subplots_adjust(wspace=0.08, bottom=0.2)
V = [("GNN", "gnn", "gnn_nn"), ("GNN\nabl. A", "nm", "nm_nn"), ("GNN\nabl. B", "wp", "wp_nn"), ("LLM", "llm", "llm_nn")]   # A, B as in Table 6
R["llm"], R["llm_nn"] = [LLM["llm"]], [LLM["llm_nonames"]]
for ax, (title, f) in zip(axs, (("Detection F1", lambda r: r["detection"]["f1"]),
                                 ("Wrong-table F1", lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]))):
    for j, (lab, a_, b_) in enumerate(V):
        for k_, (key, col, name) in enumerate(((a_, BLUE, "Names visible"), (b_, ORANGE, "Names hidden"))):
            m_, sd = ms(R[key], f); xx = j + (k_ - 0.5) * 0.38
            ax.bar(xx, m_, 0.36, color=col, edgecolor="white", linewidth=1, label=name if j == 0 else None)
            if sd: ax.errorbar(xx, m_, yerr=sd, fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
            ax.text(xx, m_ + sd + 0.02 + (0.05 if k_ == 0 and abs(m_ - ms(R[b_], f)[0]) < 0.08 else 0), f"{m_:.2f}",
                    ha="center", fontsize=9)        # lift the left label when both bars are about the same height
    ax.set_xticks(range(len(V))); ax.set_xticklabels([v[0] for v in V], fontsize=11)
    ax.set_title(title, loc="left", fontweight="bold"); ax.set_ylim(0, 1.18); ax.set_yticks([0, .25, .5, .75, 1]); hgrid(ax)
axs[0].set_ylabel("F1 on the test split")
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.02), fontsize=12)
fig.savefig("paper/figures/fig4_name_reliance.png"); plt.close(fig)

# ---------------------------------------------------------------- Fig 5: accuracy by number of injected errors
fig, ax = plt.subplots(figsize=(6.5, 4.4))
sev = ["0", "1", "2", "3"]
def curve(L): return [float(np.mean([r["diagram_acc_by_severity"][s_] for r in L])) for s_ in sev]
for lab, col, y_, mk in (("Rules", BLUE, curve([rules]), "o"), ("GNN", ORANGE, curve(R["gnn"]), "s"), ("LLM", AQUA, curve([LLM["llm"]]), "^")):
    ax.plot(range(4), y_, color=col, marker=mk, ms=9, lw=2.4, mec="white", mew=1.2, label=lab)
ax.set_xticks(range(4)); ax.set_xticklabels(["0\n(clean)", "1", "2", "3"]); ax.set_xlim(-0.25, 3.25)
ax.set_xlabel("Errors injected in the diagram"); ax.set_ylabel("Diagram YES/NO accuracy")
ax.set_ylim(0.84, 1.02); hgrid(ax)
ax.legend(frameon=False, loc="lower right", fontsize=12)
fig.savefig("paper/figures/fig5_by_severity.png"); plt.close(fig)

# ---------------------------------------------------------------- Fig 6: training curves (2 x 2)
H = [J(f"models/default_s{s}_history.json") for s in SEEDS]
ep = np.array([h["epoch"] for h in H[0]])
best = np.mean([int(np.argmax([h["val_err_acc"] for h in run])) + 1 for run in H])
fig, axs = plt.subplots(2, 2, figsize=(6.5, 5.6)); fig.subplots_adjust(hspace=0.5, wspace=0.34)
panels = (("Loss", "loss", None), ("Accuracy, all relationships", "acc", (0.6, 1.0)),
          ("Accuracy, erroneous only", "err_acc", (0.0, 1.0)))
for ax, (title, k_, yl) in zip(axs.flat, panels):
    for pre, col, lab in (("train", BLUE, "Training"), ("val", ORANGE, "Validation")):
        Y = np.array([[h[f"{pre}_{k_}"] for h in run] for run in H]); m_, sd = Y.mean(0), Y.std(0)
        ax.plot(ep, m_, color=col, lw=2.2, label=lab); ax.fill_between(ep, m_ - sd, m_ + sd, color=col, alpha=0.2, lw=0)
    ax.axvline(best, color=INK2, lw=1.2, ls=":")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold"); ax.set_xlabel("Epoch")
    if yl: ax.set_ylim(*yl)
    hgrid(ax)
h_, l_ = axs[0, 0].get_legend_handles_labels()
axs[1, 1].axis("off")
axs[1, 1].legend(h_ + [plt.Line2D([0], [0], color=INK2, lw=1.2, ls=":")], l_ + ["Epoch kept"], loc="center", frameon=False, fontsize=13)
fig.savefig("paper/figures/fig6_training_curves.png"); plt.close(fig)
print("wrote paper/tables.md, paper/tables/*.csv,", len(glob.glob("paper/figures/*.png")), "figures")
