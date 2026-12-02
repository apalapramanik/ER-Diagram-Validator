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

# Palette (given by the team): navy 2b4162 = Rules / Training / Names Visible, orange fa9f42 = GNN / Validation / Names Hidden, dark red 721817 = LLM.
# (Variable names BLUE, ORANGE, AQUA are kept from the first version; they hold navy, orange and dark red.)
BLUE, ORANGE, AQUA = "#2b4162", "#fa9f42", "#721817"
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
pc = lambda v: f"{100 * v:.2f}"                      # every score is written in percent with 2 decimals
fmt = lambda t: f"{100 * t[0]:.2f} ± {100 * t[1]:.2f}" if t[1] > 0 else f"{100 * t[0]:.2f}"
SHORT = {"FK_TARGET_NOT_KEY": "FK target\nnot a key", "PK_FK_SWAPPED": "PK/FK\nswapped", "FK_TYPE_MISMATCH": "FK type\nmismatch",
         "FK_WRONG_TARGET": "FK wrong\ntable", "PK_MISSING": "PK\nmissing", "MN_NO_JUNCTION": "M:N, no\njunction",
         "CARDINALITY_DATA_MISMATCH": "Cardinality\nvs data"}

# ---------------------------------------------------------------- tables
man = [json.loads(l) for l in open("data/dataset/manifest.jsonl")]
tabs = {}
src = [("Spider Train/Dev", "spider_train_dev", "data/raw/spider/spider_data/database/*/*.sqlite"),
       ("Spider Test", "spider_test", "data/raw/spider/spider_data/test_database/*/*.sqlite"),
       ("Chinook", "chinook", "data/raw/chinook/*.sqlite"), ("Northwind", "northwind", "data/raw/northwind/*.db"),
       ("Sakila", "sakila", "data/raw/sakila/*.db")]
rows = [["Source", "Databases Found", ">= 2 FKs", "Clean Bases (Pass Method 1)"]]
for name, key, pat in src:
    fs = [J(f) for f in glob.glob(f"data/clean/{key}/*.json")]
    rows.append([name, len(glob.glob(pat)), len(fs), sum(1 for d in fs if d.get("m1_clean"))])
rows.append(["Total"] + [sum(r[i] for r in rows[1:]) for i in (1, 2, 3)])
tabs["table1_sources"] = ("Table 1. Source databases and the clean base diagrams kept.", rows)
rows = [["Split", "Base Databases", "Diagrams", "Clean", "1 Error", "2 Errors", "3 Errors", "Erroneous Relationships"]]
for sp in ("train", "test"):
    M = [m for m in man if m["split"] == sp]; sv = Counter(m["severity"] for m in M)
    rows.append([sp.capitalize(), len({(m["source"], m["base"]) for m in M}), len(M), sv[0], sv[1], sv[2], sv[3], sum(len(m["rel_labels"]) for m in M)])
rows.append(["Total"] + [sum(r[i] for r in rows[1:]) for i in range(1, 8)])
tabs["table2_benchmark"] = ("Table 2. Benchmark composition (split by database).", rows)
cnt = {sp: Counter(t for m in man if m["split"] == sp for t in m["rel_labels"].values()) for sp in ("train", "test")}
rows = [["Error Type", "Meaning", "Train", "Test"]]
MEAN = {"FK_TARGET_NOT_KEY": "FK points at a column that is not a key", "PK_MISSING": "referenced table has no primary key",
        "PK_FK_SWAPPED": "PK side and FK side reversed", "FK_TYPE_MISMATCH": "FK and referenced column differ in data type",
        "FK_WRONG_TARGET": "FK points at the wrong table (structurally valid)", "MN_NO_JUNCTION": "many-to-many drawn without a junction table",
        "CARDINALITY_DATA_MISMATCH": "declared cardinality contradicts sample rows"}
for t in CORE_TYPES:
    rows.append([t, MEAN[t], cnt["train"][t], cnt["test"][t]])
