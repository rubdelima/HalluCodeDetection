# Independent verification of the corrected analyses

**Scope:** read-only check of the corrected post-review analyses. No model, compiler, Pyright,
EvalPlus, candidate or training execution. Inputs are frozen records; the analysis package was
recomputed by a separate implementation with separate seeds. This report verifies the corrected
numbers, not the manuscript, which was not edited.

## Verdict

All 20 independent interval checks pass. The corrected point estimates for informedness
differences differ materially from the previously published values; the balanced-accuracy false-
alarm-removal count is 340, not 339; the Pyright name-binding count is 260 total (200 unsupported,
60 supported), not 260 unsupported; and the complete training history is 54 trials across three
databases, not 29. These are documented in `discrepancy_ledger.csv` and must be applied only with
author approval.

## Inputs and hashes

| Input | Rows | SHA-256 prefix |
|---|---:|---|
| `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv` | 74,580 | `cdaff2a532d51b3d` |
| `analysis/rq3_evidence_investigation/final_verification/tables/V01-pair-status.csv` | 24,860 | `51a425a6363de429` |
| `data/results/evalplus/optuna_trials.db` | 29 trials | `581c759343378303` |
| `results/phase3_balanced_no_syntax/optuna_trials.db` | 24 trials | `eb2d86b9ae684e3f` |
| `results/phase3_accuracy_retrain/optuna_trials.db` | 1 trial | `11ba6d392797f97b` |

## Estimands and interval construction

- Unit: candidate (`task:sha1(code):generator`), 1,243 from 113 tasks; repeated judgments are
  aggregated by per-label majority for RQ1/RQ2, and by alert of that set for Table 4.
- Clustering: tasks for all marginal and paired intervals (113 clusters). Feedback intervals use
  two-way clustering over tasks and the 20 detectors (2,000 draws); marginal model intervals use
  10,000 task resamples.
- Interval: percentile 95%, two-sided; undefined draws (zero denominator) are counted and excluded
  from the percentile, never set to zero.
- Seeds: main corrected outputs use seed 20261125; the independent implementation uses seed 777.
  Independent and main intervals are required to agree within 0.02 (0.03 for informedness
  differences).
- Point estimates are computed on the complete observed cohort, not on a bootstrap sample. The
  previous script's informedness point estimate used the last bootstrap sample; that bug is fixed.

## Independent checks

Full 20-row table: `verification/ci_checks.csv`. Key rows:

| Metric | Model | Point | Main CI | Independent CI | Status |
|---|---|---:|---|---|---|
| Exact | E4B base | 0.4626 | 0.4006–0.5270 | 0.3990–0.5261 | PASS |
| Exact | Accuracy-oriented | 0.7812 | 0.7313–0.8270 | 0.7321–0.8286 | PASS |
| Precision | E4B base | 0.3646 | 0.2944–0.4389 | 0.2946–0.4359 | PASS |
| Precision | Accuracy-oriented | 0.6561 | 0.5714–0.7379 | 0.5706–0.7358 | PASS |
| J | E4B base | 0.3123 | 0.2272–0.3999 | 0.2273–0.3981 | PASS |
| J | Accuracy-oriented | 0.5786 | 0.4714–0.6779 | 0.4715–0.6783 | PASS |
| ΔJ vs base | Accuracy-oriented | +0.2663 | 0.1471–0.3804 | 0.1478–0.3758 | PASS |
| ΔJ vs base | Weighted | +0.2571 | 0.1468–0.3611 | 0.1491–0.3585 | PASS |
| ΔJ vs base | Balanced accuracy | +0.1243 | 0.0017–0.2426 | −0.0015–0.2445 | PASS |
| Exact vs Always-Correct | Accuracy-oriented | +0.0571 | 0.0072–0.1094 | 0.0072–0.1086 | PASS |
| Exact vs Always-Correct | Gemma 4 31B | +0.0040 | −0.0362–0.0426 | −0.0354–0.0442 | PASS |
| Feedback exact | pooled | −0.0107 | −0.0458–0.0156 | −0.0464–0.0170 | PASS |
| Feedback recall | pooled | +0.0515 | 0.0123–0.0985 | 0.0116–0.0995 | PASS |
| Feedback FPR | pooled | +0.0449 | 0.0008–0.1033 | −0.0016–0.1057 | PASS (boundary sensitive) |

The feedback FPR interval is the only one whose inclusion of zero depends on the seed: the main
seed gives a lower bound of 0.0008, the independent seed −0.0016. The correct reporting is a
borderline increase, not a robust one.

