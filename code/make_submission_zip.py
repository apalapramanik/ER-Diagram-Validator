"""Builds the submission folder and the zip for Canvas. Usage (from the project root):
    ./.venv/bin/python code/make_submission_zip.py [--members Apala-Pramanik,Avhishek-Biswas] [--per-group 5]
The course asks for two separate uploads per student:
    (1) Report-CSE811-First-Last.pdf   the paper
    (2) Code-CSE811-First-Last.zip     source code, mini poster (PDF) and a README with the toy-data run
so, for every member, the folder submission/<First-Last>/ gets both files (the contents are the same for all members).
The zip is self-contained and carries no link to a code host: inside it, ``data/dataset`` holds a small labeled toy benchmark (a fixed
random subset of the test diagrams: --per-group clean diagrams and --per-group diagrams for each of 1, 2 and 3 injected errors),
so the commands in README.txt run in seconds. It leaves out data/raw, data/clean, the 30 research models, the LLM answer cache and the
virtual environment. submission/3_Booth_Materials/ holds the slides, poster and signs for printing and displaying (not uploaded)."""
import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import zipfile

ap = argparse.ArgumentParser()
ap.add_argument("--per-group", type=int, default=5)
ap.add_argument("--members", default="Apala-Pramanik,Avhishek-Biswas", help="First-Last names, comma separated, one upload set each")
ap.add_argument("--course", default="CSE811")
a = ap.parse_args()
members = [m.strip() for m in a.members.split(",") if m.strip()]
ROOT = "submission"
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT)
ENV = {**os.environ, "PYTHONPATH": "code"}

# ---------------------------------------------------------------- toy benchmark: a fixed subset of the test split
with open("data/dataset/manifest.jsonl") as f:
    man = [json.loads(l) for l in f]
test = [m for m in man if m["split"] == "test"]
rng = random.Random(0)
picked = []
for sev in (0, 1, 2, 3):
    group = [m for m in test if m["severity"] == sev]
    picked += rng.sample(group, min(a.per_group, len(group)))
picked.sort(key=lambda m: man.index(m))
broken = next(m for m in picked if m["severity"] == 1)             # one broken toy diagram for the README example


# ---------------------------------------------------------------- files to put into the zip
skip_dirs = {"__pycache__", ".venv", ".git", ".DS_Store"}
files = []


def add_tree(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in skip_dirs]
        for fn in fns:
            if fn in skip_dirs or fn.endswith(".pyc") or fn.startswith("~$"):
                continue
            files.append(os.path.join(dp, fn))


for r in ("code", "tests", "docs", "data/toy"):
    add_tree(r)
files += ["requirements.txt", "paper/final-paper.pdf", "presentation/ER_Validator_Slides.pptx",
          "presentation/poster/poster.pdf", "presentation/poster/poster.png",
          "models/gnn.pt", "models/gnn_config.json", "models/gnn_history.json"]
if os.path.exists("presentation/ER_Validator_Slides.pdf"):      # PDF export of the slides, made in PowerPoint
    files.append("presentation/ER_Validator_Slides.pdf")
for fn in sorted(os.listdir("results")):                 # small summaries only
    p = os.path.join("results", fn)
    if fn.endswith((".json", ".md")) and os.path.getsize(p) < 400_000 and "_sel_" not in fn:
        files.append(p)

REPO_URL = re.compile(r"https://github\.com/[A-Za-z0-9_.-]+/ER-Diagram-Validator(\.git)?")


def scrubbed(path):
    """Text files lose the link to the code repository and the badge images (the graders get the code in the zip, not by link)."""
    with open(path, encoding="utf8") as f:
        t = f.read()
    t = "".join(l for l in t.splitlines(True) if "img.shields.io" not in l)
    return REPO_URL.sub("(repository link omitted)", t)


