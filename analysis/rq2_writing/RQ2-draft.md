# RQ2 draft (superseded)

> Superseded by `sqj/sections/05_results_rq2.tex`. The numbers below are historical; use `RQ2-final-validated-evidence.md` and the validated tables.

# RQ2. Specialized fine-tuning shifts the balance between approval and failure detection

**RQ2.** To what extent does specialized fine-tuning improve the reliability of
code-failure detection?

Specialized fine-tuning changes what the detector does, but not in the direction
the word "improve" usually implies. On the held-out cohort, fine-tuning raises
exact label-set agreement with the reference from 575 of 1,243 candidates
(46.3%) to between 797 of 1,243 (64.1%) and 971 of 1,243 (78.1%). It does so
mainly by withdrawing fault alerts: of the 469 decisions the strongest variant
corrects, 433 remove an alarm on a program that passed the reference suite and
only 3 flag a failure the base model had missed. Alert precision rises from
0.365 to between 0.508 and 0.656, while alert recall falls from 0.930 to between
0.691 and 0.810 and the missed-failure rate rises from 24 of 343 (7.0%) to
between 65 of 343 (19.0%) and 106 of 343 (30.9%). The four training designs
differ in how large this trade is, and one of them is worse than the base model
on macro-F1. Because all fine-tunes were trained on label plus teacher-rationale
data with no rationale-only ablation, none of these changes can be attributed to
the rationales as such.

## 1. Agreement rises while failure sensitivity falls

Table 1 reports the five conditions at candidate level, where each of the 1,243
candidates is one program from one generator and the three identical requests
are collapsed by per-label majority. The reference contains 900 correct
candidates (72.4%) and 343 failing candidates (27.6%).

| Condition | Exact | Macro-F1 | Alert precision | Alert recall | False alarms of 900 correct | Missed failures of 343 |
|---|---|---|---|---|---|---|
| Base E4B | 575/1,243 (46.3%) | 0.379 | 319/875 (36.5%) | 319/343 (93.0%) | 556 (61.8%) | 24 (7.0%) |
| Best | 971/1,243 (78.1%) | 0.525 | 248/378 (65.6%) | 248/343 (72.3%) | 130 (14.4%) | 95 (27.7%) |
| Weighted, Macro-F1 | 915/1,243 (73.6%) | 0.547 | 278/495 (56.2%) | 278/343 (81.1%) | 217 (24.1%) | 65 (19.0%) |
| Balanced, Macro-F1 | 797/1,243 (64.1%) | 0.358 | 239/518 (46.1%) | 239/343 (69.7%) | 279 (31.0%) | 104 (30.3%) |
| Balanced, Accuracy | 846/1,243 (68.1%) | 0.380 | 237/466 (50.9%) | 237/343 (69.1%) | 229 (25.4%) | 106 (30.9%) |

Exact agreement improves by 17.9 to 31.9 percentage points, and every paired
interval excludes zero (task-clustered bootstrap over 113 tasks, 2,000 draws; for
the best variant, +31.9 points with a 95% interval from 25.1 to 38.6). Macro-F1
tells a different story. It rises at most from 0.379 to 0.547, and the balanced
Macro-F1 variant falls below the base model at 0.358. The gap between the two
aggregates is the first sign that specialization is not changing the detector's
evidence use so much as its propensity to accuse.

The per-class recalls make the direction explicit. Functional recall falls from
237 of 272 (87.1%) to between 181 of 272 (66.5%) and 212 of 272 (77.9%), and
correct recall rises from 344 of 900 (38.2%) to between 621 of 900 (69.0%) and
770 of 900 (85.6%). Runtime recall is 26 of 79 (32.9%) at the base and does not
improve in any variant: 22 of 79 (27.9%) for the best, 26 of 79 (32.9%) for the
weighted variant, and 11 of 79 (13.9%) to 12 of 79 (15.2%) for the balanced
ones. The base model's 556 false alarms on correct programs, 445 of them
functional accusations, are the behaviour the training removes.

## 2. Newly corrected decisions are mostly cleared false alarms

Pairing each fine-tune with the base model on the same 1,243 candidates shows
where the gain comes from. The best variant corrects 469 decisions and breaks
73, a net gain of 396 (exact McNemar p = 8.7e-72). The mechanism split is
decisive: 433 corrections remove an alarm on a program the reference labels
correct, 33 change the type of an already flagged failure, and only 3 add an
alarm to a failure the base had missed. The losses mirror the gain: 60 of the 73
regressions are failures that the base detected and the fine-tune clears, 6
change the type of a correct failure flag, and 7 are other label changes. The
weighted variant corrects 407 and breaks 67, the two balanced variants correct
321 and 373 and break 99 and 102. Every variant, including the weakest, produces
far more cleared false alarms than newly detected failures: 290 against 5 for
the balanced Macro-F1 variant.

The change is broad rather than driven by a few tasks or generators. The 469
corrections of the best variant cover 93 of the 113 held-out tasks, and the five
tasks with the most corrections account for only 53 of them (11.3%); ten of the
eleven generators contribute at least one correction, and the most represented
generator accounts for 85 (18.1%). The 73 regressions are spread over 30 tasks.
The six selected decisions discussed below therefore illustrate mechanisms that
the aggregate data already show to be widespread (469 corrections across 93
tasks); they are not the source of the aggregate result.

