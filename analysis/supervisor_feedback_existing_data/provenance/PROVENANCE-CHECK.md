# Provenance check: supervisor feedback, existing data only

- **Date:** 2026-11-25 (America/Recife)
- **Repository:** `/home/rublima/Voxar/HalluCodeDetection`
- **Git HEAD:** `13c96ee3e9264440f08927dc89afa7a20e618717` (2026-11-24 11:09:20 -03)
- **Scope:** read-only provenance check. No model inference, project tool, test suite, or `/mnt/ssd` access. Only stdlib Python/`sqlite3` reads. Writes are confined to `analysis/supervisor_feedback_existing_data/provenance/`.
- **Companion CSV:** `provenance-facts.csv` (same directory).

## Verdict summary

| # | Check | Expected | Observed | Verdict |
|---|---|---|---|---|
| 1 | Optuna studies / trials | 2 / 29 | 2 / 29 | **CONFIRMED** |
| 2 | Trial states | complete / pruned / failed / running | 21 / 5 / 1 / 2 | **CONFIRMED** |
| 3 | `data/results/evalplus/trained_models.jsonl` | 21 rows | 21 rows | **CONFIRMED** |
| 4 | Four manuscript checkpoints in the *main* evalplus JSONL/DB | not stated | 2 present, 2 absent | **PARTIAL** |
| 5 | Four manuscript checkpoints in *any* local JSONL/DB | not stated | 4 present, in separate experiment dirs | **CONFIRMED (location caveat)** |
| 6 | Qwen 3.8 bibliography | evaluated `Qwen 3.8 27B` | entry names `Qwen3.8-Max`; no 27B identifier | **MISMATCH / UNSUPPORTED** |
| 7 | MiMo bibliography | alleged `V2.5` / `-RL` | `V2.6-Flash`, URL is `MiMo-V2.6-Flash-RL` | **PARTIAL: `-RL` yes, `V2.5` no** |
| 8 | Kowalczuk year / venue | not stated | 2027 / *Empirical Software Engineering* | **RECORDED; offline-unverified** |
| 9 | Corpus | 6,193 rows / 563 tasks / 11 models | exact | **CONFIRMED** |
| 10 | Judge file | 18,579 rows | 18,579 rows | **CONFIRMED** |
| 11 | Split dump test side | 3,729 entries / 113 tasks / 1,243 candidates | exact | **CONFIRMED (with 1,116-hash nuance)** |

No expected count in items 1, 3, 4, or 9-11 disagrees with the files. The substantive disagreements are in items 4-7 and are detailed below.

---

## 1. Optuna training search

**Database:** `data/results/evalplus/optuna_trials.db` (SQLite; 163,840 bytes; sha256 `581c759343378303ad5205f493436147e6139dc6fbe68dccc182eb2d76437c16`; mtime 2026-09-08).

Query used:

```sql
SELECT s.study_id, s.study_name, t.state, COUNT(*) AS n
FROM trials t JOIN studies s USING (study_id)
GROUP BY s.study_id, t.state
ORDER BY s.study_id, t.state;
```

Result:

| study_id | study_name | direction | COMPLETE | FAIL | PRUNED | RUNNING | total |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `hallucination_detection` | MAXIMIZE | 15 | 1 | 4 | 1 | **21** |
| 2 | `hallucination_detection_macro_f1_weighted` | MAXIMIZE | 6 | 0 | 1 | 1 | **8** |
| | **total** | | **21** | **1** | **5** | **2** | **29** |

- Studies table has exactly two rows: `(1, 'hallucination_detection')` and `(2, 'hallucination_detection_macro_f1_weighted')`.
- `study_directions` has two rows, both `direction='MAXIMIZE'`, `objective=0`, for `study_id` 1 and 2.
- Trial IDs by state: COMPLETE 21; FAIL `study 1, number 1, trial_id 2`; PRUNED `(1,2,3) (1,3,4) (1,12,13) (1,19,20) (2,5,27)`; RUNNING `(1,20,21)` and `(2,7,29)`.
- **Caveat:** the snapshot is not terminal. Two trials are still `RUNNING` (study 1 trial number 20 and study 2 trial number 7). The count 29 is the stored snapshot, not a declared final budget.

