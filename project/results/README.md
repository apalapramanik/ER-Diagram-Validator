# results/: metrics of every evaluation run (all on the test split)
Files are written by `code/evaluate.py` as `<method><tag>_test.json`, for example `gnn_default_s2_test.json` = method `gnn`,
model variant `default`, seed 2; `gnn_nonames_...` = the same model evaluated with all names hidden; `hybrid_sem_...` = rules plus the
GNN's wrong-table predictions; `rules_test.json` = Method 1 (no seeds, deterministic).

Each JSON holds: `diagram_yes_no_accuracy`, `diagram_acc_by_severity` (by number of injected errors, 0 = clean), `detection`
(precision, recall, F1 of "relationship flagged when truly wrong"), `macro_f1`, `per_type` (precision, recall, F1, number of test cases per
error type), `fix_correct_given_detected`, `seconds`.

Summaries over seeds: `ablation_summary.json` (made by `run_ablations.py`) and `improvement_summary.json` (`run_improvements.py`).
Paper tables and figures are built from these files by `code/make_paper_assets.py`; nothing in `paper/` is typed by hand.
