# RQ2 independent audit

Independent recomputation of the RQ2 core evidence from the canonical RQ1
rows. Written without reading `scripts/RQ2_core.py` or the lead's condition
and transition files; the comparison against those files is reported in
section 8, after the independent numbers were written.

## 1. Input and provenance

- Input: `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv`
- SHA-256: `cdaff2a532d51b3d70bcdbeefb0acb1ff773810ad807558b638e4015ca25fbb5`
- Rows in file: 74,580; RQ2 subset: 18,645 rows
  (5 conditions x 1,243 candidates x 3 rationale replicas)
- Detector cohort: base `google/gemma-4-E4B-it` plus four fine-tuned Gemma 4 E4B variants

## 2. Method

Unit: **candidate** (`candidate_key` = task + code SHA + generator, D3).
For each (condition, candidate) cell the three rationale replicas are
collapsed by **per-label majority**: a label is predicted when strictly more
than half of the replicas carry it (>=2 of 3). The predicted label set is
the set of majority labels; it is compared as a set against the reference
set. Ties are impossible per label with three replicas and are counted
anyway; a candidate whose replicas are all distinct is also counted as a
tie diagnostic.

Metrics over the four labels {syntax, runtime, functional, correct}:
TP/FP/FN/TN per label, precision = TP/(TP+FP), recall = TP/(TP+FN),
F1 = 2TP/(2TP+FP+FN) with the zero rule (F1=0 when the denominator is 0).
Macro-F1 is the unweighted mean of the four per-label F1 values under that
rule; an undefined-aware variant (mean over classes with a defined F1) is
also reported. Every class has positive support here (17, 79, 272 and 900
candidates), so 2TP+FP+FN>0 for all four classes and the undefined-aware
variant is numerically identical to the zero-rule value; the identity is a
property of the reference distribution, not a validation.
Exact-set accuracy counts candidates whose full predicted set
equals the reference set. The any-failure alert view marks a candidate
positive when its set intersects {syntax, runtime, functional}; `correct`
alone is negative. Undefined ratios are printed as `undefined`.

## 3. Sanity checks

| check | expected | observed | verdict |
|---|---|---|---|
| rows per condition | 3,729 | google/gemma-4-E4B-it: 3,729, trained/gemma-4-e4b-balanced-accuracy-retrained: 3,729, trained/gemma-4-e4b-balanced-macro-f1-best: 3,729, trained/gemma-4-e4b-best: 3,729, trained/gemma-4-e4b-weighted-macro-f1-best: 3,729 | PASS |
| candidates per condition | 1,243 | google/gemma-4-E4B-it: 1,243, trained/gemma-4-e4b-balanced-accuracy-retrained: 1,243, trained/gemma-4-e4b-balanced-macro-f1-best: 1,243, trained/gemma-4-e4b-best: 1,243, trained/gemma-4-e4b-weighted-macro-f1-best: 1,243 | PASS |
| replicas per (condition, candidate) | 3 | {3: 6215} | PASS |
| rationale_index completeness | {0,1,2} per cell | True | PASS |
| duplicate (detector, sample_index) rows | 0 | 0 | PASS |
| empty predicted strings | 0 | 0 | PASS |
| invalid_output rows | 0 | 0 | PASS |
| off-vocabulary label rows | 0 | 3 | **FAIL** |
| duplicate label tokens in a prediction | 0 | 0 | PASS |
| candidates with inconsistent expected labels | 0 | 0 | PASS |
| empty expected strings | 0 | 0 | PASS |
| majority-empty predicted sets | 0 | 1 | **FAIL** |

Majority ties: 0 of 24,860 candidate-label cells (5 conditions x 4 labels x 1,243 candidates); a tie is impossible with three replicas and none was observed. Candidates whose three replicas produce three distinct sets: 0 of 6,215 cells. Candidate-label votes that are non-unanimous (0 < votes < 3): 0 of 24,860.

Predicted-label vocabulary (rows): `{'correct': 10446, 'functional': 7131, 'range': 3, 'runtime': 852, 'syntax': 384}`.
Reference-label vocabulary (rows): `{'correct': 13500, 'functional': 4080, 'runtime': 1185, 'syntax': 255}`.

