# RQ2 evidence dossier: specialized fine-tuning shifts the balance between false alarms and missed failures

Consolidated RQ2 dossier for the Software Quality Journal submission. Every
number below is copied from artifacts inside this directory that were produced
and independently recomputed before drafting. No analysis was re-run to write
this report.

**RQ2.** To what extent does specialized fine-tuning improve the reliability of
code-failure detection?

**Answer this dossier supports.** Specialized training moves the detector's
operating point rather than sharpening its evidence use. On the 1,243 held-out
candidates, exact label-set agreement rises from 575 of 1,243 (46.3%) to between
797 of 1,243 (64.1%) and 971 of 1,243 (78.1%), and alert precision rises from
319 of 875 (36.5%) to between 237 of 466 (50.9%) and 248 of 378 (65.6%). In the
same move, alert recall falls from 319 of 343 (93.0%) to between 237 of 343
(69.1%) and 278 of 343 (81.1%), and the missed-failure rate rises from 24 of 343
(7.0%) to between 65 of 343 (19.0%) and 106 of 343 (30.9%). Of the 469 decisions
corrected by the strongest variant, 433 remove a false alarm on a program the
reference labels correct and only 3 detect a failure the base had missed; of its
73 regressions, 60 are failures the base detected and the fine-tune clears. The
finding is a change in the balance between unsupported accusations and silent
clearances, not a gain in failure sensitivity.

---

## 1. Executive finding inventory

| ID | Status | Finding | Key numbers (candidate unit) | Evidence |
|---|---|---|---|---|
| R2-F1 | supported | Fine-tuning raises exact-set agreement | 575/1,243 to 797-971/1,243, +17.9 to +31.9 pp; every interval excludes 0 | `reliability/RQ2-conditions.csv` |
| R2-F2 | supported | The gain is mostly cleared false alarms, not new detection | 433 clears, 33 retypes, 3 new detections of 469 corrections (best variant) | `reliability/RQ2-transitions.json` |
| R2-F3 | supported | Precision is bought with recall and missed failures | precision +29.2 pp, recall -20.7 pp, missed-failure rate +20.7 pp (best) | `risk/RQ2-paired-uncertainty.json` |
| R2-F4 | supported | Macro-F1 improves far less than exact agreement; one variant is below the base | 0.3790 to 0.5255/0.5466, and 0.3580 for balanced Macro-F1 | `reliability/RQ2-per-class.csv` |
| R2-F5 | supported | Regressions are mostly lost detections | 60/73 (best), 39/67, 70/99, 74/102 | `reliability/RQ2-transitions.json` |
| R2-F6 | supported | Runtime detection does not improve and falls in balanced variants | recall 0.279/0.329/0.139/0.152 against base 0.329 | `reliability/RQ2-per-class.csv` |
| R2-F7 | supported | Two variants stop emitting syntax entirely | 0 of 17 candidates; precision undefined | `reliability/RQ2-per-class.csv` |
| R2-F8 | qualified | Training design changes the size of the trade | recall loss 12.0 to 23.9 pp across four designs | `validation/RQ2-independent-audit.md` |
| R2-F9 | not evaluated | No gain can be attributed to teacher rationales | no rationale-only ablation exists | `provenance/RQ2-data-identity.md` |

Full ledger with denominators, alternatives and case links:
`synthesis/RQ2-finding-ledger.csv`.

## 2. Data provenance and scope

| ID | Path | Role |
|---|---|---|
| SRC-RQ2-1 | `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv` | 74,580 detector judgments, built and validated in the RQ1 investigation |
| SRC-RQ2-2 | `data/results/evalplus/dataset_base.json` | generated code and stored oracle evidence strings |
| SRC-RQ2-3 | `data/results/evalplus/evaluation_results.jsonl` | raw detector responses, cited by line in the cases |

Conditions: the control `google/gemma-4-E4B-it` and four retained fine-tunes,
`trained/gemma-4-e4b-best`, `trained/gemma-4-e4b-weighted-macro-f1-best`,
`trained/gemma-4-e4b-balanced-macro-f1-best` and
`trained/gemma-4-e4b-balanced-accuracy-retrained`. Population: 113 held-out
tasks x 11 generators = 1,243 candidates, of which 900 are reference-correct
(72.41%) and 343 reference-failing (27.59%). Primary unit is the candidate; each
condition answered every candidate three times with an identical request, and
labels are collapsed by per-label majority. Zero majority ties occur.

