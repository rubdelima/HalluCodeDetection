# HalluCodeDetection: Continuation Guide

This file is the working context for a new agent or a new machine. Read it
before modifying training, evaluation, dataset splits, or files on the SSD.

## Project overview

HalluCodeDetection evaluates whether code generated for EvalPlus tasks is
correct or contains one or more of four labels:

- `correct`
- `functional`
- `runtime`
- `syntax`

The CLI has seven practical phases:

1. **Dataset building:** generate code for HumanEval/MBPP tasks and run
   EvalPlus.
2. **Dataset judging:** use judge models to provide explanations for the
   labels.
3. **Fine-tuning:** supervised QLoRA/LoRA training with resumable Optuna.
4. **Evaluation:** ask each judge model to classify held-out generated code.
5. **Static analysis:** compare Python compilation and static checkers against
   execution-derived Syntax and Runtime labels.
6. **Tool-assisted iterative generation:** generate new code, inspect it with
   compilation and Pyright, and let the model submit or revise it for up to
   five cycles before one final EvalPlus evaluation.
7. **Tool-assisted error detection:** classify held-out original Phase-1 code
   with compilation and Pyright feedback; do not use Phase-6 generations.

These CLI phase numbers are not identical to manuscript RQ numbers. In the
article, RQ1 is code generation; RQ2 is error/self-error detection; RQ3 is
fine-tuning; RQ4 is static tools; RQ5 is static-feedback detection; RQ6 is
iterative generation; and RQ7 synthesizes SLM-versus-larger-model comparisons
across settings. Do not treat article RQ7 as synonymous with CLI `--phase7`.

The CLI entry point is [main.py](main.py). Run commands with `uv run`.

```bash
uv run main.py --config <config-file> --build_dataset
uv run main.py --config <config-file> --dataset_judge
uv run main.py --config <config-file> --train_model
uv run main.py --config <config-file> --evaluate
uv run main.py --config <config-file> --phase5
uv run main.py --config <config-file> --phase6
uv run main.py --config <config-file> --phase7
```

## Important behavior

- The phase-4 judge receives **the original programming-task description and
  the generated code**. It must return JSON labels and an explanation.
- The evaluated model does **not** receive the ground-truth labels, EvalPlus
  test output, phase-1 labels, or phase-2 explanations.
- Ground truth is used only afterward to calculate multilabel metrics.
- Evaluation errors, including CUDA OOM for a sample, are recorded and skipped
  instead of aborting the entire evaluation. Use `--retry` to retry saved
  error rows.

## Layout and key modules

| Area | Primary files |
|---|---|
| Configuration loading | `src/constants/__init__.py`, `src/constants/*.py` |
| Dataset build and judge | `src/dataset/build.py`, `src/dataset/augmentation.py` |
| Dataset split/sampling | `src/dataset/judge_dataset.py` |
| Model handlers/prompts | `src/models/` |
| QLoRA training | `src/training/runner.py`, `hyperparams.py`, `search.py`, `storage.py` |
| Phase-4 evaluation | `src/evaluations/run.py`, `metrics.py`, `ui.py` |
| Static tools / Phase 5 | `src/static_analysis/run.py`, `tools.py`, `feedback.py` |
| Iterative generation / Phase 6 | `src/phase6/run.py`, `src/schemas/phase6.py` |
| Tool-assisted detection / Phase 7 | `src/phase7/run.py`, `src/schemas/phase7.py` |
| Hosted backend | `src/models/opencode_go_handler.py` |
| Article and reproducibility checks | `article/`, `scripts/check_article_references.py`, `scripts/run_statistical_analysis.py` |
| Results notebook | `notebooks/phase_results.ipynb` |

`pyproject.toml` defines the Python dependencies. The normal local runtime is
the repository `.venv`, managed through `uv`.

## Dataset integrity and balancing

`load_hallucination_dataset()` builds records from:

- `data/results/evalplus/dataset_base.json`
- `data/results/evalplus/judge/dataset_judge.jsonl`

The split is deterministic and grouped by `task_id`. A whole task is assigned
to exactly one of train, validation, or test. The greedy split objective also
matches class frequencies as closely as possible. Do not replace it with a
row-level random split: it would leak different generated answers for the
same programming task across splits.

The balanced phase-3 option is intentionally applied **after** that split and
only to `train`:

- records containing `syntax` are excluded;
- records are bucketed by primary label `runtime`, `functional`, `correct`;
- data are downsampled without duplication to the requested ratio;
- validation and test remain unmodified and task-disjoint.

The current supported ratios are written in configuration as
`[runtime, functional, correct]`, for example `[1, 3, 3]`.

## Configuration files

### `config.yaml`

Base configuration: all Ollama/Hugging Face model definitions, dataset source
paths, and the prior standard/weighted experiments. Treat it as the shared
base; do not point it at an experiment-specific result directory unless that
is deliberate.

### `config_phase3_balanced.yaml` (current phase-4 configuration)

This is the main configuration to use for the current balanced experiment and
final phase 4. It uses `extends: config.yaml`; recursive YAML merge support is
implemented in `src/constants/__init__.py`.

