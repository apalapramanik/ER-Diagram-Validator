# CSCE 811 Final Project Notes

## Requirements summary
- **Theme:** automated validation of logical diagrams (ER, ORM, UML, ...). Pick one diagram type.
- **Team:** 1-4 members; no mixing 411 and 811 students.
- **Lines:**
  - Defense: automated method to check whether a diagram satisfies rules/constraints (missing connections, invalid relationships, conflicting constraints, violations of data constraints). Output YES/NO, a score, and/or fixes.
  - Offense: generate or mutate diagrams that intentionally violate rules, to evade the validator. Report the degree of distortion and the escape rate.
- Method must be automated and generic (nothing hard-coded to a dataset). AI, ML, or own algorithm is fine.
- **811:** compare **three methods**; at least one must be a different method/model, not just different parameters. Discuss differences and recommend the best. Worth up to 50 points of the paper.
- Collaboration (Defense + Offense) is optional. You test the other team's best method independently, and it counts as one of your three.

## Timeline
- Team formed by **11/06**
- 11/09-11/13: ideas and feasibility
- 11/16-11/20: design and implement
- Thanksgiving week: keep moving
- 11/30-12/04: implement, test, prepare poster
- 12/07-12/11: booth presentation, wrap up
- Finals week: submit on Canvas

## Deliverables (Canvas)
1. **Paper PDF**, 5-7 pages. Single column, Times New Roman 10 pt.
   - Sections: Abstract (200-250 words), Intro, Method, Data, Results (2.5-3 pages, at least 2 tables and 3 figures), Discussion/Conclusion, References.
2. **Zip file**
   - Poster (6 or more slides): title/members, motivation, method, data, results, highlights.
   - Code, with a README (how to run, input/output, parameters).
   - Small toy data.
   - No external links, except for big data.

## Grading (150 points)
- Evaluate at least 4 other groups: 25
- Booth visitors (at least 6) grade you: 25, times a complexity multiplier of 91-100%
- Paper: 50
- Poster: missing costs -50
- Code: 50 (style, completeness, obvious errors)
- AI misuse (irrelevant content, non-readable symbols): -6 per instance

---

## Proposed idea: PK/FK and cardinality validation for ER diagrams (Defense)

**Problem:** Given an ER diagram, decide whether its keys and relationships are correct. If not, flag the wrong element and suggest a fix.

**Input:** ER diagram as text (PlantUML or JSON: entities, attributes, PKs, FKs, relationships, cardinalities), optionally with sample table data.
**Output:** YES/NO verdict, flagged elements, suggested fix.

### Non-trivial errors to detect
- FK pointing to a non-key or non-unique column
- PK and FK swapped on a relationship
- FK type mismatch with the referenced column
- Many-to-many relationship without a junction table
- Cardinality contradicting sample data (e.g. declared 1:N but data shows N:M; declared-unique column has duplicates)
- Circular or missing dependencies
- Near-duplicates (trailing space or case change)

### Three methods to compare
1. **Rule-based graph checker (baseline).** Parse into a graph, apply explicit constraint rules. Exact and explainable, but limited to the rules written.
2. **Classical ML classifier (different model).** Per-relationship features (name similarity, type match, uniqueness ratio, degree, cardinality). Train Random Forest or XGBoost on clean and corrupted diagrams. Can learn patterns not covered by rules.
3. **LLM-based validator (different model).** Serialize the diagram, prompt an LLM (zero-shot and few-shot) to find errors and fixes. Flexible but can hallucinate. Optional hybrid: the LLM proposes errors, the rules verify them.

### Data
- Clean: Spider dataset (about 200 DBs with PK/FK), Sakila, Northwind, Chinook, our own HW diagrams.
- Corrupted: automatic mutation generator that injects each error type at several severities, giving labeled ground truth.
- Target: 500 or more diagrams, split into train and test.

### Evaluation
- Precision, recall, F1, and localization accuracy per method, broken down by error type.
- Also: runtime and fix correctness.
- Expected: rules win on structural errors, ML on subtle or noisy ones, the LLM is flexible but less reliable; a hybrid may be best.

### Extras
- **Offense collaboration:** test an Offense team's evasive mutations against all three methods and report the escape rate for each.
- **Highlight:** explainable output. Each flag cites the violated rule and a suggested fix.

