# A01 — Canonical keys and join contract

**Status:** frozen for Wave 1. The split order was reproduced exactly from
source, so no downstream join needs to be marked provisional.
**Producer:** [`A01_build_canonical.py`](../../scripts/A01_build_canonical.py) ·
**Audit:** [`A01-join-quality.json`](A01-join-quality.json)

---

## 1. Key definitions

| Key | Formula | Cardinality | Unique? | Notes |
|---|---|---|---:|---|
| `task_id` | `dataset_base.task_id`, format `Benchmark/id` (e.g. `Mbpp/638`, `HumanEval/1`) | 563 corpus, 113 test | yes | equals `f"{benchmark}/{benchmark_id}"`; never split a task across partitions |
| `benchmark` | `humaneval` \| `mbpp` | 2 | — | |
| `benchmark_id` | integer id inside the benchmark | — | — | same task as `task_id`; use one, not both, in group-bys |
| `generator_id` | `dataset_base.model` of the row that produced the code | 11 | — | a generator may also be a detector (self-detection requires equality here) |
| `candidate_sha` | `sha1(code.encode()).hexdigest()` (40 hex) | — | per code string | do **not** truncate; the prior-art dump uses the full 40 chars and the reproduction matches |
| `candidate_id` | `<task_id>:<candidate_sha>` | 1,116 in test | **NO** | 74 sha pairs have >1 generator; see §2 |
| `candidate_key` | `<task_id>:<candidate_sha>:<generator_id>` | 1,243 in test | **yes** | the join key for any per-program analysis |
| `detector_id` | `evaluation_results.model_id` | 20 | yes | stable configuration id, not a filesystem path |
| `inference_id` | `<detector_id>:<sample_index>` | 74,580 | yes | one recorded classification request |
| `rationale_index` | rank of the row's Phase-2 teacher in `(muse-glimmer:30b, qwen3.8:27b, ornith-1.5:35b)` | 0–2 | within candidate | a row *is* a rationale record, not a new candidate |
| `split_id` | `test-65-15-20-seed42-<sha256[:12]>` | 1 | — | sha256 over the ordered list `task_id|sha1(code)|generator_id` of the 3,729 test rows; this value is `test-65-15-20-seed42-7c4ee82f2852` |

### 1.1 `sample_index`

`sample_index` is the position of the record in
`load_hallucination_dataset(...)["test"]` — the split is over **rationale
records**, so the same generated program appears at three consecutive-by-teacher
positions. It is the only key present in `evaluation_results.jsonl`; the mapping
to `(task_id, candidate_sha, generator_id)` is reproduced by the script and
verified row by row against `sqj/revisao/a4_split_dump.json`.

Consequence: `sample_index` **is not** a candidate id. Three indices belong to
one candidate (`rationale_index` 0, 1, 2). For candidate-level analysis,
deduplicate on `candidate_key` (or on `sample_index` keeping the minimum).

### 1.2 Populations and their exact counts

| Population | Filter | Tasks | Candidates | Rows (per detector) | Rows (all 20) |
|---|---|---:|---:|---:|---:|
| `CORPUS_ALL` | `dataset_base.json` | 563 | 6,193 | — | — |
| `DETECTION_TEST` (rows) | rows of `canonical_rq1_rows.csv` | 113 | 1,243 | 3,729 | 74,580 |
| `DETECTION_TEST` (programs) | rows of `canonical_rq1_candidates.csv` | 113 | 1,243 | — | — |
| `DETECTION_MATCHED` | candidates with all 20 detectors present | 113 | 1,243 | — | — |
| `OWN_FAILURES` | candidates with `is_reference_correct == False` | 113 | **343** | — | — |
| `REFERENCE_CORRECT` | candidates with `is_reference_correct == True` | 113 | **900** | — | — |

`DETECTION_MATCHED` is the full population: every candidate has all 20 detector
rows, so no exclusion is needed for paired contrasts. Report this rather than
silently dropping rows.