Current training setup:

- base model: `google/gemma-4-E4B-it` (local HF path on the SSD);
- QLoRA; `label_weighted` loss with weight `3.0`;
- Optuna target: `macro_f1`;
- training-only syntax exclusion;
- ratios: `1:1:1` and `1:3:3`;
- `max_saved_models: 1` for the balanced Macro-F1 study;
- Optuna/results: `/mnt/ssd/HalluCode/results/phase3_balanced_no_syntax`;
- retained models: `/mnt/ssd/HalluCode/models/phase3_balanced_no_syntax`.

The evaluation list includes baselines and all selected fine-tuned models.
It is the correct configuration to finish phase 4:

```bash
uv run main.py --config config_phase3_balanced.yaml --evaluate
```

### `config_phase3_accuracy_retrain.yaml`

A one-off, isolated retraining configuration for the highest observed
validation-Accuracy candidate. It exists because Optuna will otherwise not
repeat an already completed finite-grid trial.

- one candidate, one trial;
- target: `accuracy`;
- ratio `1:3:3`;
- `r=16`, `alpha=32`, `dropout=0.1`, `lr=1e-4`, 4 epochs, `bias=all`;
- isolated artifacts under `/mnt/ssd/HalluCode/results/phase3_accuracy_retrain`
  and `/mnt/ssd/HalluCode/models/phase3_accuracy_retrain`.

## Fine-tuned model inventory

Do not delete these without explicit user approval. The external SSD is the
authoritative location for model artifacts.

| Stable ID | Purpose | Local path | Validation result |
|---|---|---|---|
| `trained/gemma-4-e4b-best` | Best original accuracy search | `/mnt/ssd/HalluCode/models/8a59793f` | Acc 66.65 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | Best prior weighted Macro-F1 search | `/mnt/ssd/HalluCode/models/macro_f1_weighted/1c41671b` | MF1 52.39 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | Best balanced Macro-F1 search | `/mnt/ssd/HalluCode/models/phase3_balanced_no_syntax/8e34f894` | Acc 67.21; MF1 43.81 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | Repeated highest-Accuracy balanced candidate | `/mnt/ssd/HalluCode/models/phase3_accuracy_retrain/c0c9e44c` | Acc 69.70; MF1 37.65 |

The original balanced run observed an Accuracy of 71.32 for the same
hyperparameters as the last row, but it was not retained because its Macro F1
was lower. The isolated repeat was retained for phase-4 comparison.

The current `models` and `evaluation.models` sections in
`config_phase3_balanced.yaml` already define and select the two balanced
models. Do not use raw absolute model paths as public model IDs; add a stable
ID with `local_path` instead.

## Training implementation

- `src/training/search.py` uses persistent Optuna TPE backed by SQLite.
  Failures are saved as `FAIL` trials and interrupted `RUNNING` trials are
  marked failed on resumption.
- Search candidates include LoRA fields, loss strategy/weight, and class
  balance ratio. A change to any of these needs a distinct study/result
  directory if prior trials must not be reused.
- `src/training/hyperparams.py` provides `ClassificationWeightedSFTTrainer`.
  It is ordinary causal SFT cross-entropy with a higher token weight for class
  names; it does not directly optimize non-differentiable Macro F1.
- Macro F1, Macro Recall, and Accuracy are calculated on the validation split
  after training. `optuna_target` can be `accuracy`, `macro_f1`, or
  `macro_recall`.
- The trainer disables in-epoch evaluation/checkpoints to avoid GPU memory
  peaks. It uses QLoRA 4-bit, gradient checkpointing, and clears CUDA memory
  between model loads.

## Evaluation and UI conventions

Evaluation is multilabel: every class has independent TP/FP/FN counts.
Metrics are not derived from a single primary label. The notebook uses a
primary-label reduction only for its confusion matrices.

The Rich progress line, used by both validation in phase 3 and phase 4, uses:

- `Acc`: exact-set accuracy;
- `MF1`: Macro F1;
- `CR`, `FR`, `RR`, `SR`: recall for Correct, Functional, Runtime, Syntax.

All displayed metric values are percentages with one decimal and no `%` sign,
for example `Acc:54.3`. Local temporary models evaluated during phase 3 are
shown as `trained_model`, not as absolute paths. The training table has a
separate `ratio` column.

Phase-4 rows are persisted in:

```text
data/results/evalplus/evaluation_results.jsonl
```

`evaluation.overwrite: false` means completed rows are reused. The final
summary reloads persisted rows so resumed evaluation includes prior models.

## Notebook

`notebooks/phase_results.ipynb` is the report notebook. Its visible prose is
English. It contains:

1. phase-1 EvalPlus classification table;
2. train/validation/test class-distribution pie charts;
3. phase-3 training table;
4. phase-4 coverage/metric tables and confusion matrices.

The phase-4 table includes Macro Precision, Macro F1, Macro Recall, recalls by
class, and starred metrics that exclude `syntax`. Confusion matrices are
row-normalized and show both percent and `predictions / real-row total`.