tabs["table3_error_types"] = ("Table 3. The seven PK/FK error types and how many erroneous relationships each has.", rows)
rows = [["Method", "Diagram YES/NO Acc. (%)", "Detection Precision (%)", "Detection Recall (%)", "Detection F1 (%)", "Macro F1, 7 Types (%)", "FK Wrong-Table F1 (%)", "Fix Correct (%)", "Time, 569 Diagrams (s)"]]
def mrow(name, L):
    g = lambda f: ms(L, f)
    return [name, fmt(g(lambda r: r["diagram_yes_no_accuracy"])), fmt(g(lambda r: r["detection"]["precision"])),
            fmt(g(lambda r: r["detection"]["recall"])), fmt(g(lambda r: r["detection"]["f1"])), fmt(g(lambda r: r["macro_f1"])),
            fmt(g(lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"])), fmt(g(lambda r: r["fix_correct_given_detected"])),
            f"{g(lambda r: r['seconds'])[0]:.2f}"]
rows += [mrow("Method 1: Rules", [rules]), mrow("Method 2: GNN", R["gnn"]), mrow("Method 2: GNN, Names Hidden At Test", R["gnn_nn"]),
         mrow("Rules + GNN (Wrong-Table Only)", R["hyb"]), mrow("Method 3: LLM (Claude Haiku, Few-Shot)", [LLM["llm"]]),
         mrow("Method 3: LLM, Names Hidden", [LLM["llm_nonames"]]), mrow("LLM, Structural Claims Checked By Rules", [LLM["llm_verified"]]),
         mrow("Rules + LLM (Wrong-Table Only)", [LLM["hybrid_llm"]])]
tabs["table4_main_results"] = ("Table 4. Main results on the test split (GNN rows: mean ± std over 5 seeds; LLM rows: one run of Claude "
                               "Haiku through Claude Code. Time of the first LLM row = model time for all 1,138 LLM requests, names "
                               "visible and hidden, 4 at a time; the other LLM rows reuse those stored answers).", rows)
rows = [["Type"] + ["Rules (%)", "GNN (%)", "Rules + GNN (%)", "LLM (%)", "LLM + Rules Check (%)", "Rules + LLM (%)"] + ["Test Cases"]]
for t in CORE_TYPES:
    rows.append([t, pc(rules['per_type'][t]['f1']), fmt(ms(R['gnn'], lambda r: r['per_type'][t]['f1'])),
                 fmt(ms(R['hyb'], lambda r: r['per_type'][t]['f1'])), pc(LLM['llm']['per_type'][t]['f1']),
                 pc(LLM['llm_verified']['per_type'][t]['f1']), pc(LLM['hybrid_llm']['per_type'][t]['f1']),
                 rules["per_type"][t]["support"]])
tabs["table5_per_type_f1"] = ("Table 5. F1 per error type on the test split.", rows)
rows = [["Variant", "Names At Test", "Diagram Acc. (%)", "Detection F1 (%)", "FK Wrong-Table F1 (%)"]]
for lab, a, b in (("Default (Names Masked In 50% Of Training)", "gnn", "gnn_nn"), ("A: Names Never Masked In Training", "nm", "nm_nn"),
                  ("B: Consistency Loss On", "wp", "wp_nn")):
    for tag, k in (("Visible", a), ("Hidden", b)):
        rows.append([lab, tag, fmt(ms(R[k], lambda r: r["diagram_yes_no_accuracy"])), fmt(ms(R[k], lambda r: r["detection"]["f1"])),
                     fmt(ms(R[k], lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]))])
tabs["table6_ablation"] = ("Table 6. Ablations (mean ± std over 5 seeds, test split).", rows)
IMP = J("results/improvement_summary.json")
rows = [["Variant", "Names At Test", "Diagram Acc. (%)", "Clean-Diagram Acc. (%)", "Detection F1 (%)", "FK Wrong-Table F1 (%)"]]
for lab, k in (("Plain GNN (Neither Extra)", "plain"), ("+ Threshold Set On Validation Data", "cal"), ("+ 'Another Table Fits Better' Evidence", "alt"), ("Both (The Default)", "default")):
    for tag, m in (("Visible", "gnn"), ("Hidden", "gnn_nonames")):
        v = IMP[f"{k} {m}"]
        rows.append([lab, tag] + [fmt(v[x]) for x in ("acc", "clean", "det", "wt")])
tabs["table7_improvements"] = ("Table 7. The two Method 2 improvements, added one at a time (mean ± std over 5 seeds, test split).", rows)
rows = [["Prompt (Style / Verbosity)", "Diagram Acc. (%)", "Detection F1 (%)", "Macro F1, 7 Types (%)", "FK Wrong-Table F1 (%)"]]
NAMES = {"zero": "Zero-Shot", "few": "Few-Shot (3 Examples)", "cot": "Checklist (Chain-Of-Thought)"}
for k, v in LLM_SUM["selection_train"].items():
    st_, vb_ = k.split("/")
    rows.append([f"{NAMES[st_]} / {vb_}" + (" (Chosen)" if [st_, vb_] == LLM_SUM["chosen_prompt"] else "")] +
                [fmt(v[x]) for x in ("diagram_acc", "detection_f1", "macro_f1", "wrong_table_f1")])
tabs["table8_llm_prompts"] = (f"Table 8. Method 3 prompt choice on {LLM_SUM['select_n']} TRAIN diagrams (Claude Haiku, mean ± std over "
                              f"{LLM_SUM['runs']} runs). The prompt with the best detection F1 is used on the test split.", rows)
N = LLM_SUM.get("strong_n", 100)
SUB = {"rules": [J(f"results/rules_n{N}_test.json")], "gnn": [J(f"results/gnn_n{N}_s{s}_test.json") for s in SEEDS],
       "haiku": [J(f"results/llm_cheap_n{N}_test.json")], "sonnet": [J(f"results/llm_strong_n{N}_test.json")],
       "sonnet_nn": [J(f"results/llm_nonames_strong_n{N}_test.json")]}
rows = [["Method", "Diagram Acc. (%)", "Detection F1 (%)", "Macro F1, 7 Types (%)", "FK Wrong-Table F1 (%)"]]
for lab, k in (("Method 1: Rules", "rules"), ("Method 2: GNN (5 Seeds)", "gnn"), ("Method 3: LLM, Claude Haiku", "haiku"),
               ("Method 3: LLM, Claude Sonnet (Larger)", "sonnet"), ("Method 3: Claude Sonnet, Names Hidden", "sonnet_nn")):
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
# All text uses Title Case; every score is shown in percent with 2 decimals.
from matplotlib.patches import Rectangle, Polygon, Ellipse
SLATE, AQUA_D = "#6b7587", AQUA
PANEL, BLUE_T, ORANGE_T, AQUA_T = "#f5f6f8", "#e3e8f0", "#fdeedb", "#f3e1e0"

def box(ax, x, y, w, h, text, fc=FILL, ec=INK2, fs=11, bold=False, lw=1.2, color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.9", fc=fc, ec=ec, lw=lw))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, fontweight="bold" if bold else "normal", linespacing=1.15)

def arrow(ax, p, q, color=INK2, lw=1.5, rad=0.0, ms=10):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0))

