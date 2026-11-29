# ER Diagram Validator: are the PK and FK defined correctly in every relationship?

<p align="center"><img src="paper/figures/fig1_pipeline.png" width="620" alt="Pipeline: real databases to ER JSON, clean diagrams, injected errors, three methods, one report"></p>

CSCE 811 final project (Defense line). **Given an ER diagram, the program checks each relationship and reports whether its primary key /
foreign key is defined correctly, which kind of error it is, and a suggested fix, plus a YES/NO verdict for the whole diagram.**

## Overview
- **Problem.** A wrong key in an ER diagram (a foreign key pointing at a non-key column, a type mismatch, a missing primary key, a key pointing at
  the wrong table, ...) leads to a broken database. Checking by eye does not scale.
- **Input.** A diagram as text (SQL DDL, SQLite, PlantUML, Mermaid or JSON), converted to one standard ER JSON. Images are a later extension.
- **Output.** For every relationship: valid or not, one of 7 error types, and a fix; for the diagram: YES or NO.
- **Data.** 1000 labeled diagrams built from 169 clean schemas (out of 375 real databases from Spider, Chinook, Northwind, Sakila) by injecting known errors, split by database
  (431 train, 569 test).
- **Three methods, one scorer.** (1) hand-written **rules**, (2) a **graph neural network**, (3) **LLM prompting**. All return the same report and are
  scored on the same test diagrams.
- **Results at a glance** (569 test diagrams, same scorer for all; GNN = mean of 5 seeds; details in section 7 and `docs/RESULTS_REPORT.md`):

  | Method | Diagram YES/NO acc. | Detection F1 | Wrong-table F1 | Time, 569 diagrams |
  |---|---|---|---|---|
  | 1. Rules | 0.965 | 0.963 | 0.552 | under 1 s |
  | 2. GNN | 0.992 | 0.985 | 0.901 | about 1 s |
  | 3. LLM (Haiku, few-shot) | 0.986 | 0.981 | 0.979 | about 2 hours |
  | **Rules + LLM** | **0.995** | **0.994** | **0.984** | |

  - Rules are exact on structural errors but miss a foreign key pointing at the wrong table. The GNN and the LLM catch it by reading names and values.
  - Rules first, then the LLM for that one case, is the best combination.
  - With table and column names hidden, wrong-table F1 falls to 0.43 (GNN) and 0.59 (LLM): both learned methods lean on names.
  - Caveats: the errors are injected by us, and clean diagrams were chosen to pass the rules, which flatters the rules.