Scope exclusions: RQ1 general-purpose detectors except the base control; RQ3
static tools and feedback, with no Pyright or tool-assisted result entering this
dossier; earlier snapshots of the detector file.

## 3. The six investigation lines

### L1. Data identity and cohort integrity

The canonical table fixes candidate identity as task plus code hash plus
generator (1,243 values), with exactly three rationale replicas per detector and
candidate. Integrity checks: 0 invalid outputs, 0 missing judgments, 0 duplicate
inference identifiers, expected labels consistent across conditions, and all
6,215 model-candidate cells of the five conditions unanimous across replicas.
The last point matters because it means candidate and row units coincide here, so
the trade reported below is not replica noise. Two record-level footnotes: three
rows of the balanced-Accuracy condition store the off-vocabulary label `range`
(one candidate, invisible to the four-class metrics and to the exact count), and
the fine-tunes inherit the frozen detector file rather than a re-run.

### L2. Aggregate reliability

| Condition | Exact | Macro-F1 | Alert precision | Alert recall | False alarms of 900 correct | Missed failures of 343 |
|---|---|---|---|---|---|---|
| Base E4B | 575/1,243 (46.3%) | 0.379 | 319/875 (36.5%) | 319/343 (93.0%) | 556 (61.8%) | 24 (7.0%) |
| Best | 971/1,243 (78.1%) | 0.525 | 248/378 (65.6%) | 248/343 (72.3%) | 130 (14.4%) | 95 (27.7%) |
| Weighted, Macro-F1 | 915/1,243 (73.6%) | 0.547 | 278/495 (56.2%) | 278/343 (81.1%) | 217 (24.1%) | 65 (19.0%) |
| Balanced, Macro-F1 | 797/1,243 (64.1%) | 0.358 | 239/518 (46.1%) | 239/343 (69.7%) | 279 (31.0%) | 104 (30.3%) |
| Balanced, Accuracy | 846/1,243 (68.1%) | 0.380 | 237/466 (50.9%) | 237/343 (69.1%) | 229 (25.4%) | 106 (30.9%) |

Per-class recall separates the effect from a general improvement. Functional
recall falls from 237 of 272 (87.1%) to between 181 of 272 (66.5%) and 212 of
272 (77.9%); Correct recall rises from 344 of 900 (38.2%) to between 621 of 900
(69.0%) and 770 of 900 (85.6%). Runtime recall is 26 of 79 (32.9%) at the base
and never exceeds it.

### L3. Paired decisions, newly corrected and regressions

| Condition | Both right | Both wrong | Corrected | Regressed | Net | McNemar p |
|---|---|---|---|---|---|---|
| Best | 502 | 199 | 469 | 73 | +396 | 8.73e-72 |
| Weighted, Macro-F1 | 508 | 261 | 407 | 67 | +340 | 1.90e-60 |
| Balanced, Macro-F1 | 476 | 347 | 321 | 99 | +222 | 1.98e-28 |
| Balanced, Accuracy | 473 | 295 | 373 | 102 | +271 | 2.53e-37 |

Mechanism of the corrections: 433 cleared false alarms, 33 retyped failures and
3 newly detected failures for the best variant; 364, 37 and 6 for the weighted
variant; 290, 26 and 5 for balanced Macro-F1; 339, 29 and 5 for balanced
Accuracy. Mechanism of the regressions: 60 lost detections, 6 retypes and 7
other label changes for the best variant; 39, 3 and 25 for weighted; 70, 16 and
13 for balanced Macro-F1; 74, 15 and 13 for balanced Accuracy. Every variant
clears far more false alarms than it newly detects failures.

The change is broad rather than concentrated. The 469 corrections of the best
variant cover 93 of 113 tasks; the five tasks with most corrections account for
53 of them (11.3%); ten of eleven generators contribute at least one correction,
and the most represented generator accounts for 85 (18.1%). The 73 regressions
are spread over 30 tasks.

### L4. Differential alert risk and persistent category weaknesses