def card(ax, x, y, w, h, title, color, band=4.4, fs=8.5):
    """White card with a colored title band on top (square bottom corners on the band)."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0", fc="white", ec=color, lw=1.3))
    ax.add_patch(FancyBboxPatch((x, y + h - band), w, band, boxstyle="round,pad=0,rounding_size=1.0", fc=color, ec=color, lw=1.3))
    ax.add_patch(Rectangle((x, y + h - band), w, band / 2, fc=color, ec=color, lw=1.3))
    lum = 0.2126 * int(color[1:3], 16) + 0.7152 * int(color[3:5], 16) + 0.0722 * int(color[5:7], 16)
    ax.text(x + w / 2, y + h - band / 2, title, ha="center", va="center", fontsize=fs, color=INK if lum > 150 else "white", fontweight="bold")

def hgrid(ax, axis="y"):
    (ax.yaxis if axis == "y" else ax.xaxis).grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)

# small icons, drawn in data units around (cx, cy)
def icon_db(ax, cx, cy, c):
    ax.add_patch(Rectangle((cx - 2.6, cy - 1.9), 5.2, 3.8, fc=c, ec="none"))
    ax.plot([cx - 2.6, cx - 2.6], [cy - 1.9, cy + 1.9], color=INK2, lw=1.0); ax.plot([cx + 2.6, cx + 2.6], [cy - 1.9, cy + 1.9], color=INK2, lw=1.0)
    ax.add_patch(Ellipse((cx, cy - 1.9), 5.2, 1.8, fc=c, ec=INK2, lw=1.0))
    ax.add_patch(Ellipse((cx, cy + 1.9), 5.2, 1.8, fc="white", ec=INK2, lw=1.0))
def icon_json(ax, cx, cy, c):
    ax.add_patch(FancyBboxPatch((cx - 3.2, cy - 2.6), 6.4, 5.2, boxstyle="round,pad=0,rounding_size=0.8", fc=c, ec=INK2, lw=1.0))
    ax.text(cx, cy - 0.15, "{ }", ha="center", va="center", fontsize=11, fontweight="bold", color=INK)
def icon_check(ax, cx, cy, c):
    ax.add_patch(Circle((cx, cy), 2.9, fc=c, ec=INK2, lw=1.0))
    ax.plot([cx - 1.4, cx - 0.3, cx + 1.7], [cy + 0.0, cy - 1.2, cy + 1.4], color=INK, lw=2.0, solid_capstyle="round", solid_joinstyle="round")
def icon_warn(ax, cx, cy, c):
    ax.add_patch(Polygon([(cx - 3.2, cy - 2.4), (cx + 3.2, cy - 2.4), (cx, cy + 3.0)], closed=True, fc=c, ec=INK2, lw=1.0, joinstyle="round"))
    ax.text(cx, cy - 0.7, "!", ha="center", va="center", fontsize=10, fontweight="bold", color=INK)
def icon_docs(ax, cx, cy, c):
    for k, f in ((2, "white"), (1, "white"), (0, c)):
        ax.add_patch(FancyBboxPatch((cx - 2.6 + 0.9 * k, cy - 2.6 + 0.9 * k), 4.6, 4.8, boxstyle="round,pad=0,rounding_size=0.5", fc=f, ec=INK2, lw=1.0))
def icon_rules(ax, cx, cy, c):
    ax.add_patch(FancyBboxPatch((cx - 3.4, cy - 3.0), 6.8, 6.0, boxstyle="round,pad=0,rounding_size=0.6", fc=c, ec=INK2, lw=1.0))
    for k in (-1.6, 0.0, 1.6):
        ax.plot([cx - 2.5, cx - 1.9], [cy + k, cy + k - 0.35], color=INK, lw=1.4); ax.plot([cx - 1.9, cx - 1.2], [cy + k - 0.35, cy + k + 0.5], color=INK, lw=1.4)
        ax.plot([cx - 0.5, cx + 2.5], [cy + k, cy + k], color=INK, lw=1.2)
def icon_graph(ax, cx, cy, c):
    pts = [(cx - 2.6, cy - 1.8), (cx + 2.6, cy - 1.8), (cx, cy + 2.4)]
    for a_, b_ in ((0, 1), (1, 2), (0, 2)):
        ax.plot([pts[a_][0], pts[b_][0]], [pts[a_][1], pts[b_][1]], color=INK2, lw=1.3)
    for q in pts:
        ax.add_patch(Circle(q, 1.25, fc=c, ec=INK, lw=1.1, zorder=3))
def icon_chat(ax, cx, cy, c):
    ax.add_patch(FancyBboxPatch((cx - 3.4, cy - 1.8), 6.8, 5.0, boxstyle="round,pad=0,rounding_size=1.0", fc=c, ec=INK2, lw=1.0))
    ax.add_patch(Polygon([(cx - 1.6, cy - 1.8), (cx - 2.8, cy - 3.6), (cx - 0.2, cy - 1.8)], closed=True, fc=c, ec=INK2, lw=1.0))
    ax.add_patch(Rectangle((cx - 1.7, cy - 1.7), 2.6, 0.5, fc=c, ec="none"))
    for k in (-1.6, 0, 1.6):
        ax.add_patch(Circle((cx + k, cy + 0.7), 0.45, fc=INK, ec="none"))

# ---------------------------------------------------------------- Fig 1: pipeline (drawn at 6.3 in, the printed width)
n_clean = sum(1 for m in man if m["severity"] == 0); n_all = len(man)
fig = plt.figure(figsize=(6.3, 3.9)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 61.9); ax.axis("off")
ax.add_patch(FancyBboxPatch((0.4, 35.2), 99.2, 26.2, boxstyle="round,pad=0,rounding_size=1.4", fc=PANEL, ec=GRID, lw=1.0))
ax.text(2.4, 58.9, "Data Preparation", fontsize=11, fontweight="bold", color=INK2, va="center")
ax.add_patch(FancyBboxPatch((0.4, 10.6), 99.2, 21.6, boxstyle="round,pad=0,rounding_size=1.4", fc=PANEL, ec=GRID, lw=1.0))
ax.text(2.4, 29.7, "Validation", fontsize=11, fontweight="bold", color=INK2, va="center")
A = [("1  Real Databases", icon_db, "375 Databases,", "Read As ER JSON"), ("2  Clean Diagrams", icon_check, f"{n_clean} Diagrams That", "Pass The Rules"),
     ("3  Error Injection", icon_warn, "7 Error Types,", "1 To 3 Per Diagram"), ("4  Benchmark", icon_docs, f"{n_all:,} Labeled", "Diagrams")]
cw, step = 22.4, 25.1
for i, (t_, ic, l1, l2) in enumerate(A):
    x0 = 1.2 + i * step
    card(ax, x0, 36.6, cw, 19.0, t_, SLATE, band=5.6, fs=10.5)
    ic(ax, x0 + cw / 2, 46.4, (BLUE_T, ORANGE_T)[i == 2])
    ax.text(x0 + cw / 2, 41.0, l1, ha="center", va="center", fontsize=10.5); ax.text(x0 + cw / 2, 38.3, l2, ha="center", va="center", fontsize=10.5)
    if i < 3:
        arrow(ax, (x0 + cw + 0.3, 44.0), (x0 + step - 0.3, 44.0), ms=11)
mx = [1.5, 35.75, 70.0]; mw = 29.5
M = [("Method 1: Rules", BLUE, icon_rules, BLUE_T, "Explicit Rules", "Exact Checks"),
     ("Method 2: GNN", ORANGE, icon_graph, ORANGE_T, "Graph Of Schema,", "Learned Model"),
     ("Method 3: LLM", AQUA_D, icon_chat, AQUA_T, "Schema As Text,", "Few-Shot Prompt")]
bx = 1.2 + 3 * step + cw / 2
ax.plot([bx, bx], [36.6, 33.7], color=INK2, lw=1.6, solid_capstyle="butt")
ax.plot([bx, mx[0] + mw / 2], [33.7, 33.7], color=INK2, lw=1.6, solid_capstyle="butt")
for (t_, col, ic, tint, l1, l2), x0 in zip(M, mx):
    card(ax, x0, 12.4, mw, 14.2, t_, col, band=5.2, fs=10.5)
    ic(ax, x0 + 6.4, 16.8, tint)
    ax.text(x0 + 19.4, 18.4, l1, ha="center", va="center", fontsize=10.5); ax.text(x0 + 19.4, 15.0, l2, ha="center", va="center", fontsize=10.5)
    arrow(ax, (x0 + mw / 2, 33.7), (x0 + mw / 2, 26.9), ms=11)
    arrow(ax, (x0 + mw / 2, 12.4), (x0 + mw / 2, 8.3), ms=11)
box(ax, 1.5, 0.8, 97.0, 7.4, "", fc=ORANGE_T, ec=ORANGE, lw=1.3)
ax.text(50, 4.5, "Report:  Valid or Error per Relationship  |  Error Type  |  Suggested Fix  |  Diagram YES/NO", ha="center", va="center",
        fontsize=9.6, fontweight="bold")
fig.savefig("paper/figures/fig1_pipeline.png", bbox_inches=None); plt.close(fig)

# ---------------------------------------------------------------- Fig 2: GNN (drawn at 6.3 in)
def along(p, q, d0, d1):
    v = np.array(q) - np.array(p); n = np.linalg.norm(v); u = v / n
    return tuple(np.array(p) + u * d0), tuple(np.array(q) - u * d1)
fig = plt.figure(figsize=(6.3, 3.5)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 55.6); ax.axis("off")
P = [(1.0, 33.0, "1  Diagram to Graph", BLUE), (38.0, 23.5, "2  Message Passing", ORANGE), (65.0, 34.0, "3  Judge Each Relationship", AQUA_D)]
for x0, w, t_, col in P:
    card(ax, x0, 1.5, w, 52.5, t_, col, band=5.6, fs=10.5)
def pill(x, y, w, h, text, fc, ec, tc=INK, fs=10, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=1.1", fc=fc, ec=ec, lw=1.3, zorder=3))
    ax.text(x, y - 0.1, text, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", zorder=4)
for cx_, name in ((9.0, "Customer"), (25.0, "Order")):
    pill(cx_, 41.0, 13.4, 5.8, name, SLATE, INK, tc="white", fs=10.5, bold=True)
cols = [(5.0, 5.6, "id", BLUE_T, BLUE, 9.0), (12.8, 8.2, "name", "white", INK2, 9.0), (20.6, 5.6, "id", BLUE_T, BLUE, 25.0), (28.8, 9.4, "cust_id", ORANGE_T, ORANGE, 25.0)]
for cx_, w, t_, fc, ec, tx in cols:
    ax.plot([tx, cx_], [38.1, 29.3], color="#b9bcc2", lw=1.6, zorder=2)
    pill(cx_, 26.8, w, 5.4, t_, fc, ec, fs=10)
arrow(ax, (28.8, 23.8), (5.0, 23.8), color=ORANGE, lw=2.2, rad=-0.55, ms=12)
ax.text(17.0, 11.6, "FK Link", ha="center", va="center", fontsize=11, color=INK, fontweight="bold")
ax.text(17.0, 5.6, "Tables And Columns\nBecome Nodes", ha="center", va="center", fontsize=10, linespacing=1.15)
cx, cy = 49.8, 28.0
nbrs = [(cx - 6.5, cy + 9.0), (cx + 6.5, cy + 9.0), (cx - 6.5, cy - 9.0), (cx + 6.5, cy - 9.0)]
for q in nbrs:
    ax.add_patch(Circle(q, 2.6, fc="white", ec=INK2, lw=1.6))
    a_, b_ = along(q, (cx, cy), 3.3, 4.1); arrow(ax, a_, b_, lw=1.7, ms=11)
ax.add_patch(Circle((cx, cy), 3.5, fc=ORANGE, ec=INK, lw=1.6))
ax.text(49.8, 12.2, "2 Rounds", ha="center", va="center", fontsize=11, fontweight="bold")
ax.text(49.8, 6.0, "Nodes Collect\nNeighbor Features", ha="center", va="center", fontsize=10, linespacing=1.15)
chips = ["FK Column", "Target Column", "FK Table", "Target Table", "Evidence"]
ys = [43.0, 36.2, 29.4, 22.6, 15.8]
for t_, y_ in zip(chips, ys):
    ev = t_ == "Evidence"
    box(ax, 66.4, y_ - 2.7, 16.0, 5.4, t_, fc=ORANGE_T if ev else FILL, ec=ORANGE if ev else INK2, fs=10, lw=1.2)
    arrow(ax, (82.6, y_), (86.0, 29.4 + (y_ - 29.4) * 0.15), lw=1.0, ms=8)
box(ax, 86.2, 24.4, 11.8, 9.0, "Small\nNetwork", fc=BLUE_T, ec=BLUE, fs=9.6, bold=True)
arrow(ax, (92.1, 24.4), (92.1, 20.0), lw=1.6, ms=11)
box(ax, 84.6, 7.4, 14.0, 12.2, "Valid or\nOne of 7\nError Types", fc="white", ec=INK, fs=9.6)
for x_ in (34.2, 61.7):
    arrow(ax, (x_, 28.0), (x_ + 3.2, 28.0), lw=1.8, ms=12)
fig.savefig("paper/figures/fig2_gnn.png", bbox_inches=None); plt.close(fig)

# ---------------------------------------------------------------- Fig 3: per-type F1 (horizontal bars, percent; printed at 4.6 in)
fig, ax = plt.subplots(figsize=(3.1, 3.95)); fig.subplots_adjust(left=0.37, right=0.99, top=0.93, bottom=0.12)
LAB = {"FK_TARGET_NOT_KEY": "FK Target\nNot a Key", "PK_FK_SWAPPED": "PK/FK\nSwapped", "FK_TYPE_MISMATCH": "FK Type\nMismatch",
       "FK_WRONG_TARGET": "FK Wrong\nTable", "PK_MISSING": "PK\nMissing", "MN_NO_JUNCTION": "M:N, No\nJunction",
       "CARDINALITY_DATA_MISMATCH": "Cardinality\nvs. Data"}
yy = 1.45 * np.arange(len(CORE_TYPES))[::-1]; w = 0.3
series = [("Rules", BLUE, [100 * rules["per_type"][t]["f1"] for t in CORE_TYPES], None),
          ("GNN", ORANGE, [100 * ms(R["gnn"], lambda r, t=t: r["per_type"][t]["f1"])[0] for t in CORE_TYPES],
           [100 * ms(R["gnn"], lambda r, t=t: r["per_type"][t]["f1"])[1] for t in CORE_TYPES]),
          ("LLM", AQUA, [100 * LLM["llm"]["per_type"][t]["f1"] for t in CORE_TYPES], None)]   # the three methods (hybrid: Table 5)
for i, (lab, col, vals, err) in enumerate(series):
    ys_ = yy + (1 - i) * (w + 0.02)
    ax.barh(ys_, vals, w, color=col, label=lab, edgecolor="white", linewidth=1)
    if err: ax.errorbar(vals, ys_, xerr=err, fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
    for k_, (y_, v_) in enumerate(zip(ys_, vals)):
        ax.text(v_ + (err[k_] if err else 0) + 1.5, y_, f"{v_:.2f}", va="center", fontsize=8)
ax.set_yticks(yy); ax.set_yticklabels([LAB[t] for t in CORE_TYPES], fontsize=10.5, linespacing=0.95)
ax.set_xlabel("F1 (%)", fontsize=11.5); ax.set_xlim(0, 150); ax.set_ylim(-0.8, 1.45 * (len(CORE_TYPES) - 1) + 0.8); ax.set_xticks([0, 50, 100]); hgrid(ax, "x")
ax.tick_params(axis="x", labelsize=10.5)
ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.45, 0.98), fontsize=10.5, columnspacing=0.8, handlelength=1.0, handletextpad=0.4)
fig.savefig("paper/figures/fig3_per_type_f1.png", bbox_inches=None); plt.close(fig)

# ---------------------------------------------------------------- Fig 5: name reliance (percent; printed at 5 in; bars keep the model colors)
# Names visible = thick hatching, names hidden = dots; the fill color is the model color (GNN variants orange, LLM dark red).
from matplotlib.patches import Patch
fig, axs = plt.subplots(1, 2, figsize=(5.8, 3.2), sharey=True); fig.subplots_adjust(wspace=0.06, bottom=0.26, left=0.1, right=0.995, top=0.9)
YELLOWS = {"gnn": ORANGE, "nm": "#f2c14e", "wp": "#f8dd8d"}      # GNN and its two ablations: three shades of the GNN orange/yellow
V = [("GNN", "gnn", "gnn_nn", YELLOWS["gnn"]), ("GNN\nAbl. A", "nm", "nm_nn", YELLOWS["nm"]), ("GNN\nAbl. B", "wp", "wp_nn", YELLOWS["wp"]), ("LLM", "llm", "llm_nn", AQUA)]   # A, B as in Table 3
R["llm"], R["llm_nn"] = [LLM["llm"]], [LLM["llm_nonames"]]
for ax, (title, f) in zip(axs, (("Detection F1 (%)", lambda r: r["detection"]["f1"]),
                                 ("Wrong-Table F1 (%)", lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]))):
    for j, (lab, a_, b_, col) in enumerate(V):
        for k_, (key, hatch, hlw) in enumerate(((a_, "//", 3.0), (b_, "..", 1.2))):
            m_, sd = (100 * v for v in ms(R[key], f)); xx = j + (k_ - 0.5) * 0.4
            bar_ = ax.bar(xx, m_, 0.38, color=col, edgecolor="white", linewidth=0, hatch=hatch)
            bar_[0].set_hatch_linewidth(hlw)
            if col == YELLOWS["wp"]: bar_[0].set_hatchcolor("#d9972a")       # pale bar: darker hatch so the pattern stays visible
            if sd: ax.errorbar(xx, m_, yerr=sd, fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
            ax.text(xx, m_ + sd + 2, f"{m_:.2f}", ha="center", va="bottom", fontsize=9.5, rotation=90)
    ax.set_xticks(range(len(V))); ax.set_xticklabels([v[0] for v in V], fontsize=11)
    ax.set_title(title, loc="left", fontweight="bold", fontsize=12.5); ax.set_ylim(0, 132); ax.set_yticks([0, 25, 50, 75, 100]); hgrid(ax)
    ax.tick_params(axis="y", labelsize=11)
axs[0].set_ylabel("F1 (%) on the Test Split", fontsize=12)
_h1, _h2 = Patch(facecolor="#6b7587", edgecolor="white", hatch="//", linewidth=0), Patch(facecolor="#6b7587", edgecolor="white", hatch="..", linewidth=0)
_h1.set_hatch_linewidth(3.0); _h2.set_hatch_linewidth(1.2)
fig.legend([_h1, _h2],
           ["Names Visible", "Names Hidden"], ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.01), fontsize=12, handlelength=1.8, handleheight=1.1)
fig.savefig("paper/figures/fig5_name_reliance.png", bbox_inches=None); plt.close(fig)

# ---------------------------------------------------------------- Fig 5: accuracy by number of injected errors (percent; printed at 3.1 in)
fig, ax = plt.subplots(figsize=(3.1, 3.95)); fig.subplots_adjust(left=0.2, right=0.97, top=0.93, bottom=0.15)
sev = ["0", "1", "2", "3"]
def curve(L): return [100 * float(np.mean([r["diagram_acc_by_severity"][s_] for r in L])) for s_ in sev]
for lab, col, y_, mk in (("Rules", BLUE, curve([rules]), "o"), ("GNN", ORANGE, curve(R["gnn"]), "s"), ("LLM", AQUA, curve([LLM["llm"]]), "^")):
    ax.plot(range(4), y_, color=col, marker=mk, ms=7.5, lw=2.2, mec="white", mew=1.0, label=lab)
ax.set_xticks(range(4)); ax.set_xticklabels(["0\n(Clean)", "1", "2", "3"], fontsize=10.5); ax.set_xlim(-0.25, 3.25)
ax.set_xlabel("Errors Injected", fontsize=11.5); ax.set_ylabel("Diagram Accuracy (%)", fontsize=11.5)
ax.set_ylim(84, 102); ax.set_yticks([85, 90, 95, 100]); ax.tick_params(axis="y", labelsize=10.5); hgrid(ax)
ax.legend(frameon=False, loc="lower right", fontsize=10.5, handlelength=1.4, borderaxespad=0.2)
fig.savefig("paper/figures/fig4_by_severity.png", bbox_inches=None); plt.close(fig)

# ---------------------------------------------------------------- Fig 6: training curves (2 panels; printed at 3.1 in)
H = [J(f"models/default_s{s}_history.json") for s in SEEDS]
ep = np.array([h["epoch"] for h in H[0]])
best = np.mean([int(np.argmax([h["val_err_acc"] for h in run])) + 1 for run in H])
fig, axs = plt.subplots(2, 1, figsize=(3.1, 3.3), sharex=True); fig.subplots_adjust(left=0.2, right=0.97, top=0.88, bottom=0.17, hspace=0.12)
panels = (("Loss", "loss", None, 1), ("Accuracy (%)", "acc", (60, 100), 100))
for ax, (title, k_, yl, sc) in zip(axs, panels):
    for pre, col, lab in (("train", BLUE, "Training"), ("val", ORANGE, "Validation")):
        Y = sc * np.array([[h[f"{pre}_{k_}"] for h in run] for run in H]); m_, sd = Y.mean(0), Y.std(0)
        ax.plot(ep, m_, color=col, lw=2.0, label=lab); ax.fill_between(ep, m_ - sd, m_ + sd, color=col, alpha=0.2, lw=0)
    ax.axvline(best, color=INK2, lw=1.2, ls=":")
    ax.set_ylabel(title, fontsize=11.5); ax.tick_params(labelsize=10.5)
    if yl: ax.set_ylim(*yl)
    hgrid(ax)
axs[1].set_xlabel("Epoch", fontsize=11.5)
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_ + [plt.Line2D([0], [0], color=INK2, lw=1.2, ls=":")], l_ + ["Epoch Kept"], ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.58, 1.0),
           fontsize=10, columnspacing=0.8, handlelength=1.3)
fig.savefig("paper/figures/fig6_training_curves.png", bbox_inches=None); plt.close(fig)
# ---------------------------------------------------------------- Fig 7: time per diagram against diagram size (log-log; printed at 3.1 in)
if os.path.exists("results/complexity.json"):
    CX = J("results/complexity.json"); PD = CX["per_diagram"]
    fig, ax = plt.subplots(figsize=(3.1, 3.3)); fig.subplots_adjust(left=0.22, right=0.97, top=0.97, bottom=0.2)
    xs_all = np.array([r["R"] for r in PD], float)
    for lab, col, mk, ys_, key in (("Rules", BLUE, "o", [r["rules_ms"] for r in PD], "rules_time_vs_R"),
                                   ("GNN", ORANGE, "s", [r["gnn_build_ms"] + r["gnn_fwd_ms"] for r in PD], "gnn_time_vs_R"),
                                   ("LLM", AQUA, "^", [1000 * r["llm_s"] if "llm_s" in r else np.nan for r in PD], None)):
        ys_ = np.array(ys_, float); ok = ~np.isnan(ys_)
        jit = xs_all[ok] * np.exp(np.random.default_rng(0).uniform(-0.06, 0.06, ok.sum()))
        ax.scatter(jit, ys_[ok], s=9, color=col, alpha=0.45, marker=mk, edgecolor="none", label=lab)
        b, a0 = np.polyfit(np.log(xs_all[ok]), np.log(ys_[ok]), 1)
        xx = np.array([xs_all.min(), xs_all.max()])
        ax.plot(xx, np.exp(a0) * xx ** b, color=col, lw=2.0)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.minorticks_off()
    ax.set_xticks([2, 5, 10, 20]); ax.set_xticklabels(["2", "5", "10", "20"])
    ax.set_xlabel("Relationships per Diagram", fontsize=11.5); ax.set_ylabel("Time per Diagram (ms)", fontsize=11.5)
    ax.tick_params(labelsize=10.5); ax.grid(True, color=GRID, lw=0.8, which="major"); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="center", bbox_to_anchor=(0.5, 0.56), fontsize=10.5, handletextpad=0.3, markerscale=1.8, ncol=3, columnspacing=0.8)
    fig.savefig("paper/figures/fig7_time_vs_size.png", bbox_inches=None); plt.close(fig)
print("wrote paper/tables.md, paper/tables/*.csv,", len(glob.glob("paper/figures/*.png")), "figures")
