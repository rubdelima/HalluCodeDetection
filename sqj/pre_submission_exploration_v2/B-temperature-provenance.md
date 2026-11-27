# Track B — Temperature and cohort provenance

Read-only trace of stage-specific decoding settings. The author's decision (AD-2) is preserved:
comparative evaluations used `0.0`; candidate collection is a different acquisition stage. The
artifact record is reported separately and is not edited.

## B.1 Stage matrix

| Operation | Explicit setting | Where enforced / recorded | Evidence | Status |
|---|---|---|---|---|
| Code candidate collection (main corpus, 11 local models) | **1.0** | `config_phase1_opencode_baselines.yaml:17` for hosted; `dataset_base.json` frozen 2026-09-08; `config.yaml:134-139` comment states the original corpus was generated at 1.0 | `dataset_base.json` (6,193 rows); `SYNC_2026-11-24.md`; `revisao/A6` | ARTIFACT_VERIFIED |
| Code candidate collection (hosted baselines, DeepSeek/MiMo) | **1.0** | `config_phase1_opencode_baselines.yaml:17` | `phase1_opencode_baselines/dataset_base.json` (1,126 rows, `mimo-v2.5`) | ARTIFACT_VERIFIED |
| Code candidate collection, T=0.0 re-execution | 0.0 | `config_phase1_temp0_ollama.yaml:40`; `config_phase1_temp0_hosted.yaml:26` | `phase1_temp0/ollama/dataset_base.json` (6,193), `phase1_temp0/hosted` (1,126), 2026-11-24 | ARTIFACT_VERIFIED |
| Dataset split | deterministic, seed 42 | split code/config | `a4_split_dump.json` matches `dataset_base.json` by code SHA | ARTIFACT_VERIFIED |
| Teacher rationales | 0.0 | `dataset_building.judge_temperature` (config.yaml:141, default 0.0) | `judge/` rows | ARTIFACT_VERIFIED (config) |
| Specialized fine-tuning | training randomness only | QLoRA/Adam, no sampling temperature | `optuna_trials.db`, `trained_models.jsonl` | NOT_APPLICABLE (temperature) |
| General-purpose detector (Phase 4) | 0.0 | `evaluation.model_temperature` (config.yaml:255; default 0.0 in `constants/evaluation.py:9`) | `evaluation_results.jsonl` (current, 20 detectors) | ARTIFACT_VERIFIED (config) |
| Specialized detector comparison (Phase 4) | 0.0 | same | same | ARTIFACT_VERIFIED (config) |
| Feedback detector (Phase 7) | 0.0 | `phase7.model_temperature` (`config_phase7_complete.yaml:33`, default 0.0) | `phase7*/classification_with_tools.jsonl` | ARTIFACT_VERIFIED (config) |
| Revision generation (Phase 6 direct/agentic) | 0.0 | `phase6.generation_temperature` (`config_phase6_phase7_local.yaml:24`, default 0.0) | `phase6*/generation_with_tools.jsonl` | ARTIFACT_VERIFIED (config) |
| Revision review/analysis | 0.0 | `phase6.review_temperature` (config:25, default 0.0) | same | ARTIFACT_VERIFIED (config) |
| Revision hosted | 0.0 | `config_phase6_phase7_local.yaml` inherited | `phase6/generation_with_tools.jsonl` (`mimo-v2.5`) | ARTIFACT_VERIFIED (config) |

## B.2 Which corpus backs the reported detector results

The current `evaluation_results.jsonl` (2026-11-24) maps to `dataset_base.json` (T=1.0): sample 0 of
the split dump has `code_sha=c10473e0…`, which matches a `dataset_base.json` row and **no**
`phase1_temp0` row. Phase 7 sample ids also join `dataset_base` by SHA for all 1,243 candidates.
Therefore:

- The manuscript's RQ1/RQ2/RQ3 numbers (900/1,243 = 72.41% correct; 575→971 exact, etc.) come from
  the **T=1.0 candidate corpus**.
- Detector judgments on that corpus were produced at **0.0**.
- The T=0.0 corpus (904/1,243 correct = 72.73%) exists as a QA re-execution but is **not** the corpus
  behind the reported detector results, despite the `config.yaml` comment calling it "canonical".

## B.3 Conflict with the manuscript sentence

`03_experimental_setup.tex:71`: "All inference used a temperature of 0.0." This is true for
detector, judge, feedback and revision inference; it is false for candidate generation, which ran at
1.0 in both the main and hosted baseline corpora. `03_experimental_setup.tex:5` repeats "temperature
0.0 throughout." The author's intended distinction (AD-2) requires the article to separate
**candidate collection** from **detector/comparison inference**; the current sentence does not.

The feedback paragraph (`03_experimental_setup.tex:199`) says the feedback condition reused "the
temperature of the no-feedback condition" without stating the value; config resolves it to 0.0.

## B.4 Unresolved

- Whether the article should mention the T=0.0 re-execution at all. It is not the corpus behind the
  reported numbers; mentioning it as a separate acquisition would be accurate but is an author
  decision about scope. Label: `AUTHOR_INPUT_REQUIRED` (scope), `ARTIFACT_VERIFIED` (existence).
- No preservation of per-request temperature in the result rows; the setting is inferred from
  config defaults and provider handler code, not from a per-call log. `NOT_RECORDED` at row level.

Evidence: config files, handlers (`src/models/base.py`, `src/constants/*.py`),
`dataset_base.json`, `phase1_temp0/`, `evaluation_results.jsonl`, `a4_split_dump.json`,
`SYNC_2026-11-24.md`, `revisao/A6_reexecucao_temp0_qa.md`.
