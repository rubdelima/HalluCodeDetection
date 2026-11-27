# A01 — Data provenance, final roster and joins

**Subagent:** A01 (data provenance, roster, canonical joins) · **Date:** 2026-11-24
**Script:** [`A01_build_canonical.py`](../../scripts/A01_build_canonical.py) · **Command:**

```bash
/tmp/rq1-venv/bin/python \
  analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py
```

Every number below is recomputed by that script from the raw files; nothing is
copied from `artifacts/statistics/` or from prior revision artifacts. Where a
prior-art value exists it is labelled *prior art* and shown next to the
recomputed value.

---

## 1. Input inventory (what is final)

| Path | Bytes | sha256 (first 16) | Rows | Role | Status |
|---|---:|---|---:|---|---|
| `data/results/evalplus/dataset_base.json` | 10,944,733 | `0a85fdc4a0bc2730` | 6,193 | Phase-1 corpus actually judged and detected (11 local generators × 563 tasks) | **FINAL** |
| `data/results/evalplus/judge/dataset_judge.jsonl` | 10,852,125 | `487afa8da66827e0` | 18,579 | Phase-2 rationales (3 teachers × 6,193) | **FINAL** |
| `data/results/evalplus/evaluation_results.jsonl` | 90,287,834 | `0983f945910550a5` | 74,580 | Phase-4 detector rows (20 detectors × 3,729) | **FINAL** |
| `sqj/revisao/a4_split_dump.json` | 3,152,911 | `3ee04312267589ca` | 12,078 / 2,772 / 3,729 | Prior-art split reproduction (audit artifact) | comparison only |
| `config.yaml` | 8,311 | `ed71eb581bbb43ee` | — | Base config: model catalogue, paths, evaluation list | **AUTHORITATIVE for paths**, stale for the Phase-4 model list |
| `config_phase3_balanced.yaml` | 3,530 | `3782b252163bc6e3` | — | Split/sampling parameters actually used (`extends: config.yaml`) | **FINAL for the split** |
| `data/results/evalplus/phase1_temp0/hosted/dataset_base.json` | 1,823,832 | — | 1,126 | Hosted T=0.0 generation baseline (2 × 563) | FINAL for generation comparisons; **not** part of the detection cohort |
| `data/results/evalplus/phase1_temp0/ollama/dataset_base.json` | 11,035,559 | — | 6,193 | T=0.0 local re-generation (11 × 563) | secondary corpus; **not** the judged/detected corpus |
| `data/results/evalplus/phase1_opencode_baselines/dataset_base.json` | — | — | 1,126 | Legacy hosted baseline | **SUPERSEDED** — contains the retired hosted identifier; do not use |
| `data/results/evalplus/dataset_base.json.bak{,2}` | 3.4 / 9.6 MB | — | 2,055 / 5,630 | Partial corpus backups (3 / 10 models) | not analysis inputs |

`git status` is clean for `data/results/`; these files are the committed
artifacts. `evaluation_results.jsonl` has mtime 2026-11-24 11:45 while
`dataset_base.json` retains 2026-09-08 — the detector file has been **repaired
in place** after the corpus was frozen (see §7).

### 1.1 Resolved dataset configuration (the split contract)

`config_phase3_balanced.yaml` extends `config.yaml`; mappings merge
recursively, lists replace. The resolved `dataset:` block used by
`load_hallucination_dataset` is:

| Key | Resolved value | Source |
|---|---|---|
| `load_size` | `1.0` | child (`config.yaml` writes `dataset_load: 1.0`, which `DatasetConfig` **does not read**; the dataclass default `1.0` applies) |
| `correct_size` | `1.0` | child |
| `random_seed` | `42` | child |
| `validation_size` | `0.15` | child |
| `test_size` | `0.2` | child |
| `dataset_building.dataset_base` | `["humaneval", "mbpp"]` | base config |
| `dataset_building.results_dir` | `./data/results/evalplus/` | base config |
| `dataset_building.judge_results_dir` | `./data/results/evalplus/judge/` | base config |