After changing notebook source, execute it from the project root:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run jupyter nbconvert --to notebook --execute --inplace notebooks/phase_results.ipynb --ExecutePreprocessor.timeout=180
```

## Experiment history and boundaries

- The original Phase-1 output contains the local model generations and
  EvalPlus-derived labels. RQ1 compares code generation across all 563
  HumanEval+/MBPP+ tasks. Correct is task-level pass@1; Functional and Runtime
  can overlap, while Correct and Syntax are exclusive outcomes.
- The hosted DeepSeek V4.1 Flash and MiMo V2.5 code-generation baselines use
  `config_phase1_opencode_baselines.yaml` and write only to
  `data/results/evalplus/phase1_opencode_baselines/dataset_base.json`. This
  isolates their Phase-1 comparison rows from the judged/training dataset for
  Phases 2--4. Never merge those rows into the main `dataset_base.json` just
  to make an analysis convenient. **Caution:** `config.yaml` currently also
  lists these hosted IDs under `dataset_building.models`; use the dedicated
  baseline configuration for hosted Phase-1 generation, and inspect the
  selected model list before any main dataset rebuild.
- Hosted inference uses `OPENCODE_GO_API_KEY` from `.env` or the environment.
  Never commit `.env`, log the key, or embed it in a manuscript/artifact.
  `config.yaml` currently sets `reasoning_effort: none` and 12 concurrent
  threads for each hosted model. Threaded execution is specific to the
  OpenCode Go backend. Transient provider failures are retried with backoff;
  failed rows may be rerun with `--retry`. A user interrupt should not make
  already persisted results disappear.
- The 65/15/20 split is by programming task, not generated row. The held-out
  test side contains 113 task IDs. Multiple models can generate distinct
  rows for the same task, so "113 tasks" and thousands of held-out code
  samples are both correct. Phase 7 deduplicates judge explanations and
  classifies 1,243 unique original Phase-1 code samples on those tasks.
- Do not use EvalPlus tests or execution labels in model prompts for Phase 4,
  Phase 6, or Phase 7. They are used only afterward for scoring. Phase 6
  must not perform test-guided retries or use an imagined public/private
  EvalPlus split as a repair oracle. Public `base_plus` tests do not make a
  genuinely hidden evaluation set.

### Static analysis and feedback experiments

Phase 5 compares `compile`, Ruff, Pyright, Pylint, Semgrep, and CrossHair. It
reports Runtime Recall and Syntax Recall for held-out test tasks (`T`) and
all unique generated code (`G`), plus average verification time. Its raw and
summary outputs are under `data/results/evalplus/phase5/`. Compilation and
Pyright were selected for subsequent feedback experiments: compilation gives
deterministic syntax evidence; Pyright provides incomplete, potentially
false-positive runtime evidence. Do not equate low recall with low precision:
they measure different failures. Preserve the original Phase-5 raw output
when recalculating tool mappings or summaries.

Phase 6 writes new, separate generations to
`data/results/evalplus/phase6/generation_with_tools.jsonl` (or configured
`results_dir`). Within each cycle, code is generated, checked with `compile`
then Pyright, and self-reviewed by the same model. The model decides whether
to submit or revise, up to five cycles. EvalPlus runs only once on the final
candidate. Save per-cycle records and the average cycles used. A task-level
progress counter advances only after all cycles and final evaluation for that
task finish; a zero counter can coexist with in-flight requests. Use
`--phase6_limit` and `--phase6_rounds` for short smoke tests; limited runs
write separate smoke files.

Phase 7 (CLI) writes tool-assisted classifications to
`data/results/evalplus/phase7/classification_with_tools.jsonl`. It uses the
held-out, original Phase-1 generations, not Phase-6 code. It supplies
`compile`/Pyright evidence for one classification judgment; there is no
iterative code repair. It can be restricted to hosted models on a laptop with
repeatable `--model_name` and later resumed for local fine-tuned models on
the SSD-capable machine. `--phase7_only_errors` is an analysis/smoke-test
filter, not a change to the full-test definition. Limited runs are isolated
from full results.

### Manuscript, figures, and statistical interpretation

- The manuscript is `article/main.tex`, using `article/sections/` and
  `article/refs.bib`. The `article/overleaf/` directory is a separately
  prepared copy. Compile from `article/` with `latexmk main.tex`; `latexmkrc`
  selects XeLaTeX and BibTeX. Check citations bidirectionally with
  `uv run scripts/check_article_references.py`. The checker includes
  `main.tex` and the sections, reports missing keys and uncited BibTeX
  entries, and never deletes references automatically.
- RQ1's five-part bar chart is generated by
  `article/src/generate_code_generation_plot.py` into
  `article/figures/code_generation_results.pdf`. The parts distinguish
  Correct, Functional-only, Functional+Runtime, Runtime-only, and Syntax;
  they are not four mutually exclusive independent labels. Article figures
  such as this chart and the RQ5 Venn diagram should fit one column unless
  a deliberate double-column float is requested.
- RQ2 metrics are multilabel. `Acc` is exact-set Accuracy, `MF1` averages
  per-class F1 over all four labels, and `MF1(NS)` averages the three
  non-Syntax F1 scores. A high Syntax recall does not imply high Syntax F1:
  false positives can depress precision. The self-detection table uses the
  generator's own erroneous test-set code, not all generated code.
- For the RQ3 paired bootstrap, compare each fine-tuned detector with the
  Gemma 4 E4B base on exactly the same valid samples, clustered by task.
  There are 3,729 persisted rows per detector but the same three CUDA-OOM
  indices are invalid for all five compared conditions; the paired analysis
  uses 3,726 valid rows. Standalone RQ2 values include the failed rows as
  empty predictions, explaining small differences from RQ3 after rounding.
- The RQ6 comparison is *iterative generation* versus original RQ1 code
  generation, with paired task outcomes and exact two-sided McNemar tests.
  Do not import RQ6-cycle claims into the RQ7 subsection about initial code
  generation. For RQ7's initial-generation comparison, pair each of 11 SLMs
  with each of the two hosted baselines on the same 563 tasks. Correct is the
  primary outcome; the other error classes are complementary. If adjusting
  22 pairwise tests within each class, Muse Glimmer, GPT-OSS, and Gemma 4 31B
  significantly exceed both hosted baselines in Correct; under the stricter
  all-88-tests Holm family, only Muse Glimmer retains that result. State the
  multiplicity family and never infer that model size *caused* a difference
  from these purposively selected models.
- `scripts/run_statistical_analysis.py` and `artifacts/statistics/` contain
  the reproducible statistical outputs. Regenerate and validate paired raw
  data before updating manuscript statistics; do not derive tests from
  rounded percentages in tables.

## SSD and portability

The original environment mounts an external SSD at `/mnt/ssd`. Expected data:

```text
/mnt/ssd/HalluCode/hf-models/       # downloaded Hugging Face Gemma models
/mnt/ssd/HalluCode/models/          # merged fine-tuned models
/mnt/ssd/HalluCode/checkpoints/     # temporary Trainer checkpoints
/mnt/ssd/HalluCode/results/         # isolated Optuna/JSONL experiment state
```

On a new device, mount or copy this hierarchy before running the phase-3 YAML,
or update all `local_path`, `model_output_dir`, `checkpoints_path`, and
`results_dir` values. Never move or delete Hugging Face cache/model files
unless the user explicitly requests it. Check free space before downloads;
Gemma weights are large.

## Methodological audit status (2026-11-13)

An executable audit of the study was run against the frozen artifacts. Its
outputs, scripts and report live **outside this repository**, in
`~/HalluCodeDetection_metodologia/`; nothing of it is committed here.

Verified findings that affect the manuscript:

- Three current claims are not supported by the frozen data: (a) SLM
  superiority over Pyright once precision and paired tests are used (on the
  comparable population Pyright has 7 true and 20 false runtime alerts, and
  no SLM is significantly better than it after Holm correction); (b) tool
  feedback improving detection (DeepSeek 29 vs 31 correct decisions, p=0.90;
  MiMo 39 vs 98, p<1e-6); (c) the fine-tuning gain read in isolation (the
  untuned base reaches 52.9% accuracy, below the 73.4% always-correct
  baseline).
- One claim is strengthened once a matched control exists: iteration alone is
  not significant (9 improved / 2 regressed, p=0.065) while tool feedback is
  (41 / 2, p=2.2e-10) on 542 reviewer-matched pairs.
- Label definitions need a decision: 18 of 6,193 corpus rows (3 of 1,243 test
  rows) are format failures previously labelled `syntax`, and timeout was
  folded into `runtime` (17 of 79 test runtime cases, concentrated in 3 tasks).
- The `label-only` versus `label+rationale` ablation was **not executed**
  (no GPU, no `/mnt/ssd`); no rationale benefit may be claimed without it.

The journal template for Software Quality Journal is the official Springer
Nature `sn-jnl` class, not `sbc2019`; the downloaded package is in
`~/HalluCodeDetection_metodologia/sqj_template/`.

## Working rules for future agents

- Preserve existing user changes in this dirty repository. Do not reset or
  revert unrelated files.
- Use `apply_patch` for repository file edits.
- Use `rg`/`rg --files` for fast searching.
- Treat deletion of model/checkpoint directories as destructive: first list
  exact paths and request/confirm explicit approval.
- Keep experiments isolated by result/model/checkpoint directories and Optuna
  study name. Never let a new retention policy evict models from a different
  experiment.
- If a derived YAML overrides a list (`models.gemma` or `evaluation.models`),
  it replaces that list; re-declare inherited items that must remain.
- Run at least `uv run python -m compileall -q src` and parse the relevant YAML
  after code/configuration changes. Do not start expensive training or phase-4
  evaluation unless requested.

## Repository guide and system boundaries

This repository contains the experiment implementation, persisted research
data, analysis scripts, a results notebook, and a LaTeX manuscript. It is not
only a model-training package. Changes to a script, YAML file, raw result, or
manuscript can affect reproducibility and should be treated as separate kinds
of work.

The main execution path is:

```text
main.py
  -> HalluCodeDetectionConfig (YAML loading, `extends`, validation)
  -> one phase module selected by CLI flags
  -> phase-specific model/data/tool code
  -> appendable or resumable artifacts under configured result paths
  -> analysis scripts / notebook / article