## Tech stack
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge&logo=plotly&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)
![Mermaid](https://img.shields.io/badge/Mermaid-FF3670?style=for-the-badge&logo=mermaid&logoColor=white)
![PlantUML](https://img.shields.io/badge/PlantUML-A80030?style=for-the-badge)
![Anthropic](https://img.shields.io/badge/LLM%20(Claude)-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)

| Part | Used for |
|---|---|
| Python 3 (standard library) | rule checker, importers, error injection, evaluation |
| PyTorch | Method 2: relational graph neural network (message passing over the diagram) |
| NumPy | numeric helpers for training and scoring |
| Matplotlib | all paper figures |
| SQLite | reading the real databases (via `PRAGMA`) |
| SQL DDL, PlantUML, Mermaid, JSON | diagram input formats |
| Spider, Chinook, Northwind, Sakila | source databases for the benchmark |
| LLM (Claude Haiku / Sonnet via Claude Code; NRP open models and the Anthropic API also supported) | Method 3: prompting |
| Git and GitHub | version control, two-person team |

## Folder map (every folder has its own README; run every command from this folder, the project root)
| Folder | What is in it |
|---|---|
| `code/` | all programs: scripts and the `erval/` package (Method 1 rules, Method 2 GNN, Method 3 LLM, importers, error injection) |
| `data/` | `toy/` small examples, `dataset/` the labeled benchmark, `clean/` converted real schemas, `raw/` downloaded databases |
| `models/` | trained GNNs (30 models, with configs and training curves) |
| `results/` | metrics of every evaluation run (JSON) |
| `paper/` | tables, figures and the paper template for the report |
| `docs/` | project specification, dataset notes, methods and results, decisions log |
| `references/` | the assignment, the grading rubric and the four papers |

Start with `docs/README.md` for what to read first, and `docs/RESULTS_REPORT.md` for the combined results of the three methods.

## 1. Setup (once)
```
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt        # numpy, torch, matplotlib
```

## 2. Quick start on the toy data (no downloads needed)
```
./.venv/bin/python code/convert.py data/toy/shop.puml    # any format -> ER JSON -> rule-based report
./.venv/bin/python code/run_demo.py                      # break the toy diagram in each way, see what is detected
```
Toy data in `data/toy/`: the same small shop diagram as `shop.json`, `shop.sql`, `shop.puml`, `shop.mmd`.

## 3. Input
A diagram as text, converted to the standard **ER JSON** (`code/erval/model.py`). `code/convert.py` accepts `.json`, `.sql` (DDL),
`.sqlite`/`.db`, `.puml`/`.plantuml`, `.mmd`/`.mermaid`. Pictures of diagrams are not supported yet (planned extension).
```
{ "name": "shop",
  "entities": [ {"name": "Order", "attributes": [
        {"name": "id", "type": "int", "pk": true},
        {"name": "customer_id", "type": "int", "nullable": false} ]}, ... ],
  "relationships": [ {"name": "places", "from": "Order", "from_attr": "customer_id",
                      "to": "Customer", "to_attr": "id", "cardinality": "N:1"} ],
  "data": { "Order": [ {"id": 10, "customer_id": 1}, ... ] } }          // optional sample rows
```
A relationship is a foreign key: `from.from_attr` references `to.to_attr`. Cardinality is `N:1`, `1:1` or `M:N`.

## 4. Output (same for every method)
```
{ "diagram": "shop", "valid": false,
  "relationships": [ {"name": "places", "valid": false, "error_type": "FK_TYPE_MISMATCH",
                      "fix": "change Order.customer_id to int"}, ... ] }
```
Error types: `FK_TARGET_NOT_KEY`, `PK_MISSING`, `PK_FK_SWAPPED`, `FK_TYPE_MISMATCH`, `FK_WRONG_TARGET`, `MN_NO_JUNCTION`,
`CARDINALITY_DATA_MISMATCH` (definitions in `docs/PROJECT_SPEC.md`).

## 5. Full pipeline (needs the raw data, about 1.7 GB, not included)
Download Spider (https://yale-lily.github.io/spider) and the Chinook / Northwind / Sakila SQLite files into `data/raw/`
(exact sources in `docs/DATASET.md`). A ready-made benchmark is in `data/dataset/`, so steps 1 and 2 can be skipped.
```
./.venv/bin/python code/build_clean.py                  # raw SQLite -> data/clean
./.venv/bin/python code/build_dataset.py                # data/clean -> data/dataset (labeled benchmark)
./.venv/bin/python code/train_gnn.py --epochs 60 --seed 0
./.venv/bin/python code/evaluate.py --methods rules gnn gnn_nonames hybrid_sem
./.venv/bin/python code/run_ablations.py                # final experiment, 3 variants x 5 seeds, about 2 minutes
./.venv/bin/python code/run_improvements.py            # the two improvements added one at a time (run after run_ablations), about 4 minutes
export NRP_API_KEY=...                                  # Method 3 only: personal key from https://nrp.ai/llmtoken (never in a file)
                                                        #   or add --backend claude-cli (Claude Code login, no key) to run_llm.py below
./.venv/bin/python code/run_llm.py --estimate          # Method 3: requests and tokens of the plan, no API calls
./.venv/bin/python code/run_llm.py                     # Method 3: pick prompt on train, run test, stronger model on a subset
./.venv/bin/python code/make_paper_assets.py            # tables and figures for the paper (training curves need models/*_history.json)
./.venv/bin/python code/make_combined_report.py         # docs/RESULTS_REPORT.md: all three methods on the same test diagrams
```

## 6. Parameters
| Script | Parameter | Default | Meaning |
|---|---|---|---|
| `code/convert.py` | `<file> [out.json]` | | diagram to read; optional path to save the ER JSON |
| `code/build_clean.py` | `--max-rows` | 50 | sample rows kept per table |
| | `--min-rel` | 2 | databases with fewer foreign keys are dropped |
| `code/build_dataset.py` | `--severities` | 1 2 3 | number of errors injected per diagram |
| | `--variants` | 2 | corrupted copies per database and severity |
| | `--types` | the 7 core types | which error types to inject |
| | `--seed`, `--out` | 0, `data/dataset` | random seed, output folder |
| `code/train_gnn.py` | `--epochs` | 60 | training passes |
| | `--hidden`, `--layers` | 64, 2 | model width, rounds of message passing |
| | `--lr` | 0.005 | learning rate |
| | `--mask-prob` | 0.5 | chance that a training diagram has its names hidden |
| | `--consistency` | 0 | weight of the matched-pair consistency loss (0 = off; it hurt) |
| | `--no-data` | off | hide sample rows (ablation) |
| | `--no-alt` | off | turn OFF the "another table fits better" evidence (on by default) |
| | `--no-calibrate` | off | turn OFF the flagging threshold chosen on validation databases (on by default) |
| | `--bases-per-batch`, `--seed`, `--out` | 6, 0, `models/gnn.pt` | batch size in databases, random seed, model file |
| `code/evaluate.py` | `--methods` | rules | any of `rules gnn gnn_nonames hybrid hybrid_sem llm llm_nonames llm_verified hybrid_llm` |
| | `--split`, `--gnn`, `--tag` | test, `models/gnn.pt`, none | which split, which model file, result file suffix |
| | `hybrid_llm` | | rules first; the LLM may only add wrong-table errors (from the stored LLM answers) |
| | `--sample`, `--sample-seed` | 0 (all), 0 | score only a fixed random subset of this many diagrams |
| | `--rows` | 0 (as stored, up to 50) | rules/GNN only: keep at most this many sample rows per table; 20 gives them the same data as the LLM prompt |
| | `--llm-backend` | nrp | `nrp` (open models on NRP, key `NRP_API_KEY`), `anthropic` (key `ANTHROPIC_API_KEY`), `claude-cli` / `codex-cli` (the Claude Code / Codex tool on this computer, its own login, no key; command line overridable with `ERVAL_CLI_CMD`) |
| | `--llm-model` | `qwen3` | which LLM (Method 3); NRP ids: `qwen3`, `gpt-oss`, `gemma`, `glm-5`, `kimi`, ... |
| | `--llm-reasoning` | off | `off` = answer directly; `low` / `default` = let the model think first (slower) |
| | `--llm-style` | zero | `zero` (zero-shot), `few` (3 worked examples from train), `cot` (checklist before the verdict) |
| | `--llm-verbosity` | medium | `terse`, `medium`, `detailed` definitions of the error types |
| | `--llm-rows` | 20 | sample rows shown per table |
| | `--llm-run` | 0 | repeat number (each run is cached separately) |
| | `--llm-consistency` | off | also run with names hidden; marks relationships whose verdict changes (`prior_driven`) |
| | `--llm-offline`, `--llm-workers` | off, 8 | answer from the cache only; parallel API requests |
| `code/run_llm.py` | `--estimate` | off | print requests and approximate tokens, no API calls |
| | `--stage` | all | `select` (prompt choice on train), `test`, `strong`, or `all` |
| | `--backend`, `--model`, `--strong-model` | nrp, by backend | where models run; main model (full test), larger model (subset). Defaults: nrp `qwen3`/`glm-5`, claude-cli `haiku`/`sonnet`, anthropic `claude-haiku-5-5`/`claude-sonnet-5-5`, codex-cli the tool's default |
| | `--workers`, `--strong-workers` | 8, 2 | parallel requests (NRP fair use allows 2 for `glm-5` and `kimi`) |
| | `--select-n`, `--strong-n`, `--runs` | 60, 100, 3 | train diagrams for prompt choice, test subset for the strong model, repeats per prompt |

## 7. Results
All three methods are scored on the **same 569 test diagrams** (databases never seen in training), with the same code (`code/evaluate.py`),
the same ground-truth labels and the same output format. GNN = mean over 5 training seeds; rules and LLM = one deterministic run.
Full report with every table, the equal-input check and the limits: **`docs/RESULTS_REPORT.md`**.

| Method | Diagram YES/NO acc. | Clean-diagram acc. | Detection F1 | FK wrong-table F1 | Names hidden: detection F1 / wrong-table F1 |
|---|---|---|---|---|---|
| 1. Rules | 0.965 | 1.000 | 0.963 | 0.552 | n/a (rules ignore names) |
| 2. GNN (default: extra evidence + validation threshold) | 0.992 | 0.979 | 0.985 | 0.901 | 0.929 / 0.433 |
| Rules + GNN (wrong-table only) | 0.992 | 0.983 | 0.986 | 0.901 | |
| 3. LLM (Claude Haiku, few-shot, 20 sample rows) | 0.986 | 0.990 | 0.981 | 0.979 | 0.951 / 0.593 |
| LLM, structural claims checked by rules | 0.986 | 0.990 | 0.981 | 0.979 | |
| **Rules + LLM (wrong-table only)** | **0.995** | 0.990 | **0.994** | **0.984** | |

On a fixed 100-diagram subset a larger LLM (Claude Sonnet) reaches detection F1 0.987 (Haiku 0.971); that subset has only 15 wrong-table cases, so
differences of one or two diagrams are noise. Giving rules and GNN the same 20 sample rows as the LLM changes nothing (wrong-table F1 0.901 to 0.899).

**What to take from it**
- Rules are exact on the structural errors but blind to a foreign key that points at the wrong table (F1 0.55).
- The GNN learns that from names and values (0.90); the LLM does best (0.98) but is slow: about 2 hours for the test set against about 1 second for the GNN.
- With names hidden both learned methods lose most of their wrong-table skill (0.43 GNN, 0.59 LLM): they lean on names.
- Rules first, then the LLM for the wrong-table case, is the best combination.
- Caveats: the errors are injected by us (synthetic); clean diagrams were selected to pass the rules, which flatters the rules; wrong-table has about 100 test cases, so that column is noisy.

### Figures (`paper/figures/`; no captions on purpose, they are written in the report)

**Method 2 (GNN):** diagram to graph, message passing, a verdict for each relationship.

<img src="paper/figures/fig2_gnn.png" width="560" alt="GNN">

**F1 per error type** for rules, GNN and LLM. Rules fail on wrong-table errors; the LLM is best there.

<img src="paper/figures/fig3_per_type_f1.png" width="560" alt="F1 per error type">

**Reliance on names:** names visible vs hidden, for the GNN variants and the LLM.

<img src="paper/figures/fig4_name_reliance.png" width="560" alt="Names visible vs hidden">

**Diagram accuracy by number of injected errors** (0 = clean diagram).

<img src="paper/figures/fig5_by_severity.png" width="560" alt="Accuracy by severity">

**GNN training and validation** loss and accuracy per epoch.

<img src="paper/figures/fig6_training_curves.png" width="560" alt="Training curves">

Details, ablations, training curves, diagnosis, improvements and the LLM experiments: `docs/METHODS.md`; dataset caveats: `docs/DATASET.md`.
Training is repeatable (single thread, fixed seeds). Re-create the report and figures with `code/make_combined_report.py` and `code/make_paper_assets.py`.

Not shipped in the submission zip: `data/raw`, `data/clean`, `.venv`.
