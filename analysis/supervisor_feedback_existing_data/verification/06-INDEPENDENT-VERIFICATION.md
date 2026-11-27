# 06 — Independent verification of the post-review numbers

**Date:** 2026-11-25
**Verifier:** independent subagent (`verifier`), separate from the analyst who produced
`analysis/supervisor_feedback_existing_data/`
**Mode:** read-only audit. Writes are confined to
`analysis/supervisor_feedback_existing_data/verification/`. No model, compiler, Pyright,
EvalPlus or test execution was performed. Python standard library only (no pandas, no numpy).
**Verdict:** all six requested targets reproduce from the raw records. 63 checks PASS,
1 EXPLAINED (a definitional split of the same numbers), 0 FAIL. No expectation was adjusted.
The deviations found are about how the counts should be *read*, not about whether they are correct.

---

## 1. Independence statement

* The computation code reads only the raw artifacts listed in §2. `v02_sensitivity.py`
  also opens the audit's derived CSVs, explicitly and only to compare against them in
  §6.1. I consulted the audit's scripts and tables beforehand to learn the frozen definitions
  (this is why the Pyright rule→group map and the feedback before-arm rule are spelled out in
  §3); no audit number is copied into any result, and every value in §4 is recomputed from raw
  rows.
* `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv` was used **only** to
  cross-check the candidate-key mapping (`sample_index → task_id:sha1:generator`): 0 mismatches in
  3,729 rows. It was not used as the source of any prediction, label or count.
* `sample_index` in `evaluation_results.jsonl` is only a position in the Phase-4 test list, so it
  has to be resolved before anything can be grouped. I rebuilt that list from
  `dataset_judge.jsonl` + `dataset_base.json` by re-implementing, in plain stdlib, the three
  functions that produce it (`select_records`, `apply_sampling`, `grouped_split`, seed 42,
  load 1.0, correct 1.0, validation 0.15, test 0.20). The rebuild is **validated**, not assumed:
  all 18,579 rows (12,078 train / 2,772 validation / 3,729 test, 563 tasks) match
  `sqj/revisao/a4_split_dump.json` row by row on `(task_id, sha1(code), levels)`.
* No project package was imported and no re-parsing of model responses was done; stored
  `predicted_levels` / `expected_levels` are taken as recorded.

## 2. Inputs (path, size/rows, sha256)

| Input | Rows | sha256 |
|---|---:|---|
| `data/results/evalplus/evaluation_results.jsonl` (86.1 MB) | 74,580 | `0983f945910550a54090f2e7f770834de9f4de64815edc3365c02c2892a17f3c` |
| `data/results/evalplus/dataset_base.json` | 6,193 | `0a85fdc4a0bc27304ba8dcb7b496abaa2fe1fa22e4bd1367bf50e90c0587b07e` |
| `data/results/evalplus/judge/dataset_judge.jsonl` (used to rebuild the split) | 18,579 | `487afa8da66827e03dea175c08b861935e6e02ecc6b37290b6e4e00dea454033` |
| `sqj/revisao/a4_split_dump.json` | 18,579 (3,729 test) | `3ee04312267589ca327889d9bad34fb9e3b7e9b73b8be015aa75ab5b581e327c` |
| `data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl` (18 detectors) | 22,374 | `98503069f94b5c54a44bc571e60c4cfa0afc2a74f11d5f307c90009fc1a76832` |
| `data/results/evalplus/phase7/classification_with_tools.jsonl` (2 hosted detectors) | 2,486 | `d3700f4e6d1a6d7541bdf78415857d753b7d90d6ef02462ed98e006089287460` |
| `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv` | 74,580 | `cdaff2a532d51b3d70bcdbeefb0acb1ff773810ad807558b638e4015ca25fbb5` |

## 3. Definitions used (fixed before computing; none adapted after seeing results)

* **Candidate:** `candidate_key = task_id:sha1(dataset_base code):generator`, 1,243 in the test
  split. The generator is required: 1,116 distinct `(task, sha)` pairs cover 1,243 candidates
  because 74 pairs were emitted byte-identically by more than one generator (201 candidates).
* **Replica:** one Phase-4 request. Every `(detector, candidate)` cell has exactly 3 replicas
  (histogram `{3: 24,860}`); they are the 3 Phase-2 rationale records of the same program, with
  3 distinct teachers. The 6 duplicate-label rows (`['functional','functional']`, all E2B) were
  treated as sets.
* **Per-label majority prediction:** label included iff present in ≥2 of the 3 replicas.
* **Binary alert:** ≥2 of the 3 replicas emitted a failure label
  (`syntax|runtime|functional`). Reference alert = reference label set intersects that set.