## Open decisions
- [ ] Defense or Offense?
- [ ] Diagram type (ER, ORM, UML)?
- [ ] Teammates (due 11/06)?
- [ ] Collaborate with an Offense team?

## Next steps
1. Confirm the direction and team.
2. Define the diagram input format (JSON schema).
3. Build the parser and mutation generator.
4. Implement the three methods.
5. Run experiments and make tables/figures.
6. Write the paper, poster and README.

---

## Progress log (2026-11-13)
- Assumed defaults for open decisions: **Defense, ER diagrams**, no Offense collab yet. Teammates still unconfirmed.
- Built `code/erval/` (model.py JSON schema, rules.py = Method 1, mutate.py = labeled error injection), `data/toy/shop.json`, `code/run_demo.py`.
- Rule-based checker detects all 7 mutation types on the toy diagram.
- Importers done (`code/erval/importers/`): SQL DDL + SQLite (sql.py, with sample rows), PlantUML + Mermaid erDiagram (text.py), dispatcher `load_any`. CLI: `code/convert.py <file> [out.json]`. Text formats lack FK-column info, so importer resolves it by name and reports unresolved cases in `warnings`.
- Image/draw.io input not supported (stretch: vision LLM).
- Data pipeline done (details in `DATASET.md`): downloaded Spider + Chinook/Northwind/Sakila; `code/build_clean.py` -> 321 diagrams (245 pass Method 1 = clean bases); `code/build_dataset.py` -> 1611 labeled diagrams (709 train / 902 test, split by DB) in `data/dataset/`.
- TODO: audit mutation no-ops (M1 misses 94/335 swaps, 81/324 cycles); 76 real schemas fail M1 (real flaws, possible extra test set).
- **Next (remaining):** Method 2 (RandomForest); Method 3 (LLM + rule-verified hybrid); evaluation script.

## Update 2026-11-18
- Read the 4 papers; ideas + method design in `METHODS.md` (Method 2 = relational GNN with counterfactual-pair/name-masked training; Method 3 = per-relationship LLM audit with name-blind consistency check + rule-verified hybrid).
- Refocused the task on the assignment's own wording: PK/FK correctness **per relationship**. Added mutations `FK_WRONG_TARGET`, `PK_MISSING` and rule `PK_MISSING`; benchmark now core PK/FK types only (1021 diagrams, 169 clean bases); `rel_labels` per relationship in manifest.
- Input is "diagram structure" (our defined format, allowed by the spec); image front-end = optional extension.
- Open: install PyTorch? approve LLM API spend? image route yes/no?