`src/constants/dataset.py::DatasetConfig.from_config` reads `load_size`; the
`dataset_load` spelling in `config.yaml` is dead configuration. This does not
change the outcome (both are 1.0) but it means a future edit of
`dataset.dataset_load` would silently do nothing.

---

## 2. Model roster by role

Full machine-readable list: [`A01-model-roster.csv`](A01-model-roster.csv)
(47 rows, one per `(model_id, role)`; a model that plays two roles appears
twice).

| Role | n | Models | Rows used |
|---|---:|---|---:|
| `generator_local` | 11 | `gpt-oss:20b`, `gemma3:4b`, `qwen2.5-coder:7b`, `gemma4:31b`, `muse-glimmer:30b`, `qwen3.8:27b`, `devstral-small-2:24b`, `qwen2.5-coder:32b`, `qwen3-coder:30b`, `glm-4.7-flash:latest`, `ornith-1.5:35b` | 563 each |
| `generator_local_temp0` | 11 | same identifiers, T=0.0 corpus | 563 each (secondary) |
| `generator_hosted` | 2 | `deepseek-v4.1-flash`, `mimo-v2.6-flash` | 563 each (T=0.0 baseline) |
| `detector_general_local` | 11 | the 11 local generators, also evaluated as detectors | 3,729 each |
| `detector_general_hf_gemma` | 3 | `google/gemma-3-4b-it`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` | 3,729 each |
| `detector_finetuned` | 4 | `trained/gemma-4-e4b-best`, `trained/gemma-4-e4b-weighted-macro-f1-best`, `trained/gemma-4-e4b-balanced-macro-f1-best`, `trained/gemma-4-e4b-balanced-accuracy-retrained` | 3,729 each |
| `detector_hosted` | 2 | `deepseek-v4.1-flash`, `mimo-v2.6-flash` | 3,729 each |
| `teacher_rationale` | 3 | `muse-glimmer:30b`, `qwen3.8:27b`, `ornith-1.5:35b` | 6,193 each |

**MiMo identity.** The only MiMo rows anywhere in the analysed records are
`mimo-v2.6-flash` (`kind: opencode_go`): 3,729 Phase-4 detector rows and 563
hosted-baseline generation rows. The retired predecessor identifier appears in
no result row; `config.yaml` still declares it as a deprecated catalogue entry,
which is why stale config lists must not be read as the run definition. The
substitution is documented in `config_phase4_mimo26.yaml` and
`config_phase1_temp0_hosted.yaml` (provider `ModelDeprecated`, verified by the
project on 2026-11-22). **The MiMo condition is the successor model and only
the successor model.**

**GPT-OSS coverage.** `gpt-oss:20b` has 3,729/3,729 detector rows and 563/563
generation rows; there is no completion gap.

### 2.1 Provenance gap the lead must close

**No current YAML enumerates the 20 Phase-4 detectors as run.**

- `config.yaml::evaluation.models` lists 17 conditions: the 11 local generators,
  3 HF Gemma, only **one** fine-tune (`trained/gemma-4-e4b-best`), and the two
  hosted conditions under the **retired** hosted identifier.
- `config_phase3_balanced.yaml::evaluation.models` lists 6: the 4 fine-tunes and
  the 2 hosted conditions, again with the retired identifier.
- The 18 local conditions are enumerated in `config_phase7_complete.yaml`
  (Phase 7, a different phase); the 2 hosted conditions in
  `config_phase4_mimo26.yaml`.

So the frozen 20-condition cohort exists **only in
`evaluation_results.jsonl`**. The cohort is internally complete (20 × 3,729,
no duplicates), but it is not reproducible from any single configuration file,
and two of the Phase-4 configs would request a model the provider retired. If
the analysis must be re-runnable, the lead should freeze an immutable Phase-4
manifest naming the 20 `model_id` values, their `kind`, and the substituting
MiMo model. This does not block Wave 1 — the data are complete — but it is a
reproducibility defect (Gate 1).

---

## 3. Corpora: which population is which

| Population | Definition | Tasks | Candidates | Detector rows | Source |
|---|---|---:|---:|---:|---|
| `CORPUS_ALL` (local, T=1.0) | one row per (task, local generator) | 563 | 6,193 | — | `dataset_base.json` |
| Rationale rows | candidates × 3 teachers | 563 | 6,193 | 18,579 | `dataset_judge.jsonl` |
| `DETECTION_TEST` (rows) | test-split rationale rows × 20 detectors | 113 | 1,243 | **74,580** | `evaluation_results.jsonl` |
| `DETECTION_TEST` (programs) | unique (task, generator, code) | 113 | **1,243** | 3,729 per detector | derived |
| Hosted generation baseline | 2 × 563 at T=0.0 | 563 | 1,126 | — | `phase1_temp0/hosted/` |
| Local T=0.0 corpus | 11 × 563 at T=0.0 | 563 | 6,193 | — | `phase1_temp0/ollama/` |

The T=0.0 local corpus is **not** the corpus that was judged or detected: only
2,069 of 6,193 codes are byte-identical between `dataset_base.json` and
`phase1_temp0/ollama/dataset_base.json`. The detection cohort is the historical
T=1.0 corpus (`dataset_base.json`), while detector inference runs at T=0.0
(`config.yaml::evaluation.model_temperature: 0.0`). Reports must distinguish
"generation temperature of the detected code" from "detector decoding
temperature"; the manuscript's "temperature 0.0 throughout" statement is not
true of the code population itself.

---

## 4. Split reproduction — order confirmed

The pipeline was reimplemented from `src/dataset/judge_dataset.py`
(`select_records` → `apply_sampling` → `grouped_split`) in pure standard
library, with seed 42, `load_size=1.0`, `correct_size=1.0`, 0.15/0.20.

| Check | Result |
|---|---|
| Records after `select_records` | 18,579 (nothing dropped: every judge row joins a base row and a task) |
| After `apply_sampling` | 18,579 (shuffle only; no row removed) |
| Split sizes | train 12,078 · validation 2,772 · test 3,729 |
| Row-by-row order vs `a4_split_dump.json` | **exact match for all three splits** |
| Task counts | 366 / 84 / 113 |
| `expected_labels` vs dump levels, as sets | 3,729 / 3,729 agree |
| Order-only differences (same set, different list order) | **75** (*prior art:* 75) |
| `sample_index` consistency across the 20 detectors | identical expected set at every index |

**The join is NOT provisional.** The `sample_index → (task, candidate)` mapping
is reproduced, not assumed. `split_id =
test-65-15-20-seed42-7c4ee82f2852` (sha256 of the ordered
`task|sha1(code)|generator` list, first 12 hex).

Because `select_records` keys on `(benchmark, benchmark_id, response_model)`,
the join deliberately discards the rationale teacher: the same candidate enters
the split three times, once per Phase-2 teacher. **The row unit of the split is
a rationale record (18,579), not a candidate (6,193) and not a program
(1,243).** This is the single most common unit error to avoid downstream.

---

## 5. Coverage and missingness

Per-detector detail: [`A01-coverage-matrix.csv`](A01-coverage-matrix.csv).

| Check | Result |
|---|---|
| Detectors | 20 |
| Rows per detector | 3,729 / 3,729 present, 0 missing, for all 20 |
| `(model_id, sample_index)` duplicates | 0 |
| Distinct `sample_index` per detector | 3,729 (= 0..3728) |
| Tasks per detector | 113 |
| Candidates per detector | 1,243 |
| Empty `predicted_levels` | 0 |
| `judge_response.raw_response` missing | 0 |
| `judge_response.analysis` missing | 0 |
| Invalid JSON under the **current** parser | 0 |
| Raw answers that are bare JSON (no fence) | 1,061 |
| Raw answers needing fence extraction | 73,174 |
| Raw answers needing escape/bracket repair | 272 |
| Raw answers recovered by label salvage | 53 |
| Raw answers parsed from embedded prose (`raw_decode`) | 20 |

Missingness is therefore **zero at the row level**. The anomalies that do exist
are recording-level, listed next.

---

## 6. Stable identifiers (summary; full contract in `A01-canonical-keys.md`)

| Key | Definition | Cardinality |
|---|---|---:|
| `task_id` | `base.task_id` (= `Benchmark/id`) | 563 corpus / 113 test |
| `generator_id` | `dataset_base.model` of the row that produced the code | 11 |
| `candidate_sha` | `sha1(code)` (40 hex) | — |
| `candidate_id` | `task_id + ":" + sha1(code)` | **1,116 in test** |
| `candidate_key` | `task_id + ":" + sha1(code) + ":" + generator` | **1,243 in test** (unique) |
| `detector_id` | `evaluation_results.model_id` | 20 |
| `inference_id` | `detector_id + ":" + sample_index` | 74,580 (unique) |
| `rationale_index` | rank of the Phase-2 teacher for that row (0–2) | 3 per candidate |
| `split_id` | fingerprint above | 1 |

**Collision warning.** 362 `(task, sha1(code))` pairs in the corpus (74 in the
test split) were emitted by more than one generator: 201 of the 1,243 test
candidates share a `candidate_id` with another generator. Joins must use
`candidate_key` (or `task_id + generator_id`), never `candidate_id` alone.
*Prior art* in `LEAD-RECON.md` says 361 pairs; I recompute **362** with the
definition "sha1 over the exact `code` string, grouped by `(benchmark,
benchmark_id)`". The one-pair difference is unexplained and immaterial, but the
definitions are not identical and should not be quoted interchangeably.

Nine corpus rows (7 tasks, `muse-glimmer:30b` and `gpt-oss:20b`) have empty
code; `sha1("")` is `da39a3ee…`. Two of those pairs collide across generators.
Empty code is a legal candidate for identity purposes, not a missing row.

**Generator resolution method.** The split dump carries no generator, so the
generator is carried through the reproduction from the judge row's
`response_model` and validated against the corpus: for all 3,729 test rows the
carried generator is among the corpus rows that emitted that exact sha for that
task (0 unresolved).

---

## 7. Anomalies to adjudicate — do not silently clean

All are quantified in [`A01-join-quality.json`](A01-join-quality.json).

1. **Parser-version drift (60 rows).** The frozen predictions were written by a
   parser that read the **first** ```` ```json ```` fence. The current
   `src/models/base.py::_extract_json_payload` scans fences **in reverse**, so
   for answers that emit a first draft and then a revised final fence the
   current parser returns a different label. All 60 disagreeing rows match the
   older first-fence policy, none match the current parser. By detector:
   `gemma4:31b` 28, `qwen2.5-coder:32b` 19, `ornith-1.5:35b` 6, `qwen3.8:27b` 4,
   `glm-4.7-flash:latest` 2, `devstral-small-2:24b` 1. Re-running Phase 4 with
   today's code would change 60/74,580 (0.08 %) predictions, so the stored
   predictions are the measurement and re-parsing is an audit only.
   `canonical_rq1_rows.csv` keeps the stored prediction and flags the row.
