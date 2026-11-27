# RQ1 evidence: reliability, baseline, agreement, diagnosis

All values are from frozen predictions; intervals are task-clustered percentile, 10,000 draws,
seed 20261125. Tables: `tables/rq1_metrics_ci.csv`, `rq1_exact_vs_baseline_ci.csv`,
`rq1_unanimity.csv`, `rq1_runtime756.csv`, `rq1_parse_repeat.csv`.

## Anchors reproduced

- 1,243 candidates; 900 reference correct (72.41%); always-Correct exact CI 66.0–78.3.
- Base E4B: exact 575, alerts 875, TP 319, FP 556; precision 36.5% [29.4–43.7], recall 93.0%
  [88.6–96.7].
- Accuracy-oriented checkpoint: exact 971, TP 248, FP 130; weighted: 915, 278, 217.
- All values match Table 4 and the frozen audit.

## New uncertainty

Exact-set CIs for the 14 SLMs span roughly ±5–6 points (e.g., Muse 79.7 [74.4–84.6];
Gemma 4 31B 72.8 [67.6–77.8]; base 46.3 [40.1–52.8]). Gemma 4 31B is not distinguishable from the
always-Correct rule on exact sets (paired +0.4 pp, CI −3.6 to +4.3). Alert precision CIs are wide
because support is small (e.g., Muse 74.8 [66.1–82.6]; base 36.5 [29.4–43.7]).

## Unanimity denominators (14 general SLMs)

| State | Candidates | Reference-consistent |
|---|---:|---:|
| All alert | 98 | 84 failing (14 false alarms) |
| All silent | 69 | 65 correct (4 missed) |
| Mixed alert | 1,076 | — |
| All predict exactly Correct | 69 | 65 correct |
| All predict the same full set | 100 | 91 exact (9 wrong) |

All-silent and only-Correct coincide because no stored Phase 4 prediction is empty. Unanimity is
therefore a bounded signal: 9 wrong full sets out of 1,243, and 14 false-alarm consensus cases.

## 756-judgment reconciliation

54 Runtime-only candidates × 14 SLMs = 756. Runtime named 147; Functional without Runtime 435;
only Correct 152; Syntax 20; empty 2. The earlier 734 left 22 unexplained; they are the 20 Syntax
and 2 empty judgments. Detection and diagnosis differ: 587 of 756 at least alert, but only 147
name Runtime.

## Repeatability and parsing

0 empty/invalid predictions in 74,580 stored judgments. Same-full-set agreement across three
judgments ranges 85.1%–99.8%; same-alert agreement 90.9%–99.8% (lowest GLM 4.7 Flash). These are
descriptive; temperature-0 repeats are not an independent reliability experiment.

## Interpretation

Exact agreement rewards silence and is not a validation-quality score. Binary detection and
category diagnosis are separate endpoints; Runtime is a diagnosis weakness, not mainly an alerting
weakness. Model ranks are descriptive, with overlapping intervals at the top.
