# RQ3 final validated evidence

This document supersedes the specific numbers listed under "Superseded values". It is the
authoritative quantitative reference for RQ3. Prior dossier files remain on disk for provenance;
nothing was rewritten in place.

RQ3: *How do static-analysis tools complement SLM-based failure detection, and how does their
feedback affect automated code validation?*

## 1. Definitions and scopes

| Setting | Population | Unit | Size |
|---|---|---|---|
| 1. Standalone static | held-out test candidates and the rest of the corpus | candidate × tool | 1,243 test; 4,950 non-test; 6,193 all |
| 2. Paired feedback | same 20 detectors, same 1,243 candidates, with vs without static text | detector-candidate pair | 24,860 attempted |
| 3. Revision | Phase 6 direct, agentic, hosted | model-task run | 6,193 / 6,193 / 1,126 attempted |

Labels are sets over `{syntax, runtime, functional, correct}`; `correct` is exclusive. A binary
alert is any of `syntax`, `runtime`, `functional`. Exact agreement is set equality. The parent
Syntax label includes both invalid Python and output-contract violations, even when executable code
can be recovered; labels were not modified.

## 2. Standalone static tools (Phase 5)

| Scope | Candidates | Tool | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| test | 1,243 | compile | 17 | 0 | 0 | 1,226 | 1.000 | 1.000 | 0.000 |
| test | 1,243 | pyright | 7 | 20 | 72 | 1,144 | 0.259 | 0.089 | 0.017 |
| non-test | 4,950 | compile | 73 | 2 | 0 | 4,875 | 0.973 | 1.000 | 0.000 |
| non-test | 4,950 | pyright | 38 | 115 | 291 | 4,506 | 0.248 | 0.116 | 0.025 |
| all | 6,193 | compile | 90 | 2 | 0 | 6,101 | 0.978 | 1.000 | 0.000 |
| all | 6,193 | pyright | 45 | 135 | 363 | 5,650 | 0.250 | 0.110 | 0.023 |

The earlier label `corpus` meant the 4,950 non-test candidates. The whole-corpus row is new and
must not be mixed with the test row.

The 17 held-out Syntax candidates decompose by explicit criteria as: 15 raw and normalized grammar
failures, 1 candidate with no usable code that also fails compilation (Mbpp/249), and 1
contract-recoverable candidate whose normalized code compiles (Mbpp/638). Grouping the
no-usable-code case with contract gives 15/2; grouping it with grammar gives 16/1. The 14/3 split in
the RQ2 audit uses a broader contract/format definition. **Report the parent count (17) and the
raw-input compile signal; do not report a grammar/contract rate as if it were a stable
classification.**

Pyright: 7 of 62 exception-runtime candidates are detected; 0 of 17 timeouts. All 20 false alerts
are on candidates whose reference has no runtime label. Tool execution failures: 0 for compile and
Pyright; 81 CrossHair rows failed and are separate from "no diagnostic".

## 3. Complementarity (offline decision rules, test cohort)

Over all 20 detectors: SLM-only mean TP 243.85, FP 308.15, FN 98.85 (precision 0.483, recall 0.712);
tool-only TP 26, FP 14 (precision 0.650, recall 0.076); OR TP 247.3, FP 314.45 (precision 0.479,
recall 0.722); AND TP 22.55, FP 7.7 (precision 0.756, recall 0.066). The union adds 1.0 recall point
(0.712 to 0.722) and 6.3 false alarms on average. Compilation alone covers all 17 syntax positives;
Pyright adds 7 runtime positives; tools alone cover 26 of 343 failing candidates (0.076). These are
retrospective combinations of fixed predictions, not a deployed system and not the feedback
experiment.

## 4. Paired feedback

### 4.1 Pair accounting (all 24,860 possible pairs)

| Status | Count | Rule |
|---|---:|---|
| valid | 24,835 | Phase 4 majority exists; Phase 7 response present and non-error |
| Phase 4 tie | 19 | three replicas split 2-1 or 1-1-1 with no majority (glm 11, gpt-oss 7, qwen3-coder 1) |
| Phase 7 error/missing response | 6 | empty stored response, not an empty prediction (Mbpp/638 ×5, Mbpp/260 ×1) |
| total | 24,860 | 20 detectors × 1,243 candidates |

The earlier 24,841 was 24,835 valid plus the 6 error rows, which had been parsed as empty label
sets. The 6 are missing responses and are excluded from paired metrics; including them as empty
sets changes 3 regressions and 3 both-wrong cells and no direction.

### 4.2 Transitions over 24,835 valid pairs

| Exact-set transition | Count |
|---|---:|
| both exactly right | 13,526 |
| both wrong | 7,782 |
| corrected | 1,631 |
| regressed | 1,896 |

Net -265 exact decisions; mean per-detector exact delta -1.07 pp (range -25.3 to +6.4). Alert
transitions on the same pairs: 565 failing candidates newly flagged, 212 lost alerts, 1,639 false
alarms introduced on correct candidates, 831 removed. Mean per-detector alert-recall delta +5.15 pp.

### 4.3 Heterogeneity (per detector)

12 detectors improve exact agreement and 8 worsen. `qwen2.5-coder:7b` falls 25.3 pp (0.623 to 0.369;
95% CI -0.327 to -0.181) while its alert recall rises 0.519 to 0.918 and false alarms rise 253 to
688. `qwen3.8:27b` rises 6.4 pp (CI 0.036 to 0.096) while recall falls 0.796 to 0.738. Fine-tuned:
-2.9 to +2.2 pp; hosted +0.5 and +1.0 pp.

### 4.4 Conditional evidence (corrected, mutually exclusive, 24,835 pairs)

