"""Builds the submission zip: slides, code, README, tests, the default trained GNN, a small toy benchmark and toy diagram.
Usage (from the project root):
    ./.venv/bin/python code/make_submission_zip.py [--per-group 5]
Builds the whole submission folder (submission/, not tracked by git):
    submission/README.txt                                  what to upload where
    submission/1_Canvas_Paper_PDF/final-paper.pdf          the paper, uploaded as a separate PDF
    submission/2_Canvas_Zip/ER_Validator_Submission.zip    the zip (slides, poster, code, README, toy data)
    submission/3_Booth_Materials/                          slides, poster, table sign and vote sign for printing/display
The zip is self-contained (no external data needed): inside it, ``data/dataset`` holds a small labeled toy benchmark (a fixed random
subset of the test diagrams: --per-group clean diagrams and --per-group diagrams for each of 1, 2 and 3 injected errors), so the commands in
SUBMISSION.md run in seconds. It leaves out data/raw, data/clean, the 30 research models, the LLM answer cache and the virtual environment."""
import argparse
import json
import os
import random
import re
import shutil
import zipfile

REPO = "https://github.com/apalapramanik/ER-Diagram-Validator"
ap = argparse.ArgumentParser()
ap.add_argument("--per-group", type=int, default=5)
ap.add_argument("--out", default="submission/2_Canvas_Zip/ER_Validator_Submission.zip")
a = ap.parse_args()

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

SUBMISSION_MD = f"""# Submission package: ER diagram PK/FK validator (CSCE 811, Defense line)

Team: Apala Pramanik, Avhishek Biswas. Code and full data: {REPO}

## What is in this zip
| Path | Content |
|---|---|
| `presentation/ER_Validator_Slides.pptx`, `.pdf` | the slides (12 slides: title, motivation, approach, methods, data, results, complexity, highlights, conclusions), PowerPoint and PDF |
| `presentation/poster/poster.pdf`, `poster.png` | the one-sheet poster (36 x 24 in) |
| `paper/final-paper.pdf` | the report (the PDF is also uploaded separately) |
| `code/`, `tests/` | all programs (`code/erval/` is the package), unit tests |
| `README.md` | how to run, input and output formats, parameters of every script (full version) |
| `data/toy/` | one small diagram in four formats (`shop.json`, `.sql`, `.puml`, `.mmd`) |
| `data/dataset/` | a toy labeled benchmark of {len(picked)} test diagrams ({a.per_group} clean and {a.per_group} for each of 1, 2, 3 injected errors) with `manifest.jsonl` (ground truth) |
| `models/gnn.pt` | the default trained Method 2 (GNN) |
| `results/` | small result summaries of the full experiments (the full benchmark of 1,000 diagrams is in the GitHub repository) |
| `docs/` | specification, dataset notes, methods, combined results report |

## Run it (about 1 minute)
```
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python code/convert.py data/toy/shop.puml                           # any diagram format -> ER JSON -> rule-based report
./.venv/bin/python code/run_demo.py                                             # break the toy diagram in each way, see what is detected
PYTHONPATH=code ./.venv/bin/python code/evaluate.py --methods rules gnn gnn_nonames hybrid_sem   # score the methods on the toy benchmark
PYTHONPATH=code ./.venv/bin/python -m unittest discover -s tests -v             # unit tests
```
Input: a diagram as text (`.json`, `.sql`, `.sqlite`, `.puml`, `.mmd`), converted to the standard ER JSON. Output: for every relationship valid / error type / fix, and
YES or NO for the diagram (see README.md, sections 3 and 4). The numbers in the report come from the full 569-diagram test split (README.md, section 7), not from this toy benchmark.
Method 3 (LLM) needs a model service and is not run here; its stored answers and results are in the GitHub repository (`results/llm_cache.jsonl`).
"""

# ---------------------------------------------------------------- files to put into the zip
skip_dirs = {"__pycache__", ".venv", ".git", ".DS_Store"}
files = []