Reference distribution over the 1,243 candidates: `correct` 900, `functional`
247, `runtime` 54, `functional|runtime` 25, `syntax` 17 (multiples of three
rationale rows give the row-level 3,729 counts 2,700 / 741 / 162 / 75 / 51).

---

## 2. Collisions: the one way to break this join

`sha1(code)` identifies the *program*, not the producer. In the corpus, 362
`(benchmark, benchmark_id, sha)` triples were emitted by more than one
generator; in the test split, 74 such triples cover **201 of the 1,243
candidates**. Therefore:

- `candidate_id` alone is **not** unique (1,116 distinct values for 1,243 rows).
- `candidate_key` is unique and is the safe key.
- Never deduplicate a candidate across generators. Two generators that emitted
  identically texted code are two independent observations for generation
  metrics but a single *input string* for detector metrics.

`canonical_rq1_candidates.csv` carries both ids plus
`candidate_id_collision` (true for the 201 affected rows).

---

## 3. Column dictionary — `canonical_rq1_rows.csv` (74,580 × 35)

Sorted by `(sample_index, detector_model)`.

| Column | Type | Meaning |
|---|---|---|
| `sample_index` | int | test-split position, 0–3728 |
| `inference_id` | str | `<detector_model>:<sample_index>` |
| `detector_model` | str | Phase-4 `model_id` |
| `detector_role` | str | `general_local` \| `general_hf_gemma` \| `finetuned` \| `hosted` |
| `detector_kind` | str | writer backend: `ollama` \| `gemma` \| `opencode_go` |
| `task_id` | str | `Benchmark/id` |
| `benchmark` | str | `humaneval` \| `mbpp` |
| `benchmark_id` | int | |
| `generator_model` | str | generator of the code under judgement |
| `generator_role` | str | `local_generator` for all current rows |
| `candidate_sha` | str | full sha1 of the code |
| `candidate_id` | str | `task:sha` (not unique — see §2) |
| `candidate_key` | str | `task:sha:generator` (unique) |
| `split_id` | str | frozen split fingerprint |
| `expected_labels` | str | pipe-joined **sorted set**, e.g. `functional|runtime`, `correct` |
| `predicted_labels` | str | pipe-joined sorted **set** of the stored prediction |
| `exact_match` | bool | `set(predicted) == set(expected)` and prediction non-empty |
| `invalid_output` | bool | stored prediction empty / no parsed analysis (0 rows) |
| `parse_recovery` | str | current-parser audit: `verbatim`, `fenced_verbatim`, `escapes_repaired`, `truncation_closed`, `raw_decode`, `salvaged_labels`, `invalid` |
| `current_parser_matches_stored` | bool | false for the 60 parser-drift rows |
| `first_fence_parser_matches_stored` | bool | older-policy parser vs stored prediction |
| `raw_json_verbatim` | bool | `json.loads(raw_response)` succeeds with no fence stripping (1,061 rows) |
| `raw_json_after_fence` | bool | at least one ```` ```json ```` block parses |
| `stored_predicted_list_has_duplicates` | bool | true for the 6 `[functional, functional]` rows |
| `off_vocabulary_labels` | str | predicted labels outside `{correct, functional, runtime, syntax}` (`range` ×3), else `none` |
| `correct_and_error_contradiction` | bool | predicted contains `correct` and ≥1 error label (13 rows) |
| `stale_error_field` | bool | row carries a non-empty `error` string yet a valid prediction (18 rows) |
| `row_is_duplicate_rationale` | bool | the candidate has >1 rationale row in the test split (true for every row: 3 replicas) |
| `rationale_index` | int | 0–2, teacher rank |
| `rationale_teacher` | str | Phase-2 teacher of this row |
| `n_explanations` | int | explanations stored in the originating judge row (1–4) |
| `raw_response_chars` | int | length of `judge_response.raw_response` |
| `dump_level_order_matches` | bool | dump's raw label order equals the sorted expected set; false for the 75 order-only rows × 20 detectors (1,500 rows) |
| `dump_level_set_matches` | bool | dump's label set equals the expected set (true for all 74,580 rows) |
| `stored_correct_matches_recomputed` | bool | stored `correct` field vs exact-set recomputation (3 false) |

### 3.1 Measurement vs diagnostic columns

- **Measurement** (use for results): `expected_labels`, `predicted_labels`,
  `exact_match`, and the identity columns.
- **Diagnostic** (use for sensitivity/audit only, never as a new ground truth):
  `parse_recovery`, `*_parser_matches_stored`, `raw_json_*`,
  `stored_predicted_list_has_duplicates`, `stale_error_field`,
  `off_vocabulary_labels`, `dump_level_order_matches`,
  `stored_correct_matches_recomputed`.

`invalid_output` is **not** a stand-in for "wrong": it is true only when the
stored record has no parsed label at all (zero such rows). The 3 `range` rows
and the 60 drift rows are *valid* records with ordinary exact-match misses.

---

## 4. Column dictionary — `canonical_rq1_candidates.csv` (1,243 × 39)

Sorted by `(task_id, generator_model)`.

| Column | Meaning |
|---|---|
| `candidate_id`, `candidate_key`, `candidate_sha`, `task_id`, `benchmark`, `benchmark_id`, `generator_model`, `generator_role`, `split_id` | identity (§1) |
| `candidate_id_collision` | true when another generator emitted the same code for the same task (201 rows) |
| `empirical_primary_level` | `levels[0]` of the corpus row (first label, not a canonical "primary" semantics) |
| `reference_labels` | pipe-joined sorted set of reference labels |
| `n_reference_labels` | 1 or 2 |
| `is_reference_correct` | `reference_labels == "correct"` (900 candidates) |
| `n_rationale_rows` | rows in the test split for this candidate (always 3) |
| `rationale_teachers` | pipe-joined teacher ids |
| `n_detectors_covered` | 20 for every candidate |
| `detectors_covered`, `detectors_missing` | pipe-joined detector ids; `detectors_missing` is `none` everywhere |
| `cov_<slug>` × 20 | boolean coverage flags — one column per detector |

### 4.1 Detector slug mapping

| `cov_*` column | `detector_model` |
|---|---|
| `cov_deepseek_v4_1_flash` | `deepseek-v4.1-flash` |
| `cov_devstral_small_2_24b` | `devstral-small-2:24b` |
| `cov_gemma3_4b` | `gemma3:4b` |
| `cov_gemma4_31b` | `gemma4:31b` |
| `cov_glm_4_7_flash_latest` | `glm-4.7-flash:latest` |
| `cov_gemma_3_4b_it` | `google/gemma-3-4b-it` |
| `cov_gemma_4_e2b_it` | `google/gemma-4-E2B-it` |
| `cov_gemma_4_e4b_it` | `google/gemma-4-E4B-it` |
| `cov_gpt_oss_20b` | `gpt-oss:20b` |
| `cov_mimo_v2_6_flash` | `mimo-v2.6-flash` |
| `cov_muse_glimmer_30b` | `muse-glimmer:30b` |
| `cov_ornith_1_5_35b` | `ornith-1.5:35b` |
| `cov_qwen2_5_coder_32b` | `qwen2.5-coder:32b` |
| `cov_qwen2_5_coder_7b` | `qwen2.5-coder:7b` |
| `cov_qwen3_coder_30b` | `qwen3-coder:30b` |
| `cov_qwen3_8_27b` | `qwen3.8:27b` |
| `cov_gemma_4_e4b_best` | `trained/gemma-4-e4b-best` |
| `cov_gemma_4_e4b_weighted_macro_f1_best` | `trained/gemma-4-e4b-weighted-macro-f1-best` |
| `cov_gemma_4_e4b_balanced_macro_f1_best` | `trained/gemma-4-e4b-balanced-macro-f1-best` |
| `cov_gemma_4_e4b_balanced_accuracy_retrained` | `trained/gemma-4-e4b-balanced-accuracy-retrained` |

---

## 5. Join recipes

Candidate-level metrics (one observation per program, detector held fixed):

```python
import pandas as pd
rows = pd.read_csv("analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv")
cand = pd.read_csv("analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv")

