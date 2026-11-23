# ER diagram validation: are the PK and FK defined correctly in every relationship?

CSCE 811 final project (Defense line). Given an ER diagram, the program checks **each relationship** and reports whether its
primary key / foreign key is defined correctly, which kind of error it is, and a suggested fix. Three methods are compared:
(1) hand-written rules, (2) a graph neural network, (3) LLM prompting (to be added by the group; interface stub only).

## Folder map (every folder has its own README; run every command from this folder, the project root)
| Folder | What is in it |
|---|---|
| `code/` | all programs: scripts and the `erval/` package (Method 1 rules, Method 2 GNN, Method 3 stub, importers, error injection) |
| `data/` | `toy/` small examples, `dataset/` the labeled benchmark, `clean/` converted real schemas, `raw/` downloaded databases |
| `models/` | trained GNNs (30 models, with configs and training curves) |
| `results/` | metrics of every evaluation run (JSON) |
| `paper/` | tables, figures and the paper template for the report |
| `docs/` | project specification, dataset notes, methods and results, decisions log |
| `references/` | the assignment, the grading rubric and the four papers |

Start with `docs/README.md` for what to read first.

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
`CARDINALITY_DATA_MISMATCH` (definitions in `PROJECT_SPEC.md`).

## 5. Full pipeline (needs the raw data, about 1.7 GB, not included)
Download Spider (https://yale-lily.github.io/spider) and the Chinook / Northwind / Sakila SQLite files into `data/raw/`
(exact sources in `DATASET.md`). A ready-made benchmark is in `data/dataset/`, so steps 1 and 2 can be skipped.
```
./.venv/bin/python code/build_clean.py                  # raw SQLite -> data/clean
./.venv/bin/python code/build_dataset.py                # data/clean -> data/dataset (labeled benchmark)
./.venv/bin/python code/train_gnn.py --epochs 60 --seed 0
./.venv/bin/python code/evaluate.py --methods rules gnn gnn_nonames hybrid_sem
./.venv/bin/python code/run_ablations.py                # final experiment, 3 variants x 5 seeds, about 2 minutes
./.venv/bin/python code/run_improvements.py            # the two improvements added one at a time (run after run_ablations), about 4 minutes
./.venv/bin/python code/make_paper_assets.py            # tables and figures for the paper (training curves need models/*_history.json)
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
| `code/evaluate.py` | `--methods` | rules | any of `rules gnn gnn_nonames hybrid hybrid_sem llm` |
| | `--split`, `--gnn`, `--tag` | test, `models/gnn.pt`, none | which split, which model file, result file suffix |

## 7. Results (test split; GNN = mean over 5 seeds)
| Method | Diagram YES/NO acc. | Detection F1 | FK wrong-table F1 |
|---|---|---|---|
| Rules | 0.965 | 0.963 | 0.552 |
| GNN (default: extra evidence + validation threshold) | 0.992 | 0.985 | 0.901 |
| Rules + GNN (wrong-table only) | 0.992 | 0.986 | 0.901 |

Errors are injected by us (synthetic), and clean diagrams were selected to pass the rules, which flatters the rules on
structural errors. Details, ablations, training curves, diagnosis and improvements: `METHODS.md`; caveats: `DATASET.md`. Training is repeatable (single thread, fixed seeds).

Not shipped in the submission zip: `data/raw`, `data/clean`, `.venv`.