| Static state | Reference class | Cells | Corrected | Regressed |
|---|---|---:|---:|---:|
| compile fails | syntax | 333 | 170 | 1 |
| compile passes | syntax | 2 | 0 | 1 |
| Pyright diagnostic | runtime | 140 | 49 | 8 |
| no Pyright diagnostic | runtime | 1,435 | 9 | 83 |
| Pyright diagnostic | no runtime | 320 | 1 | 136 |
| no Pyright diagnostic | no runtime | 22,605 | 1,402 | 1,667 |

The two "compile passes on syntax" cells are both MiMo V2.6 on the two recoverable candidates
(Mbpp/638, Mbpp/249); they are the entire Phase 5/Phase 7 pipeline difference at detector-candidate
level. "Correct Pyright diagnostic" means a class-level runtime match, not identification of the
particular exception.

## 5. Iterative revision (Phase 6)

| Protocol | Attempted | Missing task | Missing final | Evaluable | Tasks | Mean cycles | Capped |
|---|---:|---:|---:|---:|---:|---:|---:|
| direct | 6,193 | 231 | 0 | 5,962 | 542 | 1.854 | 985 |
| agentic | 6,193 | 231 | 6 | 5,957 | 542 | 1.534 | 405 |
| hosted | 1,126 | 42 | 0 | 1,084 | 542 | 1.143 | 10 |

| Protocol | Failing to correct | Correct to failing | Net | Net rate (95% CI) |
|---|---:|---:|---:|---|
| direct | 472 | 255 | +217 | +3.64 pp (2.55 to 4.81) |
| agentic | 533 | 145 | +388 | +6.51 pp (5.24 to 7.94) |
| hosted | 67 | 4 | +63 | +5.81 pp (4.06 to 7.56) |

The 231 missing-task runs are 21 MBPP tasks absent from the cached release × 11 models; hosted
missing = 21 × 2, agentic adds 6 runs without a final code. Intervals are task-clustered percentile
bootstraps over 542 tasks, 2,000 draws, seed 20261124. The 30-second timeout is per launched
execution process. Model extremes: `glm-4.7-flash:latest` +91, `muse-glimmer:30b` +90,
`gemma3:4b` -97 net in the direct protocol.

## 6. Cases (five core, two reserve)

| ID | Task/model | Outcome | Demonstrates | Does not demonstrate |
|---|---|---|---|---|
| S1 | HumanEval/103, DeepSeek | exact false to true; alert false to true | compiler text corrects a missed syntax failure | general improvement |
| S4 | HumanEval/1, gemma4:31b | exact true to false; false alarm added | a `List` warning false relative to the oracle changes a correct judgment | that Pyright is generally wrong |
| S2 | Mbpp/160, devstral | exact false to true; runtime retained | SLM keeps runtime without a Pyright warning; adds functional | that absence of a warning is safe |
| R1 | HumanEval/0, gpt-oss | runtime to correct | revision adds a missing import | that tools caused it |
| R3 | HumanEval/100, ornith | syntax to functional; final tools clean | revision clears the static diagnostic and keeps a functional defect | that the revision was useless overall |

Reserve: S5 (compile text removes over-labelling, exact false to true), R2 (revision introduces a
syntax error, correct to failing). S3 is not recommended as a core case: its Pyright warning is a
float/int argument warning while the oracle fails with `IndexError`; before functional and after
runtime are both exact-wrong and both alerts, so it shows only a class-level label adoption, not an
alert or exact improvement. Keep it only as a qualified example of class-level adoption.

## 7. Remaining qualifications

1. No iteration-only control; revision gains are protocol effects.
2. The feedback prompt bundles diagnostics and reliability instructions; the effect of one sentence
   is not isolated.
3. Grammar/contract split is definition-sensitive; report the parent count.
4. Two MiMo cells and five Phase 7 error rows are the only pipeline anomalies; both are documented.
5. Timeouts have no stored failing input; Pyright's runtime recall applies to exceptions only.
6. 21 MBPP tasks are absent from the cached release; revision covers 542 of 563 tasks.
7. Conditional cells pool 20 detectors that judged the same candidates; counts are not independent
   observations.
8. Multiplicity: all detector-level tests are exploratory and unadjusted.

## 8. Superseded values

| Old value | Corrected value | Reason |
|---|---|---|
| 24,860 paired judgments | 24,835 valid (24,841 evaluable) | 19 ties and 6 missing responses |
| 1,899 regressed / 7,785 both-wrong | 1,896 / 7,782 | 6 error rows removed |
| mean exact delta -1.08 pp; recall +5.06 pp | -1.07 pp; +5.15 pp | valid-pair denominator |
| conditional compile cells 300/138/4 and 40/32/1 | 333/170/1 and 2/0/1 | per-(detector,candidate) feedback; old table used candidate-level overwrite |
| corpus (4,950) labelled as full corpus | non-test; all = 6,193 | scope mislabel |
| pipeline difference "2 candidates" | 2 detector-candidate cells (MiMo), plus 5 error rows | row-level tracing |

All paths are under `analysis/rq3_evidence_investigation/`:

- `final_verification/tables/V01-denominators.csv`, `V01-pair-status.csv`, `V01-per-detector.csv`
- `final_verification/tables/V02-syntax-ledger.csv`, `V02-pipeline-differences.csv`, `V02-conditional-corrected.csv`
- `final_verification/tables/V03-tool-scopes.csv`, `V03-combination-aggregates.csv`
- `final_verification/tables/V04-case-audit.csv`
- `final_verification/tables/V05-revision-cohorts.csv`, `V05-transition-checks.csv`
- `validation/RQ3-statistical-results.csv`, `validation/RQ3-revision-bootstrap.csv`
