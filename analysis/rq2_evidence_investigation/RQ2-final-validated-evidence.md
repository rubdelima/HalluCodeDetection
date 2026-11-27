# RQ2 final validated evidence

Validated version of the RQ2 dossier after the scientific review in
`sqj/guia/RQ2-scientific-review-and-corrections.md`. It supersedes the numbers in
`rq2-final-investigation-report.md` wherever the two differ. No manuscript file was modified
and no model inference or training was run.

Scope: five Gemma 4 E4B conditions (base `google/gemma-4-E4B-it` and four retained fine-tunes) on
the frozen held-out cohort. Candidate unit: 1,243 candidates, per-label majority of three identical
requests. Reference: 900 correct (72.41%) and 343 failing (27.59%). All five conditions have
unanimous replicas, so candidate and row units coincide.

## 1. Review issues and their resolution

| Issue | Resolution | Evidence |
|---|---|---|
| B1 exact-set versus binary alert transitions | reconciled; the two analyses are different quantities and are reported separately | `audit_transitions/RQ2-transition-reconciliation.md` |
| B2 trivial-baseline macro-F1 | corrected to 0.2100; one audit sentence was wrong, stored tables were right | `audit_metrics/RQ2-metrics-audit.md` |
| B3 clustered uncertainty | McNemar demoted to descriptive; task-clustered bootstrap is primary (ICC 0.3995, design effect 4.995) | `audit_statistics/RQ2-statistical-validation.md` |
| B4 mechanism language | prohibited; claims restricted to output behavior | this document, section 6 |
| B5 response contract versus normalization | confirmed; C01 cannot be a clean false alarm, verified non-fenced replacement supplied | `audit_cases/RQ2-contract-and-harness-findings.md` |
| B6 harness artifact | confirmed as evidence-string artifact; no reference label depends on it | `audit_cases/RQ2-case-audit.md` |
| B7 off-vocabulary `range` | one candidate, three replicas; no influence on any reported conclusion | `audit_labels/RQ2-label-integrity.md` |
| B8 training provenance | two fine-tunes verified from Optuna and the training log; two balanced ones documented only | `audit_training/RQ2-training-provenance.md` |
| C4 stratum denominators | separated; no combined denominator is used | `audit_transitions/RQ2-stratum-denominators.csv` |
| C5 C06 framing | corrected; all five conditions are wrong | `audit_cases/RQ2-case-corrections.md` |
| C8 design causality | removed; only observed differences among retained checkpoints are reported | section 7 |

Two additional corrections came out of the audit. The always-correct benchmark for exact agreement
is 900/1,243 = 72.41%. The earlier statement that corrections covered ten of eleven generators
(18.1% in the largest) was a parsing artifact caused by colons inside model ids; with the correct
parse all eleven generators contribute and the largest share is 10.87%.

## 2. Corrected performance evidence

| Condition | Exact | Macro-F1 | Alert precision | Alert recall | False alarms (of 900) | Missed failures (of 343) |
|---|---|---|---|---|---|---|
| Always-correct reference rule | 900/1,243 = 0.7241 | 0.2100 | undefined (no alerts) | 0.0000 | 0 | 343 |
| Base E4B | 575/1,243 = 0.4626 | 0.3790 | 319/875 = 0.3646 | 319/343 = 0.9300 | 556 | 24 |
| Best | 971/1,243 = 0.7812 | 0.5255 | 248/378 = 0.6561 | 248/343 = 0.7230 | 130 | 95 |
| Weighted Macro-F1 | 915/1,243 = 0.7361 | 0.5466 | 278/495 = 0.5616 | 278/343 = 0.8105 | 217 | 65 |
| Balanced Macro-F1 | 797/1,243 = 0.6412 | 0.3580 | 239/518 = 0.4614 | 239/343 = 0.6968 | 279 | 104 |
| Balanced Accuracy | 846/1,243 = 0.6806 | 0.3797 | 237/466 = 0.5086 | 237/343 = 0.6910 | 229 | 106 |

The baseline row makes the prevalence advantage explicit: answering `{correct}` everywhere reaches
72.41% exact agreement and 0.2100 macro-F1. The best variant adds 5.71 points of exact agreement
and 0.3155 of macro-F1 over that rule. Two of the four fine-tunes, Balanced Macro-F1 at 64.12% and
Balanced Accuracy at 68.06%, remain below the rule on exact agreement; Balanced Macro-F1 is also
0.021 below the base on macro-F1.

## 3. Exact-set and binary-alert transitions (separate quantities)

| Variant | Exact corrected | Exact regressed | Net | Cleared false alarms | Lost detections | Failing: newly signalled | Failing: alerts cleared | Net alerted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Best | 469 | 73 | +396 | 433 | 60 | 5 | 76 | -71 |
| Weighted Macro-F1 | 407 | 67 | +340 | 364 | 39 | 10 | 51 | -41 |
| Balanced Macro-F1 | 321 | 99 | +222 | 290 | 70 | 6 | 86 | -80 |
| Balanced Accuracy | 373 | 102 | +271 | 340 | 74 | 11 | 93 | -82 |

Reading rules, verified in `audit_transitions/RQ2-transition-crosswalk.csv`:

- of the 469 exact-set corrections, 433 remove a false alarm on a correct candidate, 33 retype an
  already flagged failure, and 3 correct a missed failure to the exact reference set;
- the 5 newly signalled failing candidates are a different quantity: 3 of them become exactly right
  and 2 receive the wrong error type;
- 60 of the 76 cleared alerts on failing candidates were exact detections at the base, and 16 were
  already mislabelled.

The crosswalk sums to 343 failing and 900 correct candidates for every variant. The message is that specialized training mostly withdraws alerts: alert recall falls by 20.7 to
23.9 points across the four variants, and no variant exceeds the base runtime recall of 0.3291.