**Verdict:** 2 studies and 29 trials confirmed; state distribution 21 COMPLETE / 5 PRUNED / 1 FAIL / 2 RUNNING.

---

## 2. Retained checkpoints

### 2.1 Where the stable IDs come from

The four stable IDs are defined in `config_phase3_balanced.yaml` lines 66-81, with these `local_path` values:

| Stable ID | `local_path` suffix | Config lines |
|---|---|---|
| `trained/gemma-4-e4b-best` | `/mnt/ssd/HalluCode/models/8a59793f` | 66-69 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | `/mnt/ssd/HalluCode/models/macro_f1_weighted/1c41671b` | 70-73 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | `/mnt/ssd/HalluCode/models/phase3_balanced_no_syntax/8e34f894` | 74-77 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | `/mnt/ssd/HalluCode/models/phase3_accuracy_retrain/c0c9e44c` | 78-81 |

AGENTS.md lines 156-161 repeat the same stable-ID to path mapping and add validation results (`Acc 66.65`; `MF1 52.39`; `Acc 67.21; MF1 43.81`; `Acc 69.70; MF1 37.65`).

The manuscript's specialized-detector table (`sqj/sections/03_experimental_setup.tex` lines 50-53, checked against sha256 `a666d2cc...`) uses only descriptive labels ("accuracy", "weighted Macro-F1", "balanced accuracy", "balanced Macro-F1"). **It does not print stable IDs, run hashes, or validation metrics.** Any stable-ID mapping to the manuscript therefore comes from the config/AGENTS documents, not from the manuscript itself.

### 2.2 Main evalplus artifacts (strict reading)

`data/results/evalplus/trained_models.jsonl` has 21 rows. It has no `stable_id` field. Rows are keyed by `model_name.id` (all four checkpoint rows use `google/gemma-4-E4B-it`) plus `run_path`/`model_path`. The mapping to stable IDs must be made by run hash.

`data/results/evalplus/optuna_trials.db` has matching trial `run_path` user attributes. The 21 JSONL rows map one-to-one to the 21 `COMPLETE` trials; the 8 trials without a JSONL row are exactly the 5 PRUNED, 1 FAIL, and 2 RUNNING trials.

| Stable ID | Run suffix | JSONL row | Main-DB trial | Validation metric(s) in main artifacts |
|---|---|---|---:|---|
| `trained/gemma-4-e4b-best` | `8a59793f` | line 11 | study 1, `trial_id=15`, number 14 | `val_acc=0.6664788732394367` (66.65); `val_macro_f1=null`; DB objective `0.6664788732394367` |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | `macro_f1_weighted/1c41671b` | line 21 | study 2, `trial_id=28`, number 6 | `val_acc=0.6315492957746479`; `val_macro_f1=0.5238706001644249` (52.39); `val_macro_recall=0.5493614056788302`; DB objective `0.5238706001644249` |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | `phase3_balanced_no_syntax/8e34f894` | **absent** | **absent** | **no row** |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | `phase3_accuracy_retrain/c0c9e44c` | **absent** | **absent** | **no row** |

Evidence fragments:

- JSONL line 11: `"run_path":"/mnt/ssd/HalluCode/checkpoints/8a59793f"`, `"model_path":"/mnt/ssd/HalluCode/models/8a59793f"`, `"saved_model":true`, `"val_acc":0.6664788732394367`, `"val_macro_f1":null`.
- JSONL line 21: `"run_path":"/mnt/ssd/HalluCode/checkpoints/macro_f1_weighted/1c41671b"`, `"model_path":"/mnt/ssd/HalluCode/models/macro_f1_weighted/1c41671b"`, `"saved_model":true`, `"val_acc":0.6315492957746479`, `"val_macro_f1":0.5238706001644249`.
- Main DB `trial_user_attributes` rows for `trial_id=15` contain `run_path="/mnt/ssd/HalluCode/checkpoints/8a59793f"`; for `trial_id=28`, `run_path="/mnt/ssd/HalluCode/checkpoints/macro_f1_weighted/1c41671b"`. Exact hash strings `8e34f894` and `c0c9e44c` do **not** occur anywhere in the main DB.

