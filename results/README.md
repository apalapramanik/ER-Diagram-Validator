# results/: metrics of every evaluation run (all on the test split)
Files are written by `code/evaluate.py` as `<method><tag>_test.json`, for example `gnn_default_s2_test.json` = method `gnn`,
model variant `default`, seed 2; `gnn_nonames_...` = the same model evaluated with all names hidden; `hybrid_sem_...` = rules plus the
GNN's wrong-table predictions; `rules_test.json` = Method 1 (no seeds, deterministic).

Each JSON holds: `diagram_yes_no_accuracy`, `diagram_acc_by_severity` (by number of injected errors, 0 = clean), `detection`
(precision, recall, F1 of "relationship flagged when truly wrong"), `macro_f1`, `per_type` (precision, recall, F1, number of test cases per
error type), `fix_correct_given_detected`, `seconds`.

Method 3 (LLM): `llm_test.json` (plain, with `prior_driven_share` = share of relationships whose verdict changes when names are
hidden), `llm_nonames_test.json`, `llm_verified_test.json` (with `verify`: claims proposed / kept / rejected as hallucinations);
`llm_sel_<style>_<verbosity>_r<run>_train.json` = prompt selection on train diagrams; `*_strong_n100` = stronger model on a
100-diagram test subset (`rules_n100`, `gnn_n100`, `llm_cheap_n100` on the same subset). Every LLM result also holds the model
settings and `llm_stats` (API calls, tokens, unanswered relationships); its `seconds` is time spent waiting for the API.
`hybrid_llm_test.json` = rules first, the LLM adds only wrong-table errors (from the stored answers). `gnn_n100_s<seed>_test.json` = the
5 default GNN models on the same 100-diagram subset. `llm_run.log` = output of the full `run_llm.py` run.
`llm_cache.jsonl` keeps every LLM answer (one per line) so runs can be re-scored without the API; `llm_summary.json` collects them.

`gnn_nonames_n100_s<seed>_test.json` = the same models with names hidden on that subset. `*_r20_test.json` = rules / GNN re-scored with at most 20 sample
rows per table (`--rows 20`), the same data the LLM prompt shows.

`complexity.json` (from `code/measure_complexity.py`) = time and computational complexity: sizes and timings of every test diagram (`per_diagram`), medians, fitted log-log exponents (`fits`), GNN parameters and FLOPs, LLM tokens and seconds, training time.

Summaries over seeds: `ablation_summary.json` (made by `run_ablations.py`) and `improvement_summary.json` (`run_improvements.py`).
The combined report `../docs/RESULTS_REPORT.md` (all three methods on the same test diagrams) is built from these files by `code/make_combined_report.py`.
Paper tables and figures are built from these files by `code/make_paper_assets.py`; nothing in `paper/` is typed by hand.