2. **Stale `error` fields (18 rows).** The three sample indices 1194, 1870 and
   2364 carry a non-empty `error` for six conditions (`devstral-small-2:24b`,
   `google/gemma-4-E4B-it`, and the four fine-tunes) yet now hold valid
   predictions. **Those three indices are the three rationale replicas of one
   candidate**: `Mbpp/638 × glm-4.7-flash:latest`, a 9,887-character
   two-line return that exhausted the HF detector budget. They are not three
   independent hard samples, and the identical raw responses across the three
   indices are expected (same input, deterministic decoding), not a copy bug.
   Any paired analysis that treated them as three independent units was
   over-counting by a factor of three at the candidate level. The earlier
   "3,726 valid rows" denominator does not describe this file: there are now
   **0** empty predictions.
3. **Off-vocabulary label `range` (3 rows).**
   `trained/gemma-4-e4b-balanced-accuracy-retrained` at indices 1720, 2867,
   3498 emitted `"level": "range"`, which is not one of the four classes. It is
   a valid-JSON but off-spec prediction; it is an exact-match failure and
   contributes no true positive to any class. `invalid_output` is deliberately
   **false** for these rows (the JSON parsed); use `off_vocabulary_labels`.
4. **Duplicate label inside a stored list (6 rows).**
   `google/gemma-4-E2B-it` at 386, 1180, 1763, 1974, 2382, 3508 stored
   `["functional","functional"]`. The documented metric is over sets, so the
   canonical table deduplicates; 3 of the 6 then become exact matches. The
   stored `correct` flag says False for all 6, so recomputed exact-set accuracy
   is **46,258** while the stored flag sums to **46,255**. Downstream agents
   must state which definition they use.