False alarms on the 900 reference-correct candidates: 556 for the base, 130,
217, 279 and 229 for the variants. Composition for the base: 445 functional, 59
runtime, 33 syntax, 19 mixed. For the best variant: 118 functional, 5 runtime, 7
syntax. For the weighted variant: 154 functional, 19 runtime, 44 syntax, which is
the price of retaining syntax recall. The two balanced variants emit no syntax
false alarms because they emit no syntax at all.

Missed failures on the 343 reference-failing candidates: 24 for the base, then
95, 65, 104 and 106. Composition for the best variant: 62 functional, 16 runtime,
11 runtime plus functional, 6 syntax. Fine-tuning's new missed failures are
therefore concentrated in functional mismatches and runtime, the classes its
alarms no longer reach.

Runtime precision rises from 26 of 127 (20.5%) to 22 of 31 (71.0%) for the best
variant, but the rise follows from predicting runtime far less often, not from
better runtime evidence: recall moves from 32.9% to 27.9%. Syntax behaves as a
design property: the weighted variant keeps recall at 12 of 17 (70.6%) with 50
syntax false positives, while the balanced variants never predict syntax (recall
0 of 17, precision undefined).

### L5. Qualitative evidence, six verified cases

| Case | Reference | Base | Fine-tunes | Mechanism |
|---|---|---|---|---|
| RQ2-C01 | correct, 105 tests pass | syntax | all four correct | false syntax alarm removed |
| RQ2-C02 | correct, 106 tests pass | functional | all four correct | false functional alarm removed |
| RQ2-C03 | functional, 56 pass and 50 fail | correct | best and weighted functional | failure newly detected |
| RQ2-C04 | correct, 940 tests pass | correct | weighted runtime, others correct | new false alarm from reweighted loss |
| RQ2-C05 | runtime, `IndexError` on a plus input | runtime | all four correct | detected failure lost |
| RQ2-C06 | runtime, `AttributeError` on every test | functional | all four correct | runtime never named by any condition |

Case details, code excerpts, stored expected and observed evidence, and raw
response pointers are in `cases/RQ2-case-analysis.md` and
`cases/evidence/RQ2-C01.md` through `RQ2-C06.md`. The six cases map onto the
aggregate mechanisms: two cleared false alarms, one newly detected failure, one
new false alarm, one lost detection and one shared runtime miss. Case C03's
functional label rests on two genuine failing inputs; one stored evidence line is
a Phase-1 harness artifact and is flagged in the case packet.

### L6. Independent validation

A separate implementation recomputed the four condition rows, all paired
transitions, the mechanism counts and the exact McNemar values from the frozen
canonical table before the draft was written. All four condition rows, all 80
per-class confusion cells and all transition counts reproduce exactly; 106
checks are logged in `validation/RQ2-discrepancy-log.csv`. Three presentation
defects in the lead artifacts were corrected: McNemar values now carry scientific
notation instead of rounding to zero, lost detections are split out of the
catch-all regression category (60 of 73 for the best variant), and the three
`range` rows are documented. Full audit: `validation/RQ2-independent-audit.md`.

## 4. Statistical tests and uncertainty

- **Paired exact test (McNemar, two-sided)**: corrected against regressed
  decisions on the same 1,243 candidates. Best 469 versus 73, p = 8.73e-72;
  weighted 407 versus 67, p = 1.90e-60; balanced Macro-F1 321 versus 99,
  p = 1.98e-28; balanced Accuracy 373 versus 102, p = 2.53e-37. In every variant
  the imbalance is far beyond chance.
- **Task-clustered paired bootstrap** (113 task clusters, 2,000 draws, seed
  20261124, percentile intervals; exploratory, no multiplicity control):

| Contrast | Exact-set delta | Alert precision delta | Alert recall delta | Missed-failure delta |
|---|---|---|---|---|
| Best | +31.9 pp (25.1 to 38.6) | +29.2 pp (22.2 to 36.6) | -20.7 pp (-29.5 to -12.5) | +20.7 pp (12.5 to 29.5) |
| Weighted | +27.4 pp (21.2 to 33.7) | +19.7 pp (14.3 to 25.9) | -12.0 pp (-20.1 to -4.3) | +12.0 pp (4.3 to 20.1) |
| Balanced Macro-F1 | +17.9 pp (11.2 to 24.3) | +9.7 pp (4.4 to 15.0) | -23.3 pp (-33.8 to -13.9) | +23.3 pp (13.9 to 33.8) |
| Balanced Accuracy | +21.8 pp (15.3 to 28.9) | +14.4 pp (8.4 to 20.7) | -23.9 pp (-34.4 to -14.2) | +23.9 pp (14.2 to 34.4) |

