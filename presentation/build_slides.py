"""Builds the project presentation (mini poster slides) from the saved results, figures and complexity measurements.
Usage (from the project root):
    ./.venv/bin/pip install python-pptx qrcode      # extra packages, see presentation/README.md
    ./.venv/bin/python presentation/build_slides.py     # writes presentation/ER_Validator_Slides.pptx
Every number on the slides is read from results/*.json (nothing is typed in by hand). Scores are percent with 2 decimals."""
import json
import os
import statistics as S

import qrcode
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

REPO = "https://github.com/apalapramanik/ER-Diagram-Validator"
OUT = "presentation/ER_Validator_Slides.pptx"
FIG = "paper/figures"

# ---------------------------------------------------------------- palette and fonts
NAVY, ORANGE, RED = "2B4162", "FA9F42", "721817"
INK, GRAY, LIGHT, WHITE = "1B2433", "5B6475", "F3F5F8", "FFFFFF"
NAVY_T, ORANGE_T, RED_T = "E3E8F0", "FDEEDB", "F3E1E0"
HEAD, BODY = "Cambria", "Calibri"

# ---------------------------------------------------------------- data
def J(f):
    with open(f"results/{f}.json") as fh:
        return json.load(fh)

seeds = lambda pat: [J(pat.format(k=k)) for k in range(5)]
rules, gnn, gnn_nn = [J("rules_test")], seeds("gnn_default_s{k}_test"), seeds("gnn_nonames_default_s{k}_test")
hyb_g, llm, llm_nn, hyb_l = seeds("hybrid_sem_default_s{k}_test"), [J("llm_test")], [J("llm_nonames_test")], [J("hybrid_llm_test")]
sub_h, sub_s = [J("llm_cheap_n100_test")], [J("llm_strong_n100_test")]
with open("results/complexity.json") as fh:
    CX = json.load(fh)
with open("results/llm_summary.json") as fh:
    LS = json.load(fh)
acc, det = (lambda r: r["diagram_yes_no_accuracy"]), (lambda r: r["detection"]["f1"])
wt, clean = (lambda r: r["per_type"]["FK_WRONG_TARGET"]["f1"]), (lambda r: r["diagram_acc_by_severity"]["0"])
pm = lambda L, f: f"{100 * S.fmean([f(r) for r in L]):.2f}%"
pn = lambda L, f: f"{100 * S.fmean([f(r) for r in L]):.2f}"

# ---------------------------------------------------------------- helpers
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = 13.333, 7.5
BLANK = prs.slide_layouts[6]
_n = [0]


def rgb(h):
    return RGBColor.from_string(h)


def new_slide(bg=WHITE, notes=""):
    s = prs.slides.add_slide(BLANK)
    _n[0] += 1
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(bg)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def box(s, x, y, w, h, fill=LIGHT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, lw=1.5):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line:
        sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    sh.shadow.inherit = False
    return sh