def readme_text(stage):
    """README.txt with the output of the commands as they really run inside the unpacked zip (stage)."""
    def run(cmd):
        p = subprocess.run([sys.executable] + cmd, capture_output=True, text=True, env=ENV, cwd=stage)
        return re.sub(r"\(20 diagrams, [0-9.]+s\)", "(20 diagrams)", (p.stdout + p.stderr).strip())

    demo_out = run(["code/run_demo.py"])
    conv_ok = run(["code/convert.py", "data/toy/shop.puml"])
    conv_bad = run(["code/convert.py", f"data/dataset/{broken['split']}/{broken['id']}.json"])
    eval_out = "\n".join(l for l in run(["code/evaluate.py", "--methods", "rules", "gnn"]).splitlines()
                         if l.startswith("==") or "FK_WRONG_TARGET" in l)
    conv_bad = "\n".join(l[:200] for l in conv_bad.splitlines())

    README_TXT = f"""CSCE 811 final project: automatic validation of primary and foreign keys in ER diagrams (Defense line)
Team: Apala Pramanik, Avhishek Biswas
The report is a separate upload (Report-{a.course}-First-Last.pdf); a copy is in paper/final-paper.pdf.

1. WHAT IS IN THIS ZIP
  code/        all programs (code/erval/ is the package: Method 1 rules, Method 2 GNN, Method 3 LLM, importers, error injection)
  tests/       13 unit tests
  data/toy/    one small diagram in four formats (shop.json, shop.sql, shop.puml, shop.mmd)
  data/dataset/ a toy labeled benchmark: {len(picked)} test diagrams ({a.per_group} clean and {a.per_group} with each of 1, 2 and 3 injected errors) + manifest.jsonl (ground truth)
  models/      gnn.pt, the trained Method 2 (GNN)
  results/     small result summaries of the full experiments on the 569 test diagrams
  presentation/ the mini poster (poster.pdf, poster.png), the slides (ER_Validator_Slides.pdf / .pptx)
  docs/        specification, dataset notes, methods, combined results report
  README.md    longer version of this file (all scripts and parameters)

2. SET UP (once, about 1 minute; Python 3.10 or newer)
  python3 -m venv .venv
  ./.venv/bin/pip install -r requirements.txt

3. RUN ON THE TOY DATA (run everything from this folder)
  a) Check one diagram (any format: .json .sql .sqlite .puml .mmd). It is converted to the standard ER JSON and checked by Method 1:
       ./.venv/bin/python code/convert.py data/toy/shop.puml
     expected output (the shop diagram is correct):
       {conv_ok}

  b) Check a diagram with injected errors (from the toy benchmark):
       ./.venv/bin/python code/convert.py data/dataset/{broken['split']}/{broken['id']}.json
     expected output (rule, relationship, message and fix per error found):
{chr(10).join('       ' + l for l in conv_bad.splitlines())}

  c) Break the toy diagram in each of the seven ways and see what Method 1 detects:
       ./.venv/bin/python code/run_demo.py
     expected output:
{chr(10).join('       ' + l for l in demo_out.splitlines())}
     (FK_WRONG_TARGET is the one error the rules cannot see: the structure stays valid. The GNN and the LLM handle it.)

  d) Score the methods on the toy benchmark ({len(picked)} diagrams; the ground truth is in data/dataset/manifest.jsonl):
       PYTHONPATH=code ./.venv/bin/python code/evaluate.py --methods rules gnn gnn_nonames hybrid_sem
     expected output (first lines; all four methods answer every diagram's YES/NO correctly):
{chr(10).join('       ' + l for l in eval_out.splitlines())}

  e) Unit tests:
       PYTHONPATH=code ./.venv/bin/python -m unittest discover -s tests
     expected: "Ran 13 tests ... OK"

4. INPUT AND OUTPUT
  Input: a diagram as text (.json, .sql DDL, .sqlite/.db, .puml, .mmd) converted to the standard ER JSON: entities with attributes
  (name, type, pk, unique, nullable), relationships (each one is a foreign key: from.from_attr references to.to_attr, with cardinality
  N:1, 1:1 or M:N) and optional sample rows ("data"). See data/toy/shop.json.
  Output: for every relationship: valid or not, one of 7 error types (FK_TARGET_NOT_KEY, PK_FK_SWAPPED, FK_TYPE_MISMATCH,
  FK_WRONG_TARGET, PK_MISSING, MN_NO_JUNCTION, CARDINALITY_DATA_MISMATCH) and a one-line fix; for the whole diagram: YES (no error) or NO.

5. NOTES
  The numbers in the report come from the full test split of 569 diagrams (README.md, section 7), not from this toy benchmark.
  Method 3 (LLM prompting) needs a model service and is not run here; its code is in code/erval/llm_method.py and its results are in results/.
  The full benchmark of 1,000 diagrams and the raw databases are not included (size); README.md, section 5 explains how to rebuild them.
"""
    return README_TXT