**Strict verdict:** only 2 of the 4 manuscript checkpoints have a trial/run row and validation metric in the main `data/results/evalplus` artifacts. Under this strict reading, the two balanced checkpoints are documented-only.

### 2.3 Separate local experiment artifacts (repository-wide reading)

The two balanced checkpoints are **not** undocumented if separate local result directories are counted. Their JSONL/DB copies exist in the repository (not on `/mnt/ssd`):

| Stable ID | Local JSONL | Local DB | Trial | Validation metric(s) |
|---|---|---|---:|---|
| `trained/gemma-4-e4b-balanced-macro-f1-best` | `results/phase3_balanced_no_syntax/trained_models.jsonl` line 15 | `results/phase3_balanced_no_syntax/optuna_trials.db` | study `hallucination_detection_macro_f1_balanced_no_syntax`, `trial_id=17`, number 16 | `val_acc=0.672077922077922` (67.21); `val_macro_f1=0.4380754220153289` (43.81); `val_macro_recall=0.42728319733392145`; DB objective `0.4380754220153289` |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | `results/phase3_accuracy_retrain/trained_models.jsonl` line 1 | `results/phase3_accuracy_retrain/optuna_trials.db` | study `hallucination_detection_accuracy_retrain_713`, `trial_id=1`, number 0 | `val_acc=0.696969696969697` (69.70); `val_macro_f1=0.37653215039407384` (37.65); `val_macro_recall=0.3810862155019984`; DB objective `0.696969696969697` |

Both rows have `"saved_model":true` and `model_path` ending in the stable-ID run suffix (`8e34f894`, `c0c9e44c`). The side DBs contain 24 trials (19 COMPLETE, 4 PRUNED, 1 RUNNING) and 1 trial (1 COMPLETE), respectively, both `MAXIMIZE`.

**Repository-wide verdict:** all four checkpoints have a local trial/run ID and a validation metric in some local JSONL/DB. **None is documented-only if the whole repository is searched.** The claim "documented only" is true only for the main evalplus artifacts.

### 2.4 Disagreement to report

A statement that the two balanced checkpoints have "no local metric row" is **not supported repository-wide**. It is supported only if the source scope is restricted to `data/results/evalplus/trained_models.jsonl` and `data/results/evalplus/optuna_trials.db`. The separate `results/phase3_*` artifacts are the records that make the balanced runs verifiable locally. Report the scope explicitly.

---

## 3. Reference metadata in `sqj/refs.bib`

File sha256 `95a73e2a745870881038ab9f0b1a223b478f0318dc0067624f6b5b3b913c6b55` (mtime 2026-11-25 07:25). This file is byte-identical to `analysis/supervisor_feedback_existing_data/baseline/refs.bib`.

### 3.1 Qwen 3.8

Stored entry (lines 281-288):

```bibtex
@misc{qwenteam2026qwen38,
  title        = {{Qwen3.8-Max}: A New Bar for Coding and Cowork},
  author       = {{Qwen Team}},
  year         = {2026},
  month        = aug,
  howpublished = {Official model release},
  url          = {\url{https://qwen.ai/blog?id=qwen3.8}}
}
```

Exact stored strings:

- key: `qwenteam2026qwen38`
- title: `Qwen3.8-Max: A New Bar for Coding and Cowork`
- URL: `https://qwen.ai/blog?id=qwen3.8`

Evaluated model named in the manuscript: `Qwen 3.8 27B` (`sqj/sections/03_experimental_setup.tex` line 40, sha256 `a666d2cc...`).

**Finding:** the entry names `Qwen3.8-Max`, not the evaluated `Qwen 3.8 27B`. The `-Max` suffix names a release variant distinct from the 27B checkpoint; the stored entry contains no 27B parameter count, no 27B model-card URL, and no checkpoint identifier. The stronger claim "Max is larger than 27B" is consistent with Qwen's Max-tier naming but is not documented in the bibliography. **Status: mismatch/unsupported for the evaluated 27B checkpoint.**