# one row per (detector, candidate): drop the two extra rationale replicas
per_candidate = rows.sort_values("sample_index").drop_duplicates(
    subset=["detector_model", "candidate_key"], keep="first")

# candidate-level exact-match rate for one detector
d = per_candidate[per_candidate.detector_model == "gemma4:31b"]
rate = d.exact_match.mean()          # denominator = 1,243
```

Row-level metrics (documented Phase-4 denominator, 3,729 per detector):

```python
d = rows[rows.detector_model == "deepseek-v4.1-flash"]
rate = d.exact_match.mean()          # denominator = 3,729
```

Pair a fine-tune against its base on identical candidates:

```python
base = per_candidate[per_candidate.detector_model == "google/gemma-4-E4B-it"]
tune = per_candidate[per_candidate.detector_model == "trained/gemma-4-e4b-best"]
paired = base.merge(tune, on="candidate_key", suffixes=("_base", "_tune"))
assert len(paired) == 1243
```

Task-clustered bootstrap: resample `task_id`, not rows, because 11 candidates
share each task.

SQL (DuckDB) equivalent:

```sql
CREATE VIEW rows AS SELECT * FROM read_csv_auto('canonical_rq1_rows.csv');
SELECT split_id, detector_model, count(*) FILTER (WHERE exact_match) / count(*)::DOUBLE AS acc
FROM rows GROUP BY 1, 2;
```

---

## 6. Invariants downstream code may assert

1. `rows.shape == (74580, 35)`; 20 distinct `detector_model`, 3,729 rows each.
2. `rows.groupby("detector_model").sample_index.nunique() == 3729` for all.
3. `rows.candidate_key.nunique() == 1243`; `rows.candidate_id.nunique() == 1116`.
4. `cand.candidate_key.is_unique` and `cand.groupby("task_id").size() == 11`.
5. `rows.expected_labels` equals the reproduced split for every
   `sample_index`, and is identical across the 20 detectors.
6. `rows.invalid_output.sum() == 0`; `rows.exact_match.sum() == 46258`;
   `rows.stored_correct_matches_recomputed.eq(False).sum() == 3`.
7. One `split_id` for every row.
8. Reference labels are always a non-empty set; `correct` never co-occurs with
   an error label in `expected_labels`; `predicted_labels` may (13 rows).

---

## 7. Cautions for later workstreams

- **Three rationale replicas per candidate.** Row-level n = 3,729, candidate
  level n = 1,243. A percentage computed on 74,580 mixes both multiplicities
  (20 detectors × 3 replicas × 1,243). State the unit before the denominator.
- **`correct` is an explicit label** in both reference and prediction; do not
  infer it from "no error label present" when reading raw answers.
- **The stored prediction is the measurement.** Re-parsing the frozen text with
  today's parser changes 60 labels; do not "fix" them silently and do not
  compare old and new numbers as if they were the same instrument.
- **The `sample_index` 1194/1870/2364 trio is one candidate**, not three.
- **Generation corpus ≠ detection corpus temperature.** Detected code comes from
  the historical T=1.0 corpus; detectors ran at T=0.0.
- **Hosted T=0.0 generation rows are a separate corpus.** Never merge
  `phase1_temp0/hosted/dataset_base.json` into the detection cohort; the hosted
  models also appear as *detectors* of the local corpus, which is a different
  role and must be labelled as such.