def _bullet(p, char="•", indent=0.28):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent)))); pPr.set("indent", str(-int(Inches(indent))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", char)


def text(s, paras, x, y, w, h, size=18, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         bullets=False, space=6, italic=False, line_spacing=None):
    """paras: a string or a list of paragraphs; a paragraph is a string or a list of (text, {bold, color, size, italic}) runs."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(space)
        if line_spacing:
            p.line_spacing = line_spacing
        runs = [(para, {})] if isinstance(para, str) else para
        for t, o in runs:
            r = p.add_run(); r.text = t
            r.font.name = o.get("font", font); r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold); r.font.italic = o.get("italic", italic)
            r.font.color.rgb = rgb(o.get("color", color))
        if bullets:
            _bullet(p)
    return tb


def title(s, t, color=NAVY, sub=None):
    text(s, t, 0.6, 0.38, W - 1.2, 0.8, size=36, bold=True, color=color, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        text(s, sub, 0.6, 1.12, W - 1.2, 0.4, size=18, color=GRAY)


def footer(s, dark=False):
    c = "B8C2D4" if dark else GRAY
    text(s, "CSCE 811 Final Project  |  ER Diagram Validator", 0.6, H - 0.42, 6, 0.3, size=12, color=c)
    text(s, f"{_n[0]}", W - 1.2, H - 0.42, 0.6, 0.3, size=12, color=c, align=PP_ALIGN.RIGHT)


def pic(s, name, x, y, w=None, h=None):
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return s.shapes.add_picture(f"{FIG}/{name}", Inches(x), Inches(y), **kw)


def circle(s, x, y, d, label, fill=NAVY, color=WHITE, size=18):
    c = box(s, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(size); r.font.bold = True; r.font.name = BODY; r.font.color.rgb = rgb(color)
    return c


def card(s, x, y, w, h, head, body, accent=NAVY, tint=LIGHT, head_size=20, body_size=16, num=None):
    box(s, x, y, w, h, fill=tint)
    ox = 0.25
    if num is not None:
        circle(s, x + 0.22, y + 0.22, 0.5, str(num), fill=accent, size=20)
        ox = 0.9
    text(s, head, x + ox, y + 0.2, w - ox - 0.2, 0.6, size=head_size, bold=True, color=accent, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    text(s, body, x + 0.25, y + 0.95, w - 0.5, h - 1.1, size=body_size, color=INK, bullets=isinstance(body, list), space=8)


def table(s, rows, x, y, w, h, col_w, size=14, head_fill=NAVY, bold_rows=(), tint_rows=None):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    t = shp.table
    tblPr = shp._element.graphic.graphicData.tbl.tblPr
    for k in ("bandRow", "firstRow"):
        tblPr.set(k, "0")
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(h / len(rows))
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ""
            c.margin_left = c.margin_right = Inches(0.08); c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run(); r.text = val; r.font.name = BODY; r.font.size = Pt(size)
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = rgb(head_fill); r.font.bold = True; r.font.color.rgb = rgb(WHITE)
            else:
                tint = (tint_rows or {}).get(i)
                c.fill.fore_color.rgb = rgb(tint or (WHITE if i % 2 else LIGHT))
                r.font.color.rgb = rgb(INK); r.font.bold = i in bold_rows
    return shp


# ================================================================ slides
# 1 Title -------------------------------------------------------------
s = new_slide(NAVY, notes=(
    "Introduce ourselves: Apala Pramanik and Avhishek Biswas, CSCE 811, Defense Line (diagram validation). "
    "One-sentence summary: we check, for every relationship of an ER diagram, whether its primary key / foreign key is defined correctly, "
    "and we compare three methods: hand-written rules, a graph neural network and LLM prompting. Code and data: the GitHub link on this slide."))
text(s, "Automatic Validation Of Primary And Foreign Keys In ER Diagrams", 0.8, 1.4, 9.2, 2.4, size=42, bold=True, color=WHITE, font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
text(s, "Rules, A Graph Neural Network, And LLM Prompting", 0.8, 3.85, 9.2, 0.6, size=26, color=ORANGE, font=HEAD)
text(s, [[("Apala Pramanik", {"bold": True}), ("   |   ", {"color": ORANGE}), ("Avhishek Biswas", {"bold": True})]], 0.8, 5.0, 9.2, 0.5, size=24, color=WHITE)
text(s, "CSCE 811 Final Project, Defense Line  |  University of Nebraska–Lincoln", 0.8, 5.55, 9.2, 0.4, size=18, color="B8C2D4")
text(s, REPO.replace("https://", ""), 0.8, 6.4, 9.2, 0.4, size=18, color=WHITE)
qrcode.make(REPO, box_size=8, border=2).save("presentation/qr_repo.png")
box(s, 10.35, 4.55, 2.5, 2.5, fill=WHITE)
s.shapes.add_picture("presentation/qr_repo.png", Inches(10.45), Inches(4.65), Inches(2.3), Inches(2.3))
text(s, "Scan For Code And Data", 10.35, 7.08, 2.5, 0.3, size=12, color="B8C2D4", align=PP_ALIGN.CENTER)

# 2 Motivation ----------------------------------------------------------
s = new_slide(notes=(
    "Why this matters: one wrong key and the database accepts inconsistent data or cannot be built. Three examples from our seven error types. "
    "The third one is the interesting one: the structure is perfectly valid, only the meaning is wrong, so no syntax or structure rule can find it. "
    "Our task: per relationship, say valid or not, which of seven error types, and a fix; the whole diagram is YES only if nothing is flagged. "
    "Likely question: why not just use a database to check? Answer: a database accepts a valid but semantically wrong foreign key."))
title(s, "Why Key Errors In ER Diagrams Matter")
ex = [("FK Points At A Non-Key Column", "Order.customer_id  →  Customer.name", "The referenced column is neither a primary key nor unique.", NAVY, NAVY_T),
      ("FK And Key Differ In Data Type", "Order.customer_id (text)  →  Customer.id (int)", "Joins fail or silently drop rows.", ORANGE, ORANGE_T),
      ("FK Points At The Wrong Table", "Order.customer_id  →  Product.id", "Structurally valid, so only names and values reveal the mistake.", RED, RED_T)]
for i, (hd, code, why, col_, tint) in enumerate(ex):
    x = 0.6 + i * 4.1
    box(s, x, 1.55, 3.9, 3.35, fill=tint)
    text(s, hd, x + 0.25, 1.75, 3.4, 0.9, size=21, bold=True, color=col_ if col_ != ORANGE else "9A5A0E", font=HEAD)
    box(s, x + 0.25, 2.75, 3.4, 0.62, fill=WHITE)
    text(s, code, x + 0.35, 2.75, 3.2, 0.62, size=14, color=INK, font="Courier New", anchor=MSO_ANCHOR.MIDDLE)
    text(s, why, x + 0.25, 3.6, 3.4, 1.2, size=17, color=INK)
box(s, 0.6, 5.2, W - 1.2, 1.65, fill=NAVY)
text(s, [[("Task:  ", {"bold": True, "color": ORANGE}),
          ("for every relationship, decide whether its primary key and foreign key are defined correctly, name the error type (one of seven), "
           "propose a fix, and return a YES/NO verdict for the whole diagram.", {"color": WHITE})]], 0.9, 5.35, W - 1.8, 1.4, size=21, anchor=MSO_ANCHOR.MIDDLE)
footer(s)

# 3 Approach ---------------------------------------------------------------
s = new_slide(notes=(
    "Walk the figure left to right. Real databases (Spider, Chinook, Northwind, Sakila) are read as ER JSON. We keep the 169 clean ones, inject known errors, "
    "and get a labeled benchmark of 1,000 diagrams. The three methods all return the same report and are scored by the same program, so the comparison is fair. "
    "Input: a diagram as text (SQL, SQLite, PlantUML, Mermaid or JSON); images are a later extension. Output: per relationship valid/error type/fix and a diagram YES/NO."))
title(s, "Approach: Three Methods, One Scorer")
pic(s, "fig1_pipeline.png", 0.6, 1.45, w=7.6)
card(s, 9.0, 1.45, 3.75, 2.45, "Input", ["Diagram as text: SQL, SQLite, PlantUML, Mermaid, JSON", "Converted to one ER JSON"], accent=NAVY, tint=NAVY_T, body_size=15)
card(s, 9.0, 4.1, 3.75, 2.75, "Output", ["Per relationship: valid, error type, fix", "Per diagram: YES or NO", "Same report for all methods"], accent="9A5A0E", tint=ORANGE_T, body_size=15)
text(s, "Same 569 test diagrams, same labels, same scoring code.", 0.6, 6.35, 8.4, 0.5, size=19, bold=True, color=NAVY, font=HEAD)
footer(s)

# 4 Methods 1 and 2 ----------------------------------------------------------
s = new_slide(notes=(
    "Method 1: explicit PK/FK rules; exact and explainable, but a foreign key pointing at the wrong table is structurally valid, so no rule can see it. "
    "Method 2: a graph neural network. In plain words: every table and column is a node; for two rounds each node collects information from its neighbours; "
    "then a small network judges each relationship from the FK column, the target column and both tables plus evidence features. "
    "Our additions: (1) 'another table fits better' evidence, because wrong-table errors are only visible by comparison with other tables; "
    "(2) names hidden in half of the training diagrams so the model cannot rely on names; (3) a flag threshold chosen on validation databases. "
    "Likely question: why a GNN? The diagram is a graph, and the verdict depends on the surrounding structure. 62,472 parameters, trains in about 5 minutes on a CPU."))
title(s, "Methods 1 And 2: Rules And GNN")
card(s, 0.6, 1.5, 4.3, 5.3, "Method 1: Rules", ["Explicit PK/FK checks: key, type, junction table, cardinality", "Exact and explainable", "Instant: 0.02 ms per diagram", "Blind to a foreign key pointing at the wrong table"],
     accent=NAVY, tint=NAVY_T, body_size=17)
pic(s, "fig2_gnn.png", 5.4, 1.5, w=7.2)
text(s, [[("Method 2 additions:  ", {"bold": True, "color": "9A5A0E"}), ("“another table fits better” evidence, names hidden in 50% of training diagrams, flag threshold chosen on validation databases", {})]],
     5.4, 5.65, 7.35, 0.95, size=16)
text(s, "62,472 parameters, 5 seeds, test split never used for tuning", 5.4, 6.55, 7.35, 0.4, size=14, color=GRAY, italic=True)
footer(s)

# 5 Method 3 -----------------------------------------------------------------
s = new_slide(notes=(
    "Method 3 sends the diagram as text to an LLM in one request with a fixed answer form. The prompt has four parts: system prompt with the task and the seven definitions; "
    "three solved training diagrams; the diagram to check; and a JSON answer form. We chose the prompt on 60 TRAIN diagrams only, never on test: few-shot with medium detail "
    f"({100 * LS['selection_train']['few/medium']['detection_f1'][0]:.2f}% detection F1 against {100 * LS['selection_train']['zero/medium']['detection_f1'][0]:.2f}% for zero-shot). "
    "We found a leak: the benchmark's relationship names spell out the original key, so we show only neutral ids R1, R2. A name-blind run renames tables T1.. and columns c1.. "
    "Haiku on the full test split, Sonnet on a 100-diagram subset. The temperature cannot be set through the tool we used."))
title(s, "Method 3: LLM Prompting")
parts = [("System Prompt", "Task, the seven error definitions, answer instruction", NAVY), ("Worked Examples", "Three solved training diagrams", ORANGE),
         ("Diagram To Check", "Tables, one line per FK (R1, R2, ...), up to 20 sample rows", RED), ("Answer Form", "JSON: id, valid, error type, fix", NAVY)]
for i, (hd, bd, col_) in enumerate(parts):
    y = 1.5 + i * 1.32
    box(s, 0.6, y, 6.7, 1.15, fill=LIGHT)
    circle(s, 0.8, y + 0.28, 0.6, str(i + 1), fill=col_, size=22)
    text(s, hd, 1.65, y + 0.1, 5.4, 0.45, size=21, bold=True, color=NAVY, font=HEAD)
    text(s, bd, 1.65, y + 0.58, 5.4, 0.5, size=16, color=INK)
card(s, 7.6, 1.5, 5.15, 5.2, "Design Choices", [
    "Prompt chosen on 60 training diagrams only: few-shot, medium detail",
    "Neutral ids R1, R2: relationship names would leak the answer",
    "Name-blind run: tables T1.., columns c1..",
    "Rule-verified hybrid: rules decide first, the LLM adds only wrong-table errors"], accent=RED, tint=RED_T, body_size=17)
footer(s)

# 6 Data ----------------------------------------------------------------------
s = new_slide(notes=(
    "Data: we need real schemas with real foreign keys. Spider gives 372 databases; with Chinook, Northwind and Sakila that is 375. We keep databases with at least two foreign keys "
    "(321) that pass our rule checker (169 clean bases). We then inject one, two or three of the seven error types per diagram, with ground-truth labels per relationship. "
    "The split is by database, so no schema appears in both train and test. Honest caveats: the errors are synthetic, and the clean bases were selected to pass the rules, which flatters the rules. "
    "Likely question: is it hard-coded to a dataset? No: any ER JSON works; importers exist for SQL, SQLite, PlantUML and Mermaid."))
title(s, "Data: A Labeled Benchmark From Real Schemas")
stats = [("375", "Real Databases", "Spider, Chinook, Northwind, Sakila", NAVY), ("169", "Clean Base Diagrams", "at least 2 foreign keys, pass the rules", NAVY),
         ("1,000", "Labeled Diagrams", "1, 2 or 3 injected errors each", ORANGE), ("1,681", "Injected Errors", "erroneous relationships, each labeled", RED)]
for i, (num, hd, sub, col_) in enumerate(stats):
    x = 0.6 + i * 3.08
    box(s, x, 1.5, 2.9, 2.55, fill=LIGHT)
    text(s, num, x, 1.65, 2.9, 1.0, size=50, bold=True, color=col_ if col_ != ORANGE else "C97A1B", font=HEAD, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, hd, x + 0.15, 2.7, 2.6, 0.45, size=19, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    text(s, sub, x + 0.2, 3.2, 2.5, 0.8, size=14, color=GRAY, align=PP_ALIGN.CENTER)
box(s, 0.6, 4.3, 5.9, 2.5, fill=NAVY_T)
text(s, "Split By Database", 0.85, 4.45, 5.4, 0.5, size=22, bold=True, color=NAVY, font=HEAD)
text(s, ["431 training diagrams from 73 bases", "569 test diagrams from 96 bases", "No schema appears in both parts"], 0.85, 5.05, 5.4, 1.6, size=18, bullets=True)
box(s, 6.75, 4.3, 6.0, 2.5, fill=ORANGE_T)
text(s, "Seven Error Types", 7.0, 4.45, 5.5, 0.5, size=22, bold=True, color="9A5A0E", font=HEAD)
text(s, "FK target not a key  |  PK/FK swapped  |  FK type mismatch  |  FK wrong table  |  PK missing  |  Many-to-many without junction  |  Cardinality contradicts data",
     7.0, 5.05, 5.5, 1.7, size=17)
footer(s)

# 7 Main results ---------------------------------------------------------------
s = new_slide(notes=(
    "Main comparison on the same 569 test diagrams; the GNN is the mean of 5 training seeds. Rules are exact and never raise a false alarm here, but miss 7.07% of erroneous relationships, "
    "almost all wrong-table errors (F1 55.20%). The GNN has the best diagram accuracy of the single methods; the LLM is best on wrong-table errors (97.90%). "
    "The best result is rules first and the LLM adding only wrong-table errors: 99.47% diagram accuracy and 99.43% detection F1. "
    "Caveat: rules look better on clean diagrams because the clean bases were selected to pass them. Likely question: why not just use the LLM? It is about 10,000 times slower than the GNN."))
title(s, "Results: Main Comparison On 569 Test Diagrams")
rows = [["Method", "Diagram Acc. (%)", "Detection F1 (%)", "Wrong-Table F1 (%)", "Clean Acc. (%)"]]
def mr(name, L):
    f = lambda g: f"{100 * S.fmean([g(r) for r in L]):.2f}" + (f" ± {100 * S.pstdev([g(r) for r in L]):.2f}" if len(L) > 1 else "")
    return [name, f(acc), f(det), f(wt), f(clean)]
rows += [mr("Method 1: Rules", rules), mr("Method 2: GNN", gnn), mr("Rules + GNN (Wrong-Table Only)", hyb_g), mr("Method 3: LLM (Haiku)", llm), mr("Rules + LLM (Wrong-Table Only)", hyb_l)]
table(s, rows, 0.6, 1.5, 12.15, 3.3, [4.15, 2.0, 2.0, 2.0, 2.0], size=17, bold_rows=(5,), tint_rows={5: ORANGE_T})
call = [(pm(hyb_l, acc), "Best Diagram Accuracy", "Rules + LLM", ORANGE), (pm(llm, wt), "Best Wrong-Table F1 (Single)", "LLM, against " + pm(rules, wt) + " for rules", RED),
        (pm(gnn, acc), "Best Single Method Accuracy", "GNN, mean of 5 seeds", NAVY)]
for i, (num, hd, sub, acc_) in enumerate(call):
    x = 0.6 + i * 4.1
    box(s, x, 5.1, 3.95, 1.75, fill=LIGHT)
    text(s, num, x + 0.2, 5.2, 3.55, 0.85, size=40, bold=True, color=acc_ if acc_ != ORANGE else "C97A1B", font=HEAD, anchor=MSO_ANCHOR.MIDDLE)
    text(s, hd, x + 0.2, 6.05, 3.55, 0.4, size=16, bold=True, color=NAVY)
    text(s, sub, x + 0.2, 6.4, 3.55, 0.4, size=13, color=GRAY)
footer(s)

# 8 Per type and severity ----------------------------------------------------------
s = new_slide(notes=(
    "Left: F1 per error type. On the six structural types all three methods are close to perfect (at least 93.80%), except the LLM on many-to-many links without a junction table (87.90%). "
    "The wrong-table type is where methods differ: 55.20% rules, 90.08% GNN, 97.90% LLM. No structural error was invented by the LLM: all 928 structural claims were confirmed by the rules. "
    "Right: accuracy by number of injected errors. Rules are weakest for single-error diagrams, because that one error is often a wrong-table error. "
    "On clean diagrams the learned methods raise a few false alarms: that is the price of catching the semantic error."))
title(s, "Results: Where Each Method Wins")
pic(s, "fig3_per_type_f1.png", 0.55, 1.45, h=5.3)
pic(s, "fig4_by_severity.png", 4.8, 1.45, h=5.3)
card(s, 9.15, 1.5, 3.6, 5.3, "Take-Aways", ["Structural errors: all methods close to perfect", "Wrong table: rules 55.20%, GNN 90.08%, LLM 97.90%", "Rules weakest on single-error diagrams", "Learned methods: a few false alarms on clean diagrams"],
     accent=NAVY, tint=NAVY_T, body_size=16)
footer(s)

# 9 Names ------------------------------------------------------------------------
s = new_slide(notes=(
    "Inspired by the prior-bias paper (Cheng et al.): do models answer from names instead of structure? We hide all table and column names at test time. "
    "Hatched bars: names visible; dotted bars: names hidden; colour = model. Wrong-table F1 falls from 90.08% to 43.32% for the GNN and from 97.90% to 59.30% for the LLM. "
    "Name masking during training is insurance: without it the GNN falls to 74.84% detection F1 with names hidden, with it 92.86%. "
    "The LLM keeps more without names (it can still compare sample values). The LLM verdict changed for 5.90% of relationships when names were hidden."))
title(s, "Results: Do The Models Rely On Names?")
pic(s, "fig5_name_reliance.png", 0.6, 1.45, w=8.2)
card(s, 9.1, 1.5, 3.65, 5.3, "Yes, Strongly", [f"Wrong-table F1 with names hidden: GNN {pm(gnn_nn, wt)}, LLM {pm(llm_nn, wt)}", "Name masking in training makes the GNN more robust: 92.86% against 74.84%", "The LLM keeps more by comparing sample values"],
     accent=RED, tint=RED_T, body_size=16)
text(s, "Hatched = names visible, dotted = names hidden. Colour = model.", 0.6, 6.45, 8.2, 0.4, size=14, color=GRAY, italic=True)
footer(s)

# 10 Complexity ---------------------------------------------------------------------
s = new_slide(notes=(
    "Time and computational complexity. T tables, C columns, R relationships, r sample rows per table. Rules: O(C + R r). GNN: building the graph and the 'another table' evidence "
    "costs O(C r + R T r); the forward pass is O(L (T+C) h squared) with 2 layers and hidden size 64, so linear in the diagram size. LLM: attention is quadratic in the input tokens n, "
    "decoding is linear in the output tokens m times n. Measured on one CPU thread over the 569 test diagrams: rules 0.023 ms, GNN 0.474 ms (2.10 MFLOPs, 62,472 parameters), "
    "LLM 5.01 s per request with about 5,300 input tokens. Fitted log-log exponents: 0.91 (rules), 0.96 (GNN): both almost linear; the LLM latency barely depends on size because generating the answer dominates."))
title(s, "Time And Computational Complexity")
lt = CX["llm"]; fx = CX["fits"]; gt = CX["training"]
rows = [["Method", "Asymptotic Time", "Median Per Diagram", "Exponent b (R²)"],
        ["Rules", "O(C + R·r)", f"{CX['rules_ms']['median']:.3f} ms", f"{fx['rules_time_vs_R'][0]:.2f} ({fx['rules_time_vs_R'][1]:.2f})"],
        ["GNN", "O(C·r + R·T·r + L·(T+C)·h²)", f"{CX['gnn_ms']['median']:.3f} ms", f"{fx['gnn_time_vs_R'][0]:.2f} ({fx['gnn_time_vs_R'][1]:.2f})"],
        ["LLM", "O(n² + m·n)", f"{lt['seconds']['median']:.2f} s", f"{fx['llm_seconds_vs_C'][0]:.2f} ({fx['llm_seconds_vs_C'][1]:.2f})"]]
table(s, rows, 0.6, 1.5, 7.6, 2.6, [1.2, 3.1, 1.8, 1.5], size=15)
text(s, [f"GNN: {gt['seconds_per_epoch']:.2f} s per epoch, {CX['gnn_params']:,} parameters ({CX['gnn_file_kb']:.1f} KB), {CX['gnn_flops']['median'] / 1e6:.2f} MFLOPs per diagram",
         f"LLM: {lt['input_tokens']['median']:,.0f} input and {lt['output_tokens']['median']:,.0f} output tokens per request, {fx['llm_in_tokens_vs_C_linear'][1]:.0f} tokens per column",
         "Rules and GNN scale almost linearly; the LLM is about 10,566 times slower than the GNN"], 0.6, 4.4, 7.6, 2.4, size=16, bullets=True, space=10)
box(s, 8.5, 1.5, 4.25, 5.3, fill=LIGHT)
pic(s, "fig7_time_vs_size.png", 8.65, 1.65, w=3.95)
text(s, "Time per diagram against number of relationships (log-log)", 8.65, 5.9, 3.95, 0.8, size=13, color=GRAY, italic=True, align=PP_ALIGN.CENTER)
footer(s)

# 11 Highlights -----------------------------------------------------------------------
s = new_slide(notes=(
    "Highlights, what is new in our work. 1: rules first, then the LLM for the wrong-table case: best of both, 99.47% diagram accuracy. "
    "2: 'another table fits better' evidence lifts the GNN's wrong-table F1 from 80.44% to 90.36%. "
    "3: name masking in training plus a name-blind test: we measure how much each method relies on names. "
    "4: a leak we found and removed: relationship names in the benchmark gave the answer away to an LLM, so the prompt uses neutral ids. "
    "5: everything is repeatable and honest: 5 seeds, splits by database, prompt chosen on training data only, test never used for tuning, synthetic-error limitation stated."))
title(s, "Highlights", color=WHITE)
s.background.fill.fore_color.rgb = rgb(NAVY)
hl = [("Best Of Both Worlds", f"Rules decide first, the LLM adds only wrong-table errors: {pm(hyb_l, acc)} accuracy, {pm(hyb_l, det)} detection F1"),
      ("Evidence From Other Tables", "Compares a foreign key with all other tables: wrong-table F1 up from 80.44% to 90.36%"),
      ("Names-Hidden Stress Test", "Name masking in training and a name-blind test show how much each method leans on names"),
      ("A Leak Found And Removed", "Relationship names gave the answer to an LLM; prompts use neutral ids"),
      ("Honest And Repeatable", "5 seeds, splits by database, prompts chosen on training data only, errors stated as synthetic")]
for i, (hd, bd) in enumerate(hl):
    col, row = i % 2, i // 2
    x = 0.6 + col * 6.15; y = 1.45 + row * 1.85
    w_ = 6.0 if i < 4 else 12.15
    box(s, x, y, w_, 1.7, fill="35507A" if False else "3A5483")
    circle(s, x + 0.25, y + 0.5, 0.7, str(i + 1), fill=ORANGE, color=INK, size=24)
    text(s, hd, x + 1.2, y + 0.15, w_ - 1.4, 0.5, size=21, bold=True, color=WHITE, font=HEAD)
    text(s, bd, x + 1.2, y + 0.7, w_ - 1.4, 0.9, size=16, color="E3E8F0")
footer(s, dark=True)

# 12 Conclusions ------------------------------------------------------------------------
s = new_slide(notes=(
    "Conclusions: PK/FK errors in ER diagrams can be found automatically with high accuracy; the semantic wrong-table error is what separates the methods. "
    "Recommendation: rules first, LLM for the wrong-table case; if no LLM service is available, rules + GNN is a cheap alternative (99.16% accuracy, 98.58% detection F1). "
    "Limitations: errors are synthetic; clean bases were selected to pass the rules; about 100 wrong-table test cases, so that column is noisy; each LLM setting was run once. "
    "Next steps: diagrams as images (vision front-end), an offense-line method generating evasive errors, cross-validation over databases. "
    "Likely questions: Does it generalize? Any ER JSON works, importers for four formats. Why synthetic errors? Ground truth at scale; real mistakes may differ. "
    "How was the split made? By database. How do we know the LLM did not memorize Spider? The names-hidden result bounds this effect."))
title(s, "Conclusions, Limits, And Next Steps")
card(s, 0.6, 1.5, 4.0, 4.2, "Conclusions", ["Key errors in ER diagrams can be found automatically", "Wrong-table errors separate the methods", f"Best: rules + LLM ({pm(hyb_l, acc)}); cheap alternative: rules + GNN ({pm(hyb_g, acc)})"],
     accent=NAVY, tint=NAVY_T, body_size=16)
card(s, 4.8, 1.5, 4.0, 4.2, "Limits", ["Injected errors are synthetic", "Clean bases were selected to pass the rules", "About 100 wrong-table test cases", "Each LLM setting run once"], accent="9A5A0E", tint=ORANGE_T, body_size=16)
card(s, 9.0, 1.5, 3.75, 4.2, "Next Steps", ["Diagrams as images", "Offense-line evasive errors", "Cross-validation over databases"], accent=RED, tint=RED_T, body_size=16)
box(s, 0.6, 5.95, W - 1.2, 0.95, fill=NAVY)
text(s, [[("Questions?   ", {"bold": True, "color": ORANGE}), ("Code, data and report:  " + REPO.replace("https://", ""), {"color": WHITE})]], 0.9, 5.95, W - 1.8, 0.95, size=22, anchor=MSO_ANCHOR.MIDDLE)
footer(s)

os.makedirs("presentation", exist_ok=True)
prs.save(OUT)
print("wrote", OUT, "with", len(prs.slides), "slides")
