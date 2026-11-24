# Project specification: input, output, dataset and standards

Living document, last updated 2026-11-18. Plain-language rule: every technical term used anywhere in this
project is listed in the glossary (section 8) with a note on whether it was covered in class. Anything marked
"new" must be explained in the paper and poster before it is used.

## 1. Goal (the assignment's own example, Defense line)
Detect whether the **primary key (PK) and foreign key (FK) are defined correctly in each relationship** of an
ER diagram. For every relationship the method says: correct or not, which kind of error, and a suggested fix.

## 2. Input
A diagram is given **as its structure in text** (the assignment lets us define the input format). Our standard
format is JSON; other formats are converted to it by importers (`code/convert.py`).

| Format | Extension | Status |
|---|---|---|
| ER JSON (standard) | `.json` | done |
| SQL DDL (`CREATE TABLE ...`) | `.sql` | done |
| SQLite database file | `.sqlite`, `.db` | done |
| PlantUML ER (IE notation) | `.puml` | done |
| Mermaid `erDiagram` | `.mmd` | done |
| Picture of a diagram (PNG) | | **later extension**, not part of the core project |

### ER JSON fields
| Field | Meaning |
|---|---|
| `name` | diagram name |
| `entities[]` | each: `name`, `attributes[]` |
| `attributes[]` | `name`, `type` (data type), `pk` (part of primary key), `unique`, `nullable` |
| `relationships[]` | one per foreign key: `name`, `from` + `from_attr` (the table and column holding the FK), `to` + `to_attr` (the table and column it points at), `cardinality` |
| `cardinality` | read from `from` to `to`: `N:1` (many rows point at one), `1:1`, `M:N` (many-to-many drawn directly) |
| `data` (optional) | sample rows per entity, used for checks against real values |
| `data_truncated` (optional) | entities whose rows are only a sample (completeness checks are skipped for them) |

Example: `data/toy/shop.json`. The same diagram in the other formats: `shop.sql`, `shop.puml`, `shop.mmd`.

## 3. Output (same for every method)
Defined in `code/erval/output.py`:
```
{ "diagram": "shop",
  "valid": false,                                   // YES/NO for the whole diagram
  "relationships": [
     { "name": "places", "valid": false,
       "error_type": "FK_TYPE_MISMATCH",            // null when valid
       "fix": "change Order.customer_id to int" }   // null when valid
  ] }
```
Rule: diagram `valid` is true only if every relationship is valid. Method 1 additionally prints a
human-readable explanation per finding (`code/convert.py`).

## 4. Error types (what "defined incorrectly" means)
All concern how the PK/FK of one relationship is defined.

| Error type | Plain meaning | Example |
|---|---|---|
| `FK_TARGET_NOT_KEY` | the FK points at a column that is not a primary key or unique | `Order.customer_id` references `Customer.name` |
| `PK_MISSING` | the table being pointed at has no primary key | `Customer` has no PK |
| `PK_FK_SWAPPED` | PK side and FK side reversed | `Customer.id` references `Order.customer_id` |
| `FK_TYPE_MISMATCH` | FK column and referenced column have different data types | int vs varchar |
| `FK_WRONG_TARGET` | FK points at a valid key of the wrong table | `Order.customer_id` references `Product.id` |
| `MN_NO_JUNCTION` | a many-to-many relationship drawn directly, no linking table | Student M:N Course |
| `CARDINALITY_DATA_MISMATCH` | declared cardinality contradicts the sample rows | declared 1:1 but rows repeat |

Extra types (outside the core task, off by default): `CIRCULAR_DEPENDENCY`, `NEAR_DUP_ATTR`.

## 5. Dataset (full details: `DATASET.md`)
- **Clean sources:** Spider (372 small databases), Chinook, Northwind, Sakila; all SQLite files, converted by
  `code/build_clean.py`. 321 have at least 2 FKs; 169 pass Method 1 and become **clean base diagrams**.
- **Errors are injected by us** (`code/erval/mutate.py`), one labeled mistake per chosen relationship, so ground truth is known.
- **Benchmark:** `data/dataset/` (built by `code/build_dataset.py`): 1000 diagrams = 169 clean + 831 corrupted
  (severity 1, 2 or 3 injected errors), 431 train / 569 test, `manifest.jsonl` holds the labels.
