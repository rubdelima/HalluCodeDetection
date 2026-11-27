# S5. Label integrity

Computed by `scripts/S5_label_audit.py`; tables `RQ2-offvocabulary.csv`,
`RQ2-label-inconsistencies.csv`, `RQ2-label-sensitivity.csv`.

## 1. Out-of-vocabulary predictions

Three rows contain the string `range`: the three replicas of one balanced-Accuracy prediction for
`HumanEval/156:e6e46585fd1814125b5866ec561072f531aed2d1:gemma4:31b`. No other out-of-vocabulary
label exists in the five RQ2 conditions (or in any of the 74,580 canonical rows). The prediction is
`{range}` in all replicas, so the parsed majority is `{range}` and the four-class metrics ignore it.

## 2. Other classification inconsistencies

| Check | Count in the five conditions |
|---|---|
| Empty predictions (as stored) | 0 |
| Duplicate labels inside one prediction | 0 |
| `correct` combined with an error label | 0 |
| Stored predicted list disagreeing with the parsed set | 0 |
| Expected labels inconsistent across conditions for a candidate | 0 |
| Expected labels outside the four-label vocabulary | 0 |

So the correct wording is: **zero parser-invalid or missing responses, and one candidate whose
three replicas carry an out-of-vocabulary prediction**. `invalid_output=False` does not imply that
every prediction is semantically valid.

## 3. Influence

| Treatment | Exact | Macro-F1 | Alert TP/FP/FN/TN | Alert precision | Alert recall |
|---|---|---|---|---|---|
| As stored | 846/1,243 = 0.6806 | 0.3797 | 237/229/106/671 | 0.5086 | 0.6910 |
| Vocabulary filtered (`range` removed, empty set) | 846/1,243 = 0.6806 | 0.3797 | 237/229/106/671 | 0.5086 | 0.6910 |
| Affected candidate excluded | 846/1,242 = 0.6812 | 0.3798 | 237/229/106/670 | 0.5086 | 0.6910 |

The affected candidate is reference-correct. As stored, `{range}` is not an alert, so it counts as a
true negative; filtering it to the empty set also counts as no alert. Excluding the candidate
removes one true negative and changes no reported conclusion, at a cost of one candidate of
denominator.

## 4. Note on the balanced-Accuracy false-alarm count

The binary-alert reconciliation (S2) reports 340 false alarms removed for this variant against 339
exact corrections. The extra case is this same candidate: the fine-tune removes the alert by
predicting the out-of-vocabulary label, which is not `{correct}` and therefore not an exact match.
This is a definitional consequence of the vocabulary, not an error in either count.

## 5. Deliverables

`RQ2-offvocabulary.csv`, `RQ2-label-inconsistencies.csv`, `RQ2-label-sensitivity.csv`,
`scripts/S5_label_audit.py`.