5. **13 `correct` + error-label contradictions.** Recomputed from stored
   predictions: 13 (*prior art:* 13). Canonical table flags them; the scoring
   treatment belongs to A02/A04.
6. **928 multi-label predictions** (distinct label count > 1). *Prior art* says
   934; the difference is exactly the 6 repeated-label lists above
   (928 + 6 = 934).
7. **The detector file has been repaired in place.** Three independent
   signatures: 18 stale `error` rows (§7.2); 0 empty predictions; and **8
   `mimo-v2.6-flash` rows** (indices 81, 678, 727, 1679, 1845, 2700, 3256,
   3601) whose stored label matches the **current** parser but not the older
   first-fence parser — the exact signature of
   `scripts/refill_empty_predictions.py`, which re-answers rows with today's
   parser. Any manuscript number derived from an earlier snapshot of this file
   (notably the 3,726 paired-row denominator) must be re-derived from the
   current sha256.

---

## 8. NOT OBSERVABLE FROM AVAILABLE RECORDS

- **Per-run provenance** (date, git commit, resolved config hash, temperature,
  `num_ctx`, `reasoning_effort`) for `evaluation_results.jsonl`: no run manifest
  is written next to the results. Needed file: a Phase-4 run manifest; none
  exists. Only the current YAML defaults are observable, and they are not proof
  of what ran.