The six selected decisions show the same pattern at code level: 2 corrections, 1 newly detected failure, 1 new false alarm, 1 lost detection and 1 shared runtime miss. In one Mbpp task,
the base model called a function that passed 105 reference tests and failed none
a syntax error, and all four fine-tunes returned the correct label; the code
compiles and the detector's own raw answer named no line. In another, the base
model labelled a correct binomial sum functional while all four fine-tunes
agreed with the reference. The reverse direction is equally concrete: in an Mbpp
task where the base model caught an `IndexError` on a plus-suite input with
73 tests passing and 34 failing, all four fine-tunes returned correct and lost
the runtime label. New failure detection is rare rather than absent: in one case
with two genuine failing inputs, the best and weighted variants added a
functional alert that the base and the two balanced variants did not make.

| Case | Reference | Base | Fine-tunes | Mechanism |
|---|---|---|---|---|
| RQ2-C01 | correct, 105 tests pass | syntax | all four correct | false syntax alarm removed |
| RQ2-C02 | correct, 106 tests pass | functional | all four correct | false functional alarm removed |
| RQ2-C03 | functional, 50 tests fail | correct | best and weighted functional | failure newly detected |
| RQ2-C04 | correct, 940 tests pass | correct | weighted runtime, others correct | new false alarm from reweighted loss |
| RQ2-C05 | runtime, `IndexError` on plus input | runtime | all four correct | detected failure lost |
| RQ2-C06 | runtime, `AttributeError` on every test | functional | all four correct | runtime never named by any condition |

## 3. Differential alert risk and persistent category weaknesses

The trade is not only a change in accuracy. It changes which error the detector
is likely to make. On the 900 correct candidates the best variant removes 426
false alarms but adds 71 missed failures; on failing programs it now stays
silent in 95 of 343 cases instead of 24. The added missed failures are
concentrated in functional mismatches (62 of 95) and in runtime failures (16),
with 11 more in the runtime and functional overlap. The reference error classes
are therefore not treated uniformly: fine-tuning makes the model better at
recognising that a program is acceptable and worse at recognising that a
computation is wrong.

Runtime is the category the training does not reach. Recall stays between 0.139
and 0.329 and never exceeds the base model's 0.329. Precision rises, from 26 of
127 (20.5%) to 22 of 31 (71.0%) for the best variant, but the rise is a
consequence of predicting runtime far less often, not of better runtime
evidence. The `AttributeError` case shows the limit: the failing call is on the first line
and 0 of 108 reference tests pass, yet the base model says functional and all
four fine-tunes say correct. None of the five conditions names runtime,
so the improvement in exact agreement here comes from agreeing with a label that
is not the reference.

Syntax exposes the sensitivity of the trade to the training design. The weighted
variant retains syntax recall at 12 of 17 (70.6%) and pays with 50 syntax false
positives, while the two class-balanced variants never emit syntax at all, with
recall 0 of 17 and precision undefined rather than zero. One balanced model
invented a runtime alarm on a program that passed 940 tests. Category behaviour
is therefore a property of the retained checkpoint, not a uniform consequence of
specialization.

## 4. What the training design explains, and what it does not

The four fine-tunes are different treatments, not four replications. The
weighted-loss variant has the highest macro-F1 (0.547), keeps syntax recall, and
loses the least alert recall (12.0 points). The two balanced variants gain less
exact agreement, lose 23.3 to 23.9 points of alert recall, and drop syntax
entirely. The accuracy-targeted variant sits between them. Because each design
was searched and retained as a single checkpoint, these differences describe
four training runs; they do not identify which component, weighting, sampling
ratio or checkpoint selection, produced the difference.

The measurement itself is stable for this model family. All 6,215
model-candidate cells formed by five conditions and 1,243 candidates are
unanimous across the three identical requests, unlike several local detectors in
the broader evaluation. The candidate and row units therefore coincide here, and
the trade described above is not an artefact of replica variance.

The direction of the trade is the same in all four variants, but its size is not. Every paired interval
for exact agreement, alert precision, alert recall and missed-failure rate
excludes zero, and all four variants move the same way. The magnitudes vary
widely: recall loss ranges from 12.0 to 23.9 points and the missed-failure
increase from 12.0 to 23.9. A manuscript claim should therefore say that fine-tuning shifts the operating
point toward approval, with a design-dependent magnitude (12.0 to 23.9 points of
alert-recall loss across the four variants), rather than that it improves
detection reliability by a fixed amount.

Two limits bound the interpretation. First, there is no rationale-only or
label-only ablation. All variants trained on label plus teacher-rationale data,
so the gain cannot be assigned to the rationales, to the labels, or to the
supervised format as a whole; it belongs to the bundled training procedure.
Second, the evidence comes from one model family, 113 tasks and an
EvalPlus-derived oracle, and the detector never sees the oracle output. The
results support a statement about how supervised specialization moves this
detector's decisions under this oracle. They do not establish that the fine-tune
is a better validator in deployment, and they say nothing about static analysis,
which is examined separately.

The practical implication is a choice of error. A fine-tuned checkpoint can
reduce unsupported accusations from 61.8% (556 of 900) to 14.4% (130 of 900) of
correct programs, at the cost of clearing more than a quarter of failing
programs (95 of 343, up from 24 of 343). Whether that is an improvement depends on which failure is more costly in the
validation setting, since 130 to 279 of 900 correct programs are still accused
and 65 to 106 of 343 failing programs are cleared, and the evidence in this
study supports making that preference explicit rather than reporting a single
accuracy number.