* **Reference:** label set stored for the candidate in the split dump (identical to the
  `expected_levels` field of all 74,580 evaluation rows: 0 mismatches).
  Candidate distribution: 900 `correct`, 247 `functional`, 54 `runtime`, 25 `functional|runtime`,
  17 `syntax` → 343 failing, 79 containing `runtime`.
* **Phase-4 "before" arm (feedback):** modal exact predicted set among the 3 replicas;
  `None` when the 3 sets are all distinct (19 cells, all in `glm-4.7-flash:latest` 11,
  `gpt-oss:20b` 7, `qwen3-coder:30b` 1).
* **Phase-7 "after" arm:** the single stored prediction for the cell; a cell is a missing
  response when `error` is truthy or the prediction is empty (the two criteria select the same
  6 cells).
* **Pyright cells:** Phase-7 `(detector, candidate)` cells with a non-empty
  `tool_feedback.pyright_diagnostics`. The 6 stored rule IDs were mapped to Pyright's own rule
  families: `reportUndefinedVariable → name_binding`, `reportArgumentType → call_argument`,
  `reportOperatorIssue → type_consistency`, `reportAttributeAccessIssue` and `reportIndexIssue →
  attribute_index`, `reportOptional* → optional_value`.
* **Informedness:** `J = TP/343 − FP/900`, aggregating the per-candidate majority alerts.

## 4. Results

### 4.1 Candidate-level anchors (target 1)

| Model | exact / 1,243 | alerts | alert TP | alert FP | alert FN | alert TN |
|---|---:|---:|---:|---:|---:|---:|
| `google/gemma-4-E4B-it` (base) | **575** | **875** | **319** | **556** | 24 | 344 |
| `trained/gemma-4-e4b-best` (accuracy) | **971** | 378 | **248** | **130** | 95 | 770 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | **915** | 495 | **278** | **217** | 65 | 683 |

Expected: 575 / 875 / 319 / 556; 971 / 248 / 130; 915 / 278 / 217. **PASS.**

Independent second path (no candidate grouping at all): because these are temperature-0 HF
detectors, their 3 replicas are byte-identical per candidate, so the row-level counts must be
exactly 3× the candidate counts. For the base: 1,725 exact rows = 3×575 and 2,625 alert rows =
3×875. The same holds for the two checkpoints (2,913 = 3×971; 2,745 = 3×915) and for all seven
deterministic detectors (0 candidates with differing replicas).

### 4.2 Informedness (target 2)

| Model | alert recall | FP/900 | J (exact) | expected |
|---|---:|---:|---:|---:|
| `google/gemma-4-E4B-it` | 0.930029 | 0.617778 | **0.312251** | ~0.312 |
| `trained/gemma-4-e4b-best` | 0.723032 | 0.144444 | **0.578588** | ~0.579 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 0.810496 | 0.241111 | **0.569385** | ~0.569 |
| `muse-glimmer:30b` | 0.588921 | 0.075556 | **0.513366** | ~0.513 |
| `gpt-oss:20b` | 0.629738 | 0.126667 | **0.503071** | ~0.503 |

The expected values are the exact values rounded to 3 decimals. **PASS.**

### 4.3 Runtime-only candidates × 14 general SLMs (target 3)

54 candidates whose reference set is exactly `{runtime}`; the 14 general SLMs are re-derived
from raw fields (`kind ∈ {ollama, gemma}` and ID not starting with `trained/`): 11 Ollama + 3 HF
Gemma; 54 × 14 = 756 judgments, none missing.

| Category | Judgments | Expected |
|---|---:|---:|
| runtime named | **147** | 147 |
| functional without runtime | **435** | 435 |
| only Correct | **152** | 152 |
| other (syntax-only) | 20 | — |
| empty prediction | 2 | — |
| other incl. empty | **22** | 22 (20 syntax + 2 empty) |

The 20 `other` judgments are all exactly `{syntax}`; the 2 empty predictions belong to
`qwen3-coder:30b` and `glm-4.7-flash:latest` on different candidates. The audit's own
`tables/rq1_runtime756.csv` stores `other = 20` and `empty = 2` as separate rows, so the
expected "22 (20 syntax + 2 empty)" is a sum of two of its rows. That is why this row is
**EXPLAINED** rather than PASS in the CSV, while each component is PASS.

### 4.4 Unanimity across the 14 general SLMs (target 4)

| State | Candidates | Reference-consistent | Expected |
|---|---:|---:|---:|
| unanimous all-alert | **98** | 84 reference failing | 98 (84) |
| unanimous all-silent | **69** | 65 reference exactly `{correct}` | 69 (65) |
| mixed alert | 1,076 | — | — |
| all 14 predict exactly `{correct}` | 69 | 65 exact | 69 (65) |
| all 14 predict the same set | **100** | 91 exact | 100 (91) |