## Decisions (2026-11-18)
| Question | Decision |
|---|---|
| Task scope | PK/FK correctness per relationship (assignment example); core error types only in main results |
| Input | Diagram structure as text (JSON standard; SQL/SQLite/PlantUML/Mermaid imported). **Image route = later extension.** |
| Environment | Python virtual env `.venv` (numpy, pandas, scikit-learn). PyTorch not installed. |
| Method 2 | **Relational GNN (user's final choice, overrides the earlier logistic-regression idea).** Matched-pair training, name masking, inclusion-dependency evidence. Not taught in class, so it is explained in plain words in code, glossary and (later) paper. Built and evaluated. |
| Method 3 (LLM) | **Implemented later by the group.** Only a stub (`code/erval/llm_method.py`) and a shared output format (`code/erval/output.py`) exist. No API spend. |
| "Nothing unexplained" rule | Every term is in the glossary of `PROJECT_SPEC.md` with an "in class?" flag; "new" terms get explained in the paper. Check the flags against class notes. |
| Documentation | `PROJECT_SPEC.md` (input, output, dataset, standards, glossary), `DATASET.md`, `METHODS.md`, `notes.md` |
| Team | 2 people (you and Avhishek Biswas) |

## Progress (2026-11-18, later)
- Installed torch in `.venv`. Built `code/erval/gnn.py`, `code/train_gnn.py`, `code/evaluate.py` (one scorer for all methods), `code/erval/output.py` (shared output), `code/erval/llm_method.py` (stub).
- Audited labels and fixed two label problems (PK_MISSING now labels all affected relationships; swaps of key columns skipped). Dataset rebuilt: 1000 diagrams (431 train / 569 test).
- Results (test, 5 seeds): rules diagram acc 0.965 / detection F1 0.963; GNN 0.956 / 0.936; GNN without names 0.915 / 0.885. FK_WRONG_TARGET F1: rules 0.55, GNN 0.64, GNN no names 0.37. Details in `METHODS.md`.
- TODO: hybrid (rules + GNN), ablations (no data evidence, no matched-pair loss, no masking), fix-correctness metric, per-severity table, figures (need >=3) and tables (>=2) for the paper, README, poster, toy zip subset, Method 3 (group), image route (later), check glossary "in class?" flags.

## Ablation results (2026-11-18, later still)
- Built hybrid methods (rules first, GNN fills gaps / adds only wrong-target), fix-correctness metric, per-severity numbers, `code/run_ablations.py` (4 variants x 5 seeds, about 3 minutes).
- **Findings:** consistency loss (our "matched pair" idea) HURT (no_pairs best: acc 0.976, wrong-target F1 0.77); name masking works (without it, names hidden -> detection F1 0.54); data evidence no clear effect; hybrid-semantic is the best "full" variant but the no-consistency GNN beats it. Details + caveats in `METHODS.md`.
- **Decision needed:** make "no consistency loss" the default? Selected after seeing test results, so confirm on the validation split first (or keep as a reported ablation). Also check data evidence with a larger row sample.
- Remaining TODO: README, paper tables/figures (>=3 figures), poster, toy zip subset, Method 3 (group), image route (later), glossary class flags.

## Final model decisions (2026-11-18, end of day)
| Question | Decision |
|---|---|
| Consistency loss | **Off by default** (`--consistency 0`). Kept as ablation B (negative result). Chosen after seeing test results of an earlier run; direction held in the final re-run. |
| Ablations in final report | Only 2 besides default and rules: A = never mask names, B = consistency loss on. "No data evidence" dropped (no clear effect); plain hybrid dropped, `hybrid_sem` kept. |
| Final numbers (test, 5 seeds) | rules acc 0.965 / det F1 0.963 / wrong-target F1 0.55; **GNN default 0.978 / 0.968 / 0.80**; hybrid-semantic **0.982 / 0.975 / 0.81**; GNN names hidden 0.949 / 0.931 / 0.43 |
| Saved models | All 15 in `models/` (3 variants x 5 seeds); `models/gnn.pt` = default seed 0 |
| Cleanup done | removed old/extra models and results, `__pycache__`, `.DS_Store`; scikit-learn, pandas and unused packages removed from `.venv`; `requirements.txt` = numpy + torch |
| Remaining TODO | README, paper tables and >=3 figures, poster, toy-data zip subset, Method 3 (group, LLM), image route (later), glossary class flags |

## Paper assets and README (2026-11-18, evening)
- Wrote the plain-language results guide into `METHODS.md`; wrote `README.md` (setup, input, output, parameters, layout).
- `code/make_paper_assets.py` generates 6 tables (`paper/tables.md`, CSV) and 5 figures (`paper/figures/`: pipeline, GNN architecture, per-type F1, name reliance, accuracy by severity). Palette checked with the dataviz validator (3 colors, all-pairs pass; aqua is below 3:1 contrast on white, so bars carry printed values).
- New finding from Fig 5: on clean diagrams the GNN falsely flags about 10% (acc 0.90; hybrid 0.92); rules are 100% on clean only by construction. Must be reported in the paper.
- `matplotlib` added to `.venv` / `requirements.txt`.
- Remaining TODO: poster (6+ slides), toy-data zip subset, paper text (5-7 pages, 10 pt Times), Method 3 (group), image route (later), check glossary class flags.

## Training curves, diagnosis, improvements (2026-11-18, night)
- Fig 6 (training/validation loss and accuracy per epoch, 5 seeds) added; `code/train_gnn.py` now saves `models/*_history.json`.
- Training was not exactly repeatable (thread order); fixed with `torch.set_num_threads(1)`; ALL experiments rerun, so every number in docs and `paper/` is from one consistent run. Updated final numbers (test, 5 seeds): GNN acc 0.979 / det F1 0.974 / wrong-target 0.804; rules 0.965 / 0.963 / 0.552; hybrid 0.983 / 0.977 / 0.828; names hidden 0.936 / 0.908 / 0.397.
- Diagnosis (details in `METHODS.md`): clean-diagram false alarms = borderline "wrong table" flags (about 1% of relationships, 7% of diagrams); wrong-table is hard because nothing structural is broken and integer ids overlap across tables (13/30 misses had >=99% FK values present in the wrong table).
- Improvements tested: threshold on validation data (clean acc 0.927 -> 0.975), "another table fits better" evidence (wrong-table F1 0.80 -> 0.90); both: acc 0.992. Names hidden stays low (<= 0.48). Flags: `--calibrate`, `--alt`.
- **Decision pending:** adopt `alt_cal` as the final Method 2? (alt features were designed after seeing test-set diagnostics; threshold uses validation only; cleanest is a fresh database split or cross-validation.)

## Reorganization, figure style, new default (2026-11-18, late night)
| Decision | What was done |
|---|---|
| Folder layout | `code/` (scripts + `erval/` package), `data/`, `models/`, `results/`, `paper/`, `docs/`, `references/`, each with its own README; run commands from the project root with `code/...` paths. Paper template `final-paper-template.docx` moved to `paper/`. |
| Figure style | No captions inside figures (write them in the report); fonts large, figures drawn at 6.5 in (column width). Fig 3 became horizontal bars; Fig 6 is a 2x2 grid. |
| Method 2 default | **Both improvements ON by default**: "another table fits better" evidence and validation-chosen flag threshold (`--no-alt`, `--no-calibrate` to turn off). Ablations rerun on top of this default; old default is now the `plain` variant. |
| Results (test, 5 seeds) | rules 0.965 / det F1 0.963 / wrong-table 0.552; **GNN 0.992 / 0.985 / 0.901**; names hidden 0.937 / 0.929 / 0.433; hybrid adds nothing (0.992 / 0.986 / 0.901); ablation A (no masking) hidden-names det F1 0.748; ablation B (consistency loss) no gain. |
| Caveat to state | Extra evidence was designed after diagnostics on test diagrams; threshold uses validation only. Cleanest confirmation: fresh database split or cross-validation. |
| Remaining TODO | poster (6+ slides), toy-data zip subset, paper text (5-7 pages, 10 pt Times, use the template), Method 3 (group), image route (later), check glossary "in class?" flags, optional: confirm on fresh split. |

## Method 3 built (2026-11-24, Avhi + Claude)
| Item | What was done / decided |
|---|---|
| Method 3 code | `code/erval/llm_method.py` implements the 2026-11-18 plan: text serialization, one request per diagram with a fixed answer form (tool, JSON schema), styles zero / few / cot, verbosity terse / medium / detailed, name-blind run + `prior_driven` flag, rule-verified hybrid, answer cache. Standard library only; key from `ANTHROPIC_API_KEY`. |
| Leak avoided | Benchmark relationship names (`A.x->B.y`) keep the ORIGINAL FK after mutation, so they reveal wrong-table and swap errors. The LLM sees neutral ids R1, R2 ... instead. (Methods 1 and 2 never read relationship names, so their results are unaffected.) |
| Prompt choice | Chosen on 60 TRAIN diagrams (3 runs per prompt, best detection F1), never on test. |
| Evaluation | `code/evaluate.py` gained `llm`, `llm_nonames`, `llm_verified`, `--llm-*` options and `--sample` (fixed random subset). `code/run_llm.py` runs the plan (`--estimate` first). |
| Models | `claude-haiku-5-5` on the full test split; `claude-sonnet-5-5` on a 100-diagram test subset (rules and GNN rescored on the same subset). |
| Status | Tested with simulated replies only. **Open: approve API spend and run** (`--estimate`: ~2240 requests, ~3.8 M input / ~0.8 M output tokens). |
| Remaining TODO | run Method 3; add LLM rows to `code/make_paper_assets.py` (Tables 4-5, Fig 3-4) once results exist; poster (6+ slides), toy-data zip subset, paper text, glossary class flags, image route (later). |

## Method 3 moves to NRP open models (2026-11-24)
| Item | Decision |
|---|---|
| Backend | Free open models on the National Research Platform (NRP), OpenAI-compatible API, key in `NRP_API_KEY`. No API spend needed. Anthropic kept as an option (`--llm-backend anthropic`). |
| Models | `qwen3` on the full test split; `glm-5` (larger) on a 100-diagram test subset. Thinking mode off by default. |
| Fair use | 8 parallel requests by default (2 for glm-5 / kimi); retries with growing waits on 429 / overload. |
| Status | Code tested with simulated replies. **Open: create an NRP LLM key** (https://nrp.ai/llmtoken; needs an NRP account and a namespace with LLM access), then run `code/run_llm.py`. |

## Method 3 can run through Claude Code / Codex on the laptop (2026-11-24)
- NRP key not available yet (account has no LLM group). Added backends `claude-cli` (`claude -p`) and `codex-cli` (`codex exec`): they use the tool's own login, no API key. Must be run on Avhi's Mac (where the tools are logged in). Default models with claude-cli: `haiku` (full test), `sonnet` (100-diagram subset).
- `run_llm.py` no longer needs numpy (uses the standard library); the GNN rescoring on the subset is skipped if torch is not installed.
- Next: smoke test on 3 train diagrams, then `code/run_llm.py --backend claude-cli`.

## Method 3 results (2026-11-24)
| Item | Result / decision |
|---|---|
| How run | `code/run_llm.py --backend claude-cli` on Avhi's Mac (Claude Code 2.1, Haiku; Sonnet on a 100-diagram subset), 2,177 requests, ~1.5 h. Claude Code overhead cut ~20x with `--tools '' --strict-mcp-config --setting-sources ''`. |
| Prompt (chosen on train) | few-shot / medium (detection F1 0.992, macro 0.987); tie with zero-shot / terse on detection, terse much worse on error type. |
| Test results | LLM: acc 0.986, det F1 0.981, macro 0.957, wrong-table **0.979** (best single method on it). Names hidden: wrong-table 0.593. 0 of 928 structural claims rejected by rules. |
| New best method | **Rules + LLM (wrong-table only)**: acc 0.995, det F1 0.994, macro 0.985, wrong-table 0.984 (`hybrid_llm`, from stored answers, no extra calls). |
| Sonnet vs Haiku (100 diagrams) | det F1 0.987 vs 0.971; GNN 0.992 on the same subset. |
| Paper assets | Tables 4-5 gain LLM rows/columns; new Table 8 (prompt choice) and Table 9 (models on the subset); Figures 3-5 now compare rules, GNN and LLM. Figures regenerated on the Mac (Times New Roman). |
| Recommendation for the paper | Rules + LLM for accuracy; GNN when speed/offline matters (0.992 acc in ~1 s, no model service). |
| Remaining TODO | poster (6+ slides), paper text, toy-data zip subset, glossary class flags, image route (later); optional: NRP open-model run once the NRP key exists. |

## 2026-12-02: paper written, figures and tables reformatted, complexity measured
- Paper written in the provided template: `paper/final-paper.docx` (+ `.pdf` exported from Word): 7 pages of text plus references, 7 figures, 3 tables, 1 prompt listing. Text uses present perfect passive; every reference to a figure, table or listing is written "In Fig. X, we show/report ...", never "Fig. X shows".
- Formatting decisions: all scores in percent with 2 decimals (paper, figures, `paper/tables.md`, README, `docs/RESULTS_REPORT.md`; older internal docs such as `docs/METHODS.md` still use decimals); Title Case in headings, table headers, legends and figure text; figures drawn at the printed size with large fonts.
- New figures: pipeline and GNN redrawn (no overlaps); per-type F1 given more spacing; figure files renumbered (fig4 = accuracy by severity, fig5 = names visible vs hidden, fig7 = time vs size).
- LLM prompt structure is included in the paper (Listing 1: system prompt, solved examples, diagram to check, answer form).
- Time and computational complexity: `code/measure_complexity.py` -> `results/complexity.json` (asymptotics in the paper; measured: rules 0.023 ms, GNN 0.474 ms and 2.10 MFLOPs, LLM 5.01 s per diagram; log-log exponents 0.91, 0.96 and 0.25).
- Open: scorer counts a few more relationships per type than the manifest (190 vs 189, 263 vs 262, 118 vs 115); the paper uses the manifest counts. Author affiliation and e-mails in the paper still need to be confirmed.