- **Generation attempt identity**: `dataset_base.json` holds one row per
  (task, model) with no attempt counter, so "multiple attempts resolved without
  favouring outcomes" cannot be audited — there is exactly one recorded
  generation per pair.
- **Which teacher's rationale was used in fine-tuning**: all three teacher rows
  are stored in parallel and the training loader's selection is not recorded
  per example.
- **The generation temperature of `dataset_base.json` in the record itself**:
  the field is absent from every row. It is documented only in comments
  (`config.yaml`, `AGENTS.md`) as T=1.0. Needed: a corpus manifest with the
  build parameters.
- **Why prior-art counted 361 sha collisions vs 362**: no prior script computes
  that number with a stated definition; `sqj/revisao/scripts/a4_02_split_repro.py`
  uses a 12-character sha, which does not reproduce 361 either.

---

## 9. Regeneration and files written

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py
# --check-only  validates the split and parser invariants without writing
```

The script exits non-zero if the split order, the generator resolution, the
expected-label sets or the `analysis` vs `predicted_levels` invariant fails. It
prints a warning (not a failure) for the 60 documented parser-drift rows.

| File | Contents |
|---|---|
| [`canonical_rq1_rows.csv`](canonical_rq1_rows.csv) | 74,580 × 35 — one row per `(detector, sample_index)` |
| [`canonical_rq1_candidates.csv`](canonical_rq1_candidates.csv) | 1,243 × 39 — one row per `(task, generator)` |
| [`A01-model-roster.csv`](A01-model-roster.csv) | 47 rows — model × role |
| [`A01-coverage-matrix.csv`](A01-coverage-matrix.csv) | 20 rows — detector coverage and row-level audit counts |
| [`A01-join-quality.json`](A01-join-quality.json) | counts, hashes, drift, anomalies, prior-art comparisons |
| [`A01-canonical-keys.md`](A01-canonical-keys.md) | key contract and join recipes |

Invariants the script enforces: split sizes 12,078/2,772/3,729; exact row order
against the dump; 18,579 records with zero drops; 20 detectors; 3,729 rows and
1,243 candidates per detector cohort; `analysis.levels` set ==
`predicted_levels` set for every row.
