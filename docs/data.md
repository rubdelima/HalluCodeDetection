# Data packages

Everything under `data/raw/` is a plain `tar.gz` of JSONL/JSON/CSV. There is no
catalogue service, no manifest format and no certification command: open the
files. Every package extracts into `data/processed/`, which is git-ignored.

```bash
mkdir -p data/processed
for package in data/raw/*.tar.gz; do tar -xzf "$package" -C data/processed; done
```

Historical field names are preserved inside the packages. Translation to the
new domain types happens in one place, `src/hallucode/storage/legacy.py`; new
runs write the compact schema (`status`, `predicted_labels`, `candidate_id`,
`condition`, ...). Sizes below are the shipped compressed files.

| Package | Size | Files after extraction |
|---|---:|---|
| `01_generation.tar.gz` | 1.6 MB | `original/candidates.jsonl`, `original/tasks.jsonl`, `original/task_splits.json`, `original/sample_indices.csv` |
| `02_rationales.tar.gz` | 2.2 MB | `original/rationales.jsonl` |
| `03_training.tar.gz` | 19 KB | `training/trials.jsonl`, `training/studies/optuna_trials.db` |
| `04_detection.tar.gz` | 9.9 MB | `detection/judgments.jsonl` |
| `05_static.tar.gz` | 353 KB | `static/diagnostics.jsonl` |
| `06_feedback.tar.gz` | 4.7 MB | `feedback/local.jsonl`, `feedback/hosted.jsonl` |
| `07_revision.tar.gz` | 7.5 MB | `revision/single.jsonl`, `revision/dual.jsonl`, `revision/initial_outcomes.csv` |

## 01_generation

- `original/candidates.jsonl` — 6,193 generated candidates: 11 local generators
  × 563 tasks (HumanEval+ 164, MBPP+ 399). Fields: `benchmark`,
  `benchmark_id`, `task_id`, `model`, `code`, `tc_ok`, `tc_fail`,
  `base_passed`, `plus_passed`, `exception_type`, `failure_stage`,
  `levels[{level_name, evidences}]`. The labels are execution-derived; the
  file is named `.tar.gz` but the payload is JSONL.
- `original/tasks.jsonl` — 563 public task specifications: `task_id`,
  `benchmark`, `prompt`, `entry_point`, `signature`, `completion_mode`
  (`body` for HumanEval+, `full` for MBPP+). The prompts come from the
  installed `evalplus` benchmark snapshot (see `project.benchmark_version` in
  `configs/base.yaml`); they contain no tests and no canonical solution.
- `original/task_splits.json` — `task_id -> train|validation|test`, grouped by
  task: 366 / 84 / 113 tasks. All generations of a task stay in one split.
- `original/sample_indices.csv` — 3,729 rows, the historical mapping
  `sample_index -> task_id, candidate_sha, generator, expected_levels,
  judge_model` for the rationale-expanded test view (3 rows per candidate).
  `sample_index` is a position in that repeated view, never a task index. The
  order is the *sampled* one (`split.select_records` → `apply_sampling`), not the
  raw rationale-file order; consuming this CSV directly is the supported way to
  resolve a stored `sample_index`, and rebuilding the view without the sampling
  step produces a different permutation.

## 02_rationales

`original/rationales.jsonl` — 18,579 teacher explanations: 6,193 candidates ×
3 teachers (`muse-glimmer:30b`, `qwen3.8:27b`, `ornith-1.5:35b`). Fields:
`benchmark`, `benchmark_id`, `response_model`, `judge_model`,
`explanations[{level, explanation}]`. A rationale is supervision, not ground
truth: labels come from execution.

## 03_training

`training/trials.jsonl` — 21 retained trial records (`lora_r`, `lora_alpha`,
`lora_dropout`, `bias`, `learning_rate`, `num_epochs`, `optimizer`,
`classification_loss_strategy`, `classification_loss_weight`, `use_qlora`,
`model_name`, `model_path`, `run_path`, `saved_model`, `train_acc`,
`val_acc`, `val_macro_f1`, `val_macro_recall`, `test_acc`, `training_time`).
`training/studies/optuna_trials.db` is the SQLite study that was available.
This is not a complete history of every trial ever run: the original SSD is not
part of the delivery, and no trial state was invented to fill gaps.

## 04_detection

`detection/judgments.jsonl` — 74,580 stored judgements = 20 detectors × 3,729
rationale-expanded test rows. Fields: `model_id`, `kind`, `sample_index`,
`expected_levels`, `predicted_levels`, `correct`, `judge_response{analysis,
raw_response, thoughts}`. There is no free-text prompt stored per row; join it
to `original/sample_indices.csv` for the candidate identity.

## 05_static

`static/diagnostics.jsonl` — 37,158 rows = 6 tools × 6,193 candidates. Fields:
`sample_id`, `task_id`, `tool`, `tool_label`, `status`, `is_test`,
`expected_runtime`, `expected_syntax`, `predicted_runtime`,
`predicted_syntax`, `diagnostics`, `elapsed_seconds`, `tool_version`.
`predicted_*` are tool mappings retained from the frozen run; the analyzer uses
them instead of re-running the tools. `is_test` marks held-out test tasks.

## 06_feedback

`feedback/local.jsonl` (22,374 rows, 11 local detectors) and
`feedback/hosted.jsonl` (2,486 rows, 2 hosted detectors) — one judgement per
unique original candidate with compile/Pyright feedback supplied. Fields:
`sample_id`, `benchmark`, `benchmark_id`, `task_id`, `model_id`,
`response_model`, `kind`, `expected_levels`, `predicted_levels`, `correct`,
`error`, `tool_feedback`, `judge_response`. `model_id` is the detector,
`response_model` the generator whose code was judged.

## 07_revision

`revision/single.jsonl` and `revision/dual.jsonl` — 6,193 task/model records per
protocol: `task_id`, `benchmark`, `benchmark_id`, `model`, `rounds[{round_number,
code, tool_feedback, decision, assessment, review_raw_response,
review_thoughts}]`, `final_code`, `levels`, `base_passed`, `plus_passed`,
`tc_ok`, `tc_fail`, `exception_type`, `failure_stage`, `error`.

`revision/initial_outcomes.csv` — 13,003 retrospective paired outcomes
(`protocol`, `model`, `task_id`, `initial_labels`, `final_labels`,
`transition`, `initial_tc_ok`, `initial_tc_fail`, `initial_exception`,
`final_exception`, `final_stage`). It exists because the revision rows contain
only the final candidate outcome; the initial outcome was evaluated in the
original study and is needed to compute the initial/final contrast without
re-running EvalPlus.

## Identifiers

- Candidate (historical): `benchmark:benchmark_id:model`, for example
  `humaneval:0:gemma3:4b`. Extra responses from a new run append `#<index>`.
- Task: `HumanEval/<n>` or `Mbpp/<n>`.
- Detector, generator, teacher: the configured stable ID (see `configs/models.yaml`).
- New persisted rows always carry `candidate_id`, `response_index`,
  `condition` and `status`, so they do not depend on file order.