```

The CLI may run more than one of the first four legacy flags in a single
invocation because `main()` checks them sequentially. Phase 4 and phases 5--7
return after their own runner. For clarity and reproducibility, invoke one
phase per command. Do not assume that flags represent mutually exclusive
subcommands.

### Source tree

- `src/constants/` loads YAML and defines typed configuration for datasets,
  models, training, evaluation, static analysis, Phase 6 and Phase 7. A child
  file's `extends` path is resolved relative to that file. Mappings merge
  recursively; lists are replaced, not concatenated.
- `src/core/` contains shared logging and terminal UI helpers.
- `src/schemas/` defines validated record shapes for datasets, judges,
  EvalPlus results, training, evaluation and tool-assisted phases.
- `src/dataset/` loads benchmark tasks, generates candidate code, runs
  EvalPlus, persists Phase-1 records, augments them with judge explanations,
  and constructs grouped training splits.
- `src/models/` implements provider/model adapters, prompt construction and
  output parsing. Ollama, Hugging Face, and OpenCode Go are distinct backends;
  configuration IDs select a registered model and should remain stable in
  result files.
- `src/training/` builds the supervised dataset, samples Optuna parameters,
  trains/validates QLoRA candidates, persists trial state and retains selected
  model artifacts.
- `src/evaluations/` runs phase-4 classification, resumes per-sample results,
  computes multilabel metrics and renders the terminal summary.
- `src/static_analysis/` executes the Phase-5 tools and normalizes their
  results and feedback.
- `src/phase6/` contains the code-generation, tool-feedback, reviewer and
  final EvalPlus lifecycle. `src/phase7/` performs tool-assisted
  classification of the original held-out Phase-1 programs.
- `tests/` contains focused regression tests. Current named coverage includes
  `tests/test_phase6.py` and article-reference checks.
- `scripts/` contains result migration, dataset inspection, plotting,
  consistency checks, paper extraction, statistical analysis and preparation
  utilities. Inspect a script before running it: some are read-only analyses,
  while others can rewrite outputs or reset experiment state.
- `notebooks/` contains the phase-results notebook. Root-level notebooks are
  historical or analysis-specific and may have different data assumptions.
- `article/` contains the working manuscript, bibliography, figures, LaTeX
  class files and a separately prepared `article/overleaf/` copy.
- `artifacts/` contains the replication manifest, statistical audit, derived
  statistical tables and submission/revision checklists. Raw inputs and
  derived outputs must not be confused.
- `data/results/` contains persisted experiment records. Treat these as
  research data, not disposable build output.

## Environment, dependencies, and commands

The project requires Python 3.12 or newer according to `pyproject.toml` and
uses `uv` to manage the local `.venv` and lockfile. Use `uv run ...` so the
locked project environment is selected. `uv sync` reconciles dependencies
with `pyproject.toml` and `uv.lock`; it may install or update packages and
should not be run casually on a constrained machine.

Useful low-risk inspection commands:

```bash
git status --short --branch
git log --oneline --decorate -10
uv run main.py --help
rg --files src tests scripts
```

Before a code/configuration change, identify the current branch, worktree
changes, relevant configuration, and any paths on external storage. Never
assume the configuration currently open in an editor is the one used by a
running experiment. Do not start a long-running generation, training, or
evaluation merely to validate a change. Prefer focused tests, compilation,
YAML parsing, and dry-run-sized smoke tests when those are safe and requested.

The dependency set includes PyTorch, Transformers, PEFT, TRL, Accelerate,
bitsandbytes, Optuna, EvalPlus, Ollama, Pandas, SciPy, PyYAML, Rich, Jupyter,
and the Phase-5 tools Ruff, Pyright, Pylint, Semgrep and CrossHair. GPU/CUDA
compatibility is environment-specific; `uv.lock` does not guarantee that a
particular CUDA driver or external Ollama service is available.

## Configuration reference

`config.yaml` is the shared base, but it is not automatically the correct
configuration for every run. Always pass `--config` explicitly for a
reproducible experiment. The repository currently includes:

- `config.yaml`: model/provider definitions, main Phase-1 datasets and paths,
  training defaults, Phase-4 selection and default Phase-6/7 settings.
- `config_phase1_opencode_baselines.yaml`: isolated generation-only baseline
  for the hosted DeepSeek and MiMo models. It disables judge/evaluation and
  tool-assisted model lists and writes to a separate Phase-1 directory.
- `config_phase3_balanced.yaml`: syntax-excluded, train-only class-balanced
  Gemma 4 E4B search and the selected phase-4 comparisons. Its lists replace
  inherited lists, so review the final resolved config before running.
- `config_phase3_accuracy_retrain.yaml`: one isolated Accuracy-targeted
  repeat with its own Optuna study and artifact directories.
- `config_phase6_phase7_local.yaml`: local Ollama models and 12,288-token
  context / 3,000-token generation cap for the tool-assisted experiments.
- `config_phase6_agentic_local.yaml`: inherits the local Phase-6/7 setup,
  selects Phase-6 `interaction_mode: agentic`, gives Developer and Analyzer
  separate histories, and isolates its Phase-6 output directory.

Configuration keys are consumed by phase-specific dataclasses under
`src/constants/`. When adding a setting, inspect the corresponding config
class, defaults and consumers; an arbitrary YAML key may be silently ignored
or rejected. When changing a child YAML, verify the fully resolved values,
especially list-valued settings such as `models.gemma`, `evaluation.models`,
`phase6.models` and `phase7.models`.

Common top-level sections are `ui`, `models`, `dataset_building`, `dataset`,
`training`, `evaluation`, `phase6` and `phase7`. The same model ID can be
referenced in several phases, but a phase's own model list controls selection.
Provider-specific fields (for example Ollama context, Hugging Face local
paths, or OpenCode Go threads/reasoning effort) are not interchangeable.

## Data contracts and provenance

### Phase 1 and Phase 2

Phase 1 generates code for HumanEval+ and MBPP+ tasks, runs the EvalPlus
checks, and records execution-derived outcomes. The main corpus currently
contains 11 local models × 563 tasks = 6,193 rows. Correct and Syntax are
exclusive outcomes; Functional and Runtime can co-occur. A generation can
therefore carry multiple error labels, and the labels must not be converted
into mutually exclusive categories except where an analysis explicitly
defines a primary-label reduction.

The separate OpenCode Go baseline has 2 models × 563 tasks = 1,126 rows. It
must remain in `data/results/evalplus/phase1_opencode_baselines/`; it is not
part of the Phase-2 judge or Phase-3 training source. Its purpose is a matched
no-tool generation comparator, not a replacement for the local Phase-1 set.

Phase 2 adds model-generated explanations to each Phase-1 code sample. The
current source has 6,193 programs × 3 judge explanations = 18,579 JSONL rows.
The explanation is supervision for fine-tuning, not ground truth. EvalPlus
execution is the label source. Judge output quality and parse status should
be audited separately from target labels.

### Dataset split and sampling

The grouping key is the programming task ID, which prevents alternate model
generations for one prompt from crossing train/validation/test boundaries.
The configured split is 65/15/20 (train/validation/test), deterministic with
seed 42. The held-out task side has 113 task IDs. Because each task can have
many model generations and judge rationales, it contains thousands of code
and judge rows, not just 113 records.

Balancing and syntax exclusion are applied after the split and only to the
training portion. This avoids resampling or removing evaluation examples.
Ratios in the balanced config are ordered `runtime:functional:correct`.
Sampling is downsampling without replacement/duplication; it does not create
synthetic rows. Validation and test retain their natural distributions. If
the split algorithm, labels, grouping key, seed, or source files change, all
reported train/validation/test counts and contamination checks must be
recomputed.

## Phase-by-phase operational reference

### Phase 1: generate and execute code

Command:

```bash
uv run main.py --config config.yaml --build_dataset
```

Inputs include benchmark task descriptions, configured model IDs and
EvalPlus tests. The model sees the task description, not test feedback. The
runner persists results/checkpoints at configured intervals and reuses
completed rows unless overwrite/retry behavior says otherwise. The
generation temperature is configured separately from the deterministic
judge/classification temperature. A Phase-1 rebuild can change the source of
all downstream data, so do not run it against the main result path just to
test a new model or backend; make a dedicated config and output directory.

### Phase 2: judge augmentation

Command:

```bash
uv run main.py --config config.yaml --dataset_judge
```

The judge receives the task, generated output, and associated execution
context as used by the augmentation code, then writes rationale rows. The
exact prompt is defined by the current implementation under `src/models/` and
`src/dataset/augmentation.py`; consult it before changing what information is
shown to a judge. The judge must not be mistaken for the execution oracle.

### Phase 3: supervised training and search

Command:

```bash
uv run main.py --config config_phase3_balanced.yaml --train_model
```

The trainer formats classification examples for causal supervised
fine-tuning. The ordinary strategy optimizes token-level causal loss; the
`label_weighted` option increases the weight assigned to class-name tokens.
It is not a differentiable direct Macro-F1 objective. Optuna compares fully
trained candidates by validation Accuracy, Macro F1, or Macro Recall as
selected by `optuna_target`. Validation is the model-selection criterion;
the test partition is not consulted for search selection.

Search is persisted in SQLite and is resumable. The trial budget counts
completed and failed trials, and failures remain inspectable. A change to
search space, objective, data sampling or loss semantics should normally use
a new study/results location to avoid mixing incomparable runs. Temporary
Trainer checkpoints, retained merged model directories, Optuna storage and
JSONL training summaries are separate artifacts with separate retention
rules.

### Phase 4: held-out classification

Command:

```bash
uv run main.py --config config_phase3_balanced.yaml --evaluate
```

The detector receives the original task description and generated code. It
returns label decisions and an explanation in the expected output format.
It does not receive true labels, EvalPlus test outcomes, Phase-2 rationales or
tool diagnostics. Those are used only after prediction to score the model.
Every class is an independent multilabel target. Exact-set Accuracy counts a
row as correct only when its full predicted label set equals the reference;
Macro Precision/F1/Recall average classwise metrics and class recalls are
reported individually. Error rows can be resumed/retried according to the
evaluation flags and configuration; inspect coverage before interpreting a
metric.

### Phase 5: static-analysis benchmark

Command:

```bash
uv run main.py --config config_phase3_balanced.yaml --phase5
```

The configured static tools are compilation, Ruff, Pyright, Pylint, Semgrep
and CrossHair. They operate on code records and are scored against the
execution-derived Runtime/Syntax labels. Tool outputs are heuristics, not
ground truth, and some tools have different semantics or optional
dependencies. The full run is resumable; `--phase5_tool` can select tools,
`--phase5_limit` bounds a smoke test, and `--retry` retries failed rows. Full
results belong under the configured Phase-5 path and limited runs should
remain isolated.

### Phase 6: tool-assisted generation

Command for the direct-review experiment:

```bash
uv run main.py --config config_phase6_phase7_local.yaml --phase6
```

Command for the separate Developer/Analyzer conversation experiment:

```bash
uv run main.py --config config_phase6_agentic_local.yaml --phase6
```

The direct protocol generates a candidate, runs compilation and Pyright,
passes task + code + tool findings to the reviewer, then submits or asks for
revision. In the agentic variant, Developer and Analyzer use isolated chat
histories: Developer receives feedback as user messages and emits code;
Analyzer receives the task and candidate/tool findings and decides submit or
revise. At most the configured number of cycles is used. EvalPlus is run once
on the final submitted candidate and its test output is not returned to either
agent. Do not add test-driven repair or expose hidden test outcomes.

For a local smoke test, use `--phase6_limit` and optionally
`--phase6_rounds`; repeat `--model_name` to select specific configured model
IDs. Limited outputs use separate smoke artifacts. A progress counter may
not advance while a task is in-flight because it advances only when the
task's complete interaction and final evaluation have finished. Generation
timeouts, output-token caps, parser failures and infrastructure retries are
distinct events; do not collapse them into an EvalPlus label without checking
the persisted record.

### Phase 7: tool-assisted classification

Command:

```bash
uv run main.py --config config_phase6_phase7_local.yaml --phase7
```

Phase 7 classifies original held-out Phase-1 code; it is not a classifier of
Phase-6-generated code. It supplies compilation/Pyright feedback to the
classifier in a single classification call and has no code-repair cycle. The
prompt must not include the reference labels or EvalPlus test output. The
full test set is based on the task-disjoint held-out split; the current
deduplicated rationale-expanded data produce 1,243 unique code samples from
113 tasks. `--phase7_only_errors` deliberately changes the sample population
and is not a full-test run. Smoke-test limits write separate artifacts.

## Persistence, resumption, and error semantics

JSONL result files are append-oriented experiment records. A row can represent
a completed prediction, a parse failure, an infrastructure failure, a
timeout, or another terminal status. These states have different meanings.
Before computing a metric, inspect status, coverage and the denominator policy
in `src/evaluations/metrics.py` or the relevant phase reducer. In particular,
do not assume every non-parsed/failed response is silently counted as a
negative for all metrics; phase implementations can exclude it, store an
empty prediction, or count it as incorrect depending on the exact code path.
Any claim must state the parser/coverage treatment used.

The `overwrite` setting and `--retry` flag are not interchangeable. Overwrite
controls whether saved rows may be replaced; retry generally selects
previously failed infrastructure/error rows. Check each phase's resume key
and error classification before deleting or rerunning results. Preserve raw
responses when available: they permit parser audits without incurring model
inference again. Never truncate a results file to remove a subset unless the
target rows have been backed up and the intended scope has been verified.

For experiments on the external SSD, verify mount identity, available space,
and exact configured directories before any download, training, model
retention, reset or cleanup. The SSD is the authoritative store for large HF
weights, merged fine-tunes, Trainer checkpoints and isolated search state.
This repository may contain small result summaries while the large artifacts
are absent. A configuration path being present does not prove the file is
currently mounted or readable.

## Models and prompts

Configured model families include local Ollama models, Hugging Face Gemma
models and fine-tunes, plus hosted OpenCode Go models. `src/models/` is the
source of truth for handler selection, provider request construction,
generation limits, response parsing and prompt templates. Avoid duplicating
provider assumptions in phase code. In particular:

- Ollama IDs use the local model/tag syntax and may accept context, output
  token and thinking settings. Context length affects memory use and can
  trigger CPU offload; verify actual model placement in Ollama rather than
  inferring it from YAML.
- Hugging Face IDs may map to `local_path` entries. For fine-tunes, stable
  public IDs map to exact model artifact directories. Preserve base-vs-trained
  identity in result rows.
- OpenCode Go uses `OPENCODE_GO_API_KEY`; obtain it from the environment or
  ignored `.env`, never print or commit it. Concurrency and retry/backoff
  settings are provider-specific. A provider timeout is not an invalid model
  prediction.
- Output parsers are part of the measurement instrument. Audit raw outputs
  and parser behavior before attributing format failures to model capability.
  Do not silently repair or relabel generations in a way that changes the
  experimental protocol.

Prompts define which evidence a model can use and therefore belong to the
method. Record prompt changes in experiment outputs/manuscript notes, and
avoid changing prompts mid-resume under the same result key. Tool feedback in
Phases 6 and 7 is limited to the documented compile/Pyright findings.

## Results, notebook, article, and statistics

Raw experiment files are the primary evidence. `artifacts/statistics/` holds
derived analysis outputs, while `article/` contains claims and presentation.
The manifest `artifacts/manifest.md` maps raw files to research questions,
independent units, and manuscript tables. Before regenerating statistics:

1. verify all required raw inputs exist and match the documented provenance;
2. inspect `analysis_metadata.json` and the validation report for input
   hashes, versions and missing conditions;
3. run `uv run scripts/run_statistical_analysis.py --config
   config_phase3_balanced.yaml`;
4. inspect the regenerated CSVs and validation report, then update the
   manuscript only where the corresponding evidence supports the claim.

Do not reconstruct missing local-SSD results from rounded manuscript tables.
The statistical audit records both supported and unsupported claims and has
explicit limitations. Its metadata and some reported counts describe a
historical frozen snapshot, not necessarily the current working tree. When
the current branch/data differ from a cited commit or hash, rerun the pipeline
and report the new provenance instead of presenting the old numbers as
current.

The working LaTeX entry point is `article/main.tex`; its sources are in
`article/sections/` and references in `article/refs.bib`. The prepared
Overleaf copy is separate and can drift. Compile from `article/` with
`latexmk main.tex`; use `uv run scripts/check_article_references.py` to check
citation keys and bibliography usage. The check is diagnostic and does not
automatically edit or remove citations. Keep manuscript claims aligned with
the correct CLI phase and article RQ: article RQ numbering is explicitly not
the same as CLI phase numbering.

The phase-results notebook is descriptive/reporting work, not the canonical
analysis pipeline. It includes Phase-1 classification, dataset distributions,
Phase-3 training, Phase-4 metrics and confusion matrices. Its confusion
matrices use primary-label reduction, row normalization, and both a percentage
and count ratio; these are visual summaries, not the multilabel metrics used
for inference. Execute it only after verifying that its data paths and
packages are available:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run jupyter nbconvert --to notebook --execute \
  --inplace notebooks/phase_results.ipynb \
  --ExecutePreprocessor.timeout=180
```

