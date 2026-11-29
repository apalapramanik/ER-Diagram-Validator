# Methods design (living document, updated 2026-11-18)

## Task (from the assignment's own ER example)
> Detect if primary key and foreign key are defined correctly in each of the relationships in an ER diagram.

So the unit of prediction is **one relationship** (a FK edge): is its PK/FK definition correct? If not, which
error, and what is the fix. Diagram verdict (YES/NO) = no relationship flagged.

Core error types (all about PK/FK definition): `FK_TARGET_NOT_KEY`, `PK_MISSING`, `PK_FK_SWAPPED`,
`FK_TYPE_MISMATCH`, `FK_WRONG_TARGET` (valid structure, wrong table: only semantics/data reveal it),
`MN_NO_JUNCTION`, `CARDINALITY_DATA_MISMATCH`. Extras kept out of the default benchmark:
`CIRCULAR_DEPENDENCY`, `NEAR_DUP_ATTR`.

## Input: diagram vs. text
The assignment says the input format is ours to define ("as long as the input format is same as you defined").
Our canonical input is the *structure of the diagram* as JSON; importers accept SQL, SQLite, PlantUML, Mermaid.
**Decision: the image route is a later extension, not part of the core project.** A real picture of a diagram needs an extra **image → structure** front-end (vision LLM). Papers 1, 2 and 4 show
this step is error-prone, and Paper 4 shows it is worst exactly on arrow *direction* (our PK/FK swap). Plan:
validate on structured diagrams (main results), and add the image route as a separately measured extension
(render diagrams to PNG, vision LLM extracts JSON, then validate; report extraction error apart from validation error).

## What the 4 papers give us
| Paper | Idea we use |
|---|---|
| P1 Conrardy & Cabot 2024, image → UML | Hallucinated or missing elements count as mistakes; run each prompt 3 times (variance); **the least descriptive prompt did best**, so ablate prompt verbosity; keep a human in the loop. |
| P2 Bates et al. 2025, diagram → PlantUML | Synthetic, programmatically generated diagrams are an accepted way to get training data at scale; LoRA vs full fine-tuning; code-level metrics. Supports our mutation-generated benchmark. |
| P3 De Bari et al. 2024, LLM-made class diagrams | Error taxonomy (syntactic / semantic / pragmatic): LLMs err most on **semantic** quality. Our `FK_WRONG_TARGET` is a semantic error, and we expect LLMs to be weakest there or on direction. |
| P4 Cheng et al. 2026, VLM prior bias | Models answer from **name priors** instead of the drawn structure (reversing an arrow drops accuracy about 33% on average). Method: matched pairs that differ only in the edge direction. We copy the design: matched clean/corrupted pairs and **name-blind** variants. |

## Method 1: rule-based checker (done, `code/erval/rules.py`)
Explicit PK/FK rules; exact, explainable; blind to anything not written as a rule (cannot see `FK_WRONG_TARGET` at all).

