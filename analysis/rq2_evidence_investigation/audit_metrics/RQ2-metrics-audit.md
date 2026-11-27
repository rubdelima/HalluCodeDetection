# S1. Metrics audit

Independent recomputation from `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv`
with a separate implementation (`scripts/S1_metrics_audit.py`). Candidate unit: 1,243 candidates;
reference 900 correct and 343 failing. All five conditions have unanimous replicas, so the row unit
coincides with the candidate unit (largest observed gap 0.0000).

## 1. Trivial-baseline arithmetic (review item B2)

The always-`{correct}` rule predicts `{correct}` for every candidate. Per-class confusion:

| Label | TP | FP | FN | Support | F1 |
|---|---:|---:|---:|---:|---:|
| syntax | 0 | 0 | 17 | 17 | 0.0000 |
| runtime | 0 | 0 | 79 | 79 | 0.0000 |
| functional | 0 | 0 | 272 | 272 | 0.0000 |
| correct | 900 | 343 | 0 | 900 | 0.8399 |
| **Macro** | | | | | **0.2100** |
| Exact-set accuracy | 900 | 343 | 0 | 1,243 | 0.7241 |

Macro-F1 = (0 + 0 + 0 + 0.8399) / 4 = 0.209986, i.e. **0.2100**, not 0.25. The 0.25 value
follows only if the correct class is assigned F1 = 1.0, which ignores the 343 false positives the
rule produces on failing candidates. The error was confined to one sentence in
`validation/RQ2-independent-audit.md`; the stored tables were correct. Qualification: the "106
reproduced checks" claim remains true for the checks it names, but that audit was not error-free.

## 2. Recomputed performance

| Condition | Exact | Macro-F1 | Alert precision | Alert recall | False alarms (900) | Missed (343) |
|---|---|---|---|---|---|---|
| base-e4b | 575/1,243 = 0.4626 | 0.3790 | 319/875 = 0.3646 | 319/343 = 0.9300 | 556 | 24 |
| ft-best | 971/1,243 = 0.7812 | 0.5255 | 248/378 = 0.6561 | 248/343 = 0.7230 | 130 | 95 |
| ft-weighted-mf1 | 915/1,243 = 0.7361 | 0.5466 | 278/495 = 0.5616 | 278/343 = 0.8105 | 217 | 65 |
| ft-balanced-mf1 | 797/1,243 = 0.6412 | 0.3580 | 239/518 = 0.4614 | 239/343 = 0.6968 | 279 | 104 |
| ft-balanced-acc | 846/1,243 = 0.6806 | 0.3797 | 237/466 = 0.5086 | 237/343 = 0.6910 | 229 | 106 |

Per-class values are in `RQ2-per-class-recomputed.csv`. Two structural facts: macro-F1 is 0.3580
for one variant, below the base; and runtime recall never exceeds the base's 0.3291.

## 3. Comparison with stored artifacts

Twenty comparisons differ by at most 4.2e-5 from the stored tables, entirely because the stored
CSVs round to four decimals. Under a 1e-4 tolerance there are **zero substantive discrepancies**
(`RQ2-metrics-discrepancies.csv`). Definitions, denominators, tie handling and the alert collapse
rule all match.

## 4. Denominator check (review item C4)

Two changes currently share a sentence: 556 -> 130 false alarms is a change within the 900
correct candidates (426 fewer), while 24 -> 95 missed failures is a change within the 343 failing
candidates (71 more). They are different strata with different denominators; no combined
denominator is valid. The recomputed tables keep the strata separate.

## 5. Deliverables

`RQ2-metrics-recomputed.csv`, `RQ2-per-class-recomputed.csv`, `RQ2-baseline-arithmetic.csv`,
`RQ2-metrics-discrepancies.csv`, `scripts/S1_metrics_audit.py`.
