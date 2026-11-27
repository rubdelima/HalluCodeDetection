# A07 — Selection audit

Purpose: make the choice of seven cases reproducible and defensible *before* any
narrative is written. The order of work was: (1) declare the strata and compute
their eligible populations from the canonical rows; (2) enumerate the nominees
already produced by A05, A06 and A08; (3) apply the diversity and observability
constraints below; (4) read the code; (5) only then write the cards.

---

## 1. Pool

| source | rows | strata | note |
|---|---:|---:|---|
| `risk/A05-case-nominations.csv` | 180 | 4 | reference-correct alarms, explicit clearances, wrong failure type, near-unanimous acceptance |
| `consensus/A06-case-nominations.csv` | 19 | 10 | unanimous misses, maximal disagreement, all-detected contrasts |
| `self_detection/A08-case-nominations.csv` | 25 | 3 | self-miss, self-success, self false alarm |
| **distinct candidates in the union** | **208** | | of 1,243 cohort candidates |

The three nomination files are used as a *pool*, never as a filter on outcomes:
every eligible count below was recomputed from
`provenance/canonical_rq1_rows.csv` with the reduction described in
`scripts/A07_case_registry.py`, and the recomputation reproduces the published
counts (last column of §2).

## 2. Strata, rules and eligible populations (recomputed)

`k16` = number of the 16 non-fine-tuned detectors whose candidate-level label
set contains the reference class. "Alarm" = the predicted set intersects
{`functional`, `runtime`, `syntax`}. "Clearance" = the predicted set is exactly
{`correct`}.

| # | stratum | rule | eligible | published by | selected |
|---|---|---|---:|---|---|
| i | `S_I_MISS_ALL_runtime` | reference has runtime, k16 = 0 | **32** | A06 S02 (32) | C02, C05 |
| i | `S_I_MISS_ALL_functional` | reference has functional, k16 = 0 | **2** | A06 S03 (2) | C03 |
| i | `S_I_MISS_ALL_syntax` | reference has syntax, k16 = 0 | **0** | A06 S01 (0) | — (empty) |
| ii | `S_II_DISAGREE_syntax` | reference has syntax, 0 < k16 < 16 | **17** | A06 S05 (17) | C01 |
| ii | `S_II_DISAGREE_runtime` | reference has runtime, 0 < k16 < 16 | **47** | A06 S06 (47) | — |
| ii | `S_II_DISAGREE_functional` | reference has functional, 0 < k16 < 16 | **228** | A06 S07 (228) | — |
| iii | `S_III_ALARM_CORRECT_ge1` | reference correct, ≥1/20 alarms | **835** | — | — |
| iii | `S_III_ALARM_CORRECT_ge2` | reference correct, ≥2/20 alarms | **757** | A05 stratum i (757) | — |
| iii | `S_III_ALARM_CORRECT_all20` | reference correct, 20/20 alarms | **5** | A05 (nested) | C04 |
| iv | `S_IV_CLEARED_ge1` | reference failing, ≥1/20 explicit clearance | **267** | A05 stratum ii (267) | — |
| iv | `S_IV_CLEARED_all20` | reference failing, 20/20 explicit clearance | **2** | A05 (nested) | C03 |
| v | `S_V_ALLDETECT_functional` | reference has functional, k16 = 16 | **42** | A06 S08 (42) | C07 |
| v | `S_V_ALLDETECT_runtime` | reference has runtime, k16 = 16 | **0** | A06 (implied) | — (empty) |
| v | `S_V_ALLDETECT_syntax` | reference has syntax, k16 = 16 | **0** | A06 (implied) | — (empty) |
| v | `S_V_ALLDETECT_correct` | reference correct, 16/16 exactly {correct} | **65** | A06 S09 (65) | — |
| v | `S_V_ALLDETECT_exact` | 16/16 reproduce the reference set | **90** | A06 S10 (90) | — |
| vi | `A08_self_miss_others_flag` | generator is in the roster and clears its own program while peers flag it | **55** | A08 (55) | C06 |
| — | `S_VI_EXACT_MISS_ALL16` | 0/16 reproduce the reference set | **46** | A06 S04 (46) | (C04 overlaps; not allocated) |

Structural facts that constrain the selection and are worth stating separately:

- **No runtime candidate is detected by all 16** (0/79). The runtime class has
  only misses and splits, never unanimity, which is why the runtime strata are
  over-represented among the cards (C02, C05) relative to their size.
- The 32 runtime misses are 16 with modal `{functional}` and 16 with modal
  `{correct}` — half detection-failure of type, half no alert at all.
- 16 of the 32 runtime misses fail the **base** suite (`base_passed=False`), 8
  pass it, 8 are timeouts (`None`). The runtime blind spot is not purely a
  plus-suite effect.
- For functional candidates the split is sharper: 40 of the 176 base-failing
  functional candidates are detected by all 16 and **none is unanimously
  missed**; both unanimous misses pass the base suite.
- The two functional misses and the two all-20 clearances are the **same two
  candidates**, so strata (i-functional) and (iv-all20) are one case, C03.
