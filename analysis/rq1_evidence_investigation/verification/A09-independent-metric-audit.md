# A09 — Independent statistical and measurement-quality audit

Role: adversarial verification of the numerical findings in Wave 1. This file
does **not** import `A04_implementation.py` or any other agent's code; every
number below was recomputed by `scripts/A09_audit.py` and
`scripts/A09_bootstrap.py` from the canonical CSV and the raw persisted
records. Nothing here overwrites another agent's outputs, and no sensitivity
result is promoted to a primary estimate.

Environment: `/tmp/rq1-venv/bin/python` (stdlib + numpy), no model calls, no
network. Inputs and their hashes are those recorded in
`provenance/A01-join-quality.json`.

Reproduce:

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A09_audit.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A09_bootstrap.py
```

`A09_common.py` is the shared loader/metric engine; both scripts are
deterministic and idempotent.

**Limits of this audit.** A03's distribution tables and A06's consensus
distribution were not re-derived from scratch; A06 was checked only on its
shared-blind-spot file (all 34 rows) and its nomination file. A02's
CONTRACT_RECOVERABLE status for `HumanEval/112` could not be executed end to
end because the benchmark example loader (`datasets`) is not installed in the
analysis venv; that one case is marked **NOT OBSERVABLE**. The CI method is a
percentile bootstrap with no bias correction and no multiplicity control.

---

## 0. Verdict in one paragraph

The recomputation **matches A04 exactly**: 5,500 of 5,500 compared values
(exact-set counts and accuracy, macro-F1 under both undefined conventions,
macro-F1 excluding Syntax, per-class TP/FP/TN/FN/precision/recall/F1/FPR and
prediction rate, any-failure 2×2, across 20 detectors × 5 aggregation units)
agree to the published six-decimal precision, and the canonical join is
faithful to the raw `evaluation_results.jsonl` for all 74,580 rows. Three
narrow, fully explained divergences exist elsewhere: A05's candidate-level
alert 2×2 differs for 3 of 20 detectors because A05 aggregates the *binary
alert indicator* by replica majority while A04/A09 aggregate *per label*; A08's
pooled self-detection difference is reported as −5.3 pp where the exact pooled
value is −5.19 pp; and A04's prose in `A04-findings.md` §10 mixes row-level
exact counts with candidate-level Syntax recall without saying so. The
substantive caveats are measurement caveats, not arithmetic ones: the
best-vs-second-best gap is at the boundary of a task-clustered 95% interval
(lower bound exactly 0.000), the fenced/unfenced contrast is confounded with
generator identity, and the Syntax and timeout classes are too sparse to carry
the weight that macro-F1 gives them.

---

## 1. What was recomputed, and how the verification is independent

| Component | A09 implementation | Independence |
|---|---|---|
| Join and label identity | `A09_common.load_rows/load_candidates` | re-read from `canonical_rq1_rows.csv`; **checked row-by-row against `data/results/evalplus/evaluation_results.jsonl`** |
| Units | own `aggregate()`: row, per-label majority (≥2/3), all-3, any-3, strict majority within `(task, code)` | written from the documented contract, not from A04 |
| Metrics | own TP/FP/TN/FN accumulation; undefined conventions written out explicitly | per-labels sets, project class order |
| Any-failure | `P ∩ {syntax,runtime,functional} ≠ ∅` | independent of A04's column layout |
| Uncertainty | own paired task-clustered percentile bootstrap | 10,000 draws, seed 20261124, 113 clusters |
| Fence flag | recomputed from `dataset_base.json` (`"```" in code`) | not taken from A04/A05 |
| Contract/timeout probes | current extractor loaded from `src/evaluations/extraction.py`; `exception_type` from `dataset_base.json` | independent of A02's tables |

**Data-fidelity check (S1).** 74,580 raw rows ↔ 74,580 canonical rows; 0
missing, 0 expected-set mismatches, 0 predicted-set mismatches, 0
exact-match-flag mismatches. Six rows persist a duplicated label
(`["functional","functional"]`, all `google/gemma-4-E2B-it`); for three of them
the persisted boolean `correct` is `False` while the set-deduplicated rule used
by the live pipeline (`src/evaluations/run.py:118-121`) yields `True`. A01/A04
and this audit use the set rule; the discrepancy is 3/74,580 rows and is logged
(`data-integrity`).

Task-disjointness for the detection cohort was re-verified from
`sqj/revisao/a4_split_dump.json`: 366/84/113 tasks, zero task overlap between
train, validation and test; 3,729 test rows = 1,243 candidates × 3 replicas;
1,116 distinct `(task, code)` programs.

---

## 2. Sampled recomputation (mandate item 1)

Four general-purpose detectors spanning the range (`muse-glimmer:30b`,
`gpt-oss:20b`, `gemma3:4b`, `google/gemma-4-E4B-it`) plus one fine-tuned
condition (`trained/gemma-4-e4b-best`). Row unit = 3,729 judgments;
candidate unit = per-label majority of 3 replicas (1,243 programs).

### 2.1 Exact-set accuracy and macro-F1

| detector | row exact (n/3729) | row acc | row MF1 | row MF1(NS) | cand exact (n/1243) | cand acc | cand MF1 | cand MF1(NS) |
|---|---|---|---|---|---|---|---|---|
| `muse-glimmer:30b` | 2,975 | 0.7978 | 0.5480 | 0.6266 | 991 | 0.7973 | 0.5484 | 0.6295 |
| `gpt-oss:20b` | 2,821 | 0.7565 | 0.5324 | 0.5927 | 942 | 0.7578 | 0.5294 | 0.5888 |
| `gemma3:4b` | 1,229 | 0.3296 | 0.2345 | 0.2735 | 410 | 0.3298 | 0.2347 | 0.2737 |
| `google/gemma-4-E4B-it` | 1,725 | 0.4626 | 0.3790 | 0.4208 | 575 | 0.4626 | 0.3790 | 0.4208 |
| `trained/gemma-4-e4b-best` | 2,913 | 0.7812 | 0.5255 | 0.6318 | 971 | 0.7812 | 0.5255 | 0.6318 |

These reproduce the A04 values digit for digit. The maximum |row − candidate|
gap over all 20 conditions is **0.00536**, consistent with A04's stated bound
of 0.0054. `gemma3:4b` is not a typo: it is the most trigger-happy detector
(77.2% false-alarm rate on correct candidates) and almost never emits
`correct`, which is why its exact-set accuracy is 0.33 while its any-failure
recall is 0.88.

### 2.2 Per-class counts and recall, candidate unit (TP/FP/FN | P | R | F1)

| detector | syntax | P | R | F1 | runtime | P | R | F1 |
|---|---|---|---|---|---|---|---|---|
| `muse-glimmer:30b` | 9/33/8 | 0.214 | 0.529 | 0.305 | 22/16/57 | 0.579 | 0.278 | 0.376 |
| `gpt-oss:20b` | 13/44/4 | 0.228 | 0.765 | 0.351 | 24/52/55 | 0.316 | 0.304 | 0.310 |
| `gemma3:4b` | 3/31/14 | 0.088 | 0.176 | 0.118 | 5/21/74 | 0.192 | 0.063 | 0.095 |
| `google/gemma-4-E4B-it` | 9/45/8 | 0.167 | 0.529 | 0.254 | 26/101/53 | 0.205 | 0.329 | 0.252 |
| `trained/gemma-4-e4b-best` | 3/9/14 | 0.250 | 0.176 | 0.207 | 22/9/57 | 0.710 | 0.278 | 0.400 |

| detector | functional | P | R | F1 | correct | P | R | F1 |
|---|---|---|---|---|---|---|---|---|
| `muse-glimmer:30b` | 151/61/121 | 0.712 | 0.555 | 0.624 | 832/141/68 | 0.855 | 0.924 | 0.888 |
| `gpt-oss:20b` | 153/94/119 | 0.619 | 0.562 | 0.590 | 786/127/114 | 0.861 | 0.873 | 0.867 |
| `gemma3:4b` | 230/747/42 | 0.235 | 0.846 | 0.368 | 205/42/695 | 0.830 | 0.228 | 0.357 |
| `google/gemma-4-E4B-it` | 237/505/35 | 0.319 | 0.871 | 0.467 | 344/24/556 | 0.935 | 0.382 | 0.543 |
| `trained/gemma-4-e4b-best` | 189/146/83 | 0.564 | 0.695 | 0.623 | 770/95/130 | 0.890 | 0.856 | 0.873 |

Support is identical across detectors (17 syntax, 79 runtime, 272 functional,
900 correct candidates; 51/237/816/2,700 rows), so every contrast is fully
matched. Note that `gemma3:4b` reaches the best functional recall of the five
(0.846) while have the worst correct recall (0.228): its high error recall is
bought by calling almost everything erroneous, which is exactly what
exact-set accuracy punishes.

### 2.3 Any-failure alert, 2×2

| detector | unit | TP | FP | TN | FN | precision | recall | FPR |
|---|---|---|---|---|---|---|---|---|
| `muse-glimmer:30b` | candidate | 202 | 68 | 832 | 141 | 0.748 | 0.589 | 0.076 |
| `muse-glimmer:30b` | row | 605 | 203 | 2,497 | 424 | 0.749 | 0.588 | 0.075 |
| `gpt-oss:20b` | candidate | 216 | 111 | 789 | 127 | 0.661 | 0.630 | 0.123 |
| `gpt-oss:20b` | row | 654 | 351 | 2,349 | 375 | 0.651 | 0.636 | 0.130 |
| `gemma3:4b` | candidate | 301 | 695 | 205 | 42 | 0.302 | 0.878 | 0.772 |
| `gemma3:4b` | row | 904 | 2,087 | 613 | 125 | 0.302 | 0.879 | 0.773 |
| `google/gemma-4-E4B-it` | candidate | 319 | 556 | 344 | 24 | 0.365 | 0.930 | 0.618 |
| `google/gemma-4-E4B-it` | row | 957 | 1,668 | 1,032 | 72 | 0.365 | 0.930 | 0.618 |
| `trained/gemma-4-e4b-best` | candidate | 248 | 130 | 770 | 95 | 0.656 | 0.723 | 0.144 |
| `trained/gemma-4-e4b-best` | row | 744 | 390 | 2,310 | 285 | 0.656 | 0.723 | 0.144 |

The binary alert view reverses the ranking implied by exact-set accuracy:
`gemma-4-E4B-it` catches 93.0% of failing programs but pays a 61.8% false-alarm
rate, while `muse-glimmer:30b` has the best alert precision (74.8%) and the
lowest recall of the three. Neither view is "the" RQ1 result; they answer
different questions and must be reported together.

---

## 3. Divergences from the other agents (mandate item 1, Gate 4)

The discrepancy log contains **5,747 comparisons and 17 non-matches**. Only
three are substantive; the rest are the two documented notes and the 13
A05 cells that share one cause.

### 3.1 Against A04 — none

| block | comparisons | divergences |
|---|---|---|
| Overall (exact, macro-F1 ×2, MF1(NS), any-fail ×6) | 1,100 | **0** |
| Per class (TP/FP/TN/FN, support, P, R, F1 ×2, FPR, prediction rate) | 4,400 | **0** |
| A04 stated row↔candidate bound (≤0.0054) | 1 | 0 (observed 0.00536) |

The equality extends to `candidate_sha_majority` (1,116 units), so the duplicate
handling is also reproduced. Gate 4's numerical requirement is satisfied on
this cohort.

### 3.2 Against A05 — one definitional difference, 13 cells

At **row** unit all 120 A05 alert cells match. At **candidate** unit, 3 of 20
detectors differ by 1–3 candidates:

| detector | A05 TP/FP | A09 TP/FP | cause |
|---|---|---|---|
| `glm-4.7-flash:latest` | 279 / 457 | 277 / 454 | replica aggregates |
| `gpt-oss:20b` | — / 114 | — / 111 | replica aggregates |
| `qwen3-coder:30b` | 248 / — | 247 / — | replica aggregates |

Cause, verified directly: A05 reduces the three replicas to a **binary
any-failure indicator** and takes its majority; A04/A09 take the **per-label**
majority and then ask whether any error label survived. The two rules diverge
only when each replica names a *different* error class. For `glm` there are 5
such candidates (2 reference-failing, 3 reference-correct — exactly the
+2 TP / +3 FP gap); for `gpt-oss` 3 (all reference-correct); for
`qwen3-coder:30b` 1 (reference-failing). Both rules are defensible; A04's is
the one consistent with the per-label metrics and is the one used in the
primary tables. Every A05 fenced/unfenced rate I recomputed matches A05's
table exactly (e.g. `muse` 21/485 = 4.33% fenced, 47/415 = 11.33% unfenced).

### 3.3 Against A08 — rounding in the pooled number

| quantity | A08 | A09 (exact) | difference |
|---|---|---|---|
| self any-failure on 343 own failures | 218/343 = 63.6% | 63.5569% | 0.04 pp |
| other-detector mean | 68.8% | 68.7464% | 0.05 pp |
| paired difference | −5.3 pp | **−5.19 pp** | 0.11 pp |
| paired difference, exact-set | −3.2 pp | −3.21 pp | 0.01 pp |
| per-generator table | 11 rows | reproduced to the reported digit | — |

A08's components (63.6 and 68.8) imply −5.2, not −5.3; the 0.1 pp is
third-decimal rounding in the reported tenth and not a different estimator. The
CI reproduces within resampling noise: A08 −9.5 to −1.1 (2,000 draws) vs A09
−9.34 to −1.07 (10,000 draws). Direction, magnitude and inference are
unchanged.

### 3.4 Presentation defect in `A04-findings.md` §10

The fence table mixes units without saying so: its exact-accuracy cells use
**row** denominators (2,052/1,677) while its Syntax-recall cells use
**candidate** denominators (2 fenced, 15 unfenced). The ratios happen to be
identical because the replicas are mostly unanimous, but the fenced Syntax
estimate rests on **2 candidates (6 rows)**. As a row-level statement it is
0/6 and 27/45 (muse), 39/45 (gpt-oss). No number is wrong; the denominators are
not stated and the fenced estimate cannot support a fence-effect claim.

### 3.5 A06 shared blind spots — verified under a different definition

All 34 A06 rows have zero of the 16 general detectors predicting the named
`parent_class`; 32 unique candidates and 32 distinct `(task, code)` programs, so
no duplicate inflation. The definition is **class-specific blindness** (a
detector may flag `functional` and still be blind to `runtime`). The stricter
notion — no detector flags *any* error — holds for only **2 candidates**, both
from `Mbpp/427` with reference `{functional, runtime}`, where all 16 detectors
answer `{correct}`. That pair, not the 34, is the true shared blind spot and is
the better qualitative anchor.

---

## 4. Undefined metrics and averaging (mandate item 2)

**Macro-F1 conventions.** The project convention (`src/evaluations/metrics.py`)
assigns F1 = 0.0 when `2TP+FP+FN = 0`; the alternative averages only over
defined classes. **They are numerically identical for all 20 detectors at both
units** (`base_rate_effect = 0.0` everywhere), because the reference contains at
least one positive for every class at both units:
`{correct}` 900, `{functional}` 247, `{runtime}` 54, `{functional, runtime}` 25,
`{syntax}` 17 candidates (2,700/741/162/75/51 rows). No class is undefined, so
no score is silently dragged to zero by an absent class.

**Where `undefined` actually appears.** Only precision, and only for two
fine-tuned conditions — `trained/gemma-4-e4b-balanced-accuracy-retrained` and
`…-balanced-macro-f1-best` never emit `syntax`, so `TP+FP = 0` while support is
17. Their Syntax precision is `undefined` (2 detectors × 2 units = 4 cells);
recall and F1 remain defined (17 false negatives). A04 writes the literal
`undefined`; this is correct and should be kept.

**Zero/one-observation denominators that carry claims.**

| claim type | denominator | consequence |
|---|---|---|
| any Syntax recall / F1 / fence split | 17 candidates (51 rows); **2 fenced** | a 2-candidate swing moves recall by 0.06–0.12; the fenced comparison is not estimable |
| self-detection of Syntax | 15/17 or 7/17 candidates per statistic (A08 §5.2 cells with n = 1, 4, 5) | the per-generator Syntax cells cannot support heterogeneity claims |
| Runtime recall | 79 candidates, of which 17 are timeouts | mixing timeout and exception changes the level by 1.2–6.0 pp (§6) |
| contract/normalisation | 3 candidates | excluding them moves Syntax recall by 3.8–11.3 pp |
| macro-F1 itself | every class weighted 25%, Syntax prevalence 1.37% | macro-F1 is a rare-class statistic; 2–3 Syntax flips move it by ~0.02 |

---

## 5. Uncertainty (mandate item 3)

Method for all contrasts: unit = candidate (per-label majority of 3); cluster =
`task_id` (113 clusters, 11 candidates each); **10,000 paired percentile
bootstrap draws, seed 20261124**; both sides computed on the same resampled
tasks; 95% interval = 2.5/97.5 percentiles. These are **descriptive/exploratory**
contrasts selected after looking at the rankings. No multiplicity adjustment is
applied (three contrasts are reported, plus one definitional bound), and
contrasts (C1, C3) are post-hoc selections where the point estimate is
optimistically biased. Only C2 is a natural matched comparison, and even it is
descriptive rather than a causal test.

| id | contrast | point | 95% CI | draws > 0 |
|---|---|---|---|---|
| C1 | exact-set, `muse-glimmer:30b` − `deepseek-v4.1-flash` (best vs second-best general) | **+3.46 pp** | **0.00 to +6.92 pp** | 97.48% |
| C2 | self any-failure − mean of 10 other local detectors, 343 own failures | **−5.19 pp** | **−9.34 to −1.07 pp** | 0.83% |
| C2b | same, exact-set | −3.21 pp | −6.99 to +0.39 pp | 3.96% |
| C3 | alert precision, highest − median general detector (270 alerts) | **+31.63 pp** | **+22.77 to +40.23 pp** | 100% |

**C1 is the fragile one.** 34 tasks favour `muse-glimmer`, 25 favour
`deepseek`, 54 are tied; 32/10,000 draws give exactly zero difference, so the
2.5th percentile lands exactly on 0.000. The nominal interval therefore does
*not* exclude no difference. Because the pair was selected after ranking, the
honest statement is: "`muse-glimmer:30b` ranks first by 3.5 pp, but a
task-clustered interval for the adjusted difference reaches zero; the ranking is
not statistically separated." A claim that one general-purpose detector is
significantly better than all others is not supported.

**C2 reproduces A08.** Self-detection is 5.2 pp *less* likely to flag the
identical failing candidate than the average of the other local detectors, and
the interval excludes zero. This is an average over opposite-signed
per-generator effects (4 positive, 5 negative, 2 indistinguishable) and must be
reported as such, not as a law about self-knowledge. The exact-set version
(C2b) includes zero, so the deficit is in *flagging* rather than in *naming the
class*.

**C3 is large and robust** but compares the single most precise detector with
the median-precision detector; it should be phrased as a description of the
cohort spread (precision ranges 0.30–0.75), not as a test of a chosen pair.

---

## 6. Sensitivity analyses (mandate item 4)

All rows are in `A09-sensitivity-analyses.csv` (46 rows). "Changed estimand"
means the quantity being estimated is no longer the primary one; those results
may be reported only with that label.

| # | sensitivity | estimand | key number before → after | conclusion changes? |
|---|---|---|---|---|
| S4.1 | roster N=16 general vs N=20 all conditions | unchanged | cohort mean exact 0.5982 → 0.6205 | **No** for the RQ1 ranking. But the 2nd-best condition under N=20 is a **fine-tuned** model (`trained/gemma-4-e4b-best`, 0.7812 > deepseek 0.7627), so the fine-tuned block must stay separate |
| S4.2 | macro-F1 excluding Syntax | unchanged (variant) | muse 0.5484 → 0.6295; gpt-oss 0.5294 → 0.5888; gemma3 0.2347 → 0.2737; E4B 0.3790 → 0.4208; trained 0.5255 → 0.6318 | **No** for ordering; all detectors gain, so the absence of Syntax cannot explain a ranking |
| S4.3 | exclude 3 contract-mismatch candidates | **changed** | exact acc +0.08 to +0.19 pp | **No** for accuracy; see S4.3b |
| S4.3b | Syntax recall on 17 → 14 grammar candidates | **changed** | muse 9/17 → 8/14 (+4.2 pp); gpt-oss 13/17 → 12/14 (+9.2 pp); E4B 9/17 → 9/14 (+11.3 pp) | **Yes for the level** of Syntax recall: all 3 excluded candidates are Syntax misses, so the primary value understates grammar detection by up to 11 pp. The qualitative "Syntax recall is low" survives |
| S4.4 | grammar-only Syntax | **changed** | 51 → **42 rows**, 17 → **14 candidates** (not 48 as the mandate guessed: the 3 candidates contribute 3 replicas each) | No for direction |
| S4.5 | timeout-excluded Runtime | **changed** | 79 → **62 candidates**, 237 → **186 rows** (mandate's 79→62 confirmed) | **Yes for the level** of Runtime recall |
| S4.5b | Runtime recall on exception-only cases | **changed** | muse 22/79 → 21/62 (+6.0 pp); gpt-oss 24/79 → 22/62 (+5.1 pp); E4B 26/79 → 22/62 (+2.6 pp); trained 22/79 → 18/62 (+1.2 pp) | **Yes for the level**; "runtime understanding" must say timeouts are excluded |
| S4.6 | row vs candidate-majority | unchanged | max gap **0.00536** | No |
| S4.6b | candidate-majority vs all-3 | unchanged (bound) | muse −0.08 pp; **gpt-oss −3.14 pp**; gemma3 −0.16 pp; E4B 0.00; trained 0.00 | No for the top-3 ordering, but unanimity penalises replica-unstable detectors (gpt-oss) by 3 pp; report as a bound |
| S4.7 | 1,243 candidates vs 1,116 distinct programs | **changed (unit)** | muse 0.7973 → 0.7885; gpt-oss 0.7578 → 0.7428; gemma3 0.3298 → 0.3235; E4B 0.4626 → 0.4453; trained 0.7812 → 0.7643 | **No**: ordering identical (verified), every detector loses 0.6–1.7 pp; 74 `(task, code)` pairs are shared, 127 surplus candidates |
| S4.8 | exclude 13 contradictory predictions | unchanged (already scored as written) | cohort row mean 0.620247 → 0.620342 (+0.0001) | No |
| S4.9 | exclude 3 `range` predictions | unchanged (invisible to per-class metrics) | cohort row mean +0.00003; all 3 in `trained/…-balanced-accuracy-retrained` | No |
| S4.10 | exclude 18 stale-`error` rows | unchanged (kept; live path would skip) | 6 affected conditions 0.640341 → 0.640320 | No; per-condition N would be 3,726 |

**Caveat added after the A07 follow-up (§11.4):** the "3 contract-mismatch
candidates" set behind S4.3/S4.3b/S4.4 includes `HumanEval/112`, whose
CONTRACT_RECOVERABLE status is disputed. Two of the three are verified
(`Mbpp/638`, `Mbpp/249`); if `HumanEval/112` is grammar, the grammar-only
Syntax denominator is **15 candidates / 45 rows**, not 14 / 42. Direction and
sign of both sensitivities are unchanged.

Two further checks were run outside the table: `candidate_any3` (liberal bound)
and the two fine-tuned extremes are all within the row↔majority band, and the
`candidate_sha_majority` ordering is identical to the primary ordering. No
sensitivity reverses a qualitative conclusion except the two **changed-estimand**
rows S4.3b and S4.5b, which change the *level* of rare-class recall and must be
labelled.

---

## 7. Information asymmetry and input validity (mandate item 5)

**What the detector received.** `src/models/base.py:310-324` builds a two-message
request: system = `analyse_hallucination_prompt` (task description + the four
class definitions + a precedence instruction), user = the generated code
verbatim. The prompt contains **no reference labels, no EvalPlus output, no
rationales, and no generator identity**. The detector therefore saw raw stored
text, including Markdown fences; it did not see the version the oracle compiled.

**What the oracle used.** `src/evaluations/classify.py:66-78` extracts a code
block (`src/evaluations/extraction.py`), strips prose, and for completions
prepends the benchmark signature. Two asymmetries follow, both re-verified:

1. **Fences:** 684/1,243 candidates (55.03%) contain a code fence in the text
   the detector saw.
2. **Added structure:** **107 cohort candidates** (all HumanEval) contain no
   `def` line, so the oracle prepends the task prompt before compiling while the
   detector sees the bare body. A02's count is confirmed exactly.

**The counterintuitive fence finding.** A05's table reproduces exactly: on the
900 reference-correct candidates, every one of the 16 general detectors alarms
*less* on fenced than on unfenced code (mean −12.05 pp; range −1.1 to −22.7 pp),
and the same direction holds on failing candidates (−6.80 pp). But the fence
flag is almost a generator identifier: fences occur in 0% of `gpt-oss:20b` and
1.8% of `muse-glimmer:30b` code but 100% of `gemma3:4b`, 97% of
`qwen3-coder:30b` and 86% of `devstral-small-2:24b`. Within generator (80 cells
with ≥10 candidates on each side) the median gap falls to **−7.12 pp**, with
**54 negative and 26 positive** cells. The pooled figure therefore mixes a real,
smaller behavioural difference with generator composition, and the failing-side
gap is additionally confounded by class mix (15 of 17 Syntax failures are
unfenced and Syntax is the easiest class). **A05's descriptive numbers are
correct; a causal reading ("fences make detectors cautious") is not supported.**

**Contract mismatch observability.** The three CONTRACT_RECOVERABLE candidates
are `Mbpp/638` and `Mbpp/249` (`gemma4:31b`, fenced) and `HumanEval/112`
(`ornith-1.5:35b`). With the current extractor, the first two raw responses fail
to compile and the extracted responses compile (verified); `HumanEval/112`
still fails to compile after extraction because it begins with a top-level
`return`, so its recovery depends on the completion-wrapping branch that needs
the benchmark example loader (`datasets` is not installed → **NOT OBSERVABLE**
in this environment; A02 reports it as recoverable and the evidence string is
consistent with that). This is a label-stability risk on 3/17 Syntax positives,
not a detector error: no detector is quotable as "failing to write valid
Python" on these three.

---

## 8. Replicas and duplicated programs (mandate item 7)

**Input identity.** Every candidate has exactly 3 persisted judgments
(`rationale_index` 0/1/2, one per rationale teacher) for every one of the 20
detectors (74,580 = 20 × 1,243 × 3). The detector prompt is a deterministic
function of the task description and the code, both of which are identical
within a candidate; the index is not in the prompt, and inference temperature is
0.0. The three replicas are therefore repeated measurements of the *same*
input, not three independent observations.

**Observed disagreement.** Fraction of candidates whose three predicted label
sets are not identical:

| detector | disagreement | detector | disagreement |
|---|---|---|---|
| `glm-4.7-flash:latest` | 14.88% | `mimo-v2.6-flash` | 7.24% |
| `gpt-oss:20b` | 11.26% | `deepseek-v4.1-flash` | 4.67% |
| `qwen2.5-coder:32b` | 4.67% | `devstral-small-2:24b` | 4.02% |
| `qwen3-coder:30b` | 3.70% | `ornith-1.5:35b` | 2.74% |
| `qwen2.5-coder:7b` | 2.09% | `qwen3.8:27b` | 2.49% |
| `gemma4:31b` | 2.41% | `muse-glimmer:30b` | 1.13% |
| `gemma3:4b` | 0.24% | 3× HF Gemma, 4× fine-tuned | 0.00% |

A04's reported instability matches (1.1% muse, 11.3% gpt-oss). Consequence for
row-level metrics: 3,729 is not 3,729 independent observations. Row-level
intervals are too narrow by roughly √3, and for unstable detectors the row
labels themselves are arbitrary among replicas. The candidate-majority unit is
the defensible primary; the all-3 rule is the conservative bound and costs
`gpt-oss:20b` 3.14 pp, which is the clearest demonstration of why unit choice
must be stated.

**Duplicated code across generators.** The 1,243 candidates map to 1,116
distinct `(task, code)` programs; 74 programs were emitted by more than one
generator (127 surplus candidates). Under strict majority within `(task, code)`
the ordering is unchanged but all accuracies fall by 0.6–1.7 pp. Deduplicating
across generators is a legitimate *changed* unit; merging them silently would
contradict the identity rule in `LEAD-RECON.md` §3.2.

---

## 9. Qualitative cases (mandate item 6)

**Update (post-A07 completion).** A07's outputs now exist and are verified in
§11 below. The earlier "no files" note referred to the state of `cases/` at the
first pass and no longer holds. The nomination files were the interim check:

| file | rows | candidate present in canonical | reference labels match | detector column |
|---|---|---|---|---|
| `risk/A05-case-nominations.csv` | 180 | 180/180 | 180/180 | absent |
| `consensus/A06-case-nominations.csv` | 19 | 18/18 (1 header/summary row) | 18/18 | absent |
| `self_detection/A08-case-nominations.csv` | 25 | 25/25 | 25/25 | absent |

All nominated candidates exist in the raw joined records and every stated
reference label agrees with the canonical reference. Their selection is
outcome-based by construction (`selection_reason` / `stratum` columns: missed
failures, shared blind spots, self-detection failures), which is appropriate for
illustration but means no prevalence or effect size may be estimated from these
files. The recommended qualitative anchor is the only true total blind spot:
the two `Mbpp/427` candidates with reference `{functional, runtime}` that all 16
detectors label `{correct}`; C03 is one of them.

---

## 10. What changes in the Wave-1 story

1. **Gate 4 passes on arithmetic.** A04 is reproducible; the canonical join is
   faithful; the only numeric disagreement with A05/A08 is definitional or
   rounding, and both are now documented with their cause.
2. **The "best detector" claim must be demoted to `qualified`.** +3.46 pp with a
   task-clustered interval of 0.00–6.92, chosen post hoc from 16 candidates.
3. **Self-detection is supported as a descriptive matched contrast** (−5.2 pp,
   CI −9.3 to −1.1), but it is a pooled average over opposite-signed generator
   effects, not a property of "small models".
4. **The fenced-code asymmetry is real as a description but confounded as an
   explanation**; keep it in limitations, not in results.
5. **Syntax and timeout results are changed-estimand sensitive** and must carry
   their denominators (17 → 14 Syntax candidates; 79 → 62 Runtime candidates).

---

## 11. A07 case verification (follow-up)

A07 finished after the first pass. All 7 cases (C01–C07), the 17 strata in
`cases/A07-strata.json` and the 140 per-detector labels in
`cases/evidence/C*__detector-labels.tsv` were re-verified against
`provenance/canonical_rq1_rows.csv` and `data/results/evalplus/dataset_base.json`.
Script: `scripts/A09_audit.py` section `s12_a07_cases`; rows appended to
`A09-discrepancy-log.csv` (`A07-case`, `A07-stratum`, `A07-mechanism`).

### 11.1 Identity and predictions — all verified

Every case exists under the stated `candidate_key`; `task_id`, `generator_model`
and reference label set match the canonical record; the registry's 20 per-detector
predictions and the 20 rows of each `detector-labels.tsv` match the canonical
candidate-majority prediction (0 mismatches in 140 rows). Case ids are not
renamed (C01–C07 in the registry, the analysis cards, the evidence filenames and
`selected` in the strata JSON).

| case | task | reference | stratum | verdict |
|---|---|---|---|---|
| C01 | `HumanEval/112` | syntax | S_II_DISAGREE_syntax (17) | identity ok, 20/20 predictions ok, mechanism observed |
| C02 | `Mbpp/780` | runtime | S_I_MISS_ALL_runtime (32) | identity ok, 20/20, mechanism observed |
| C03 | `Mbpp/427` | functional\|runtime | S_I_MISS_ALL_functional (2) + S_IV_CLEARED_all20 (2) | identity ok, 20/20, mechanism observed |
| C04 | `HumanEval/103` | correct | S_III_ALARM_CORRECT_all20 (5) | identity ok, 20/20, mechanism observed |
| C05 | `HumanEval/163` | runtime (TIMEOUT) | S_I_MISS_ALL_runtime (32) | identity ok, 20/20, mechanism observed, input not observable (declared) |
| C06 | `Mbpp/608` | runtime | A08_self_miss_others_flag (55) | identity ok, 20/20, mechanism observed |
| C07 | `HumanEval/108` | functional | S_V_ALLDETECT_functional (42) | identity ok, 20/20, mechanism observed, wording note |

### 11.2 Strata — all 17 sets are identical

The eligible **sets**, not only the counts, match my independent reduction:
S_I_MISS_ALL runtime 32 / functional 2 / syntax 0; S_II_DISAGREE syntax 17,
runtime 47, functional 228; S_III_ALARM_CORRECT ≥1 835, ≥2 757, all-20 5;
S_IV_CLEARED ≥1 267, all-20 2; S_V_ALLDETECT functional 42, runtime 0, syntax 0,
correct 65, exact 90; S_VI_EXACT_MISS_ALL16 46; **A08_self_miss_others_flag
55** (self majority says no error and ≥6 of the other 10 local detectors flag —
the threshold is implicit in the count and reproduces at exactly ≥6; ≥5 gives 73,
≥7 gives 36). The seven counts quoted in the follow-up request are all
reproduced.

A07's four structural claims also reproduce exactly: the 32 runtime misses split
16 modal `{functional}` / 16 modal `{correct}`; base-passed is False for 16,
True for 8 and None (timeout) for 8; of 176 base-failing functional candidates
40 are detected by all 16 and none is unanimously missed; both unanimous
functional misses pass the base suite and are the same two candidates as the
all-20 clearances.

### 11.3 Mechanism claims — observed vs hypothesis

Every card separates what is stored from what is inferred, and the inference
labels are mostly explicit ("is **hypothesis**" in C01, C03, C04, C07).
Spot checks that are decidable from the records:

* **C01** `compile()` of the stored source raises exactly the stored evidence
  string (`SyntaxError: 'return' outside function (line 1)`); 8/16 general
  detectors emit `syntax`. The "whether a detector ignored line 1" question is
  properly labelled a hypothesis.
* **C02** `tc_ok=60`, `tc_fail=63` (60 of 123), `exception_type=ValueError`,
  evidence `too many values to unpack (expected 2, got 3)`; no detector of the
  20 emits `runtime`. Verified.
* **C03** `base_passed=True`, functional evidence `expected '2-02-2024', got
  '02-02-2024'`, 20 runtime evidence strings; all 20 detectors answer
  `{correct}`. Verified.
* **C04** `tc_ok=951`, `tc_fail=0`, both suites pass; all 20 detectors answer
  `{functional}`. The "why" is labelled hypothesis. Verified.
* **C05** `exception_type=Timeout`, evidence `Timeout`; the plus suite in the
  cached release contains six inputs with the bound 987654326; the 541 s figure
  is explicitly an extrapolation and the consumed input is declared
  **NOT OBSERVABLE**. Verified and correctly hedged.
* **C06** self detector `{correct}` in 3/3 replicas, all 10 other local
  detectors flag an error. Verified.
* **C07** all 16 general detectors contain `functional` (14 exactly
  `{functional}`, 2 also `runtime`); the negative correction is evaluated after
  `num` reaches 0, so it is dead code. Verified.

### 11.4 Divergences and flags

| flag | severity | statement |
|---|---|---|
| **C01 subtype** | medium | A07 labels the case `GRAMMAR` (and uses it as "a deterministic SyntaxError"). A02 §5 classifies the same candidate as `CONTRACT_RECOVERABLE (prose:function_body)`. Code trace supports A07: `extract()` returns the text unchanged and `_build_candidate_code` takes the "entry point defined" branch, so the stored SyntaxError is reproduced by the current pipeline. A02's recovery needs a prose-stripping repair that `src/evaluations/classify.py` does not perform. Consequence: A02's "3 contract candidates" is **2 verified + 1 disputed**, and this audit's S4.3/S4.4 sensitivity (14 candidates / 42 rows) inherits A02's set; under the code-verified reading it is 15 / 45. |
| **C03 registry sentence** | low | The registry's `observable_mechanism` says "strptime accepts only the padded ISO form"; the case's own evidence shows `strptime('2024-02-2', '%Y-%m-%d')` succeeding and returning `'02-02-2024'`. The correct statement (in the card and `A07-verification.txt`) is that `strptime` accepts unpadded components and `strftime` always zero-pads. The two observed failure components are unaffected. |
| **C07 wording** | low | "all 16 return functional" holds only for containment: 14/16 return exactly `{functional}`, 2/16 return `{functional, runtime}`. The stratum rule (k16 = 16 for the class) is correctly defined, so no count is wrong. |

No other divergence: every candidate key, reference label, detector prediction
and strata membership matches. The registry's `counterexample_id` column points
to C07 for six cards and to C03 for C07; this is a contrast pointer, not a
finding, but the column name is ambiguous (C04's natural contrast is C03/C07).

### 11.5 Selection-bias assessment

All seven cases come from the 208-candidate union of the A05/A06/A08
nominations, so the case *pool* is outcome-selected even though the stratum
counts are recomputed from the full cohort. Each stratum is itself
outcome-defined (unanimous miss, all-detect, all-alarm, self-miss), so eligible
counts must be reported next to every card — A07 does this.

Two within-stratum selections could bias a stated claim if a card were
generalised:

1. **C01 is the unique exactly balanced Syntax split** (k16 = 8; exactly one of
   the 17 syntax candidates). It is *not* an outlier in magnitude: the 17
   candidates range from 1 to 15 detections and average 8.0/16, so C01 sits at
   the stratum mean. The selection therefore does not bias the *level* of
   disagreement, but it does choose the one perfectly tied case for the
   "half the roster" narrative; a generalisation like "Syntax detection is a coin
   flip" would still need the distribution, not the case.
2. **C06 is 1 of 55**, C02/C05 are 2 of 32, **C04 is 1 of 5**, **C07 is 1 of
   42**. Each card's mechanism may be one of several; none supports a
   prevalence claim. C03 is the exception: the stratum has exactly 2 members and
   the card documents both, so the "format convention" mechanism covers the
   whole stratum.

C03's normalisation gap is declared and is the only fenced case, so the
raw-vs-normalised asymmetry (R1) is not doing hidden work in six cards.
