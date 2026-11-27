# RQ2 differential alert risk and uncertainty

Source: `scripts/RQ2_risk.py`; tables `risk/RQ2-alert-risk.csv` and
`risk/RQ2-paired-uncertainty.json`. Intervals are task-clustered paired
bootstraps (113 task clusters, 2,000 draws, seed 20261124, percentile),
exploratory and without multiplicity control.

## 1. The trade, with uncertainty

| Contrast vs base | Exact-set delta | Alert precision delta | Alert recall delta | Missed-failure-rate delta |
|---|---|---|---|---|
| ft-best | +31.9 pp (25.1 to 38.6) | +29.2 pp (22.2 to 36.6) | −20.7 pp (−29.5 to −12.5) | +20.7 pp (12.5 to 29.5) |
| ft-weighted-mf1 | +27.4 pp (21.2 to 33.7) | +19.7 pp (14.3 to 25.9) | −12.0 pp (−20.1 to −4.3) | +12.0 pp (4.3 to 20.1) |
| ft-balanced-mf1 | +17.9 pp (11.2 to 24.3) | +9.7 pp (4.4 to 15.0) | −23.3 pp (−33.8 to −13.9) | +23.3 pp (13.9 to 33.8) |
| ft-balanced-acc | +21.8 pp (15.3 to 28.9) | +14.4 pp (8.4 to 20.7) | −23.9 pp (−34.4 to −14.2) | +23.9 pp (14.2 to 34.4) |

Every interval excludes zero. The direction is identical in all four variants:
agreement and precision improve, recall and missed-failure rate worsen. The
magnitude of the recall loss differs by design (12.0 to 23.9 pp), so the trade is
not uniform across the training variants.

## 2. False-alarm composition

On the 900 reference-correct candidates:

| Condition | False alarms | Functional | Runtime | Syntax | Mixed |
|---|---|---|---|---|---|
| base-e4b | 556 (61.8%) | 445 | 59 | 33 | 19 |
| ft-best | 130 (14.4%) | 118 | 5 | 7 | 0 |
| ft-weighted-mf1 | 217 (24.1%) | 154 | 19 | 44 | 0 |
| ft-balanced-mf1 | 279 (31.0%) | 263 | 16 | 0 | 0 |
| ft-balanced-acc | 229 (25.4%) | 209 | 19 | 0 | 1 |

The base's dominant error is calling correct programs `functional` (445 cases);
fine-tuning removes most of that. The weighted variant trades some of the gain
for syntax accusations (44), consistent with its retained syntax recall.

## 3. Missed-failure composition

On the 343 reference-failing candidates:

| Condition | Missed | Functional | Runtime | Functional+Runtime | Syntax |
|---|---|---|---|---|---|
| base-e4b | 24 (7.0%) | 11 | 5 | 7 | 1 |
| ft-best | 95 (27.7%) | 62 | 16 | 11 | 6 |
| ft-weighted-mf1 | 65 (19.0%) | 40 | 17 | 7 | 1 |
| ft-balanced-mf1 | 104 (30.3%) | 70 | 15 | 13 | 6 |
| ft-balanced-acc | 106 (30.9%) | 72 | 15 | 13 | 6 |

Fine-tuning's new missed failures are concentrated in functional mismatches
(62 of 95 for ft-best) and in runtime (16), with a further 11 in the
runtime+functional overlap. The base misses almost no functional failures; the
fine-tunes miss many because they now answer `{correct}` to failing programs
that used to be flagged.

## 4. Reading the trade

The same change that removes 426 false alarms (ft-best) adds 71 missed failures.
Because the cohort has 900 correct and 343 failing candidates, a policy that
shifts toward approval gains more exact-set matches per switched decision than it
loses. Exact-set accuracy therefore rises even though the detector becomes less
sensitive to failure. Macro-F1, which weights the rare error classes equally,
captures this and rises far less (0.379 to 0.525) or not at all.

Any claim that fine-tuning makes the detector "more reliable" must therefore
state which reliability: agreement with the reference under the cohort's
prevalence, or the ability to flag failures. The evidence supports the first and
does not support the second.