## Method 2 (DONE): relational graph neural network, `code/erval/gnn.py`, `code/train_gnn.py`
Decision 2026-11-18: use a GNN (user's choice) even though it was not taught in class; therefore it is explained in
plain words in the code header, the glossary of `PROJECT_SPEC.md`, and must be explained in the paper and poster.
- **Graph:** every table and column is a node. Edges: table-to-column, column-to-table, FK column to target column and back.
- **Node facts:** data type, pk / unique / nullable, data statistics (uniqueness, share of empty values), a name fingerprint.
- **Model:** a linear layer, then 2 rounds of relational message passing (one weight matrix per edge type, neighbour
  average), hidden size 64. For each relationship it combines 4 nodes (FK column, target column, source table, target
  table) with relationship evidence, and a small network outputs 8 classes: valid + 7 error types.
- **Relationship evidence:** share of FK values found in the target and the reverse, type match, declared cardinality, key flags,
  name similarities, **plus the "another table fits better" evidence** (5 numbers: how much better another table's name matches the
  FK column than the actual target does, whether the target is the best name match, how much more of the FK values another table's key
  contains, how many other tables contain all the values, and a data-available flag).
- **Default settings (final, decided 2026-11-18):** extra "another table fits better" evidence ON; **flag threshold chosen on the
  validation databases** (flag a relationship only if the model's chance of "error" exceeds the threshold, instead of whichever class
  wins; the threshold varies by seed, 0.5 to 0.85); names hidden in 50% of training diagrams (name masking); **no consistency loss**;
  Adam, 60 epochs, class weights; 15% of training *databases* held out for validation and for picking the best epoch. The test split is
  never used for training or tuning. Each of these can be switched off (`--no-alt`, `--no-calibrate`, `--mask-prob 0`, `--consistency 1`).
- **Environment:** `.venv` with torch (CPU), numpy and matplotlib (`requirements.txt`). Single thread, fixed seeds: training is repeatable.
- **Hybrid-semantic** (`evaluate.py --methods hybrid_sem`): rules decide first; the GNN may only add the semantic error
  `FK_WRONG_TARGET`. With the extra evidence the GNN already covers that error, so the hybrid no longer adds anything.

### Final experiment (`code/run_ablations.py`): test split, 569 diagrams, 96 databases, mean +- std over 5 seeds
Reported variants: rules (Method 1), the default GNN (Method 2), and two ablations that test our two design ideas.
| Variant | Diagram YES/NO acc | Detection F1 | Macro F1 (7 types) | FK_WRONG_TARGET F1 | Fix correct* |
|---|---|---|---|---|---|
| Method 1: rules | 0.965 | 0.963 | 0.923 | 0.552 | 0.994 |
| **Method 2: GNN (default)** | **0.992 +- 0.001** | **0.985 +- 0.001** | **0.976 +- 0.003** | **0.901 +- 0.017** | 0.996 |
| Method 2 GNN, names hidden at test | 0.937 +- 0.026 | 0.929 +- 0.032 | 0.910 +- 0.007 | 0.433 +- 0.048 | 0.998 |
| Rules + GNN (wrong-table only) | 0.992 +- 0.001 | 0.986 +- 0.001 | 0.973 +- 0.002 | 0.901 +- 0.017 | 0.995 |
| Ablation A: never mask names in training | 0.987 +- 0.006 | 0.979 +- 0.011 | 0.970 +- 0.013 | 0.898 +- 0.050 | 0.995 |
| Ablation A, names hidden at test | 0.877 +- 0.017 | 0.748 +- 0.089 | 0.859 +- 0.025 | 0.222 +- 0.055 | 0.977 |
| Ablation B: matched-pair consistency loss ON | 0.989 +- 0.003 | 0.982 +- 0.007 | 0.974 +- 0.008 | 0.877 +- 0.053 | 0.997 |
| Ablation B, names hidden at test | 0.963 +- 0.001 | 0.958 +- 0.001 | 0.922 +- 0.008 | 0.489 +- 0.050 | 0.999 |

*Fix correct = among detected errors, share given the right error type (so the right fix template).
Per-type and per-severity numbers: `results/*.json`. Summary: `results/ablation_summary.json`. Tables for the paper: `paper/tables.md`.

**Reading:**
1. The GNN beats the rules overall (0.992 vs 0.965 diagram accuracy) and on the semantic error (wrong-table F1 0.90 vs 0.55); on
   structural errors both are near-perfect (the rules mirror how errors were injected). The hybrid adds nothing on top of the default GNN.
2. **Name masking is insurance:** with names visible, masking in training changes little (detection F1 0.985 vs 0.979), but without
   it, hiding names at test falls to 0.75; with it, 0.93. Both stay far below the names-visible value on wrong-table errors.
3. **Matched-pair consistency loss no longer hurts clearly** now that the extra evidence is on (0.877 vs 0.901 wrong-table F1,
   inside about one standard deviation), but it does not help either; it also makes the names-hidden case better (0.489 vs 0.433,
   also within noise). Earlier, without the extra evidence, it clearly hurt (0.68 vs 0.80). So: no gain, more complexity; off by default.
4. Every variant loses most of its wrong-table ability without names (0.2 to 0.5): names carry that signal.
5. Dropped from the final report: the "no data evidence" ablation (earlier run: no clear effect) and the plain hybrid.
Caveats: errors are synthetic; Method 1's structural scores are flattered (DATASET.md); wrong-table has only about 100
test cases, so seed spread is large (+-0.02 to 0.05). The extra evidence and the default choices were made after looking at
diagnostics that used test diagrams (see "Diagnosis"); the threshold uses validation data only.

### Training curves (Figure 6, `models/*_history.json`)
Per epoch we record loss and accuracy on the training and on the validation databases (15% of the training databases, chosen by
database), measured in evaluation mode. Both curves rise quickly: relationship accuracy is 0.98 (training) and 0.96 (validation) by
epoch 10, accuracy on erroneous relationships 0.95 and 0.92. After about epoch 20 the training loss keeps shrinking (0.06 at epoch
20, 0.025 at epoch 60) while the validation loss flattens near 0.15, and validation accuracy stays at 0.97 to 0.98 (training 0.99).
That small gap is mild **overfitting**. We keep the epoch with the best validation accuracy on erroneous relationships (epochs
15 to 22 over the 5 seeds, mean 18), so training longer does not hurt the result. Validation has only about 11 databases, so its curve is
noisy (shaded band = spread over 5 seeds). (Before the two improvements the gap was larger: validation loss about 0.25 to 0.3.)

### Why were the clean-diagram and wrong-table numbers weaker? (diagnosis of the plain GNN, before the improvements)
**Clean diagrams (Figure 5).** Rules are 100% on clean diagrams only because clean bases were chosen to pass the rules. The plain GNN
flagged on average 7% of clean test diagrams (accuracy 0.927 +- 0.053 over seeds; seed 0: 2 of 96). Per relationship the false-alarm
rate was only about 1% (3 of 416 clean relationships for seed 0), but a diagram is flagged if any one of its 4 to 5 relationships
is, so small relationship errors add up. Every false flag was borderline (the model's confidence was 0.52 to 0.56) and was a
"wrong table" flag on a relationship whose FK column name does not say the table (for example `Likes.student_id` pointing to
`Highschooler`). The validation-chosen threshold removes most of these (see below).

**FK wrong-table F1 was about 0.80 instead of 0.97+ (seed 0: precision 0.85, recall 0.69).**
1. *Nothing structural is broken.* The injected FK still points at a real key of the same data type, so the only clues are names and data.
2. *Data often cannot tell tables apart.* In 13 of the 30 missed cases, at least 99% of the FK values also exist in the wrong table
   (small integer ids 1, 2, 3 ... overlap across tables). Without data (empty tables) recall was 6 of 14; with data 61 of 83.
3. *Real names are not always clear.* Many real FK columns do not name their table, so a name mismatch is not always an error;
   the model hesitates (this is also the source of its false alarms on clean diagrams).
4. *Fewest training examples:* 71 wrong-table cases against 118 to 205 for the other types.
5. *Names hidden:* only data is left, which is weak for reason 2.

### The two improvements, added one at a time (`code/run_improvements.py`; 5 seeds, test split)
| Variant | Names | Diagram acc | Clean-diagram acc | Detection F1 | Wrong-table F1 |
|---|---|---|---|---|---|
| Plain (neither) | visible / hidden | 0.979 / 0.936 | 0.927 / 0.756 | 0.974 / 0.908 | 0.804 / 0.397 |
| + threshold chosen on validation data (`cal`) | visible / hidden | 0.982 / 0.955 | 0.975 / 0.969 | 0.978 / 0.947 | 0.815 / 0.411 |
| + "another table fits better" evidence (`alt`) | visible / hidden | 0.991 / 0.942 | 0.954 / 0.815 | 0.983 / 0.929 | 0.904 / 0.480 |
| **Both (the default)** | visible / hidden | **0.992** / 0.937 | **0.979** / 0.800 | **0.985** / 0.929 | 0.901 / 0.433 |
- **Threshold:** cuts false alarms on clean diagrams (0.927 to 0.975) at no cost.
- **"Another table fits better" evidence:** lifts wrong-table F1 from 0.80 to 0.90 and detection F1 from 0.974 to 0.983.
- **Names hidden stays hard** (wrong-table 0.40 to 0.48): without names only weak data evidence is left. This is a stress test,
  not the normal use.
- **Both are now the default** (team decision). Honest caveat: the extra evidence was designed after the diagnosis above, which used
  test diagrams; a clean confirmation would use a fresh split of databases or cross-validation over databases.

### Further ideas (not tested)
- More sample rows per table (50 to 200 or more), so data evidence is less often missing or truncated.
- More data signals than "share of values found": value ranges, uniqueness patterns, key-length patterns.
- Better name features: split `snake_case` and CamelCase into words, singular/plural matching, abbreviations, or word embeddings
  (note: embeddings are another thing to explain in the paper).
- More wrong-table training examples (more variants per base database, for training only) and harder cases (similar names).
- Rank candidate tables for each FK ("which table explains this column best?") instead of judging one at a time.
- Average several trained models (an ensemble over seeds) to reduce variance and false alarms; a larger validation set.

### Saved models
All 30 trained models are kept in `models/` (8 MB): `{default,no_mask,with_pairs,plain,cal,alt}_s{0-4}.pt`, each with a
`_config.json` and a `_history.json` (per-epoch training curves). `models/gnn.pt` = `default_s0.pt` (used by `code/evaluate.py` by default).

## Method 3 (DONE 2026-11-24): LLM audit with name-blind consistency check
Code: `code/erval/llm_method.py` (method), `code/run_llm.py` (experiments), scored by the same `code/evaluate.py`.
Same input (ER JSON) and output (`code/erval/output.py`) as Methods 1 and 2. Standard library only (urllib); the API key is
read from `ANTHROPIC_API_KEY`, never stored. The plan below is the one written on 2026-11-18, now built as follows.

1. **Serialize** the diagram as text: tables, columns with type and PK / UNIQUE / NOT NULL, one line per foreign key
   (`R1: Order.customer_id -> Customer.id [N:1]`), then up to 20 sample rows per table (`--llm-rows`; values cut to 24
   characters; the note "the table has more rows" when the stored rows are only a sample).
   **Leak found and avoided:** the benchmark's relationship names spell out the ORIGINAL foreign key
   (`A.x->B.y`, set by the importer) and mutations do not rename them, so for `FK_WRONG_TARGET` and `PK_FK_SWAPPED` the
   name gives the answer away. Methods 1 and 2 never read relationship names; the LLM would, so relationships are shown only
   as neutral ids R1, R2, ... and mapped back afterwards.
2. **One request per diagram** with a per-relationship verdict. The model must answer by filling a fixed answer form (a
   "tool" with a JSON schema: `id, valid, error_type, fix` per relationship; `error_type` limited to the 7 types), at
   temperature 0. A relationship is flagged if the model gives an error type (or says `valid: false`, then type
   `UNSPECIFIED`); ids it skips count as valid and are counted (`llm_stats.unanswered`).
3. **Prompt variants:** `zero` (zero-shot), `few` (3 worked examples: the smallest one-error TRAIN diagrams covering 3
   different types, picked deterministically, never test), `cot` (checklist: the model first answers 6 check questions per
   relationship in a `checks` field, then the verdict). **Prompt-verbosity ablation** (Paper 1): `terse`, `medium`,
   `detailed` definitions of the error types. **3 runs per prompt** for run-to-run variance.
   **The prompt is chosen on TRAIN diagrams only** (60, fixed subset; best mean detection F1 over 3 runs), so the test split
   is never used for tuning (honesty rule).
4. **Name-blind consistency (Paper 4):** every test diagram is also sent with tables renamed T1, T2 ... and columns c1, c2
   ... (types, keys and sample values unchanged). A relationship whose verdict changes is marked `prior_driven`; the result
   file reports the share (`prior_driven_share`). `llm_nonames` scores the name-blind run on its own (compare with `gnn_nonames`).
5. **Rule-verified hybrid** (`llm_verified`): the LLM proposes; a structural claim is kept only if Method 1 also flags that
   relationship (Method 1's exact type and fix are then used), otherwise it is dropped as a hallucination; wrong-table
   claims are kept as the LLM gave them. The result reports proposed / kept / rejected claims (hallucination rate).
- **Where the models run (decided 2026-11-24):** open models hosted free for research by the **National Research Platform
  (NRP)**, OpenAI-compatible API `https://ellm.nrp-nautilus.io/v1`, personal key in `NRP_API_KEY`. No per-token cost (replaces
  the paid-API plan); Claude stays available with `--llm-backend anthropic`. NRP fair use: at most 8 to 16 parallel requests
  per model (2 for `glm-5` and `kimi`), 48,000 output tokens per minute; the code retries with growing waits as NRP asks.
- **Without an NRP key (added 2026-11-24):** backends `claude-cli` and `codex-cli` run the same prompt through the Claude Code
  (`claude -p`, models `haiku` / `sonnet`) or Codex (`codex exec`) command-line tool on the user's laptop, using its login (no
  API key; counts against that plan's usage limits). Tools are switched off and the tool runs in an empty temporary folder,
  so the model sees only the prompt. These tools do not let us set the temperature (state this in the paper). The answer form
  is requested as a JSON object in the prompt (schema included) instead of a forced tool call.
- **Models:** main `qwen3` (Qwen3.8 Flash, 180B total / 6B active, NRP "main" status) on the full test split; larger
  `glm-5` (GLM-5.3, 753B; NRP status "evaluating") on a fixed 100-diagram test subset, with rules, GNN and `qwen3` scored on
  the same subset. Thinking mode off by default (`--llm-reasoning off`) for speed; it can be switched on as an extra variant.
- **Size of the plan** (`code/run_llm.py --estimate`, about 4 characters per token): selection 900 requests (~1.7 M input,
  ~0.4 M output tokens), test 1138 requests (~1.8 M input, ~0.4 M output), larger-model subset 200 requests (~0.3 M input,
  ~0.05 M output). At NRP's output limit this is at least about 17 minutes of generation. Actual tokens are logged (`llm_stats`).
- **Answer cache:** every answer is stored in `results/llm_cache.jsonl` (keyed by model, settings, exact prompt and run
  number), so results can be re-scored and checked without the API (`--llm-offline`).
- **Run 2026-11-24** with `claude-cli` (Claude Haiku on the full test split, Claude Sonnet on a 100-diagram subset); the NRP key was
  not available yet (account had no LLM group). Results below.
- Expected (to check): rules win on structural errors; the LLM is flexible but prior-driven (large drop with names hidden)
  and may hallucinate structural errors, which the hybrid removes.


### Method 3 results (2026-11-24; `code/run_llm.py --backend claude-cli`; test split unless stated)
**How it was run.** Claude Code 2.1 (`claude -p`) on Avhi's Mac, Haiku for the selection and test stages, Sonnet for the subset.
Claude Code's own added text was cut from ~22,000 to ~1,200 tokens per request with `--tools '' --strict-mcp-config
--setting-sources ''` (also keeps user settings out, so runs are repeatable). The temperature cannot be set through Claude Code,
so repeated runs differ slightly (measured in the selection stage). 2,177 requests in total, none unanswered on the test split.

**Prompt choice (Table 8, 60 TRAIN diagrams, 3 runs each).** Few-shot / medium was chosen (detection F1 0.992 ± 0.005, macro F1
0.987). It tied with zero-shot / terse on detection F1 (the tie went to the first listed), but terse names the wrong error type far
more often (macro F1 0.865), so few-shot is the better prompt either way. Paper 1's "the least descriptive prompt is best" holds only
half: terse finds errors as well, but labels them worse. Zero-shot / medium was weakest (0.975).

**Main comparison (Table 4).**
| Method | Diagram acc. | Detection F1 | Macro F1 | Wrong-table F1 | Model time |
|---|---|---|---|---|---|
| Method 1: rules | 0.965 | 0.963 | 0.923 | 0.552 | < 1 s |
| Method 2: GNN (5 seeds) | 0.992 | 0.985 | 0.976 | 0.901 | ~1 s |
| Method 3: LLM (Haiku, few-shot) | 0.986 | 0.981 | 0.957 | **0.979** | ~2.1 h of model time (4 at a time), both name runs |
| LLM, names hidden | 0.972 | 0.951 | 0.874 | 0.593 | (included above) |
| LLM, structural claims checked by rules | 0.986 | 0.981 | 0.967 | 0.979 | from stored answers |
| **Rules + LLM (wrong-table only)** | **0.995** | **0.994** | **0.985** | **0.984** | from stored answers |

**Reading:**
1. **The LLM is the best single method on the semantic error** (wrong-table F1 0.979 vs GNN 0.901 and rules 0.552): it reads what
   a column name means (for example `customer_id` belongs with `Customer`) without being trained for it. Paper 3 expected LLMs to be
   weakest on semantic errors; here, with the structure given as text, it is the opposite.
2. **It is weaker on simple structural checks** that rules do exactly: M:N without a junction table F1 0.879 (it misses some
   directly drawn M:N links), PK/FK swap 0.938, PK missing 0.975. Overall diagram accuracy 0.986 (GNN 0.992).
3. **No hallucinated structural errors:** all 928 structural claims were confirmed by Method 1 (0 rejected). The rule check helps only
   by correcting the error TYPE (macro F1 0.957 to 0.967, fix correct 0.981 to 0.994).
4. **Best overall: rules + LLM, the LLM adding only wrong-table errors** (diagram acc 0.995, detection F1 0.994, macro F1 0.985),
   better than every other variant including rules + GNN (0.992 / 0.986 / 0.973). Each part does what it is good at: rules are exact
   on structure, the LLM sees meaning. Cost: one LLM call per diagram (seconds) instead of milliseconds.
5. **Names matter for both learned methods** (Paper 4): hiding names drops wrong-table F1 from 0.979 to 0.593 (GNN: 0.901 to 0.433).
   The LLM keeps more without names (it can still compare sample values). Name-blind consistency: the verdict changed on 5.9% of
   relationships when names were hidden (`prior_driven`); Sonnet: 6.9% on its subset.
6. **Larger model (Table 9, same 100 test diagrams):** Sonnet detection F1 0.987 vs Haiku 0.971, macro 0.974 vs 0.951; GNN on the
   subset 0.992. Wrong-table: Haiku 1.000, Sonnet 0.968 (only 15 cases, noise). Sonnet left 7 relationships unanswered. The larger
   model helps on structure, not on the semantic error; the cheap model is enough for the hybrid.

**Caveats (state in the paper).** One test run per setting (selection used 3); the temperature is not controllable through Claude
Code. Spider, Chinook and Northwind are public, so the model may have seen these schemas in training; the names-hidden result
bounds how much it relies on recognizing them. Errors are synthetic (as for all methods). Wall-clock cost is far higher than for the
GNN, and it needs a model service or a logged-in CLI. 64 test requests were identical to earlier ones (identical diagrams in the
benchmark) and reused the stored answer.

## Evaluation (all three methods, same code)
Per relationship: precision, recall, F1 per error type; localization accuracy; diagram-level YES/NO accuracy;
fix correctness (fix matches the injected inverse); breakdown by severity; runtime / cost. Plus: name-blind drop
(Methods 2 and 3), and optional Offense-team escape rate.
Expected story (written before the runs): rules win on structural errors, miss `FK_WRONG_TARGET`; GNN learns it from names + inclusion
dependency; LLM is flexible but prior-driven; the hybrid is best. Outcome: confirmed, except that the LLM is the strongest single
method on `FK_WRONG_TARGET`, and the best hybrid is rules + LLM (see Method 3 results).

## Plain-language guide to the results (what each score and variant means)
Think of the test as 569 diagrams, each with relationships that are either correct or broken in a way we know.

### The scores
- **Diagram YES/NO accuracy.** For each whole diagram the method says "this diagram is fine" or "this diagram has a
  mistake". This score is how often it is right. 0.992 means about 99 diagrams in 100 get the correct verdict.
- **Detection F1.** Did the method find the broken relationships without crying wolf? It combines two questions:
  *precision* (of everything flagged, how much was really broken; low precision = many false alarms) and *recall*
  (of everything really broken, how much was flagged; low recall = missed mistakes). F1 blends them into one number and is
  only high if both are high. It checks "was something wrong here", not "what kind of wrong".
- **Wrong-table F1.** The same idea for one error type only: a foreign key pointing at the wrong table (for example
  `Order.customer_id` pointing at `Product` instead of `Customer`). It looks structurally fine, so it is the hardest type
  and the most interesting one for comparing methods.
- **Macro F1.** The average F1 over the 7 error types, so rare types count as much as common ones.
- **Fix correct.** Among the mistakes it caught, how often it named the right kind of mistake, and so the right fix. About 0.99
  for every method, so it does not separate them.
- **Mean ± std over 5 seeds.** A seed fixes the random choices in training. Training five times with different seeds and
  reporting the average and spread shows the result is not a lucky run.

### The variants
- **Rules (Method 1).** A checklist written by hand ("the target of a foreign key must be a key", "the data types must match").
  Exact and explainable, but it only catches what someone wrote a rule for. It cannot tell that `customer_id` pointing at
  `Product` is wrong, because no rule covers that.
- **GNN, default (Method 2).** A model that learns from examples instead of following a checklist. Two helpers are on by default: it also
  asks "does another table fit this FK column better than the one it points at?", and it flags a relationship only when its confidence
  is above a threshold chosen on held-back data (so it raises fewer false alarms). It turns the diagram into a
  web of dots (every table and column is a dot; lines join a column to its table and a foreign key to the column it points at).
  Each dot passes information to its neighbours a couple of times, so every dot learns about its surroundings. Then, for each
  relationship, a small network looks at the four dots involved and decides: correct, or one of 7 kinds of error. It was shown
  hundreds of correct and broken diagrams to learn what mistakes look like. (Figure 2.)
- **GNN, names hidden at test.** The same trained model, tested with all table and column names blanked out. If it still scores
  well it is reading structure; if it falls apart it was leaning on names like "customer". The score drops a lot, especially on
  wrong-table errors, which shows names are the main clue for that error.
- **Rules + GNN (hybrid-semantic).** Rules answer first because they are exact. The GNN may only add the wrong-table error, the
  one thing rules cannot see. With the default GNN this adds nothing, because the GNN already handles that error.
- **Ablation.** Removing one design idea to see whether it mattered.
  - **Ablation A: never hide names in training.** In the default model half the training diagrams have names hidden; here none do.
    The model then depends heavily on names and falls apart when they are hidden (detection F1 0.75). This shows why hiding names in
    training is worth doing.
  - **Ablation B: consistency loss on.** Our extra idea from Paper 4: train each broken diagram together with its clean twin, and
    require that a relationship that did not change gets the same answer in both. It sounded sensible but made results worse, so it
    is off by default. A failed idea is still a real finding, and we report it.

### Reading the table in one sentence
Rules are exact but blind to wrong-table errors, and the GNN learns to catch them mostly by reading names and comparing candidate tables.

### One more honest finding (Figure 5)
On the 96 clean test diagrams the rules are 100% right **by construction** (clean bases were chosen because they pass the rules),
while the default GNN is right on 0.979 of them (the plain GNN: 0.927). On diagrams with one injected error the rules are weaker
(0.90) because of the wrong-table errors they cannot see, while the GNN gets 0.985. So the GNN trades a few false alarms for better
coverage. Both numbers belong in the paper.

## Paper assets (`code/make_paper_assets.py`)
Everything is generated from `results/` and `data/`, never typed by hand: `paper/tables.md` (+ CSV in `paper/tables/`) has
7 tables (sources, benchmark composition, error types, main results, per-type F1, ablations, the two improvements); `paper/figures/` has 6 figures
(1 pipeline, 2 GNN architecture, 3 per-type F1, 4 name reliance, 5 accuracy by number of injected errors, 6 training curves; no captions: write them in the report). The paper needs at
least 2 tables and 3 figures in the Results section; the rest can go to the poster or be dropped.
