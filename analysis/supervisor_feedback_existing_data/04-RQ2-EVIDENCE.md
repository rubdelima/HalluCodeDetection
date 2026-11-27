# RQ2 evidence: specialization, calibration, cost

Sources: `tables/rq2_informedness.csv`, `rq2_informedness_vs_base.csv`,
`rq2_false_alarm_decomp.csv`, `rq2_decision_cost.csv`; provenance check in
`provenance/PROVENANCE-CHECK.md`.

## Matched performance

| Condition | Exact | Precision | Recall | FA/900 | Missed/343 | J [CI] |
|---|---:|---:|---:|---:|---:|---|
| E4B base | 575 | 36.5 | 93.0 | 556 | 24 | 0.312 [0.226–0.396] |
| Accuracy-oriented | 971 | 65.6 | 72.3 | 130 | 95 | 0.579 [0.474–0.681] |
| Weighted Macro-F1 | 915 | 56.2 | 81.0 | 217 | 65 | 0.569 [0.464–0.664] |
| Balanced Macro-F1 | 797 | 46.1 | 69.7 | 279 | 104 | 0.387 [0.267–0.504] |
| Balanced accuracy | 846 | 50.9 | 69.1 | 229 | 106 | 0.437 [0.321–0.552] |

The reviewer's checks reproduce: 31.2, 57.9, 56.9, 51.3, 50.6 (Muse, GPT-OSS). Paired ΔJ vs base:
accuracy +0.229 [0.152–0.380]; weighted +0.243 [0.152–0.360]; balanced accuracy +0.112
[−0.001–0.246]; balanced Macro-F1 +0.168 [−0.044–0.186]. The two primary checkpoints show genuine
informedness gains; the balanced ones are not distinguishable from the base on this endpoint.

## False-alarm decomposition (900 correct)

Base 556: 445 Functional-only, 59 Runtime-only, 33 Syntax-only, 19 multiple. Accuracy-oriented 130:
118 Functional-only, 5 Runtime-only, 7 Syntax-only, 0 multiple. The reduction is mostly less
Functional over-alerting; Syntax-only is 5.9% of base false alarms.

## Decision-cost sensitivity

Cost = r·FN + FP per candidate; r = miss-to-false-alarm ratio. At r=1: Muse 0.168, accuracy 0.181,
base 0.467. At r=2: accuracy 0.257; r=5: weighted 0.436; r=10: base 0.640. No condition dominates;
the preferred checkpoint depends on the cost ratio. These are hypothetical ratios, not measured
review costs.

## Provenance

29 Optuna trials (2 studies), 21 complete. Four checkpoints have local records and validation
metrics (accuracy 66.65; weighted MF1 52.39/accuracy 63.15; balanced MF1 67.21/43.81; balanced
accuracy 69.70/37.65). Two sit outside the main results directory. No label-only or rationale-only
ablation exists; the comparison is of the bundled procedure.