### 3.2 MiMo

Stored entry (lines 298-304):

```bibtex
@misc{xiaomimimo2026mimov26flash,
  title        = {{MiMo-V2.6-Flash}},
  author       = {{Xiaomi MiMo Team}},
  year         = {2026},
  howpublished = {Official model card},
  url          = {\url{https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL}}
}
```

Exact stored strings:

- key: `xiaomimimo2026mimov26flash`
- title: `MiMo-V2.6-Flash`
- version named by the key/title: **V2.6** (title `V2.6`, key `mimov26flash`)
- URL: `https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL`

Evaluated model named in the manuscript: `MiMo V2.6 Flash` (`sqj/sections/03_experimental_setup.tex` line 58, sha256 `a666d2cc...`).

**Finding:** the entry does **not** point to V2.5, and it does **not** point to a plain `MiMo-V2.6-Flash` card. It points to `MiMo-V2.6-Flash-RL`, i.e. the `-RL` variant. So the alleged "V2.5/-RL" is half right: `-RL` is present, `V2.5` is not. The manuscript's evaluated name omits the `-RL` suffix, so whether the evaluated checkpoint is the RL variant is not established by the stored record. **Status: version mismatch, `-RL` confirmed, evaluated-vs-RL identity unsupported.**

**Cross-file drift:** `article/refs.bib` (a different bibliography, lines 309-315) still contains the older `@misc{xiaomimimo2026mimov25}` with title `MiMo-V2.5` and URL `https://huggingface.co/collections/XiaomiMiMo/mimo-v25`. Thus a "V2.5" claim is true of `article/refs.bib` but not of `sqj/refs.bib`. The supervisor-feedback document itself says not to reintroduce obsolete MiMo V2.5 results (`sqj/23-supervisor-feedback-evidence-and-final-revision.md` line 16). Do not import the article-bib V2.5 metadata into the SQJ file as a correction.

### 3.3 Kowalczuk

Stored entry (lines 55-64):

```bibtex
@article{kowalczuk2027codetrans,
  author    = {Kowalczuk, Vera and Wei{\ss}l, Oliver and Kacianka, Severin and Stocco, Andrea},
  title     = {{CodeTransBenchmark}: Evaluating {LLM}-Based Code Translation and Repair across Programming Languages},
  journal   = {Empirical Software Engineering},
  volume    = {32},
  pages     = {55},
  year      = {2027},
  doi       = {10.1007/s10664-026-10968-3},
  note      = {Published online 3 November 2026; assigned to the 2027 journal volume}
}
```

Exact stored strings:

- key: `kowalczuk2027codetrans`
- year: `2027`
- venue/journal: `Empirical Software Engineering`
- volume: `32`; pages: `55`; DOI: `10.1007/s10664-026-10968-3`
- note: `Published online 3 November 2026; assigned to the 2027 journal volume`

**Finding:** the stored year is 2027 and the venue is *Empirical Software Engineering*. The note explains the forward volume assignment: online 2026, volume year 2027. This is internally consistent and duplicated in `sqj/guia/03-related-work-references.bib` lines 66-76 (which also adds the Springer article URL). No local source contradicts it. **Status: recorded as 2027 / EMSE; external bibliographic truth not verified offline.**

### 3.4 Unsupported metadata (do not invent corrections)

- **Qwen 3.8:** no 27B-specific identifier, title, URL, or size in `sqj/refs.bib`; the entry names `Qwen3.8-Max`. Do not relabel the entry as 27B without a source.
- **MiMo:** the title is V2.6, not V2.5; the URL is the `-RL` card. The evaluated manuscript label `MiMo V2.6 Flash` cannot be confirmed as the `-RL` checkpoint from this entry. Do not add a V2.5 claim to `sqj/refs.bib`.
- **Kowalczuk:** volume 32, article 55, DOI, and the 2027 assignment are stored but not independently checked against Crossref/Springer in this read-only pass. Do not "correct" the year without an external record.

---

## 4. Cohort counts

### 4.1 `data/results/evalplus/dataset_base.json`