Scored candidates 1,243. **PASS.** The all-silent and only-Correct counts coincide structurally:
no Phase-4 row anywhere stores an empty prediction (0 of 74,580), so "silent" can only mean
`{correct}`, and a per-label majority over three non-empty sets cannot be empty.

### 4.5 Feedback pairs (target 5)

| Quantity | Recomputed | Expected |
|---|---:|---:|
| attempted cells (1,243 × 20) | **24,860** | 24,860 |
| Phase-4 ties (3 distinct sets → no before) | **19** | 19 |
| missing Phase-7 responses | **6** | 6 |
| valid pairs | **24,835** | 24,835 |
| corrected (before wrong → after right) | **1,631** | 1,631 |
| regressed (before right → after wrong) | **1,896** | 1,896 |

Consistency: both_right 13,526 + both_wrong 7,782 + 1,631 + 1,896 = 24,835. All 24,860 Phase-7
rows resolve to a candidate key (0 unresolved, 0 duplicate cells). The 19 ties are entirely in
three stochastic detectors (glm 11, gpt-oss 7, qwen3-coder 1). The 6 missing responses are
`Mbpp/638` for five HF detectors and `Mbpp/260` for `muse-glimmer:30b`; all six store
`error=true` with an empty prediction, so counting "error" or "empty" gives the same 6.
**PASS.**

### 4.6 Pyright warning cells (target 6)

| Quantity | Recomputed | Expected |
|---|---:|---:|
| cells with a mapped diagnostic | **460** | 460 |
| matched (reference has runtime) | **140** | 140 |
| unsupported (reference has no runtime) | **320** | 320 |
| unique name_binding | **260** | 260 |
| unique call_argument | **100** | — |
| unique type_consistency | **40** | — |
| unique attribute_index | **40** | — |
| unique optional_value | **20** | — |
| unique-group total | 460 | — |

Every warning cell has exactly one group (no multi-group cells), so the five unique-group counts
sum to the 460 cells. Diagnostic totals: `reportUndefinedVariable` 320,
`reportArgumentType` 140, `reportOperatorIssue` 40, `reportAttributeAccessIssue` 20,
`reportIndexIssue` 20, `reportOptionalMemberAccess` 20 (560 diagnostics in 460 cells).
`List is not defined` appears in 200 cells. **PASS.**

Only `name_binding = 260` was stated as an anchor in the brief; the other four unique-group values
in the CSV are compared against the audit's `tables/rq3_pyright_groups.csv` and are labelled there
as such. They are agreement checks on that table, not independent anchors. The structural
identity (five counts summing to 460) is checked separately and holds.

## 5. Discrepancies, reconciliations and reading caveats

No numeric discrepancy with any stated expectation. The following points change how the numbers
should be read, and one of them (5.5) affects what can be inferred from the "460 cells".

1. **Target 3's "22" is 20 + 2 in the audit's own table.** Both components reproduce; only the
   row granularity differs. Marked EXPLAINED in the CSV.

2. **All-silent ≡ only-Correct (target 4).** 69/69 and 65/65 are the same candidates, not two
   independent agreements, because empty predictions do not occur. The table should not present
   them as two findings.

3. **Alert convention is only visible in tie cells.** "Binary majority of alerts" and
   "alert of the per-label majority" disagree in 9 of 24,860 cells, all of them Phase-4 tie
   cells. It moves no anchor; the only informedness model affected is `gpt-oss:20b`
   (J = 0.5031 frozen vs 0.5064 under the alternative). The frozen convention is the one that
   reproduces the expected 0.503, and it is the one stated in the analysis plan.

4. **The before-arm convention is not a source of divergence.** On the same 24,835 evaluable
   cells, "modal exact set" and "per-label majority" produce the identical transition table
   (1,631 corrected / 1,896 regressed / 13,526 both_right / 7,782 both_wrong); 0 non-tie cells
   differ between the two set definitions. So the reported comparison does not hinge on that
   choice.

5. **The 460 Pyright cells are 23 distinct tool outcomes replicated by the detector grid.**
   Pyright runs on the code, not on the detector: for all 1,243 candidates the
   `pyright_diagnostics` list is identical across all 20 detectors (0 candidates with
   detector-varying diagnostics). 460 = 23 candidates × 20 detectors; the 23 candidates split
   into 7 with reference runtime (→140 matched cells) and 16 without (→320 unsupported cells),
   and into 13/5/2/2/1 candidates for the five unique groups. Any inference from
   "460 cells / 140 matched" has an effective sample size of 23 code samples, not 460
   independent judgments. The expected numbers are arithmetically correct; they are not
   460 independent measurements.