## 4. Statistical evidence

- Clustering: 113 tasks, exactly 11 candidates per task; ICC of base exact correctness 0.3995;
  design effect 4.995; effective sample size 248.8. Candidates are not independent observations.
- McNemar exact values (Best 8.73e-72; Weighted 1.90e-60; Balanced Macro-F1 1.98e-28; Balanced
  Accuracy 2.53e-37) are **descriptive only**; they are not cluster-valid inference.
- Task-clustered paired bootstrap (113 clusters, 10,000 draws, seed 20261124, percentile):

| Variant | Exact delta (95% CI) | Precision delta (95% CI) | Recall delta (95% CI) | Missed-rate delta (95% CI) |
|---|---|---|---|---|
| Best | +31.9 pp (24.9 to 39.1) | +29.2 pp (22.2 to 36.3) | -20.7 pp (-29.8 to -12.5) | +20.7 pp (12.5 to 29.8) |
| Weighted | +27.4 pp (21.2 to 33.9) | +19.7 pp (14.2 to 25.5) | -12.0 pp (-20.5 to -4.3) | +12.0 pp (4.3 to 20.5) |
| Balanced Macro-F1 | +17.9 pp (11.1 to 24.5) | +9.7 pp (4.3 to 15.1) | -23.3 pp (-33.5 to -13.8) | +23.3 pp (13.8 to 33.5) |
| Balanced Accuracy | +21.8 pp (14.7 to 28.8) | +14.4 pp (8.3 to 20.7) | -23.9 pp (-34.5 to -14.0) | +23.9 pp (14.0 to 34.5) |

All intervals exclude zero; every variant points the same way; sixteen exploratory contrasts,
unadjusted for multiplicity. The 10,000-draw intervals agree with the earlier 2,000-draw intervals
within rounding except for a slightly wider exact-agreement interval for the best variant.

## 5. Verified case set

| Case | Task / generator | Reference | Base | Fine-tunes | Status |
|---|---|---|---|---|---|
| RQ2-C01R | Mbpp/238 / qwen2.5-coder:32b | correct (105/105 tests) | syntax | all four correct | verified replacement for the fenced C01; non-fenced, compiles, rationale self-contradictory |
| RQ2-C02 | Mbpp/592 / qwen3-coder:30b | correct (106/106 tests) | functional | all four correct | keep with raw-versus-normalized disclosure; fence present |
| RQ2-C03 | Mbpp/794 / glm-4.7-flash | functional (50 failures) | correct | best and weighted functional | keep; quote only `aabAbbbc` and `accddbbjjj`; empty-input line is an artifact |
| RQ2-C05 | Mbpp/391 / devstral | runtime (IndexError) | runtime | all four correct | keep; lost detection |
| RQ2-C06 | Mbpp/227 / qwen2.5-coder:32b | runtime (AttributeError) | functional | all four correct | keep; all five wrong |

C04 (HumanEval/35) is qualified: the runtime accusation is false under the oracle, but `max([])`
raises and the statement does not exclude an empty list. It is not evidence of a hallucinated
failure; a non-fenced alternative exists (`HumanEval/117`, weighted predicts syntax). The original
C01 is withdrawn because the response is fenced and the generation contract forbids fences.

## 6. Wording that the evidence does not support

- "the detector changed its propensity to accuse" or any statement about internal evidence use,
  representations, reasoning or thresholds. The data show a change in output labels: 5 new alerts
  versus 76 cleared alerts for the best variant, with 433 false alarms cleared and 60 lost detections.
- "the gain reflects a shift toward approval rather than improved reasoning". Replace with: "the
  exact-agreement gain occurs alongside substantially fewer alerts and lower alert recall; the data
  cannot establish whether underlying failure recognition changed."
- "precision improved because runtime predictions became rarer, not because of better runtime
  evidence". Replace with: "runtime precision rose while runtime predictions and runtime recall
  fell; the evidence cannot separate a threshold change from a change in recognition."
- any causal attribution to weighting, balancing or teacher rationales. There is no ablation.

## 7. Limitations

1. Four non-replicated training runs; between-design differences are descriptive.
2. No rationale-only or label-only ablation; the training bundle is not factorised.
3. Sparse supports: 17 syntax positives; 79 runtime positives of which 17 are timeouts whose input
   is not stored.
4. Raw-versus-normalized input asymmetry: 684 of 1,243 candidates contain fences; the detector sees
   raw text, the oracle sees normalized code.
5. One candidate with an out-of-vocabulary `range` prediction; no influence.
6. Training provenance is incomplete: the two balanced models have no trial, metric or checkpoint
   artifact on this machine.
7. One oracle artifact line in 22 records across two MBPP tasks; no label depends on it.
8. Scope: one model family, 113 tasks, one Python corpus, an EvalPlus-derived oracle. No claim about
   deployment validation, test-suite quality or real-world testing effectiveness.

## 8. Readiness

The core trade is supported by independently reproduced numbers, cluster-valid intervals and
verified cases. The issues that blocked integration in the review are resolved. Remaining blockers
for writing are editorial and decision-level, not evidential: which primary metric to lead with,
whether the fine-tuned variants appear as one treatment or four, and whether C04 is kept with its
qualifier. See `RQ2-writing-handoff.md`.

## 9. Artifacts

Audit outputs: `audit_metrics/`, `audit_transitions/`, `audit_statistics/`, `audit_cases/`,
`audit_labels/`, `audit_training/`. Validated tables: `tables/`. Claim ledger:
`synthesis/RQ2-claim-ledger-validated.csv`. Scripts: `scripts/S1_*.py` through `scripts/S7_*.py`.