The file is JSONL despite the `.json` extension. Counts were computed with stdlib `json` line-by-line (no pandas, no model).

| Fact | Observed | Method |
|---|---:|---|
| Rows | **6,193** | non-empty JSONL lines |
| Unique `task_id` | **563** | set of `task_id` |
| Unique `model` | **11** | set of `model` |
| Rows per model | **563 each** | counter over `model` |

Models: `devstral-small-2:24b`, `gemma3:4b`, `gemma4:31b`, `glm-4.7-flash:latest`, `gpt-oss:20b`, `muse-glimmer:30b`, `ornith-1.5:35b`, `qwen2.5-coder:32b`, `qwen2.5-coder:7b`, `qwen3-coder:30b`, `qwen3.8:27b`.

**Verdict: exact match to 6,193 / 563 / 11.**

### 4.2 `data/results/evalplus/judge/dataset_judge.jsonl`

| Fact | Observed |
|---|---:|
| Rows | **18,579** |
| Judge models | 3 (`muse-glimmer:30b`, `qwen3.8:27b`, `ornith-1.5:35b`) |
| Rows per judge model | 6,193 each |
| Unique `(benchmark, benchmark_id, response_model)` | 6,193 |
| Unique `(benchmark, benchmark_id)` | 563 |

The judge rows do not carry `task_id`; they carry `benchmark`, `benchmark_id`, `response_model`, `judge_model`, and `explanations`. `benchmark_id` alone is not globally unique because HumanEval and MBPP both number tasks; use `(benchmark, benchmark_id)`.

**Verdict: 18,579 confirmed; composition is 3 judges × 6,193 responses.**

### 4.3 Split dump `sqj/revisao/a4_split_dump.json`

Top-level keys: `train`, `validation`, `test`.

| Partition | Entries | Unique tasks | Unique `(task_id, code_sha)` |
|---|---:|---:|---:|
| train | 12,078 | 366 | 3,641 |
| validation | 2,772 | 84 | 828 |
| test | **3,729** | **113** | 1,116 |
| **total** | **18,579** | 563 | — |

Test-side candidate count:

- **1,243 unique `(task_id, generator)` candidates** = 113 test tasks × 11 generators. This was verified by joining test `task_id` values to `dataset_base.json` rows and counting unique `(task_id, model)` pairs (11 models per test task).
- **3,729 = 3 × 1,243.** The test array is therefore request/label-expanded: three stored entries per candidate, not 3,729 distinct candidates. The dump carries no `judge_model` field, so the threefold expansion cannot be attributed to a specific axis from this file alone; it is consistent with the three judge requests.
- **1,116 unique `code_sha` values** in the test array, not 1,243. Forty-nine test tasks contain at least one code hash shared by two or more generators; 74 shared hashes cover 201 pairs, i.e. 127 pairs beyond one per hash. Thus "1,243 unique code samples" is imprecise: 1,243 is unique `(task, generator)` cells, while 1,116 is the number of distinct code blobs. The task's wording, "unique (task, generator) candidates", is correct.

Partition integrity: train/validation/test task sets are pairwise disjoint; union = 563 tasks. This matches the manuscript's 366/84/113 task counts and the 1,243 = 11 × 113 statement (`sqj/sections/02_methodology.tex` lines 10-14 and `03_experimental_setup.tex` lines 90-93).

**Verdict: 3,729 / 113 / 1,243 confirmed, with the 1,116-hash terminology caveat.**

---

## 5. Disagreements and caveats (summary)