def build_zip(out, readme):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", readme)
        for p in files:
            if p.endswith((".md", ".py")):
                z.writestr(p, scrubbed(p))
            else:
                z.write(p, p)
        z.write("data/dataset/config.json", "data/dataset/config.json")
        z.writestr("data/dataset/manifest.jsonl", "".join(json.dumps(m) + "\n" for m in picked))
        for m in picked:
            src = f"data/dataset/{m['split']}/{m['id']}.json"
            z.write(src, src)


# ---------------------------------------------------------------- the organized submission folder
import tempfile
stage = tempfile.mkdtemp()                                       # unpack a first build and run the README commands inside it
build_zip(f"{stage}/first.zip", "placeholder")
with zipfile.ZipFile(f"{stage}/first.zip") as z:
    z.extractall(f"{stage}/pkg")
README_FINAL = readme_text(f"{stage}/pkg")
for k, name in enumerate(members):
    d = f"{ROOT}/{name}"
    os.makedirs(d)
    shutil.copy("paper/final-paper.pdf", f"{d}/Report-{a.course}-{name}.pdf")
    if k == 0:
        build_zip(f"{d}/Code-{a.course}-{name}.zip", README_FINAL)
        first = f"{d}/Code-{a.course}-{name}.zip"
    else:
        shutil.copy(first, f"{d}/Code-{a.course}-{name}.zip")
booth = f"{ROOT}/Booth_Materials"
os.makedirs(booth)
for it in ["presentation/ER_Validator_Slides.pptx", "presentation/ER_Validator_Slides.pdf", "presentation/poster/poster.pdf",
           "presentation/poster/poster.png", "presentation/poster/table_sign.pdf", "presentation/poster/vote_sign.pdf"]:
    if os.path.exists(it):
        shutil.copy(it, f"{booth}/{os.path.basename(it)}")
with open(f"{ROOT}/README.txt", "w") as f:
    f.write(f"""CSCE 811 final project, Team 36. Two separate uploads on Canvas (the same two files for each member; each uploads under their own name):
  {members[0]}/Report-{a.course}-{members[0]}.pdf   (1) the report, research paper format, both teammates as authors
  {members[0]}/Code-{a.course}-{members[0]}.zip     (2) source code + mini poster (PDF) + README.txt with the toy-data run
""" + "".join(f"  {m}/  the same two files named for {m}\n" for m in members[1:]) + """
Booth_Materials/ is for the booth only (not uploaded): slides, poster, table sign, vote sign (print at 100% scale, US Letter for the signs).

Rebuild everything:  ./.venv/bin/python code/make_submission_zip.py
""")
size = os.path.getsize(first) / 1e6
shutil.rmtree(stage, ignore_errors=True)
print(f"zip: {size:.1f} MB, {len(files) + 2 + len(picked)} files, toy benchmark of {len(picked)} diagrams")
for dp, _, fns in sorted(os.walk(ROOT)):
    for fn in sorted(fns):
        print("  ", os.path.join(dp, fn))
