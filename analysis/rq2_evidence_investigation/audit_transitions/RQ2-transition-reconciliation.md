# S2. Decision-transition reconciliation

Two analyses coexisted and were being conflated: exact-set corrections and binary alert changes.
They answer different questions and have different counts. Computed by `scripts/S2_transition_audit.py`
on the same 1,243 paired candidates.

## 1. Exact-set transitions (the classification outcome)

| Variant | Both right | Corrected | Regressed | Both wrong | Net |
|---|---:|---:|---:|---:|---:|
| ft-best | 502 | 469 | 73 | 199 | +396 |
| ft-weighted-mf1 | 508 | 407 | 67 | 261 | +340 |
| ft-balanced-mf1 | 476 | 321 | 99 | 347 | +222 |
| ft-balanced-acc | 473 | 373 | 102 | 295 | +271 |

Mechanisms inside the corrections and regressions:

| Variant | Corrections: cleared false alarm / retyped failure / newly exact-detected failure | Regressions: lost detection / retyped flag / other |
|---|---|---|
| ft-best | 433 / 33 / 3 | 60 / 6 / 7 |
| ft-weighted-mf1 | 364 / 37 / 6 | 39 / 3 / 25 |
| ft-balanced-mf1 | 290 / 26 / 5 | 70 / 16 / 13 |
| ft-balanced-acc | 339 / 29 / 5 | 74 / 15 / 13 |

The "3 newly exact-detected failures" are corrections to the exact reference label set. They are
not the number of failing candidates that receive any new alert.

## 2. Binary alert transitions (the operational signal)

| Variant | Failing: newly signalled | Failing: cleared | Net alerted | Correct: false alarm removed | Correct: false alarm introduced |
|---|---:|---:|---:|---:|---:|
| ft-best | 5 | 76 | -71 | 433 | 7 |
| ft-weighted-mf1 | 10 | 51 | -41 | 364 | 25 |
| ft-balanced-mf1 | 6 | 86 | -80 | 290 | 13 |
| ft-balanced-acc | 11 | 93 | -82 | 340 | 13 |

These figures reproduce the reviewer's independent reaggregation (5/76, 10/51, 6/86, 11/93).
Together with the both-alert and both-silent cells the failing stratum sums to 343 and the correct
stratum to 900 for every variant (`RQ2-transition-crosswalk.csv`).

## 3. Crosswalk: how the two analyses relate

- **Exact-set corrections are a subset of alert changes, and the alert change is larger.**
  For ft-best, 5 failing candidates gain an alert but only 3 become exactly right, because 2 receive
  the wrong error type.
- **Lost detections are a subset of cleared alerts.** 76 failing candidates lose the alert; 60 of
  them were exactly right at the base (lost detections), and 16 were already mislabelled.
- **On the correct stratum the two nearly coincide, with one exception.** ft-balanced-acc removes
  340 false alarms but produces 339 exact corrections; the extra candidate becomes an empty
  prediction after vocabulary filtering (the `range` candidate, see S5), which removes the alert
  without matching `{correct}`.
- Consequently the correct statements are: "3 newly exact-correct failure classifications and 5
  newly alerted failing candidates" and "60 regressions involving a lost detection inside 76 total
  lost alerts". The lower numbers must never be presented as the full alert change.

## 4. Stratum denominators

| Variant | Correct stratum: false-alarm change | Failing stratum: missed-failure change |
|---|---|---|
| ft-best | 556 -> 130, i.e. -426 of 900 | 24 -> 95, i.e. +71 of 343 |
| ft-weighted-mf1 | -339 of 900 | +41 of 343 |
| ft-balanced-mf1 | -277 of 900 | +80 of 343 |
| ft-balanced-acc | -327 of 900 | +82 of 343 |

## 5. Concentration of changes

| Variant | Corrections | Tasks covered | Top-five task share | Generators covered | Largest generator share | Regressions | Tasks with a regression |
|---|---:|---:|---:|---:|---:|---:|---:|
| ft-best | 469 | 93/113 | 0.113 | 11/11 | 0.1087 | 73 | 30 |
| ft-weighted-mf1 | 407 | 91/113 | 0.1278 | 11/11 | 0.1204 | 67 | 28 |
| ft-balanced-mf1 | 321 | 87/113 | 0.1620 | 11/11 | 0.1340 | 99 | 39 |
| ft-balanced-acc | 373 | 88/113 | 0.1421 | 11/11 | 0.1206 | 102 | 42 |

Correction: an earlier version of the dossier reported ten of eleven generators and an 18.1%
largest share. That was a parsing artifact: model ids such as `qwen2.5-coder:32b` contain a colon,
so splitting the candidate key from the right truncated the generator name. With the correct
parse, all eleven generators contribute and the largest share is 10.9%.

## 6. Deliverables

`RQ2-exact-transitions.csv`, `RQ2-alert-transitions.csv`, `RQ2-transition-crosswalk.csv`,
`RQ2-stratum-denominators.csv`, `RQ2-transition-concentration.csv`, `scripts/S2_transition_audit.py`.