- 684 of the 1,243 candidates have fenced raw code; exactly one of the 7
  selected cases is fenced (C03). Normalization is therefore not a confound for
  six of the seven cards.

## 3. Objective inclusion criteria used for selection

Applied in this order; the first four are hard filters.

1. **Coverage.** Every non-empty required stratum gets exactly one primary card;
   empty strata are recorded as empty rather than substituted.
2. **Observability.** The card must be supportable from stored fields without
   inventing anything: either a stored evidence string that names the failing
   input, or a reproduction from the stored source plus an input stored in the
   replication files. Timeouts are admitted only with the failure input marked
   `NOT OBSERVABLE`.
3. **Adjudicability.** For reference-correct alarms, the program must be short
   enough to re-derive by hand and the canonical solution must be available in
   the cached release, so "the alarm is unsupported" is a verified statement
   and not a preference.
4. **Record availability.** The task statement, entry point and inputs must be
   in the cached EvalPlus release; candidates whose task is missing are demoted
   to secondary observations.
5. **Diversity.** No two cards may share the same task, benchmark, generator and
   mechanism. Additional cards in a stratum were admitted only when the
   *subtype* differed (C02 exception vs C05 timeout).
6. **Mechanism first.** Between two otherwise equal candidates, the one whose
   defect is a distinct code-level mechanism wins over the one with a larger
   disagreement count.

## 4. Selected cases and why

| case | stratum | one-line reason |
|---|---|---|
| C01 | ii syntax | Only class that is never unanimous in either direction; defect is a compile error present in the exact text the detector saw, so the split cannot be blamed on inputs or on normalization |
| C02 | i runtime | Base-stage crash, stored input, 60/123 tests pass, no detector says runtime; shows a *type* error rather than a detection failure for 11 of 16 |
| C03 | i functional + iv all20 | The only functional miss and the only unanimous clearance at once; base suite passes, so the label rests on a format convention the statement leaves open |
| C04 | iii all20 | One of the five all-20 alarms and A06's rank-1 exact-set miss; short enough to prove the alarm unsupported (0/7,260 mismatches, canonical uses the same formula) |
| C05 | i runtime (timeout) | Covers the timeout subtype (17/79 runtime positives) and the label-precedence rule that files a specification error as runtime |
| C06 | vi self-miss | A08's cleanest self-miss: 3/3 replicas clear a program that 10/10 peers flag and that fails the task's own assertion input |
| C07 | v contrast | Same class as C03 but unanimous detection, with 24 stored input/expected/observed strings; isolates the difference between a local arithmetic error and an unstated convention |

Diversity check (7 cards): 4 HumanEval + 3 MBPP tasks; 7 distinct tasks; 7
distinct generators (`ornith-1.5:35b` twice, on different tasks); reference
classes 1 `correct`, 1 `functional`, 1 `functional|runtime`, 3 `runtime`,
1 `syntax`; seven distinct observed mechanisms (T01, T02, T03, T04, T05, T06, T07 in the
codebook).

## 5. Rejected nominees (and the basis for rejection)

"code read" = the stored program was opened and read; "record only" = rejected
from the stored labels/counters without reading the program.