def add_tree(root, exts=None):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in skip_dirs]
        for fn in fns:
            if fn in skip_dirs or fn.endswith(".pyc") or fn.startswith("~$"):
                continue
            if exts and not fn.endswith(exts):
                continue
            files.append(os.path.join(dp, fn))


for r in ("code", "tests", "docs", "data/toy"):
    add_tree(r)
files += ["requirements.txt", "paper/final-paper.pdf", "presentation/ER_Validator_Slides.pptx", "presentation/build_slides.py",
          "presentation/poster/poster.pdf", "presentation/poster/poster.png",
          "models/gnn.pt", "models/gnn_config.json", "models/gnn_history.json"]
if os.path.exists("presentation/ER_Validator_Slides.pdf"):      # PDF export of the slides, made in PowerPoint
    files.append("presentation/ER_Validator_Slides.pdf")
for fn in sorted(os.listdir("results")):                 # small summaries only
    p = os.path.join("results", fn)
    if fn.endswith((".json", ".md")) and os.path.getsize(p) < 400_000 and "_sel_" not in fn:
        files.append(p)
os.makedirs(os.path.dirname(a.out), exist_ok=True)
with open("README.md", encoding="utf8") as f:                # the zip carries no external images (the tech-stack badges)
    readme = "".join(l for l in f if "img.shields.io" not in l)
with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in files:
        z.write(p, p)
    z.writestr("README.md", readme)
    z.writestr("SUBMISSION.md", SUBMISSION_MD)
    z.write("data/dataset/config.json", "data/dataset/config.json")
    z.writestr("data/dataset/manifest.jsonl", "".join(json.dumps(m) + "\n" for m in picked))
    for m in picked:
        src = f"data/dataset/{m['split']}/{m['id']}.json"
        z.write(src, src)
size = os.path.getsize(a.out) / 1e6
print(f"wrote {a.out}: {len(files) + 4 + len(picked)} files, {size:.1f} MB, toy benchmark of {len(picked)} diagrams")

# ---------------------------------------------------------------- the organized submission folder
root = "submission"
for sub, items in (("1_Canvas_Paper_PDF", ["paper/final-paper.pdf"]),
                   ("3_Booth_Materials", ["presentation/ER_Validator_Slides.pptx", "presentation/ER_Validator_Slides.pdf", "presentation/poster/poster.pdf", "presentation/poster/poster.png",
                                          "presentation/poster/table_sign.pdf", "presentation/poster/vote_sign.pdf"])):
    os.makedirs(f"{root}/{sub}", exist_ok=True)
    for it in items:
        if os.path.exists(it):
            shutil.copy(it, f"{root}/{sub}/{os.path.basename(it)}")
README_TXT = """CSCE 811 final project, Team 36: ER diagram PK/FK validator (Defense line). Apala Pramanik, Avhishek Biswas.

WHAT TO UPLOAD ON CANVAS
  1. 1_Canvas_Paper_PDF/final-paper.pdf       the research paper, as a separate PDF
  2. 2_Canvas_Zip/ER_Validator_Submission.zip  the zip: slides, poster, code, README, toy data (self-contained, about 2 MB)

FOR THE BOOTH (not uploaded)
  3_Booth_Materials/ER_Validator_Slides.pptx   slides (12); ER_Validator_Slides.pdf is the PDF export
  3_Booth_Materials/poster.pdf, poster.png     one-sheet poster, 36 x 24 in (QR code to the GitHub repository)
  3_Booth_Materials/table_sign.pdf             table sign: title, QR code, team 36 (print at 100% scale, US Letter)
  3_Booth_Materials/vote_sign.pdf              vote sign (print at 100% scale, US Letter)

REPOSITORY
  https://github.com/apalapramanik/ER-Diagram-Validator

REBUILD
  ./.venv/bin/python code/make_submission_zip.py
"""
with open(f"{root}/README.txt", "w") as f:
    f.write(README_TXT)
print("submission folder:", ", ".join(sorted(os.listdir(root))))
