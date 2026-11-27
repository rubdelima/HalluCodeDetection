# Lead reconnaissance — verified facts, join contract, open questions

Purpose: give every workstream the same starting point so that independent
computations are comparable. Everything below was **read directly from the
persisted files** on 2026-11-24; each agent must still re-verify what it uses.

## 1. Roles and rosters

| Role | Models |
|---|---|
| Local generators (Phase 1, T=1.0 corpus) | 11 Ollama models, 563 tasks each |
| Rationale teachers (Phase 2) | `muse-glimmer:30b`, `qwen3.8:27b`, `ornith-1.5:35b` — 6,193 rows each |
| Hosted generation baseline (separate T=0.0 corpus) | `deepseek-v4.1-flash`, `mimo-v2.6-flash` — 563 each |
| Detectors evaluated in Phase 4 | 20 conditions × 3,729 rows |

Detector roster (Phase 4, `model_id`), grouped by role:

- **General-purpose Ollama (11):** `gpt-oss:20b`, `gemma3:4b`,
  `qwen2.5-coder:7b`, `gemma4:31b`, `muse-glimmer:30b`, `qwen3.8:27b`,
  `devstral-small-2:24b`, `qwen2.5-coder:32b`, `qwen3-coder:30b`,
  `glm-4.7-flash:latest`, `ornith-1.5:35b`.
- **General-purpose Hugging Face Gemma (3):** `google/gemma-3-4b-it`,
  `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it`.
- **Fine-tuned (4, RQ2 candidate material):** `trained/gemma-4-e4b-best`,
  `trained/gemma-4-e4b-weighted-macro-f1-best`,
  `trained/gemma-4-e4b-balanced-macro-f1-best`,
  `trained/gemma-4-e4b-balanced-accuracy-retrained`.
- **Hosted (2):** `deepseek-v4.1-flash`, `mimo-v2.6-flash`.

`mimo-v2.5` does not occur in any analysed file and is out of scope.

## 2. Population sizes and how they were counted

| Population | Definition | Count | How verified |
|---|---|---|---|
| `CORPUS_ALL` | finalized generated candidates, T=1.0 corpus (local) | 6,193 | one line per (task, model); 563 tasks × 11 models |
| Rationale rows | 3 teachers × 6,193 | 18,579 | `judge_model` counter |
| Held-out tasks | task-grouped split, 65/15/20 | 113 test / 84 val / 366 train | `sqj/revisao/a4_split_dump.json` |
| `DETECTION_TEST` (rows) | 113 × 11 × 3 rationales | 3,729 per detector | `sample_index` 0..3728, unique |
| `DETECTION_TEST` (unique programs) | 113 × 11 | 1,243 | code hash per (task, generator) |
| Detector judgments | 20 × 3,729 | 74,580 | `model_id` counter |
| Hosted generation baseline | 2 × 563 | 1,126 | `phase1_temp0/hosted` |

The three counts 6,193 / 18,579 / 3,729 refer to different units (candidate,
rationale row, detector row). Do not conflate them.

## 3. Join contract (to be confirmed by A01, not assumed)

1. **`sample_index` ↔ test order.** Phase 4 rows carry `sample_index` and
   `model_id` but no `task_id`. `sqj/revisao/a4_split_dump.json["test"]` is the
   audit's reproduction of `load_hallucination_dataset(config)["test"]`, in
   order. Comparing `expected_levels` as **sets** for every index: 3,729/3,729
   agree; 75 rows differ only in list order (`["runtime","functional"]` vs
   `["functional","runtime"]`). Treat labels as sets, never as ordered lists.
   A01 must re-derive the split independently (from
   `src/dataset/judge_dataset.py`, seed 42, `correct_size=1.0`,
   `dataset_load=1.0`) and confirm the order, or mark the join provisional.
2. **Candidate program identity** = `(task_id, sha1(code))`. The split dump
   stores `code_sha`; `sha1(code)` of the `dataset_base.json` code reproduces
   it. **Caution:** 361 `(task_id, code_sha)` pairs correspond to more than one
   generating model (identical code emitted by different models); the generator
   must be resolved from `dataset_base.json`, and joins must never deduplicate
   candidates across generators.
3. **Detector identity** = `model_id`. **Generator identity** = `dataset_base`
   row. **Self-detection** requires `model_id == generator model_id` *and* the
   same model configuration (the four fine-tunes share a family name with the
   base and must not be merged).
4. **Rationale records**: each test candidate appears 3 times (one per teacher)
   as identical detector inputs. For candidate-level analyses, deduplicate to
   the 1,243 unique programs and report the deduplication; for row-level
   analyses, state the 3,729 denominator. A09 must judge which is primary.

## 4. Known anomalies to adjudicate (do not "clean" silently)

- **13 detector rows** predict `correct` together with at least one error label.
  The spec says: flag the contradiction and respect the documented scoring
  parser (check `src/evaluations/metrics.py` and `src/models/base.py`).
- **934 detector rows** have multi-label predictions, mostly
  `{functional, runtime}`.
- **0 empty predictions** in Phase 4 (the historical refill is complete);
  invalid JSON must be counted from `judge_response`, not inferred from empties.
- The reference label for a candidate can contain `runtime+functional`
  simultaneously; `correct` is exclusive.
- Phase 4 evaluates local-corpus candidates only; the hosted T=0.0 corpus is a
  generation comparator and must not be merged into the detection cohort.

## 5. Ground truth available

- `expected_levels` (top-level labels) per row — authoritative for RQ1.
- `dataset_base.json`: `levels` with evidence strings, `exception_type`,
  `failure_stage`, `base_passed`, `plus_passed`, `tc_ok`, `tc_fail`.
- Subtype reconstruction: `src/dataset/taxonomy.py` (v2 rules) and
  `artifacts/taxonomy/phase1_temp0_v2.jsonl` — note the latter is the **T=0.0**
  corpus, so it cannot be joined to the T=1.0 detection cohort by row; the v2
  rules must be applied to the T=1.0 records if subtypes are needed.
- Timeout is folded into `runtime` in v1; contract mismatch into `syntax`.
  Any subtype split is a **descriptive sensitivity**, never a new ground truth.

## 6. Environment

- Analysis interpreter: `/tmp/rq1-venv/bin/python` (pandas 3.1.1, numpy, scipy).
  The repository `.venv` is not usable; do not attempt `uv sync`.
- Pure-stdlib scripts are welcome and preferred for anything that must be
  auditable without third-party versions.
- Write only inside `analysis/rq1_evidence_investigation/`.

## 7. Open questions the lead could not close alone

1. Does `load_hallucination_dataset` reproduce the dump order exactly, including
   `apply_sampling`? (A01)
2. How does `src/evaluations/metrics.py` score the 13 contradictory rows and the
   934 multi-label rows? (A02/A04)
3. Which of the 3 rationales should be the row-level unit, if any? (A09)
4. Are the four fine-tuned detectors in scope for RQ1 or purely RQ2? (A10, with
   the lead deciding from evidence)