- **Split by database:** a database and its corrupted copies are never in both train and test.
- **Limits:** errors are synthetic; row samples capped at 50 per table; Spider schemas are small.

## 6. Standards for this project
1. **Scope:** PK/FK correctness per relationship (core types only in the main results).
2. **Same input and output for all methods** (sections 2 and 3), so one script can score all.
3. **Three methods, compared** (CSCE 811): rules (Method 1, done), graph neural network (Method 2, done; default = extra evidence + validation threshold, no consistency loss), LLM prompting
   (Method 3, done 2026-11-24: `code/erval/llm_method.py`, run by `code/run_llm.py`; Claude Haiku / Sonnet through Claude Code; NRP open models supported).
4. **Metrics** (per relationship, per error type, test split only; computed by `code/evaluate.py`, identical for all methods): precision, recall, F1; localization
   (right relationship flagged); diagram-level YES/NO accuracy; fix correctness; runtime. Definitions in the glossary.
5. **Honesty rules:** report results on the test split only; never tune on test; state that errors are
   synthetic; do not report Method 1 numbers on the benchmark as findings without noting the clean bases were
   chosen to pass Method 1.
6. **Reproducibility:** results from several random seeds (mean and spread, not one lucky run); fixed random seeds (`--seed`), deterministic dataset build, Python virtual environment
   (`.venv`, packages in `requirements.txt`: numpy, torch and matplotlib (figures) only), commands in section 7.
7. **Code:** standard library or the packages in `requirements.txt`: numpy, torch and matplotlib (figures) only only; every function has a short comment
   saying what it does in plain words; no secrets in the code; no external links in the submission zip (small toy
   data only; raw data is not shipped).
8. **Nothing unexplained:** no technique is used unless it appears in the glossary and is explained in the paper.
9. **Documentation kept current:** `notes.md` (decisions and progress), `DATASET.md`, `METHODS.md`, this file.

## 7. How to run
```
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt      # once
./.venv/bin/python code/convert.py data/toy/shop.puml        # any format -> JSON -> Method 1 report
./.venv/bin/python code/run_demo.py                          # inject each error type once and check detection
./.venv/bin/python code/build_clean.py                       # raw SQLite -> data/clean (needs data/raw, not shipped)
./.venv/bin/python code/build_dataset.py                     # data/clean -> data/dataset (parameters in DATASET.md)
./.venv/bin/python code/train_gnn.py --epochs 60 --seed 0    # train Method 2 (about 10 s on a laptop)
./.venv/bin/python code/evaluate.py --methods rules gnn gnn_nonames hybrid_sem   # score on the test split -> results/*.json
./.venv/bin/python code/run_ablations.py                     # final experiment: 3 variants x 5 seeds, saves all models, about 2 min
./.venv/bin/python code/run_improvements.py                  # the two improvements added one at a time
./.venv/bin/python code/make_paper_assets.py                 # tables -> paper/tables.md, figures -> paper/figures/
```

## 8. Glossary (term, plain meaning, taught in class?)
"Class" column: **yes** = a topic of the course (slides on ER/EER, ORM, UML, design; homeworks 1-6);
**new** = not a course topic, so it must be explained in the paper. *Slide contents were judged from their titles
and the homework statements; please check this column against your notes.*

