# data/
| Folder | Content | Size | How it was made | In the submission zip? |
|---|---|---|---|---|
| `toy/` | one small shop diagram in 4 formats (`shop.json/.sql/.puml/.mmd`) | 20 KB | written by hand | yes |
| `dataset/` | the labeled benchmark: `train/`, `test/` (one ER JSON per diagram), `manifest.jsonl`, `config.json` | 21 MB | `code/build_dataset.py` | a small subset only |
| `clean/` | real schemas converted to ER JSON, one folder per source, each tagged with whether it passes the rules | 8 MB | `code/build_clean.py` | no |
| `raw/` | downloaded databases: Spider, Chinook, Northwind, Sakila | 1.7 GB | downloaded (links in `../docs/DATASET.md`) | no |

`dataset/manifest.jsonl` has one line per diagram: `id, split, source, base, severity (number of injected errors, 0 = clean),
labels, n_relationships, rel_labels` (ground truth: relationship name to error type; relationships not listed are correct).
Benchmark: 1000 diagrams, 431 train and 569 test, split by database. Details, licenses and caveats: `../docs/DATASET.md`.
