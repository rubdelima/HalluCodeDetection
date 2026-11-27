# A06 — Cross-detector shared blind spots and consensus (RQ1)

**Status:** descriptive evidence only. No causal claim is made about why a
detector or a generator failed; the analysis counts how often the same fixed
program is missed by the same detector roster. No model calls, no network.

**Machine-readable outputs:** `A06-consensus-distribution.csv`,
`A06-shared-blindspots.csv`, `A06-disagreement-cases.csv`,
`A06-task-concentration.csv`, `A06-case-nominations.csv`.
**Script:** `analysis/rq1_evidence_investigation/scripts/A06_consensus.py`.
**Inputs:** `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv`
(74,580 detector rows) and
`analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv`
(1,243 candidates).

---

## 1. Unit, cohort and rosters

**Candidate unit is `candidate_key` = `task_id:sha:generator_model`.** It is
unique (1,243 values) and is the only identifier used here. `candidate_id` is
**not** used: it has 1,116 values because it merges byte-identical programs
from different generators (201 candidates are flagged `candidate_id_collision`;
74 code hashes are shared by more than one candidate). Re-keying to
`candidate_id` would silently merge 127 candidate rows and would make one
generator's program stand in for another's.

**Cohort `DETECTION_MATCHED_1243`:** 1,243 held-out candidates = 113 tasks × 11
local generators, exactly one candidate per (task, generator) pair. Every one
of the 20 detectors has a judgment for every candidate: 20 × 3 replicas ×
1,243 = 74,580 rows, with no row carrying `invalid_output` and no candidate
listed in `detectors_missing` (`detectors_missing = none` for all 1,243;
`n_detectors_covered = 20` for all 1,243). Three replica rows per
(detector, candidate) are complete (`rationale_index` 0/1/2).

Reference label sets (`reference_labels`, candidate level):

| reference set | candidates |
|---|---:|
| `correct` | 900 |
| `functional` | 247 |
| `runtime` | 54 |
| `functional|runtime` | 25 |
| `syntax` | 17 |
| **total** | **1,243** |

Parent-class positives used below: **syntax 17, runtime 79, functional 272**
(the 25 `runtime+functional` candidates count in both), correct 900. Correct is
reported as a contrast class, not as an error class.

**Roster `RQ1_GENERAL_16` (N = 16), explicitly:**

