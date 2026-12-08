# code/: programs
Run everything from the project root, for example `./.venv/bin/python code/evaluate.py --methods rules gnn`.
Setup: see `../README.md`. Parameters of every script: `../README.md` section 6.

## Scripts (in the order you would use them)
| Script | What it does | Reads | Writes |
|---|---|---|---|
| `convert.py` | any diagram format to ER JSON, then runs the rule-based check | a `.json/.sql/.sqlite/.puml/.mmd` file | printed report, optional JSON |
| `run_demo.py` | breaks the toy diagram in each way and shows whether rules catch it | `data/toy/shop.json` | printed table |
| `build_clean.py` | converts raw SQLite databases to ER JSON; keeps those that pass the rules as clean bases | `data/raw/` | `data/clean/` |
| `build_dataset.py` | injects labeled errors, splits train/test by database | `data/clean/` | `data/dataset/` |
| `train_gnn.py` | trains Method 2 (GNN) | `data/dataset/` | `models/*.pt`, config, history |
| `evaluate.py` | scores any of the three methods (and hybrids) with the same metrics; `--sample` for a fixed subset, `--rows` to equalise the sample rows | `data/dataset/`, `models/` | `results/*.json`, printed table |
| `run_ablations.py` | final experiment: default GNN and two ablations, 5 seeds each | | `models/`, `results/` |
| `run_improvements.py` | compares the GNN with and without its two improvements | | `models/`, `results/` |
| `run_llm.py` | Method 3 experiments: cost estimate, prompt choice on train, test run, stronger model on a subset | `data/dataset/`, API | `results/llm_*`, `results/llm_cache.jsonl`, `results/llm_summary.json` |
| `measure_complexity.py` | time and computational complexity of the three methods: per-diagram timings, GNN FLOPs and parameters, LLM tokens and latency, log-log exponents, training time | `data/dataset/`, `models/`, `results/llm_cache.jsonl` | `results/complexity.json` |
| `make_submission_zip.py` | builds the submission folder: per member `Report-CSE811-First-Last.pdf` and `Code-CSE811-First-Last.zip` (code, mini poster PDF, slides, README.txt, default GNN, a toy benchmark of 20 test diagrams) | `data/dataset/`, `models/gnn.pt`, `presentation/` | the folder `submission/` (one subfolder per member, `Booth_Materials/`, `README.txt`) |
| `make_combined_report.py` | writes `docs/RESULTS_REPORT.md`, one report comparing rules, GNN and LLM on the same test diagrams | `results/` | `docs/RESULTS_REPORT.md` |
| `make_paper_assets.py` | builds the paper tables and figures from the results | `results/`, `models/*_history.json` | `paper/` |

## Package `erval/` (the reusable parts)
| Module | Role |
|---|---|
| `model.py` | ER JSON format and small helpers |
| `rules.py` | Method 1: rule-based checker |
| `gnn.py` | Method 2: graph neural network (graph building, model, prediction) |
| `llm_method.py` | Method 3: LLM prompting (diagram to text, answer form, name-blind check, rule-verified hybrid, answer cache) |
| `mutate.py` | error injection (the 7 core types and 2 extras) with ground-truth labels |
| `output.py` | the one report format every method returns |
| `importers/` | SQL/SQLite (`sql.py`) and PlantUML/Mermaid (`text.py`) readers, `load_any` picks by file extension |

## Method 3 (LLM)
The third method of the comparison. Its results sit next to the other two in `../docs/RESULTS_REPORT.md` and the paper tables 4, 5, 8 and 9.
`erval/llm_method.py` has `validate(diagram)` (plain LLM), `validate_nonames` (names hidden) and `validate_verified`
(LLM proposes, rules verify structural claims). By default it uses free open models on the National Research Platform (NRP, OpenAI-compatible API; key in
`NRP_API_KEY` from https://nrp.ai/llmtoken); `--llm-backend anthropic` uses Claude (`ANTHROPIC_API_KEY`); `claude-cli` and `codex-cli` call the Claude Code / Codex
command-line tool on this computer with its own login (no key). Standard
library only. Every answer is cached in `results/llm_cache.jsonl`, so `--llm-offline` re-scores without the API.
Quick check: `./.venv/bin/python code/evaluate.py --methods llm --sample 20`. Full plan: `code/run_llm.py --estimate`, then
`code/run_llm.py`. Design and status: `../docs/METHODS.md`.
