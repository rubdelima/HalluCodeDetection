# RQ2 reliability: what specialized training changes

All numbers are candidate unit (1,243), per-label majority of three identical
requests, recomputed from the frozen canonical table by
`scripts/RQ2_core.py`.

## 1. Aggregate

| Condition | Exact | Macro-F1 | Alert precision | Alert recall | False alarms (of 900 correct) | Missed failures (of 343) |
|---|---|---|---|---|---|---|
| base-e4b | 575/1,243 = 0.4626 | 0.3790 | 0.3646 | 0.9300 | 556 (61.8%) | 24 (7.0%) |
| ft-best | 971/1,243 = 0.7812 | 0.5255 | 0.6561 | 0.7230 | 130 (14.4%) | 95 (27.7%) |
| ft-weighted-mf1 | 915/1,243 = 0.7361 | 0.5466 | 0.5616 | 0.8105 | 217 (24.1%) | 65 (19.0%) |
| ft-balanced-mf1 | 797/1,243 = 0.6412 | 0.3580 | 0.4614 | 0.6968 | 279 (31.0%) | 104 (30.3%) |
| ft-balanced-acc | 846/1,243 = 0.6806 | 0.3797 | 0.5086 | 0.6910 | 229 (25.4%) | 106 (30.9%) |

Exact-set agreement rises by 17.9 to 31.9 points, but macro-F1 rises by 0.08 at
most (ft-best) and is *below* the base for ft-balanced-mf1. Alert precision and
recall move in opposite directions in every variant.

## 2. Per-class behaviour

| Condition | Syntax R | Runtime R | Functional R | Correct R |
|---|---|---|---|---|
| base-e4b | 0.529 (n=17) | 0.329 (n=79) | 0.871 (n=272) | 0.382 (n=900) |
| ft-best | 0.176 | 0.279 | 0.695 | 0.856 |
| ft-weighted-mf1 | 0.706 | 0.329 | 0.779 | 0.759 |
| ft-balanced-mf1 | 0.000 | 0.139 | 0.665 | 0.690 |
| ft-balanced-acc | 0.000 | 0.152 | 0.669 | 0.744 |

Two variants never emit `syntax` (precision undefined, not zero). Runtime recall
does not improve in any variant and falls in the balanced ones. Functional
recall falls everywhere while Correct recall rises sharply.

Runtime precision rises from 0.205 (base) to 0.710 (ft-best) and 0.542
(ft-weighted) because the fine-tunes stop adding runtime labels indiscriminately;
the recall column shows that this is achieved by not predicting runtime, not by
more accurate runtime evidence.

## 3. Paired decisions against the base

| Condition | Both right | Both wrong | Corrected | Regressed | Net | McNemar p |
|---|---|---|---|---|---|---|
| ft-best | 502 | 199 | 469 | 73 | +396 | 8.7e-72 |
| ft-weighted-mf1 | 508 | 261 | 407 | 67 | +340 | 1.9e-60 |
| ft-balanced-mf1 | 476 | 347 | 321 | 99 | +222 | 2.0e-28 |
| ft-balanced-acc | 473 | 295 | 373 | 102 | +271 | 2.5e-37 |

Mechanism of the 469 corrections (ft-best): 433 remove a false alarm on a
reference-correct candidate, 33 change the type of a correctly flagged failure,
and only 3 newly detect a failure the base had missed. Of the 73 regressions,
60 are failures the base detected and the fine-tune clears, 6 change a correct
failure flag into the wrong type, and 7 are other label changes. In other words,
the exact-set gain is mostly the removal of over-alerting, not new failure
detection, while the losses are mostly lost detections.

## 4. What the training design changes

- The weighted-loss variant is the only one that keeps and even raises syntax
  recall (0.706) and it has the highest macro-F1 (0.5466), at the cost of the
  largest syntax false-positive count among the fine-tunes (50).
- The two class-balanced variants lose syntax entirely and fall to 0.139 to 0.152
  runtime recall; one is below the base on macro-F1.
- The accuracy-targeted variant sits between them: large exact gain, modest
  macro-F1 gain, no syntax predictions.

These are descriptive differences between four non-replicated training runs;
they do not identify the causal contribution of any single training component.