**Off-vocabulary finding.** 3 rows (1 candidate cell) carry `off_vocabulary_labels={'range': 3}`:
- `trained/gemma-4-e4b-balanced-accuracy-retrained :: HumanEval/156:e6e46585fd1814125b5866ec561072f531aed2d1:gemma4:31b`

All three replicas of that cell store the single token `range` instead
of a label from the four-label vocabulary. `invalid_output` is False and
the predicted string is non-empty, so the stored flags do not mark it;
after vocabulary filtering the cell has an **empty predicted set**. It is
kept in the denominators (1,243 candidates) and reported, not silently
repaired. Section 7 gives the one-cell-excluded sensitivity.

Expected-label distribution per candidate (denominator 1,243):

| reference set | candidates | share |
|---|---|---|
| {correct} | 900 | 72.41% (900/1,243) |
| {functional} | 247 | 19.87% (247/1,243) |
| {runtime} | 54 | 4.34% (54/1,243) |
| {functional, runtime} | 25 | 2.01% (25/1,243) |
| {syntax} | 17 | 1.37% (17/1,243) |

The trivial always-{correct} reference scores 72.41% (900/1,243) exact-set accuracy and macro-F1 0.25
(the correct class scores F1=1, the three failure classes F1=0 because
their support is never predicted), so it already beats the base on exact
accuracy. The denominator for false alarms on reference-correct candidates
is 900; for missed failures it is 343.

## 4. Per-condition results

### 4.1 Exact-set accuracy and macro-F1

| condition | exact matches | exact rate | macro-F1 | macro-F1 (defined-aware) |
|---|---|---|---|---|
| `google/gemma-4-E4B-it` | 575 / 1,243 | 46.26% (575/1,243) | 0.3790 (4 classes) | 0.378998 |
| `trained/gemma-4-e4b-best` | 971 / 1,243 | 78.12% (971/1,243) | 0.5255 (4 classes) | 0.525538 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 915 / 1,243 | 73.61% (915/1,243) | 0.5466 (4 classes) | 0.546627 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 797 / 1,243 | 64.12% (797/1,243) | 0.3580 (4 classes) | 0.358042 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 846 / 1,243 | 68.06% (846/1,243) | 0.3797 (4 classes) | 0.379695 |

### 4.2 Per-class confusion

**`google/gemma-4-E4B-it`** (denominator 1,243 candidates)

| class | TP | FP | FN | support | precision | recall | F1 |
|---|---|---|---|---|---|---|---|
| syntax | 9 | 45 | 8 | 17 | 0.166667 (9/54) | 0.529412 (9/17) | 0.253521 (18/71) |
| runtime | 26 | 101 | 53 | 79 | 0.204724 (26/127) | 0.329114 (26/79) | 0.252427 (52/206) |
| functional | 237 | 505 | 35 | 272 | 0.319407 (237/742) | 0.871324 (237/272) | 0.467456 (474/1014) |
| correct | 344 | 24 | 556 | 900 | 0.934783 (344/368) | 0.382222 (344/900) | 0.542587 (688/1268) |

**`trained/gemma-4-e4b-best`** (denominator 1,243 candidates)

| class | TP | FP | FN | support | precision | recall | F1 |
|---|---|---|---|---|---|---|---|
| syntax | 3 | 9 | 14 | 17 | 0.250000 (3/12) | 0.176471 (3/17) | 0.206897 (6/29) |
| runtime | 22 | 9 | 57 | 79 | 0.709677 (22/31) | 0.278481 (22/79) | 0.400000 (44/110) |
| functional | 189 | 146 | 83 | 272 | 0.564179 (189/335) | 0.694853 (189/272) | 0.622735 (378/607) |
| correct | 770 | 95 | 130 | 900 | 0.890173 (770/865) | 0.855556 (770/900) | 0.872521 (1540/1765) |

**`trained/gemma-4-e4b-weighted-macro-f1-best`** (denominator 1,243 candidates)

| class | TP | FP | FN | support | precision | recall | F1 |
|---|---|---|---|---|---|---|---|
| syntax | 12 | 50 | 5 | 17 | 0.193548 (12/62) | 0.705882 (12/17) | 0.303797 (24/79) |
| runtime | 26 | 22 | 53 | 79 | 0.541667 (26/48) | 0.329114 (26/79) | 0.409449 (52/127) |
| functional | 212 | 174 | 60 | 272 | 0.549223 (212/386) | 0.779412 (212/272) | 0.644377 (424/658) |
| correct | 683 | 65 | 217 | 900 | 0.913102 (683/748) | 0.758889 (683/900) | 0.828883 (1366/1648) |

