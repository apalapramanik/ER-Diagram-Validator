# Dataset documentation

Living document: updated as the data pipeline changes. Last updated 2026-11-18.

## 1. Pipeline

```
data/raw/<source>/*.sqlite|db      (downloaded, NOT shipped, 1.7 GB)
   │  python3 code/build_clean.py [--max-rows 50] [--min-rel 2]
   ▼
data/clean/<source>/<db>.json      (ER JSON, 8 MB; each tagged m1_clean = passes Method 1)
   │  python3 code/build_dataset.py [--severities 1 2 3] [--variants 2] [--seed 0]
   ▼
data/dataset/{train,test}/<id>.json + manifest.jsonl + config.json   (36 MB)
```

Diagram format: see `code/erval/model.py` (entities, attributes with type/pk/unique/nullable,
relationships = FK edges with cardinality, optional sample `data`, optional `data_truncated`).

## 2. Sources (clean, real-world schemas)

| Source | What | Files used | License / terms (verify before redistributing) | Link |
|---|---|---|---|---|
| **Spider** | Text-to-SQL benchmark, many small cross-domain DBs, each a SQLite file with real rows | `database/` (166 DBs: 140 train + 20 dev + 6 "others") and `test_database/` (206 DBs) from `spider_data.zip` | Code repo is Apache-2.0; dataset terms are on the project site (stated there as CC BY-SA 4.0, **please confirm**). Cite Yu et al., EMNLP 2018 (and Finegan-Dollak et al. 2018 for the 6 "others" DBs) | https://yale-lily.github.io/spider , https://github.com/taoyds/spider |
| **Chinook** | Digital music store, 11 tables | `Chinook_Sqlite.sqlite` | GitHub reports no standard license (NOASSERTION); **check repo LICENSE** | https://github.com/lerocha/chinook-database |
| **Northwind** | Trading company, 13 tables | `northwind.db` | Port repo is MIT (original is a Microsoft sample DB) | https://github.com/jpwhite3/northwind-SQLite3 |
| **Sakila** | DVD rental, 16 tables | `sakila_master.db` (SQLite port of MySQL Sakila) | Port repo BSD-3-Clause | https://github.com/bradleygrant/sakila-sqlite3 |

How the Spider zip was obtained: the official Google Drive file linked from the Spider page
(file id `1403EGqzIDoHMdQF4c9Bkyl7dZLZ5Wt6J`, 206 MB). Only `database/`, `test_database/`, `tables.json`,
`test_tables.json`, `README.txt` were extracted. Spider's `tables.json` is not used; schemas are read
directly from each SQLite file, so every source goes through one code path.

## 3. Conversion parameters (`code/build_clean.py`)

| Parameter | Default | Meaning |
|---|---|---|
| `--max-rows` | 50 | Max sample rows kept per table (keeps files small). Tables with more rows are listed in `data_truncated`; completeness checks (orphan FK values) skip them, because a row sample makes missing targets look orphaned. |
| `--min-rel` | 2 | Databases with fewer FK relationships are dropped (too little structure to corrupt/validate). |

Schema extraction: SQLite `PRAGMA table_info / index_list / index_info / foreign_key_list`.
Cardinality is inferred: FK column unique (and not part of a composite PK) → `1:1`, otherwise `N:1`.
`nullable` = not (`NOT NULL` or PK). BLOB values are stored as `"<blob>"`.

### Conversion results (current)

| Source | DBs found | Converted (>=2 FKs) | Pass Method 1 (usable clean base) |
|---|---|---|---|
| spider_train_dev | 166 | 143 | see build output |
| spider_test | 206 | 175 | see build output |
| chinook / northwind / sakila | 3 | 3 | |
| **Total** | 375 | 321 | **169** |

152 converted real schemas fail Method 1 and are excluded as clean bases. These are genuine flaws in real
schemas, not bugs: entities with no declared PK (86 rule hits; the newest rule), FK type mismatches (42), orphan FK
values in complete tables (41, SQLite does not enforce FKs), referenced column with duplicates (22), FKs to
non-key columns (12), dangling references (12), one mandatory-FK cycle. They could serve later as an
"errors in the wild" test set.

## 4. Benchmark construction (`code/build_dataset.py`)

For each clean base (169): 1 clean copy + `--variants` corrupted copies per severity in `--severities`.
Severity = number of injected errors (1 to 3), each on a distinct relationship where possible.
`--types` (default: the 7 **core PK/FK types**): `FK_TARGET_NOT_KEY`, `PK_FK_SWAPPED`, `FK_TYPE_MISMATCH`,
`FK_WRONG_TARGET`, `PK_MISSING`, `MN_NO_JUNCTION`, `CARDINALITY_DATA_MISMATCH`. Extras (`CIRCULAR_DEPENDENCY`,
`NEAR_DUP_ATTR`) can be requested with `--types`. Seeds derive from (source, db, severity, variant, `--seed`),
so builds are deterministic. A variant is dropped if fewer than `severity` mutations are applicable.

**Split is by database:** train = Spider train/dev DBs; test = Spider test DBs + Chinook + Northwind.

`manifest.jsonl` per diagram: `id, split, source, base, severity, labels[{type, element}], n_relationships,
rel_labels{relationship: type}` (severity 0 = clean). `rel_labels` is the per-relationship ground truth; relationships
not listed are correct.

### Current build (severities 1 2 3, variants 2, seed 0, core types)

| | train | test | total |
|---|---|---|---|
| Diagrams | 431 | 569 | **1000** (169 clean + 831 corrupted) |
| Base databases | 73 | 96 | 169 |

By severity: clean 169, sev-1 338, sev-2 327, sev-3 166 (183 variants skipped as not applicable).
Labeled erroneous relationships by type: PK_MISSING 467, FK_TYPE_MISMATCH 328, FK_TARGET_NOT_KEY 280,
MN_NO_JUNCTION 208, FK_WRONG_TARGET 168, CARDINALITY_DATA_MISMATCH 156, PK_FK_SWAPPED 90.

Label rules worth knowing (found by auditing the first build, 2026-11-18):
- `PK_MISSING` removes a table's PK, which breaks **every** relationship pointing at that table, so all of them are labeled
  (the first build labeled only one, which made correct detections look like false alarms).
- `PK_FK_SWAPPED` is only injected when the FK column is an ordinary column; swapping two key columns can still look valid,
  so it is not a real error and is skipped (this is why swaps dropped from 174 to 90).

## 5. Caveats (state these in the paper)

1. **Synthetic errors.** Results measure detection of *our injected* errors, not real-world mistakes.
2. **Method 1 numbers on the benchmark are biased.** Clean bases were *selected* because they pass Method 1 (0/169
   false positives by construction) and the mutations mirror its rules, so its near-perfect scores on structural
   types say little. What is informative is what it cannot see: `FK_WRONG_TARGET` (recall about 0.38, only via orphan values).
3. Row samples are capped at 50 per table; data-based checks see only that sample.
4. Spider schemas are small (avg ~5.7 tables, ~5.4 FKs per DB), so diagrams are simple.
5. Size for the submission zip: ship only a small subset (e.g. `data/toy/` plus ~20 benchmark diagrams); `data/raw`
   (1.7 GB) must not be included. The assignment allows external links only for big data.

## 6. Reproduce

```
# download (not included): Spider zip from the Spider page, plus the three GitHub SQLite files, into data/raw/
python3 code/build_clean.py
python3 code/build_dataset.py
```