All intervals exclude zero and all four variants move in the same direction. The
magnitude is design dependent, so a claim should state the direction and the
observed range rather than a single effect size.

## 5. Limitations and validity threats

1. **Bundled treatment, no ablation.** All fine-tunes trained on label plus
   teacher-rationale data. No rationale-only or label-only condition exists, so
   the change cannot be attributed to the rationales, to the labels or to the
   supervised format individually.
2. **Four runs, not four replications.** Each variant is a retained checkpoint
   from a search over loss weighting, class balance and target metric. Between
   design differences are descriptive and may reflect checkpoint selection.
3. **Sparse supports.** Syntax has 17 positives and runtime 79, of which 17 are
   process timeouts whose failing input is not stored. Per-class rates for
   syntax are unstable by construction.
4. **Oracle scope.** The reference is EvalPlus on one Python corpus with 113
   held-out tasks and one model family. The detector never sees the oracle
   output. The evidence supports statements about decision behaviour under this
   oracle, not about deployment validation or test-suite quality.
5. **Operating-point framing.** Exact-set agreement rises because 900 of 1,243
   candidates are correct, so any shift toward approval converts more decisions.
   Macro-F1, which weights rare classes equally, shows how small the substantive
   gain is.
6. **Residual data notes.** Three rows of the balanced Accuracy variant carry the
   off-vocabulary label `range`; case C03 has one stored evidence artifact; the
   fine-tunes inherit the frozen detector file and were not re-run.

## 6. Readiness and decisions for the researcher

The dossier is complete for RQ2 drafting. The section draft is
`analysis/rq2_writing/RQ2-draft.md` with its review note, and the evidence above
is sufficient to defend a trade-off argument without touching RQ1 or RQ3.

Decisions still open:

1. Report the trade as an explicit exchange of error types (recommended), or
   report exact agreement with a caveat and justify why it outranks recall.
2. State the design dependence of the magnitude and keep the four variants as
   descriptive treatments, since there is no ablation.
3. Decide whether the balanced variants appear in the main table or only as a
   sensitivity block, given that one falls below the base on macro-F1.

## 7. Quality gates

| Gate | Status |
|---|---|
| Source identity | pass: frozen canonical table, 1,243 candidates, 3 replicas each |
| Units and integrity | pass: candidate unit declared; 0 invalid, 0 missing, 0 ties |
| Oracle fidelity | pass with the caveats in section 5 |
| Numerical cross-check | pass: 106 checks, all core values reproduced |
| Discovery not confirmation | pass: regressions, below-base variant and the lost-detection mechanism are retained |
| Actual cases | pass: six cases traced to code, tests and raw responses |
| RQ isolation | pass: no Pyright or tool-assisted result; RQ1 used only as control |
| Transparency | pass: no rationale attribution; limitations stated |

## Appendix: file map and reproduction

```text
provenance/RQ2-data-identity.md        inputs, conditions, units
provenance/RQ2-candidate-ids.json      corrected and regressed candidate ids
reliability/RQ2-reliability.md         aggregate, per-class, transitions
reliability/RQ2-conditions.csv         headline table
reliability/RQ2-per-class.csv          per-class confusion
reliability/RQ2-transitions.json       mechanism split
risk/RQ2-alert-risk.md                 differential risk narrative
risk/RQ2-alert-risk.csv                false alarm and missed composition
risk/RQ2-paired-uncertainty.json       bootstrap point estimates and intervals
cases/RQ2-case-analysis.md             six case cards
cases/RQ2-case-registry.csv            case metadata
cases/RQ2-selection-audit.md           strata and eligible counts
validation/RQ2-independent-audit.md    independent recomputation
validation/RQ2-discrepancy-log.csv     106 checks
synthesis/RQ2-finding-ledger.csv       claim ledger
```

```bash
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_core.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_risk.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_cases.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py
```