**`trained/gemma-4-e4b-balanced-macro-f1-best`** (denominator 1,243 candidates)

| class | TP | FP | FN | support | precision | recall | F1 |
|---|---|---|---|---|---|---|---|
| syntax | 0 | 0 | 17 | 17 | undefined (0/0) | 0.000000 (0/17) | 0.000000 (0/17) |
| runtime | 11 | 26 | 68 | 79 | 0.297297 (11/37) | 0.139241 (11/79) | 0.189655 (22/116) |
| functional | 181 | 304 | 91 | 272 | 0.373196 (181/485) | 0.665441 (181/272) | 0.478203 (362/757) |
| correct | 621 | 104 | 279 | 900 | 0.856552 (621/725) | 0.690000 (621/900) | 0.764308 (1242/1625) |

**`trained/gemma-4-e4b-balanced-accuracy-retrained`** (denominator 1,243 candidates)

| class | TP | FP | FN | support | precision | recall | F1 |
|---|---|---|---|---|---|---|---|
| syntax | 0 | 0 | 17 | 17 | undefined (0/0) | 0.000000 (0/17) | 0.000000 (0/17) |
| runtime | 12 | 29 | 67 | 79 | 0.292683 (12/41) | 0.151899 (12/79) | 0.200000 (24/120) |
| functional | 182 | 247 | 90 | 272 | 0.424242 (182/429) | 0.669118 (182/272) | 0.519258 (364/701) |
| correct | 670 | 106 | 230 | 900 | 0.863402 (670/776) | 0.744444 (670/900) | 0.799523 (1340/1676) |

### 4.3 Any-failure alert view

| condition | alert TP | FP | FN | TN | precision | recall | FPR | false alarms on ref-correct | missed failures |
|---|---|---|---|---|---|---|---|---|---|
| `google/gemma-4-E4B-it` | 319 | 556 | 24 | 344 | 36.46% (319/875) | 93.00% (319/343) | 61.78% (556/900) | 556/900 | 24/343 |
| `trained/gemma-4-e4b-best` | 248 | 130 | 95 | 770 | 65.61% (248/378) | 72.30% (248/343) | 14.44% (130/900) | 130/900 | 95/343 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 278 | 217 | 65 | 683 | 56.16% (278/495) | 81.05% (278/343) | 24.11% (217/900) | 217/900 | 65/343 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 239 | 279 | 104 | 621 | 46.14% (239/518) | 69.68% (239/343) | 31.00% (279/900) | 279/900 | 104/343 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 237 | 229 | 106 | 671 | 50.86% (237/466) | 69.10% (237/343) | 25.44% (229/900) | 229/900 | 106/343 |

Alert-cell denominators: predicted positive = TP+FP; reference positive =
TP+FN; reference correct (negative) = 900; reference failing = 343.

## 5. Paired transitions against the base

Same 1,243 candidates in every pair; base is `google/gemma-4-E4B-it`.
Every count in the table is out of 1,243 paired candidates; the McNemar
test uses b + c discordant pairs.

| variant | both correct | both wrong | newly corrected | regressed | net | McNemar exact two-sided p |
|---|---|---|---|---|---|---|
| `trained/gemma-4-e4b-best` | 502 | 199 | 469 | 73 | +396 | 8.72944e-72 (b=469, c=73) |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 508 | 261 | 407 | 67 | +340 | 1.896e-60 (b=407, c=67) |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 476 | 347 | 321 | 99 | +222 | 1.97995e-28 (b=321, c=99) |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 473 | 295 | 373 | 102 | +271 | 2.52881e-37 (b=373, c=102) |

b = discordant pairs corrected by the variant; c = discordant pairs regressed.

### 5.1 Mechanism of corrected decisions

| variant | corrected | newly_detects_failure | newly_clears_correct | retypes_failure | changes_false_alarm_type | still_misses | other_label_change |
|---|---|---|---|---|---|---|---|
| `trained/gemma-4-e4b-best` | 469 | 3 | 433 | 33 | 0 | 0 | 0 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 407 | 6 | 364 | 37 | 0 | 0 | 0 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 321 | 5 | 290 | 26 | 0 | 0 | 0 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 373 | 5 | 339 | 29 | 0 | 0 | 0 |