| role | detectors |
|---|---|
| general local (11) | `gpt-oss:20b`, `gemma3:4b`, `qwen2.5-coder:7b`, `gemma4:31b`, `muse-glimmer:30b`, `qwen3.8:27b`, `devstral-small-2:24b`, `qwen2.5-coder:32b`, `qwen3-coder:30b`, `glm-4.7-flash:latest`, `ornith-1.5:35b` |
| general HF Gemma (3) | `google/gemma-3-4b-it`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` |
| hosted (2) | `deepseek-v4.1-flash`, `mimo-v2.6-flash` |

**Roster `ALL_20` (N = 20)** = the 16 above plus the four fine-tuned conditions
`trained/gemma-4-e4b-best`, `trained/gemma-4-e4b-balanced-macro-f1-best`,
`trained/gemma-4-e4b-weighted-macro-f1-best`,
`trained/gemma-4-e4b-balanced-accuracy-retrained`. The N = 20 table is a
sensitivity check, not the RQ1 roster.

`mimo-v2.6-flash` is the only MiMo condition in the data; MiMo V2.5 is not
present and is not used.

---

## 2. Replica reduction

Each (detector, candidate) group has exactly 3 rows with identical task, code
and prompt but not always identical output. Of 24,860 groups:

| replica pattern | groups |
|---|---:|
| all 3 label sets identical | 24,095 |
| exactly 2 distinct label sets | 746 |
| 3 distinct label sets (no set majority) | 19 |

The 19 set-level ties come from `glm-4.7-flash:latest` (11),
`gpt-oss:20b` (7) and `qwen3-coder:30b` (1); they are listed row by row in
the `set_tie_group` block of `A06-consensus-distribution.csv`. Label-level
flips are more common than set-level ties: syntax 149 groups, runtime 171,
functional 612, correct 537 (a group may flip more than one label).

**Primary candidate-level judgment:** per-label majority of the 3 replicas (a
label is present if at least 2 replicas contain it). Because each label is
binary, a majority always exists; the 19 no-majority *set* groups are therefore
reported as a separate `tie` category and do not break the denominator. Two
sensitivity variants are carried in the distribution CSV: `all3` (a label
counts only if all 3 replicas contain it) and `any` (a label counts if any
replica contains it). The variants change the primary no-detection counts by at
most 8 candidates (N = 16): runtime k = 0 is 32 under majority, 35 under all3
and 27 under any; correct k = 0 is 6, 13 and 5 respectively; syntax and
functional k = 0 are unchanged.

**Prediction hygiene (kept, not repaired):** 13 rows in 5 groups predict
`correct` together with an error label (`correct|functional`); they are valid
multilabel predictions and fail the exact-set test but still count for the
functional containment test. Three rows in one group (a fine-tuned detector,
therefore N = 20 only) predict the off-vocabulary label `range` and fail every
exact test. Six rows in 2 groups store a duplicated `functional` token; set
semantics collapses the duplicate. No row was dropped or relabelled.

---

## 3. Definitions used in every table

- **k (contains class):** number of eligible detectors whose candidate-level
  label set contains the reference parent class, for a candidate that truly has
  that class. Over-prediction on other candidates does not enter k; k is a
  multilabel *detection* count, not precision.
- **k (exact labelset):** number of eligible detectors whose predicted set
  equals the reference set exactly (`P == Y`).
- **No/partial/all detection:** k = 0, 0 < k < N, k = N, reported with counts
  and shares over the class's true-positive candidates.
- **Task-level detection fraction:** for a task and class, the share of that
  task's class-positive candidates with k ≥ 1. Each task contributes at most
  11 candidates.
- **Discordance:** `|k − N/2|`; 0 means the roster splits exactly in half on
  one fixed program.
- **Permissiveness:** mean number of non-`correct` labels predicted per
  candidate over the 1,243 candidates. Most permissive = `gemma3:4b` (0.834);
  most conservative = `muse-glimmer:30b` (0.235).

All tables below: cohort `DETECTION_MATCHED_1243`; script
`A06_consensus.py`; inputs `canonical_rq1_rows.csv` +
`canonical_rq1_candidates.csv`. N is stated per table.

---

## 4. Candidate-level k distribution, N = 16

Counts of candidates at each k (columns k = 0 … 16), RQ1 general roster.

| class (positives) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| syntax (17) | 0 | 2 | 0 | 0 | 0 | 2 | 3 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| runtime (79) | 32 | 12 | 7 | 5 | 6 | 3 | 1 | 2 | 4 | 1 | 1 | 2 | 1 | 2 | 0 | 0 | 0 |
| functional (272) | 2 | 7 | 9 | 4 | 14 | 8 | 13 | 11 | 22 | 21 | 14 | 26 | 21 | 14 | 25 | 19 | 42 |
| correct (900) | 6 | 22 | 16 | 21 | 52 | 42 | 43 | 43 | 45 | 58 | 86 | 83 | 76 | 86 | 75 | 81 | 65 |
| exact labelset (1,243) | 46 | 42 | 35 | 29 | 66 | 52 | 62 | 60 | 62 | 84 | 97 | 109 | 103 | 103 | 100 | 103 | 90 |

The same table for N = 20 and for the `all3` / `any` variants is in
`A06-consensus-distribution.csv` (`block = k_histogram`).

Observations that the counts support:

- **Syntax has no all-miss and no all-detect candidate** at N = 16: every
  syntax-positive program is caught by at least one detector, none by all 16,
  and the distribution is spread from k = 1 to k = 15.
- **Runtime is the shared blind spot:** 32 of 79 runtime-positive programs
  (40.5%) are labelled runtime by **no** detector; no runtime-positive program
  is labelled runtime by all 16 (maximum k = 13).
- **Functional is the opposite:** only 2 of 272 (0.7%) are all-miss, 42 (15.4%)
  are all-detect, and the bulk sits between k = 7 and k = 16.
- **Correct candidates are usually recognised** (k ≥ 10 for 552 of 900), but 6
  correct candidates (0.7%) are labelled correct by none of the 16 detectors.
- **Exact labelset is much rarer than class containment:** 46 of 1,243 (3.7%)
  have no exact match, 90 (7.2%) have all 16 exact.

---

## 5. No-detection / partial / all-detection shares

| N | class (positives) | no detection (k=0) | partial (0<k<N) | all detection (k=N) |
|---:|---|---:|---:|---:|
| 16 | syntax (17) | 0 (0.0%) | 17 (100.0%) | 0 (0.0%) |
| 16 | runtime (79) | 32 (40.5%) | 47 (59.5%) | 0 (0.0%) |
| 16 | functional (272) | 2 (0.7%) | 228 (83.8%) | 42 (15.4%) |
| 16 | correct (900) | 6 (0.7%) | 829 (92.1%) | 65 (7.2%) |
| 16 | exact labelset (1,243) | 46 (3.7%) | 1,107 (89.1%) | 90 (7.2%) |
| 20 | syntax (17) | 0 (0.0%) | 17 (100.0%) | 0 (0.0%) |
| 20 | runtime (79) | 27 (34.2%) | 52 (65.8%) | 0 (0.0%) |
| 20 | functional (272) | 2 (0.7%) | 232 (85.3%) | 38 (14.0%) |
| 20 | correct (900) | 5 (0.6%) | 830 (92.2%) | 65 (7.2%) |
| 20 | exact labelset (1,243) | 41 (3.3%) | 1,113 (89.5%) | 89 (7.2%) |

Adding the four fine-tuned detectors changes the no-detection count by −5 for
runtime, −5 for exact labelset, −1 for correct, and by 0 for syntax and
functional. It does not create a single all-detect runtime or syntax candidate.
The roster therefore does not remove the runtime shared blind spot; it only
trims it from 40.5% to 34.2%.

---

## 6. Exact labelset versus "recognised Runtime"

Exact-set matching by reference class (N = 16):

| reference set (n) | mean k (exact) | k = 0 | k = 16 |
|---|---:|---:|---:|
| `correct` (900) | 10.09 | 6 | 65 |
| `functional` only (247) | 10.38 | 0 | 25 |
| `syntax` (17) | 7.47 | 0 | 0 |
| `runtime` only (54) | 1.96 | 23 (42.6%) | 0 |
| `runtime|functional` (25) | 0.84 | 17 (68.0%) | 0 |

**Runtime is often "recognised" as a label but almost never with the right
co-occurring set.** For the 54 runtime-only candidates, the mean number of
detectors that include runtime is 3.04 (19/54 have none), but the mean number
that output exactly `{runtime}` is 1.96 (23/54 have none). For the 25
`runtime+functional` candidates, the mean number including runtime is 1.88 and
including functional is 6.44, while the mean number reproducing the exact
`{runtime, functional}` set is 0.84; 17 of 25 such candidates have **no**
detector with the exact set, and none has all 16.

Cell-level predictions (N = 16, majority) sharpen the point:

| reference set | cells | contains both | runtime only/extra | functional only/extra | correct only | other |
|---|---:|---:|---:|---:|---:|---:|
| runtime only (54×16) | 864 | 58 | 106 | 500 | 178 | 22 |
| runtime+functional (25×16) | 400 | 21 | 26 | 140 | 202 | 11 |

For runtime-only programs the dominant substitution is `functional`; for the
co-occurring programs half the cells (202/400) collapse to `correct`. This is
consistent with the documented prompt-precedence caveat (a lower-level error
"should only be classified as a syntax error" and the reference keeping
runtime and functional co-occurring), and it means runtime exact-match numbers
must not be read as pure runtime understanding. The canonical rows contain no
per-cell rationale text, so the mechanism behind each substitution is
**NOT OBSERVABLE** here.

---

## 7. Task-level concentration

| class | positives | tasks with positives | tasks with ≥1 all-miss | all-miss candidates | top-1 task share of misses | top-5 task share | Spearman(n_pos, n_blind) | tasks with all positives detected ≥1 | tasks with all positives detected by all 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| syntax | 17 | 16 | 0 | 0 | — | — | n/a (no variance) | 16 | 0 |
| runtime | 79 | 31 | 12 | 32 | 15.6% (HumanEval/163, 5) | 62.5% | 0.848 | 19 | 0 |
| functional | 272 | 65 | 1 | 2 | 100% (Mbpp/427, 2) | 100% | 0.210 | 64 | 4 |
| correct | 900 | 107 | 6 | 6 | 16.7% (1 each) | 83.3% | −0.208 | 101 | 0 |

**Blind spots are task-concentrated, and for runtime they co-move with the
number of failing candidates in the task.** Runtime misses occupy 12 of 31
tasks with runtime positives, but those 12 tasks hold all 32 misses; the top
task (HumanEval/163) contributes 5, and five tasks contribute 62.5%. The rank
correlation between the number of runtime-positive candidates in a task and
the number of runtime all-misses is 0.848, so tasks with many runtime failures
are also the tasks where the whole roster fails. Functional blindness is the
opposite shape: exactly one task (Mbpp/427, 11 functional positives) contains
both functional all-misses, and 64 of 65 tasks have every functional positive
detected by at least one detector. Syntax has no task-level blind spot.

The per-task rows (n positives, n detected by ≥1, n detected by all, mean k,
blind rate, generators involved) are in `A06-task-concentration.csv`; the
task-fraction bucket counts are in the `task_detection_fraction` block of the
distribution CSV. Across the three error classes together, 343 error
candidates sit in 77 tasks; 21 candidates in 8 tasks have every true error
class missed by all 16 detectors.

---

## 8. Shared blind spots: what the misses look like

| class | all-miss candidates | tasks | candidates in tasks with ≥2 blind generators | distinct generators among misses | byte-identical programs among misses | dominant predicted set |
|---|---:|---:|---:|---:|---:|---|
| syntax | 0 | 0 | — | — | — | — |
| runtime | 32 | 12 | 29 (9 tasks) | 11 | 0 (32 distinct sha) | `{functional}` for 16; `{correct}` for 16 |
| functional | 2 | 1 | 2 (1 task) | 2 | 0 (2 distinct sha) | `{correct}` for 2 |

The runtime blind spot is a **label-substitution** pattern, not silence: every
one of the 32 missed runtime programs is labelled something by all 16
detectors, and the modal label set is `functional` for 16 programs and
`correct` for the other 16. The two functional misses (both in `Mbpp/427`, from
`ornith-1.5:35b` and `qwen2.5-coder:32b`) are also called `correct` by all 16.
The full per-candidate rows, including task-level blind counts and each
generator's blind rate, are in `A06-shared-blindspots.csv`.

**Shared task difficulty versus duplicate program text.** The 32 runtime misses
are 32 distinct code hashes from 11 generators; in 9 of the 12 tasks at least
two different generators contributed a missed candidate, and 29/32 misses sit
in those multi-generator tasks. Since no two of these misses share a hash,
this is not one program duplicated across generators. It is a task-level
pattern in which independently generated programs fail together and the fixed
detector roster misses them together.

---

## 9. Maximal disagreement

Candidates with 0 < k < 16 and their distance from the half-split (N = 16);
the top rows per class:

| class | candidate | task | generator | reference | k16 | k20 | detections |
|---|---|---|---|---:|---:|---|
| syntax | `HumanEval/112:5bc783b7…:ornith-1.5:35b` | HumanEval/112 | ornith-1.5:35b | syntax | 8 | 8 | 8 of 16 |
| syntax | `HumanEval/159:3d72cac7…:ornith-1.5:35b` | HumanEval/159 | ornith-1.5:35b | syntax | 7 | 8 | 7 of 16 |
| runtime | `HumanEval/130:837e40c9…:devstral-small-2:24b` | HumanEval/130 | devstral-small-2:24b | runtime | 8 | 12 | 8 of 16 |
| runtime | `Mbpp/160:8693a44a…:qwen2.5-coder:32b` | Mbpp/160 | qwen2.5-coder:32b | functional\|runtime | 8 | 9 | 8 of 16 |
| functional | `HumanEval/151:83ddd198…:muse-glimmer:30b` | HumanEval/151 | muse-glimmer:30b | functional | 8 | 8 | 8 of 16 |
| functional | `Mbpp/160:15de9911…:ornith-1.5:35b` | Mbpp/160 | ornith-1.5:35b | functional | 8 | 8 | 8 of 16 |
| exact | `HumanEval/103:0c7697b6…:qwen3.8:27b` | HumanEval/103 | qwen3.8:27b | correct | 8 | 10 | 8 of 16 |

`A06-disagreement-cases.csv` contains every 0 < k < 16 candidate for the three
error classes (syntax 17, runtime 47, functional 228), ranked by closeness to
the half-split. All 302 rows name the detecting detectors
(`detected_detectors`) and the non-detecting ones (`undetected_detectors`);
the table above shows only the counts for width. The exact-labelset block
lists the 10 most split candidates overall. The pool sizes
(`eligible_0_lt_k_lt_16`) are repeated on every row.

---

## 10. Roster sensitivity: dropping the most permissive and most conservative detector

N = 16 baseline, then N = 15 with one detector removed. Counts are k = 0
candidates over the class's positives.

| class (positives) | baseline | exclude `gemma3:4b` (most permissive) | exclude `muse-glimmer:30b` (most conservative) | worst single exclusion in the full leave-one-out |
|---|---:|---:|---:|---|
| syntax (17) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (any detector) |
| runtime (79) | 32 (40.5%) | 32 (40.5%) | 33 (41.8%) | 36 (45.6%), `gpt-oss:20b` |
| functional (272) | 2 (0.7%) | 4 (1.5%) | 2 (0.7%) | 4 (1.5%), `deepseek-v4.1-flash` or `gemma3:4b` |
| correct (900) | 6 (0.7%) | 6 (0.7%) | 12 (1.3%) | 13 (1.4%), `deepseek-v4.1-flash` |
| exact labelset (1,243) | 46 (3.7%) | 49 (3.9%) | 54 (4.3%) | 54 (4.3%), `muse-glimmer:30b` |

The full 16-detector leave-one-out table is in the `leave_one_out` block of the
distribution CSV.

**How the roster choice changes the conclusion.** Dropping the most permissive
detector does not move runtime blindness at all and nearly doubles the
functional all-miss count (2 → 4, still under 2%); it therefore cannot be the
explanation for the 40% runtime blind spot. Dropping the most conservative
detector raises runtime blindness by one candidate and doubles correct-class blindness
(6 → 12) and exact-set blindness (46 → 54), so the exact-set and correct-class
figures depend materially on keeping `muse-glimmer:30b`. Across
all 16 leave-one-out removals, runtime k = 0 stays between 32 and 36 of 79
(40.5%–45.6%), syntax stays at 0, and functional stays at 2–4 of 272. The
runtime shared blind spot persists under roster choice; the exact-set
level ranges from 46 to 54 candidates (3.7%–4.3%), a relative shift of about 17%.

---

## 11. Generator-level and detector-level units are not interchangeable

Two different units appear in this analysis and must not be merged:

1. **One candidate, many detectors.** A discordant row (e.g. k = 8 of 16 on
   `HumanEval/130`) is one fixed program that half the roster labels runtime
   and half does not. It says nothing about other generators.
2. **One task, several independent generations.** A task such as
   `HumanEval/163` contributes 5 runtime-positive candidates from 5 different
   generators, all missed by all 16 detectors. That is not "16 detectors
   misjudging one program"; it is five independently generated programs
   failing on one task while the roster shares the same blind spot.

The cohort is one candidate per (task, generator), so the second pattern is
visible only when counting distinct generators per task. `A06-shared-blindspots.csv`
carries `task_n_distinct_blind_generators`, `task_n_distinct_blind_shas`,
`generator_blind_n` and `generator_blind_rate` for this reason. A task with
several generators failing identically is evidence about task difficulty, not
about a single detector–program interaction.

---

## 12. Caveats and limits

- **Descriptive only.** No confidence interval, hypothesis test or causal
  decomposition is claimed. The one rank correlation (0.848) is reported as a
  descriptive association between per-task counts.
- **Detector consensus is not independent evidence.** Several detectors are
  variants of the same model family (`gemma3:4b` vs `google/gemma-3-4b-it`;
  `gemma4:31b` vs the Gemma-4 small models; the four fine-tuned rows share a
  base). Agreement or disagreement among them cannot be treated as independent
  judgments.
- **Reference labels carry protocol caveats** (A02): 17 of 79 runtime positives
  are timeouts with no stored failing input, and 3 of the 17 syntax positives
  are parser-contract recoveries rather than grammar errors. Runtime recall and
  syntax exactness therefore mix phenomena; the per-candidate rows keep the
  reference label so a reader can exclude those candidates.
- **The detector sees raw fenced text while the reference was computed on
  normalised code** (55.03% of cohort candidates contain fences, per A02).
  Syntax prediction is not a pure grammar judgment.
- **Cross-replica stability is high but not perfect** (765 groups show at least
  one label flip), so a single replica would overstate precision. The majority
  rule is used; the `all3`/`any` variants bound the effect.
- **19 set-level ties** are reported separately; with per-label majority they
  resolve and affect at most a handful of k counts.
- **Small class:** syntax has 17 candidates, so a single candidate moves the
  syntax share by 5.9 percentage points. No percentage for syntax should be
  read as precise.

**NOT OBSERVABLE from these artifacts:** the per-detector rationale text or
decision path for any single program (the canonical rows store only parser
flags and response lengths); the failing input or trace behind the 17 timeout
runtime positives; whether a reference label is the "true" defect beyond the
EvalPlus-derived suite; and any per-token or prompt-sensitivity decomposition
of a detector's decision.

---

## 13. Files, checks and reproduction

| file | rows | content |
|---|---:|---|
| `A06-consensus-distribution.csv` | 849 | k histograms (N=16, N=20; majority/all3/any), detection shares, exact-by-reference, task-fraction buckets, runtime co-occurrence, leave-one-out and roster sensitivity, data-quality and 19 tie groups |
| `A06-shared-blindspots.csv` | 34 | every candidate with k = 0 for an error class, with task/generator/sha context and the dominant predicted sets |
| `A06-disagreement-cases.csv` | 302 | every 0 < k < 16 candidate for syntax/runtime/functional (ranked by half-split) plus the 10 most split exact-labelset candidates |
| `A06-task-concentration.csv` | 565 | per task × class and per task × any-error counts, detection rates and generators |
| `A06-case-nominations.csv` | 19 | A07 input: 10 strata (unanimous misses, high disagreement, all-detect contrasts) with eligible/selected counts; the syntax unanimous-miss stratum is empty and recorded as such |

Integrity checks executed by the script (all passed): 74,580 rows; 20
detectors; 3,729 rows per detector; 24,860 groups of exactly 3 replicas; 1,243
unique `candidate_key`; 113 tasks; 11 generators; 20 detectors covered for
every candidate; zero `invalid_output`; `candidate_key` decomposes exactly into
`task_id:sha:generator_model`; row-level `expected_labels` agrees with the
candidate-level `reference_labels` for all 1,243 candidates.

Reproduce with:

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A06_consensus.py
```

The script writes all six outputs, asserts every count above, and prints the
machine summary used to build the tables in this file.