## Anchor reproduction

- Base E4B: exact 575, alerts 875, TP 319, FP 556.
- Accuracy-oriented: 971, 248, 130; weighted: 915, 278, 217.
- Informedness: 0.312251, 0.578588, 0.569385, 0.513366 (Muse), 0.506404 (GPT-OSS; binary-majority
  alternative 0.503071).
- 756 judgments: 147 Runtime, 435 Functional without Runtime, 152 only-Correct, 20 Syntax, 2 empty.
- Feedback: 24,860 attempted, 19 ties, 6 missing, 24,835 valid, 1,631 corrected, 1,896 regressed.
- Pyright: 23 candidates, 460 cells, 140 matched, 320 unsupported, 560 diagnostics.

## Aggregation reconciliation

- Nine of 24,860 cells have non-empty individual predictions but an empty per-label majority set.
  These are the only cells where binary majority and alert of the set differ (set no-alert, binary
  alert); the list is `evidence/empty_aggregate_cells.csv`.
- Unanimity across the 14 general SLMs: binary convention 98 all-alert (84 reference failing) and
  69 all-silent (65 correct); set convention 97 and 69. The manuscript's 98/84 is the binary
  convention; if Table 4's set convention is used for unanimity, report 97/83.
- No individual stored prediction is empty; the nine empty aggregates are not empty responses.

## Single-response sensitivity

`tables/rq3_one_response_all_indices.csv` reports all three repetition indices, without selecting a
favorable one:

| Population | n | Exact delta (indices 0/1/2) | Recall delta | FPR delta |
|---|---:|---|---|---|
| Matched valid | 24,835 | −0.96 / −1.07 / −1.05 pp | +5.26 / +5.15 / +5.14 | +4.42 / +4.48 / +4.49 |
| All available (incl. ties) | 24,854 | −0.95 / −1.06 / −1.05 | +5.22 / +5.12 / +5.09 | +4.40 / +4.44 / +4.48 |

Direction is stable; exact remains near zero and negative.

## Pyright groups

| Group | Candidates | Cells | Supported | Unsupported | Corrected | Regressed |
|---|---:|---:|---:|---:|---:|---:|
| Name/binding | 13 | 260 | 60 | 200 | 18 | 100 |
| Call/argument | 5 | 100 | 40 | 60 | 5 | 24 |
| Type consistency | 2 | 40 | 0 | 40 | 1 | 16 |
| Attribute/index | 2 | 40 | 40 | 0 | 26 | 1 |
| Optional value | 1 | 20 | 0 | 20 | 0 | 3 |

The 200 count is the unsupported subset of the 260 name-binding cells; 60 are supported. All 200
name-binding unsupported cells mention undefined `List` (10 candidates). All 460 warning cells have
a valid feedback pair (0 missing pairs). The effective sample is 23 candidates, not 460 independent
observations.

## Training provenance

| Database | Study | Trials | Complete | Pruned | Failed | Running | Best trial |
|---|---|---:|---:|---:|---:|---:|---|
| main | hallucination_detection | 21 | 15 | 4 | 1 | 1 | 15 (0.6665) |
| main | macro_f1_weighted | 8 | 6 | 1 | 0 | 1 | 28 (0.5239) |
| balanced | balanced_no_syntax | 24 | 19 | 4 | 0 | 1 | 17 (0.4381) |
| retrain | accuracy_retrain_713 | 1 | 1 | 0 | 0 | 0 | 1 (0.6970) |
| **Total** | 4 studies | **54** | **41** | **9** | **1** | **3** | |

Checkpoint mapping is in `tables/checkpoint_trial_mapping.csv`. The 29 main-database trials are not
the complete search history.

## Table 6 and decision cost

- Direct recount: base false alarms 556; balanced-accuracy checkpoint retains 216 and removes
  **340** (556 − 216). The previous 339 is a one-count error. All other transition counts match.
- Decision cost: `r × FN + FP`, with `r` a hypothetical miss-to-false-alarm ratio. At r=1 the integer
  costs are base 580, Muse 209, accuracy-oriented 225, weighted 282; r=2 accuracy 320; r=5 weighted
  542; r=10 base 796. These are parametric illustrations, not measured review costs.

## Limitations

- Intervals are percentile bootstrap with Monte Carlo error; the FPR feedback boundary is
  seed-sensitive.
- No new inference, tool execution, or benchmark execution was performed.
- The correction package does not edit the manuscript; the values above are the source for a later
  authorized writing pass.