1. **"Documented only" is scope-dependent.** The balanced Macro-F1 and balanced accuracy-retrained checkpoints are absent from `data/results/evalplus/trained_models.jsonl` and from the main Optuna DB, but each has a local JSONL row and trial in `results/phase3_balanced_no_syntax/` or `results/phase3_accuracy_retrain/`. They are not undocumented repo-wide.
2. **MiMo V2.5 is in the wrong file.** `sqj/refs.bib` stores V2.6-Flash with a `-RL` URL. The V2.5 entry survives only in `article/refs.bib`.
3. **Qwen 3.8 is cited as Max.** The SQJ entry names `Qwen3.8-Max`, not the evaluated `Qwen 3.8 27B`; no 27B identifier is stored.
4. **1,243 candidates vs 1,116 code hashes.** The candidate count is correct at `(task, generator)` level; it should not be described as 1,243 distinct code texts.
5. **The manuscript does not expose checkpoint IDs.** Its four specialized-detector labels are descriptive; stable IDs and run hashes live only in config/AGENTS. Provenance from manuscript table to checkpoint artifact is indirect.
6. **The main JSONL is not keyed by stable ID.** All four checkpoint rows use `model_name.id = google/gemma-4-E4B-it`; mapping requires `run_path`/`model_path` suffixes.
7. **The main Optuna snapshot is not terminal.** Two trials are still RUNNING; the 29-trial count includes them.
8. **Manuscript line numbers can drift.** `sqj/sections/03_experimental_setup.tex` was modified at 2026-11-25 19:55 -03 while this check ran. Line references above are pinned to sha256 `a666d2cc6a18e6136a9d3bd26fe6ee00429a5b0bcf0ac4014a3b43ea7b433817`; recheck line numbers if the hash changes.
9. **Kowalczuk metadata is not externally verified.** The 2027/EMSE record is internally consistent; no Crossref/Springer lookup was performed.

---

## 6. Input manifest (hashes)

| File | sha256 | Size / mtime |
|---|---|---:|
| `data/results/evalplus/optuna_trials.db` | `581c759343378303ad5205f493436147e6139dc6fbe68dccc182eb2d76437c16` | 163,840 B; 2026-09-08 12:04 |
| `data/results/evalplus/trained_models.jsonl` | `3ea0f247da0114285248117fee99ea1e631b7c0142112538eac21f5666d6e31e` | 14,881 B; 2026-09-08 12:04 |
| `data/results/evalplus/dataset_base.json` | `0a85fdc4a0bc27304ba8dcb7b496abaa2fe1fa22e4bd1367bf50e90c0587b07e` | 10.4 MB |
| `data/results/evalplus/judge/dataset_judge.jsonl` | `487afa8da66827e03dea175c08b861935e6e02ecc6b37290b6e4e00dea454033` | 10.3 MB |
| `sqj/revisao/a4_split_dump.json` | `3ee04312267589ca327889d9bad34fb9e3b7e9b73b8be015aa75ab5b581e327c` | 3,152,911 B; 2026-11-24 11:45 |
| `sqj/refs.bib` | `95a73e2a745870881038ab9f0b1a223b478f0318dc0067624f6b5b3b913c6b55` | 16.0 KB; 2026-11-25 07:25 |
| `sqj/sections/03_experimental_setup.tex` | `a666d2cc6a18e6136a9d3bd26fe6ee00429a5b0bcf0ac4014a3b43ea7b433817` | 2026-11-25 19:55 |
| `config_phase3_balanced.yaml` | `3782b252163bc6e354f5d05d60acb0fe78221e069e6cce1de49bc0beffec0a91` | 3.4 KB |
| `results/phase3_balanced_no_syntax/optuna_trials.db` | `eb2d86b9ae684e3f84419f82ccc55962e1e05d805ac8b81565a5fe1cad0ff46c` | 163,840 B; 2026-09-20 12:36 |
| `results/phase3_balanced_no_syntax/trained_models.jsonl` | `949e50f1faee7b2275a8102b52ef1ac5c327ee35b08b253ec4f4a86087dc2da4` | 15,667 B; 2026-09-20 12:36 |
| `results/phase3_accuracy_retrain/optuna_trials.db` | `11ba6d392797f97b9b2901abc78d631183e1fec2fb56aef01e0089b7d919e4c0` | 114,688 B; 2026-09-20 12:36 |
| `results/phase3_accuracy_retrain/trained_models.jsonl` | `e2176c50b901f04441b6cdf5abe463d0dca3b61c5263620e3b536d3af3e8fee8` | 813 B; 2026-09-20 12:36 |

All reads used `sqlite3` opened with `mode=ro` or stdlib `json`/`hashlib`; no file outside `analysis/supervisor_feedback_existing_data/provenance/` was written.
