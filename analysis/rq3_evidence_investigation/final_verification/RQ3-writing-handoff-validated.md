# RQ3 writing handoff (validated)

Facts and narrative directions only. No manuscript paragraphs. Use only the verified claims below;
the signed evidence package is `RQ3-final-validated-evidence.md`.

## 1. Three fixable definitions

| Setting | Unit | Size | What it measures |
|---|---|---|---|
| Standalone tools | candidate × tool | 1,243 test (4,950 non-test) | what compilation and Pyright can see |
| Paired feedback | detector-candidate | 24,835 valid of 24,860 attempted | change in the same detector's judgment after static text |
| Iterative revision | model-task | 5,962 / 5,957 / 1,084 evaluable | final validity after up to five tool-assisted cycles |

Do not merge the three settings. The offline union in setting 1 is not the feedback experiment in
setting 2, and neither is the revision protocol in setting 3.

## 2. Proposed argumentative blocks

**Block 1 — What static tools can and cannot see.** Compilation detects the recorded raw-input
compile signal on all 17 held-out Syntax candidates (0 false positives), but the Syntax label is
broader than grammar: 15 grammar failures, 1 no-usable-code case, 1 contract-recoverable case.
Pyright detects 7 of 79 Runtime candidates (0.089) with 20 false alerts among 1,164 negatives
(precision 0.259). The offline union adds 1.0 recall point (0.712 to 0.722) and 6.3 false alarms on
average; tools alone cover 26 of 343 failing candidates. Source: `V03-tool-scopes.csv`,
`V03-combination-aggregates.csv`.

**Block 2 — Feedback changes the operating point, not reliability.** Over 24,835 valid pairs,
1,631 decisions were corrected and 1,896 regressed (mean exact delta -1.07 pp), while mean alert
recall rose 5.15 pp and 1,639 false alarms were introduced against 831 removed. The effect is
model-specific: 12 detectors improve, 8 worsen; one loses 25.3 pp while its alert recall rises to
0.918 and false alarms to 688. Source: `V01-per-detector.csv`, `V01-denominators.csv`.

**Block 3 — Diagnostic quality determines sign.** Compilation failure on a Syntax candidate yields
170 corrections against 1 regression; a Pyright runtime diagnostic yields 49 against 8; a false
Pyright alert yields 1 correction against 136 regressions; absence of a Pyright warning on a runtime
positive yields 9 corrections against 83 regressions. The two confusing cells are MiMo V2.6 on the
two recoverable candidates. Source: `V02-conditional-corrected.csv`.

**Block 4 — Iteration helps on average and regresses some models.** Direct +3.64 pp (95% CI 2.55 to
4.81; 472 corrections vs 255 regressions), agentic +6.51 (5.24 to 7.94), hosted +5.81 (4.06 to
7.56); `gemma3:4b` loses 97 net programs. The design has no iteration-only control, so this is a
protocol effect, not a static-tool effect. Source: `V05-revision-cohorts.csv`,
`V05-transition-checks.csv`, `validation/RQ3-revision-bootstrap.csv`.

## 3. Chosen tables and figures

| Priority | Item | Source |
|---|---|---|
| 1 | Tool validity by scope and label | `V03-tool-scopes.csv` |
| 2 | Coverage intersections and OR/AND deltas | `V03-combination-aggregates.csv` |
| 3 | Feedback transition balance (exact and alert) | `V01-denominators.csv`, `V01-per-detector.csv` |
| 4 | Conditional correction/regression by static evidence | `V02-conditional-corrected.csv` |
| 5 | Revision initial-to-final matrix and cycles | `V05-revision-cohorts.csv`, `V05-transition-checks.csv` |
| 6 | Five-case panel | `V04-case-audit.csv`, `cases/evidence/` |

## 4. Five core cases (with limits)

| Case | Use | Limitation to state |
|---|---|---|
| S1 | compiler text corrects a missed syntax failure | single case; body-fragment syntax |
| S4 | a `List` warning false relative to the oracle causes a wrong runtime alert | Pyright's warning is valid for the snippet in isolation |
| S2 | a correct runtime diagnosis survives without a Pyright warning; exact improves by adding functional | exact improvement comes from adding functional, not runtime |
| R1 | revision fixes a missing-import runtime failure | no control; one case |
| R3 | revision clears compile and Pyright and still fails tests | one case; shows the limit, not a rate |

Reserve: S5 (over-labelling removed), R2 (revision-introduced syntax error). Do not use S3 as a core
case: its Pyright warning (float versus int argument) differs from the observed `IndexError`, and
before/after are both exact-wrong and both alerts.

## 5. Claim/evidence/qualification ledger (condensed)

| Claim | Evidence | Qualification |
|---|---|---|
| Compilation detects all 17 recorded Syntax candidates | V03 test row | raw-input signal against a composite label |
| Pyright recall 0.089, precision 0.259 | V03 test row | exceptions only; 0/17 timeouts |
| Union adds ~1 recall point | V03 aggregates | offline rule, not deployment |
| Feedback: 1,631 corrected, 1,896 regressed | V01 | 24,835 valid; no mechanism |
| Effects range -25.3 to +6.4 pp | V01 | 12 improve, 8 worsen |
| Correct compiler evidence 170/1 | V02 conditional | class-level; pooled detectors |
| False Pyright alert 1/136 | V02 conditional | class-level |
| No warning on runtime 9/83 | V02 conditional | class-level |
| Revision +3.64 / +6.51 / +5.81 pp | V05, bootstrap | protocol effect, no control |
| gemma3:4b -97 net | V05 | single-model result |
| Static clean yet functional failure | R3, S10 | case evidence |

## 6. Forbidden claims

- No claim that static tools are runtime or functional oracles.
- No claim that the revision gain is caused by Pyright or compilation.
- No claim about model-internal trust, reasoning or thresholds.
- No merging of the three settings or adding their effects.
- No grammar/contract rate as a stable classification.
- No latency, token or cost claims; only cycle counts and measured tool seconds.
- No deployment or real-repository generalization.