Shares are of each variant's corrected count, not of 1,243.

### 5.2 Mechanism of regressions

| variant | regressed | newly_detects_failure | newly_clears_correct | retypes_failure | changes_false_alarm_type | still_misses | other_label_change |
|---|---|---|---|---|---|---|---|
| `trained/gemma-4-e4b-best` | 73 | 0 | 0 | 6 | 0 | 60 | 7 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 67 | 0 | 0 | 3 | 0 | 39 | 25 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 99 | 0 | 0 | 16 | 0 | 70 | 13 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 102 | 0 | 0 | 15 | 0 | 74 | 13 |

The six mechanism names were applied as fixed predicates in this order:
(1) reference failing, base no alert, variant alert; (2) reference correct,
base alert, variant no alert; (3) reference failing, both alert, alert set
changed; (4) reference correct, both alert, alert set changed; (5) reference
failing, variant no alert; (6) everything else.

One of the six names is structurally unreachable among discordant pairs,
and one more is unreachable among corrections only. A corrected pair has
the variant equal to the reference, and a regressed pair has the base equal
to the reference. Name (4) would require a reference-correct pair in which
the right-hand detector still alerts, which contradicts correctness; name
(5) cannot occur among corrected pairs because the variant then alerts on
every reference-failing candidate. For
**regressions**, name (5) means the variant drops an alert the base had (a
lost detection), and name (6) in practice means a newly introduced false
alarm on a reference-correct candidate or an off-vocabulary empty
prediction. The zeros in the tables are therefore expected, not missing
data, and the per-detail rows in
`RQ2-independent-transitions.csv` separate the two sub-cases of name (6).