| Term | Plain meaning | In class? |
|---|---|---|
| ER diagram, entity, attribute, relationship | tables, their columns, and links between tables | yes |
| Primary key (PK) | column(s) that uniquely identify a row | yes |
| Foreign key (FK) | column that refers to the primary key of another table | yes |
| Cardinality (1:1, N:1, M:N) | how many rows on one side relate to rows on the other | yes |
| Junction (linking) table | extra table that turns an M:N into two N:1 links | yes |
| Uniqueness / mandatory constraint | a value may not repeat / may not be empty | yes (ORM) |
| Data type | int, varchar, date, ... | yes |
| PlantUML, Mermaid | text languages that draw diagrams | PlantUML yes (HW4); Mermaid used in HW1 |
| SQL, `CREATE TABLE`, SQLite | database language / a database stored in one file | basic SQL: assumed; SQLite is only a file format we read |
| Referential integrity, orphan value | every FK value must exist in the target; an FK value with no target row is an orphan | yes (FK concept) |
| Enumerate vs step-wise filtering | brute-force search vs narrowing in stages | yes (HW2) |
| Prompting an AI model (ChatGPT) to produce diagrams | writing instructions for an LLM | yes (HW1, 3, 4, 6) |
| Rule-based checker | a program of explicit if-then checks | new (simple, explained in paper) |
| Mutation / error injection | deliberately breaking a correct diagram to make a test case | new (the Offense idea of the assignment) |
| Ground truth, label | the known right answer for a test case | new |
| Training set, test set, split by database | data used to fit a model vs data kept to measure it; no database in both | new |
| Precision, recall, F1 | of flagged items how many are real errors; of real errors how many were found; their balance | new |
| Localization | the method points at the correct relationship, not just "something is wrong" | new |
| Inclusion dependency (share of FK values found in the target) | the referential-integrity check expressed as a number between 0 and 1 | new name, class idea |
| Graph, node, edge | dots (here: tables and columns) joined by lines (here: has-column, foreign-key links) | new (but it is the ER diagram itself) |
| Graph neural network (GNN), message passing (Method 2) | a model where each dot repeatedly averages its neighbours' information so it learns from its surroundings; a small network then judges each relationship | new, to be explained |
| Neural network, weights, training, loss | a function with many adjustable numbers (weights) tuned on labeled examples to reduce its mistakes (loss) | new, to be explained |
| Ablation | removing one design idea and re-measuring, to see whether it mattered | new, to be explained |
| Consistency loss (ablation B only) | a penalty if a relationship that did not change gets a different prediction in the clean and the corrupted copy; turned out to hurt | new, to be explained |
| Validation data, overfitting | a slice of the training databases held back to watch progress during training; overfitting = doing much better on training data than on unseen data | new, to be explained |
| Threshold (decision threshold) | the confidence level above which a relationship is flagged as wrong | new, to be explained |
| Random seed | a number that fixes the "random" choices so a run can be repeated | new |
| Mean and spread over seeds | average result over several repeated runs and how much it varies | new |
| Class imbalance, class weights | most relationships are correct, so errors are weighted up during training | new |
| Name similarity, name fingerprint | a number for how alike two names are (`customer_id` vs `Customer`); a fixed-length list of numbers built from a name's 3-letter pieces | new, to be explained |
| Counterfactual pair, name masking | a correct diagram and its broken twin used together; hiding names so the model cannot rely on them | new, to be explained |
| LLM, zero-shot / few-shot | an AI text model; asking with no examples / with a few examples | LLM use: yes (HW); the named variants: new |
| Prompt, system prompt | the text sent to the LLM; the part that sets its task and rules | yes (HW prompting) |
| Chain-of-thought (checklist prompt) | asking the model to answer check questions step by step before its verdict | new, to be explained |
| Prompt verbosity | how much detail the instructions give (terse / medium / detailed) | new |
| Temperature | how random the model's wording is; 0 = always the most likely answer | new |
| Token | the unit LLM text is counted and billed in, roughly 4 characters | new |
| API | a web address a program sends requests to (here: the Anthropic model service) | new (tooling) |
| Structured output (answer form / tool) | the model must fill a fixed JSON form, so the answer can be read by a program | new |
| Hallucination | the model reports something that is not there (here: a structural error the rules do not confirm) | new |
| Name prior, prior-driven answer | an answer based on what names suggest rather than the drawn structure; found by hiding names and seeing if the answer changes | new (Paper 4) |
| Open model; NRP | an LLM whose weights are public (Qwen, gpt-oss, Gemma, GLM); the National Research Platform hosts them free for research | new (tooling) |
| Reasoning (thinking) mode | the model writes hidden step-by-step working before answering; slower, sometimes more accurate | new |
| Answer cache | stored model answers, so results can be re-scored without new API calls | new (tooling) |
| Virtual environment (`.venv`) | a private folder of installed Python packages | new (tooling only) |