6. **The candidate key needs the generator.** 201 of 1,243 candidates sit in 74 `(task, sha)`
   collision groups. Using `task:sha` alone would merge them (1,116 units) and quietly change
   denominators; every count here uses the three-part key. For the deterministic detectors this
   does not change predictions (identical code and prompt), but it does change candidate
   multiplicity, so the 1,243 denominator must be stated.

7. **6 stored predictions contain a duplicated label** (`['functional','functional']`, only
   `google/gemma-4-E2B-it`). Set semantics (used everywhere in this verification and by the
   audit) deduplicates them; no target is affected.

8. **Out-of-scope observation for the lead.** `AGENTS.md` says the paired RQ3 analysis uses
   3,726 valid rows because three CUDA-OOM indices are invalid in all five compared conditions.
   In this frozen `evaluation_results.jsonl` no row has an empty prediction (0/74,580) and there
   is no error field, so those three invalid indices are not observable here. Nothing in the six
   targets depends on it, but the 3,726-row statement should be checked against whatever artifact
   it came from before it is repeated.

## 6. Cross-checks against the audit's derived tables (not used as inputs)

### 6.1 Agreement

| Value | Mine | Derived CSV |
|---|---|---|
| base exact | 0.4625905 | 0.462591 (`rq1_metrics_ci.csv`, 6 dp) |
| base J | 0.3122514 | 0.312251 (`rq2_informedness.csv`) |
| accuracy-ckpt J | 0.5785876 | 0.578588 |
| weighted-ckpt J | 0.5693845 | 0.569385 |
| muse J | 0.5133657 | 0.513366 |
| gpt-oss J | 0.5030709 | 0.503071 |
| runtime756 | 147/435/152, other 20, empty 2 | same (`rq1_runtime756.csv`) |
| unanimity | 98/84, 69/65, 69/65, 100/91 | same (`rq1_unanimity.csv`) |
| pyright | 460/140/320, 260/100/40/40/20 | same (see §4.6; `rq3_pyright_groups.csv`) |

### 6.2 Not recomputed (outside the brief)

Bootstrap CIs (`rq1_metrics_ci.csv`, `rq2_*`, `rq3_feedback_ci.csv`), decision-cost curves,
one-response sensitivity, and the task-level resampling are not part of the six targets and were
not recomputed. Nothing here validates or invalidates those intervals.

## 7. Commands and artifacts

Run from the repository root with the system Python (no virtualenv, no project imports):

```bash
python3 analysis/supervisor_feedback_existing_data/verification/v00_split_map.py
python3 analysis/supervisor_feedback_existing_data/verification/v01_recompute.py
python3 analysis/supervisor_feedback_existing_data/verification/v02_sensitivity.py
python3 analysis/supervisor_feedback_existing_data/verification/v03_invariants.py
python3 analysis/supervisor_feedback_existing_data/verification/v04_edge_cases.py
python3 analysis/supervisor_feedback_existing_data/verification/v05_emit_checks.py
```

Total runtime under 2 s per script; peak memory well under 1 GB (the two phase-7 files are read
twice in `v01`).

| Artifact | Content |
|---|---|
| `verification/verification-checks.csv` | 64 checks: `check,value,expected,status,note` (63 PASS, 1 EXPLAINED) |
| `verification/v00_split_map.py` | rebuild of the Phase-4 test order, validated against `a4_split_dump.json` |
| `verification/v01_recompute.py` | the six targets from raw records |
| `verification/v02_sensitivity.py` | aggregation-convention sensitivity + cross-check vs derived CSVs |
| `verification/v03_invariants.py` | row-level ×3 determinism invariants, roster derivation, reference counts, Phase-7 coverage |
| `verification/v04_edge_cases.py` | tie/missing-row accounting, alternative before-arm |
| `verification/v05_emit_checks.py` | builds the checks CSV from the computed JSON |
| `verification/artifacts/split_map.csv` | `sample_index,task_id,candidate_sha,generator,expected_levels,judge_model` (3,729 rows) |
| `verification/artifacts/recomputed.json` | every number in §4 (authoritative) |
| `verification/artifacts/invariants.json` | determinism invariants and population counts |
| `verification/artifacts/sensitivity.json` | convention sensitivity and derived-table cross-check |
| `verification/artifacts/edge_cases.json` | 19 ties, 6 missing responses, alternative transitions |

## 8. Bottom line

The candidate-level anchors, the five informedness values, the 756-judgment reconciliation, the
unanimity counts, the 24,860-pair feedback bookkeeping, and the 460-cell Pyright decomposition
all reproduce exactly from the raw JSONL/JSON records. The recomputation was done on a separate
code path (stdlib only, rebuilt split, independent grouping), and the audit's derived CSVs agree
where they can be compared. The one thing that must not be carried into prose as-is is the
independence of the 460 Pyright cells (§5.5): the count is exact, but it is 23 tool outcomes
observed through 20 detectors.