Reference-class split of discordant decisions (denominator = that
variant's corrected or regressed count):

| variant | corrected on ref-failing | corrected on ref-correct | regressed on ref-failing | regressed on ref-correct |
|---|---|---|---|---|
| `trained/gemma-4-e4b-best` | 36/469 | 433/469 | 66/73 | 7/73 |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 43/407 | 364/407 | 42/67 | 25/67 |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 31/321 | 290/321 | 86/99 | 13/99 |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 34/373 | 339/373 | 89/102 | 13/102 |

### 5.3 What the mechanism split implies

Corrections are dominated by clearing false alarms on reference-correct
candidates (`newly_clears_correct`); newly detected failures are rare:

| variant | newly_clears_correct / corrected | newly_detects_failure / corrected | still_misses / regressed |
|---|---|---|---|
| `trained/gemma-4-e4b-best` | 92.32% (433/469) | 0.64% (3/469) | 82.19% (60/73) |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 89.43% (364/407) | 1.47% (6/407) | 58.21% (39/67) |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 90.34% (290/321) | 1.56% (5/321) | 70.71% (70/99) |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 90.88% (339/373) | 1.34% (5/373) | 72.55% (74/102) |

Consistently, the base over-alerts and the variants trade recall for
precision: alert recall is 93.00% (319/343) for the base and 72.30% (248/343) for `gemma-4-e4b-best`, 81.05% (278/343) for `gemma-4-e4b-weighted-macro-f1-best`, 69.68% (239/343) for `gemma-4-e4b-balanced-macro-f1-best`, 69.10% (237/343) for `gemma-4-e4b-balanced-accuracy-retrained`; alert precision is 36.46% (319/875) for the base and 65.61% (248/378) for `gemma-4-e4b-best`, 56.16% (278/495) for `gemma-4-e4b-weighted-macro-f1-best`, 46.14% (239/518) for `gemma-4-e4b-balanced-macro-f1-best`, 50.86% (237/466) for `gemma-4-e4b-balanced-accuracy-retrained`.

The evidence therefore supports a narrower statement than "fine-tuning
improves code-failure detection": on this cohort fine-tuning raises
exact-set accuracy and alert precision mainly by suppressing alerts on
reference-correct code, while alert recall falls and true failure
detection gains are 3-6 candidates. The exact-set gain is real and
strongly significant (exact McNemar p from 2.53e-37 to 8.73e-72 across
the four pairs), but it is not evidence of better failure sensitivity.

## 6. Training-design contrast (descriptive)

| variant | macro-F1 | syntax precision | syntax recall | runtime recall | alert precision | alert recall |
|---|---|---|---|---|---|---|
| `trained/gemma-4-e4b-best` | 0.5255 (4 classes) | 0.250000 (3/12) | 17.65% (3/17) | 27.85% (22/79) | 65.61% (248/378) | 72.30% (248/343) |
| `trained/gemma-4-e4b-weighted-macro-f1-best` | 0.5466 (4 classes) | 0.193548 (12/62) | 70.59% (12/17) | 32.91% (26/79) | 56.16% (278/495) | 81.05% (278/343) |
| `trained/gemma-4-e4b-balanced-macro-f1-best` | 0.3580 (4 classes) | undefined (0/0) | 0.00% (0/17) | 13.92% (11/79) | 46.14% (239/518) | 69.68% (239/343) |
| `trained/gemma-4-e4b-balanced-accuracy-retrained` | 0.3797 (4 classes) | undefined (0/0) | 0.00% (0/17) | 15.19% (12/79) | 50.86% (237/466) | 69.10% (237/343) |

Differences are descriptive: the four variants were selected by different
validation targets and none of these contrasts is a randomized comparison.
`undefined` syntax precision for the two balanced variants means they never
predict syntax on any of the 1,243 candidates (TP+FP=0), so the ratio has
no denominator; their syntax recall is 0/17 by construction. Macro-F1 for
those variants still includes a defined syntax F1 of 0 (the F1 denominator
2TP+FP+FN=17 because support is 17).

## 7. Sensitivity

One candidate in `trained/gemma-4-e4b-balanced-accuracy-retrained` has an
off-vocabulary prediction. Excluding that single candidate from that
condition (1,242 candidates) gives:

| quantity | with cell (n=1,243) | without cell (n=1,242) |
|---|---|---|
| exact matches | 846 | 846 |
| exact rate | 68.06% (846/1,243) | 68.12% (846/1,242) |
| alert TN | 671 | 670 |
| alert FP | 229 | 229 |

The excluded cell has reference {correct}, the base predicts {correct}, and
the variant's three replicas all store `range`; it is a regression by
format, not by detection reasoning.

Because all three replicas agree in every cell of these five conditions,
the row-unit exact rate equals the candidate-unit exact rate exactly
(0.462591, 0.781175, 0.736122, 0.641191 and 0.680611 respectively; 3,729
rows per condition versus 1,243 candidates). The row-vs-candidate gap that
matters for other detectors in RQ1 is absent here, so the majority
collapse does not move any RQ2 number.

## 8. Comparison with the lead files

106 lead-vs-auditor checks were run; 93 agree exactly and 13 differ. The disagreements are listed below; none is an arithmetic disagreement on the central metrics.

| check | lead_value | auditor_value | delta | cause |
|---|---|---|---|---|
| `conditions:ft-best:mcnemar_p` | 0.0 | 8.72944e-72 | 8.73e-72 | presentation: lead field is rounded to four decimals, so every exact value (<1e-27) collapses to 0.0; exact p=8.72944e-72 with b=469, c=73, n=542 |
| `conditions:ft-weighted-mf1:mcnemar_p` | 0.0 | 1.896e-60 | 1.9e-60 | presentation: lead field is rounded to four decimals, so every exact value (<1e-27) collapses to 0.0; exact p=1.896e-60 with b=407, c=67, n=474 |
| `conditions:ft-balanced-mf1:mcnemar_p` | 0.0 | 1.97995e-28 | 1.98e-28 | presentation: lead field is rounded to four decimals, so every exact value (<1e-27) collapses to 0.0; exact p=1.97995e-28 with b=321, c=99, n=420 |
| `conditions:ft-balanced-acc:mcnemar_p` | 0.0 | 2.52881e-37 | 2.53e-37 | presentation: lead field is rounded to four decimals, so every exact value (<1e-27) collapses to 0.0; exact p=2.52881e-37 with b=373, c=102, n=475 |
| `transitions:ft-best:regressed_by_kind:other_label_change` | 67 | 7 | -60 | definitional: lead aggregates lost detections into other_label_change; auditor splits them out as still_misses=60, leaving 7 true new-false-alarm/format regressions |
| `transitions:ft-best:regressed_by_kind:still_misses` | absent | 60 | n/a | definitional: the lead JSON has no still_misses key and folds these lost detections into other_label_change; auditor value 60 is the subset where the variant drops an alert on a reference-failing candidate |
| `transitions:ft-weighted-mf1:regressed_by_kind:other_label_change` | 64 | 25 | -39 | definitional: lead aggregates lost detections into other_label_change; auditor splits them out as still_misses=39, leaving 25 true new-false-alarm/format regressions |
| `transitions:ft-weighted-mf1:regressed_by_kind:still_misses` | absent | 39 | n/a | definitional: the lead JSON has no still_misses key and folds these lost detections into other_label_change; auditor value 39 is the subset where the variant drops an alert on a reference-failing candidate |
| `transitions:ft-balanced-mf1:regressed_by_kind:other_label_change` | 83 | 13 | -70 | definitional: lead aggregates lost detections into other_label_change; auditor splits them out as still_misses=70, leaving 13 true new-false-alarm/format regressions |
| `transitions:ft-balanced-mf1:regressed_by_kind:still_misses` | absent | 70 | n/a | definitional: the lead JSON has no still_misses key and folds these lost detections into other_label_change; auditor value 70 is the subset where the variant drops an alert on a reference-failing candidate |
| `transitions:ft-balanced-acc:regressed_by_kind:other_label_change` | 87 | 13 | -74 | definitional: lead aggregates lost detections into other_label_change; auditor splits them out as still_misses=74, leaving 13 true new-false-alarm/format regressions |
| `transitions:ft-balanced-acc:regressed_by_kind:still_misses` | absent | 74 | n/a | definitional: the lead JSON has no still_misses key and folds these lost detections into other_label_change; auditor value 74 is the subset where the variant drops an alert on a reference-failing candidate |
| `sanity:off_vocabulary_cell` | not reported | 3 rows / 1 cell (`range`) | n/a | coverage gap: lead files contain no sanity block; canonical CSV flags off_vocabulary_labels=range on trained/gemma-4-e4b-balanced-accuracy-retrained :: HumanEval/156:e6e46585fd1814125b5866ec561072f531aed2d1:gemma4:31b; canonical RQ2 rows have 0 empty predicted strings and 0 invalid_output rows, so the empty prediction only appears after vocabulary filtering |

The five condition rows (exact count/rate, macro-F1, alert precision and
recall, false alarms on reference-correct candidates, missed failures) and
the corrected/regressed/net counts reproduce the lead file to the precision
it reports. All 80 per-class confusion cells (5 conditions x 4 classes x
support/TP/FP/FN/TN) are identical.

Two defects in the lead artefacts are worth stating plainly.

1. **`mcnemar_p` is stored as `0.0` for all four variants.** The exact
   two-sided McNemar p-values are far below 1e-27 but not zero; a p-value
   of exactly zero is impossible. As written, the field is wrong. The
   rounded value should be replaced by the exact value or by a bound such
   as `<1e-27`. This is a presentation defect, not a disagreement about
   significance.
2. **The regression mechanism table hides the dominant mechanism.** The
   lead JSON records only `other_label_change` (67, 64, 83, 87) and
   `retypes_failure` for regressions. Most of `other_label_change` is
   actually lost detections: cases where the base alerted on a
   reference-failing candidate and the variant returns no alert. Separating
   them changes the reading of the regressions: for `ft-best`, 60 of 73
   regressions are lost detections, not new false alarms. The totals
   reconcile exactly (e.g. 60 + 7 = 67), so this is a taxonomy
   aggregation, not an arithmetic error.

One data-quality finding affects the lead's `ft-balanced-acc` row but is not
visible in it: 3 rows (1 candidate x 3 replicas) store the off-vocabulary
token `range`. Its predicted set is empty after vocabulary
filtering, so the condition's 846/1,243 exact count and 102 regressions each
include one format failure. The row-level flags (`invalid_output=False`,
non-empty string) do not mark it, so the '0 invalid / 0 empty predictions'
sanity statement is true only at the raw-string level.

## 9. Reproduction

```bash
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py
```

Deterministic: input order, fixed condition order, no sampling, no model
calls. Runtime is a few seconds on one core.
