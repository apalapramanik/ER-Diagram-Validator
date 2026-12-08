# Requirements check: assignment (CSCE 411/811 final project) and grading rubric
Last checked 2026-12-02. "Done" means the evidence file exists in this repository; items marked "team" cannot be done by code.

## Assignment
| Requirement | Status | Evidence |
|---|---|---|
| Team of 1 to 4 (no mixing 411 and 811) | Done | Apala Pramanik, Avhishek Biswas (both 811) |
| Defense line: automatic validation of a logical diagram | Done | per-relationship PK/FK validation of ER diagrams, `docs/PROJECT_SPEC.md` |
| An automated method usable on generic inputs, nothing hard-coded to one dataset | Done | any ER JSON; importers for SQL, SQLite, PlantUML, Mermaid (`code/erval/importers/`) |
| Sufficient data | Done | 375 real databases, 169 clean schemas, 1,000 labeled diagrams, 569 test (`docs/DATASET.md`) |
| 811: compare three methods, at least one a different model | Done | rules, graph neural network, LLM prompting (`docs/METHODS.md`, paper Table 1) |
| Discuss the differences and suggest the best method | Done | paper Sections 4 and 5: rules first, LLM for the wrong-table case |
| Output as YES/NO or score; accuracy of detection and correction | Done | per relationship valid / error type / fix, diagram YES/NO; "fix correct" metric |
| Not nonsense or random results | Done | all numbers read from `results/` by scripts; limits stated (synthetic errors) |
| Optional: collaborate with an Offense team | Not done | optional; listed as future work |

## Deliverables on Canvas
| Item | Status | Evidence |
|---|---|---|
| Paper as a separate PDF | Done | `paper/final-paper.pdf` (+ `.docx`): 7 pages of text plus references, GitHub link under the authors |
| Poster/slides (6 or more pages: title and members, motivation, method, data, results, highlights) | Done | `presentation/ER_Validator_Slides.pptx`, 12 slides; export to PDF from PowerPoint if wanted |
| Zip with slides, code, README, small toy data | Done | `python code/make_submission_zip.py` -> `submission/<First-Last>/Code-CSE811-<First-Last>.zip` (5.1 MB, self-contained, checked; named as the course asks; the script also builds the `Report-CSE811-<First-Last>.pdf` copies and `submission/Booth_Materials/`) |
| README: how to run on toy data, expected input and output, example commands, parameters | Done | `README.txt` at the top of the zip (toy-data run with expected output, input and output) and `README.md` (all parameters) |
| No external links in the zip except for big data | Done | only the Spider/Chinook/Northwind/Sakila download pointers and the repository link |

## Paper format (assignment pages 6 to 8)
| Requirement | Status | Note |
|---|---|---|
| Single column, single spacing, Times New Roman 10 pt | Done | template `paper/final-paper-template.docx`; tables 9 pt and the prompt listing 7 pt Courier are smaller |
| Title, authors | Done | |
| Abstract 200 to 250 words, under 0.5 page | Done | 238 words |
| 1. Introduction 0.5 to 1 page | Done | |
| 2. Method 0.5 to 1 page | Over | about 1.4 pages (two figures and the prompt listing); acceptable, shorten if a page is needed elsewhere |
| 3. Data 0.5 to 1 page | Done | about 0.4 page |
| 4. Results 2.5 to 3 pages, at least 2 tables and 3 figures | Done | 3 tables, 5 figures (Figs. 3 to 7) |
| 5. Discussion/conclusion 0.5 to 1 page, pros and cons | Done | pros and cons per method, limitations |
| References (not counted) | Done | 8 references, start on a new page |
| 5 to 7 pages in total | Done | pages 1 to 7 are text, page 8 is the references |

## Code package (50 points: style, information completeness, obvious errors)
| Item | Status | Evidence |
|---|---|---|
| Source code, readable, documented | Done | docstring at the top of every script, `code/README.md` |
| Linting | Done | `pyflakes code tests` reports nothing |
| Tests | Done | `tests/test_erval.py`, 13 tests, `PYTHONPATH=code python -m unittest discover -s tests` |
| Reproducibility | Done | fixed seeds, single thread, `requirements.txt` with pinned versions, every table and figure built by a script |
| Toy data | Done | `data/toy/` (4 formats) and the toy benchmark in the zip |

## Rubric (slides: 25 points from peer review; paper 50; code 50; complexity multiplier 91 to 100%)
| Rubric item | How it is covered |
|---|---|
| A. Title, motivation, introduction | slides 1 and 2; paper Section 1 |
| B. Methods; input and output clear and useful | slides 3 to 5; paper Section 2 (input/output, prompt listing, GNN figure) |
| C. Data and results; a working tool with solid results | slides 6 to 10; paper Sections 3 and 4; the tool runs from the README |
| D. Highlights | slide 11 (rules + LLM, "another table fits better" evidence, names-hidden test, leak found, repeatability) |
| E. Overall quality incl. answers to questions | speaker notes with likely questions on every slide; limits stated on slide 12 |
| Complexity multiplier (real-world fit, sufficient methods and data, not easy to replicate, unique contribution) | three methods plus hybrids, 1,000 labeled diagrams, complexity analysis, ablations |
| AI misuse: irrelevant content, non-human-readable symbols (minus 6 each) | text proof-read; only readable symbols (%, ±, ², ·, →) are used |

## Team tasks that code cannot do
- Evaluate at least 4 other groups at the booth (25 points) and attract at least 6 visitors to grade your booth.
- Print or display the slides at the booth presentation (week of 12/07); upload the paper PDF and the zip to Canvas in finals week.
- Confirm the affiliation and e-mail addresses in the paper; check the glossary "taught in class?" flags in `docs/PROJECT_SPEC.md` against your class notes.