## Git, synchronization, and release hygiene

The canonical remote is currently named `origin`. Check the checked-out
branch, its upstream, worktree status, and ahead/behind counts before
synchronizing or publishing:

```bash
git status --short --branch
git branch -vv
git fetch origin
git rev-list --left-right --count HEAD...@{upstream}
```

Do not confuse the local `main` and `evalplus` branches. A clean fast-forward
is preferable when the local branch has no unique commits; if both sides have
unique work, inspect their commits and file-level diff before merging. Never
use `reset --hard`, force-push, or delete a branch to make the counts look
clean. Preserve uncommitted work and resolve conflicts by understanding the
experiment provenance, not by choosing a side mechanically.

Large model weights and external-SSD-only artifacts should not be committed.
Before adding data, inspect the exact file list, sizes and ignore rules. Keep
small raw data and analysis outputs only when they are intended research
artifacts and do not expose secrets or credentials. Avoid committing caches,
virtual environments, temporary logs, generated LaTeX build files, or
hardware-specific model directories unless explicitly requested. A clean
push check includes the staged diff, repository size impact, and confirmation
that no `.env`, token, checkpoint or model-weight blob is staged.

## Change-management checklist

For a code change:

1. Identify the owning module, config schema, persisted key and downstream
   consumers.
2. Preserve existing user changes; review `git diff` before and after edits.
3. Add/update focused tests for behavior and edge cases where practical.
4. Run `uv run python -m compileall -q src`, relevant tests, and parse every
   touched YAML file.
5. Check whether old result files remain compatible. If semantics or keys
   changed, use an isolated result path or an explicit migration.
6. Report what changed, what was verified and any remaining external
   dependency (GPU, Ollama, API key or SSD mount).

For a data or analysis change:

1. Make the source file, hashes, row counts and filtering rules explicit.
2. Check task-level pairing, duplicate keys, parser/coverage failures and
   missing model conditions.
3. Preserve raw inputs and write derived outputs separately.
4. Recompute uncertainty/tests from paired raw records, not rounded prose.
5. Update `artifacts/manifest.md`, the validation report and manuscript text
   when the analysis contract or provenance changes.

For a training/evaluation run, record the config filename, resolved model IDs,
Git commit, random seed, study name, result/model/checkpoint directories,
target metric, split/source hashes and environment. A successful process exit
alone is not proof that all configured samples completed: check row counts,
statuses, coverage, model retention and persisted metrics.