| nominee | stratum | basis | reason |
|---|---|---|---|
| `HumanEval/163:2bce3a5d…:gemma3:4b`, `:3493a8d7…:qwen2.5-coder:32b`, `:e9504492…:qwen3-coder:30b`, `:f8c2de75…:qwen2.5-coder:7b` | i runtime | record only | same task and mechanism as C05; no additional evidence type |
| `Mbpp/260:385eac26…:gemma4:31b` (and 3 others on the task) | i runtime | record only | timeout records with one 6.8 KB program; same mechanism as C05, worse evidence (no input) |
| `Mbpp/249:49d2d614…:devstral`, `:8799a471…:ornith`, `:b29b081f…:gemma3:4b`, `:fd1e382c…:gpt-oss` | i runtime | code read | demoted to secondary S1: task statement absent from the cached release and the functional component is a harness/spec divergence, so a primary card would over-claim |
| `Mbpp/391:635874d1…:qwen3-coder:30b` (and 2 others) | i runtime | code read | demoted to secondary S2: mechanism overlaps C02 and the three same-task candidates make it a task-level fact, not a new mechanism |
| `Mbpp/427:772b7b5c…:qwen2.5-coder:32b` | i + iv | code read | same task and mechanism as C03 (adds only an unguarded `strptime` component); a second card would be a near-identical cluster |
| `Mbpp/77:046e79…`, `:f8903f…`; `Mbpp/780:011b81…`, `:3667c1…`; `Mbpp/579:…`; `Mbpp/308:…` | i runtime | record only | remaining members of the 32; none adds a mechanism beyond C02/C05/S2 |
| `HumanEval/130:8810f674…:ornith-1.5:35b` | iii all20 | code read | second all-20 alarm; 1,181-character fenced program whose alarm is harder to adjudicate than C04, and A06 already ranks C04 first on the overlapping exact-miss stratum |
| `HumanEval/99:…`, `Mbpp/9:…`, `Mbpp/160:1a4a97…` | iii all20 | record only | same stratum, no additional mechanism inspected |
| `HumanEval/151:83ddd198…:muse-glimmer:30b` | ii functional | code read | demoted to secondary S3: `type(n) is int` excludes `bool`, which duplicates C02's type-confusion category, and only 2 of 1,006 tests fail |
| `Mbpp/160:15de9911…:ornith`, `Mbpp/160:8693a44a…:qwen2.5-coder:32b` | ii functional / ii runtime | code read | near-half splits, but both mechanisms (modular arithmetic, tuple return contract) are already represented; not needed for coverage |
| `HumanEval/112:1fdd2c7a…:devstral` | v all-detect correct | record only | same task as C01 and the same "success" evidence as C07 without C07's contrast value |
| `HumanEval/110:6a9c8f5f…:gemma4:31b` | v all-detect (correct and exact) | code read | a 17-line correct program detected by all 16; rejected as the contrast because it shares no stratum with a miss, whereas C07 shares the functional class with C03 |
| `HumanEval/159:3d72cac7…:ornith-1.5:35b` | vi self-miss (A08-013) | code read | the response is truncated from line 1; the defect is visible without reading logic, so it is a weaker instrument for the self/peer contrast than C06 |
| A08 `self_success_others_miss` (8 rows) | vi | record only | the required stratum is a self-detection *failure*; successes are reported by A08 |
| A08 `self_false_alarm_on_own_correct` (3 rows) | iii | record only | overlaps the all-20 alarm stratum; A08 owns the claim |
| A05 `iii_wrong_failure_type` (50 rows, 88 eligible) | — | record only | represented *inside* C02 (11/16 wrong type) and S3; a separate card would duplicate C02's mechanism |
| A05 `iv_near_unanimous_correct_acceptance` (25 rows, 212 eligible) | iv | record only | weaker version of C03's all-20 clearance |

## 6. What this selection cannot support

- **No prevalence inference.** Every card sits in a tail of its distribution.
  The tags in the codebook are hypotheses about *kinds* of difficulty, not
  estimates of how common they are. Prevalence claims must come from A03–A06.
- **No causal claim about detectors.** Only labels are stored. The codebook
  therefore marks every statement about *why* a detector answered as it did as
  hypothesis (T11), except where a stored rationale can be shown to be false —
  which refutes the rationale, not a proposed cause.
- **Not blind to outcome.** The strata were fixed first, but the choice among
  nominees inside a stratum used readability and record availability. Two
  nominally eligible strata are empty (syntax unanimous miss; runtime and
  syntax unanimous detection), so the case set cannot represent them.
- **A08 eligibility is imported.** The 55/24/121 eligible counts of the
  self-detection strata are taken from `A08-case-nominations.csv`; they were
  not recomputed here because the generator–detector identity mapping belongs
  to A08.
- **Task-text coverage gap.** 21 of the 399 corpus MBPP tasks are absent from
  `~/.cache/evalplus/MbppPlus-v0.2.0.jsonl`; any case on those tasks (only S1
  among those examined) cannot be checked against its own assertion text.
- **Mechanism labels are analyst-assigned.** T01–T10 are descriptive
  categories derived from seven programs plus three secondary ones; a different
  analyst reading the same ten programs could group them differently. The tags
  are therefore reported with their evidence pointer, so the grouping can be
  re-derived or disputed.

## 7. Reproduction

Scripts (stdlib only; run with `/tmp/rq1-venv/bin/python`):

```bash
python analysis/rq1_evidence_investigation/scripts/A07_case_registry.py
python analysis/rq1_evidence_investigation/scripts/A07_verify_mechanisms.py
```

`A07_case_registry.py` recomputes every eligible count in §2, writes
`cases/A07-case-registry.csv`, `cases/A07-strata.json` and six evidence files
per case. The evidence directory is `cases/evidence/` as specified in this
workstream's brief; the generic prompt template calls it `A07-evidence/`, and no
file is written under that name. `A07_verify_mechanisms.py` executes the stored source and writes
`cases/evidence/A07-verification.txt`.

Inputs are hashed into `cases/A07-strata.json`; current values (SHA-256,
truncated):

| input | bytes | sha256 |
|---|---:|---|
| `provenance/canonical_rq1_rows.csv` | 33,551,599 | `cdaff2a532d51b3d…` |
| `data/results/evalplus/dataset_base.json` | 10,944,733 | `0a85fdc4a0bc2730…` |
| `data/results/evalplus/evaluation_results.jsonl` | 90,287,834 | `0983f945910550a5…` |
| `~/.cache/evalplus/HumanEvalPlus-v0.1.10.jsonl` | — | `42526ec0e7d5f3ee…` |
| `~/.cache/evalplus/MbppPlus-v0.2.0.jsonl` | — | `b54e762755248ca4…` |
| `src/evaluations/extraction.py` | 5,940 | `15617d8f6f4ce64e…` |
