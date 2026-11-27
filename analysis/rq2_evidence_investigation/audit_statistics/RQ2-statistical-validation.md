# S3. Statistical validation

Computed by `scripts/S3_stat_audit.py`; tables `RQ2-bootstrap-recheck.csv`,
`RQ2-clustering-diagnostics.csv`, `RQ2-mcnemar.csv`, `RQ2-independence-claims.csv`.

## 1. Clustering diagnostics (why McNemar is not decisive)

| Metric | Value |
|---|---|
| Tasks (clusters) | 113 |
| Candidates | 1,243 |
| Candidates per task | exactly 11 (one per generator) |
| ICC of base exact correctness across tasks | 0.3995 |
| Design effect | 4.995 |
| Effective sample size at equal clusters | 248.8 |

Candidates within a task share the task, the generator set and the oracle. The observed intraclass
correlation (0.40) and design effect (5.0) mean the effective information is about 249 independent
units, not 1,243. Any test that treats the 1,243 candidates as independent is anti-conservative.

## 2. McNemar (descriptive only)

| Variant | Corrected | Regressed | Exact two-sided p | Status |
|---|---:|---:|---|---|
| ft-best | 469 | 73 | 8.73e-72 | descriptive; clustering invalidates the independence assumption |
| ft-weighted-mf1 | 407 | 67 | 1.90e-60 | descriptive |
| ft-balanced-mf1 | 321 | 99 | 1.98e-28 | descriptive |
| ft-balanced-acc | 373 | 102 | 2.53e-37 | descriptive |

The direction and the magnitude of the imbalance are real. The p-values are not cluster-valid
inference and must not be presented as decisive.

## 3. Task-clustered paired bootstrap, 10,000 draws

Method: resample the 113 tasks with replacement, keep all 11 candidates of each sampled task,
recompute paired deltas on the paired candidates within the draw; percentile intervals; seed
20261124. Point estimates and intervals:

| Variant | Exact delta (95% CI) | Precision delta (95% CI) | Recall delta (95% CI) | Missed-rate delta (95% CI) |
|---|---|---|---|---|
| ft-best | +0.3186 (0.2486, 0.3910) | +0.2915 (0.2219, 0.3625) | -0.2070 (-0.2978, -0.1247) | +0.2070 (0.1247, 0.2978) |
| ft-weighted-mf1 | +0.2735 (0.2116, 0.3387) | +0.1970 (0.1421, 0.2549) | -0.1195 (-0.2047, -0.0428) | +0.1195 (0.0428, 0.2047) |
| ft-balanced-mf1 | +0.1786 (0.1110, 0.2454) | +0.0968 (0.0427, 0.1511) | -0.2332 (-0.3345, -0.1381) | +0.2332 (0.1381, 0.3345) |
| ft-balanced-acc | +0.2180 (0.1472, 0.2880) | +0.1440 (0.0826, 0.2070) | -0.2391 (-0.3447, -0.1398) | +0.2391 (0.1398, 0.3447) |

All intervals exclude zero, and all four variants point the same way. Compared with the stored
2,000-draw intervals the 10,000-draw intervals are nearly identical for precision, recall and
missed rate and slightly wider for exact agreement (for example ft-best exact 0.2486 to 0.3910
versus 0.251 to 0.386). No direction changes and no interval crosses zero.

## 4. Claims that depend on inappropriate independence or denominators

| Claim or practice | Problem | Correction |
|---|---|---|
| "p = 8.7e-72 proves the improvement" | McNemar assumes 1,243 independent pairs; ICC 0.40, design effect 5.0 | Report the imbalance as descriptive and the clustered interval as the evidence |
| Any interval or test computed at row unit (3,729) | replicas are the same input repeated; not independent observations | Use candidate unit; replicas are unanimous for these five conditions |
| "n = 1,243 independent candidates" | 11 candidates per task | State 113 task clusters; effective n about 249 |
| Per-class comparisons on 17 syntax positives | sparse support, no interval | Report counts only, no test |
| "426 fewer false alarms and 71 more missed failures" as one contrast | two strata, two denominators | Report separately (S1, S2) |

Multiplicity: four variants x four contrasts = sixteen exploratory comparisons, unadjusted. A Holm
or Bonferroni correction would not change any conclusion because every clustered interval excludes
zero by a wide margin, but the analyses should still be labelled exploratory.

## 5. Deliverables

`RQ2-bootstrap-recheck.csv`, `RQ2-clustering-diagnostics.csv`, `RQ2-mcnemar.csv`,
`RQ2-independence-claims.csv`, `scripts/S3_stat_audit.py`.
