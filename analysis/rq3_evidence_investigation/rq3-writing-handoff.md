# RQ3 writing handoff

Only validated findings, definitions and source paths. No manuscript prose, no `.tex` edits.

## 1. Fixed definitions of the three populations

| Setting | Population | Unit | Size |
|---|---|---|---|
| 1. Standalone static | held-out candidates (test split) | candidate | 1,243 (6 tools × 1,243 rows) |
| 2. Feedback | same candidates, same 20 detectors, with vs without static text | detector-candidate | 74,580 without tools, 24,860 with tools |
| 3. Revision | Phase 6 direct and agentic protocols (11 models × 563 tasks) and hosted (2 × 563) | model-task | 6,193, 6,193, 1,126 runs |

The three settings must not be merged. Static tools are not functional oracles; feedback is not the
same as an offline OR; revision is not a controlled tool trial.

## 2. Validated findings, in priority order

1. Compilation detects 17 of 17 reference Syntax candidates (0 false positives) but the label is
   broader than grammar; Pyright detects 7 of 79 Runtime candidates (recall 0.089) with 20 false
   alerts (FPR 0.017). Source: `tables/RQ3-tool-metrics-validated.csv`.
2. Offline union of detector and tools adds 0.8 to 2.1 recall points; tools alone cover 26 of 343
   failures (0.076). Source: `tables/RQ3-complementarity-validated.csv`.
3. Feedback: 1,631 corrected and 1,899 regressed decisions; mean exact delta -1.08 pp, mean alert
   recall +5.06 pp; 12 detectors improve, 8 worsen. Source: `tables/RQ3-feedback-validated.csv`.
4. Conditional: correct compiler evidence 138/4 corrections/regressions; correct Pyright evidence
   49/8; false Pyright alerts 1/136; no Pyright warning on runtime positives 9/83. Source:
   `feedback/RQ3-conditional-reliability.csv`.
5. Revision: direct +3.64 pp (CI 2.55 to 4.81), agentic +6.51 (5.24 to 7.94), hosted +5.81
   (4.06 to 7.56); `gemma3:4b` net -97. Source: `tables/RQ3-revision-validated.csv`.
6. Ten audited cases; recommend S1 or S5, S4, S3, R3, and R2 or R1. Source:
   `tables/RQ3-cases-validated.csv`, `cases/RQ3-case-analysis.md`.

## 3. Source of truth and uncertainty

- Tool metrics: `tables/RQ3-tool-metrics-validated.csv` (exact counts).
- Complementarity: `tables/RQ3-complementarity-validated.csv`.
- Feedback: `tables/RQ3-feedback-validated.csv` (condition metrics merged with clustered intervals).
- Revision: `tables/RQ3-revision-validated.csv`.
- Subtypes: `tables/RQ3-subtypes-validated.csv`.
- Cycles: `tables/RQ3-cycles-validated.csv`.
- Claim ledger: `synthesis/RQ3-claim-ledger.csv`.
- Intervals: task-clustered percentile bootstrap, 113 tasks (feedback) and 542 tasks (revision),
  2,000 draws, seed 20261124; exploratory and unadjusted.

## 4. Recommended argument order

1. **Independent evidence:** what compilation and Pyright can and cannot see (table 1), and why the
   union is small (table 2).
2. **Feedback-informed judgment:** the paired transition balance (figure 1), the per-detector
   heterogeneity (figure 2), and the conditional evidence that separates helpful from harmful
   diagnostics (text plus table 3).
3. **Iterative revision:** initial-to-final matrix and cycles (figure 3), with the model-level
   regression and the no-control caveat.

## 5. Recommended tables and figures

- Table A: tool validity by label and subtype (`RQ3-tool-metrics-validated.csv`).
- Table B: complementarity intersections and OR/AND deltas (`RQ3-complementarity-validated.csv`).
- Table C: feedback conditions with exact, macro-F1, alert precision/recall, false alarms, missed
  failures, and clustered deltas (`RQ3-feedback-validated.csv`).
- Figure A: feedback transition balance, corrected/regressed and new/lost alerts, kept separate.
- Figure B: per-detector exact delta and alert-recall delta with intervals.
- Figure C: revision initial-to-final matrix and cycle histogram.
- Table D: five selected cases with code, tool text, oracle evidence and before/after labels.

## 6. Prohibited interpretations

- Do not say static tools are functional oracles or that a clean static report validates code.
- Do not call the offline OR/AND a deployed system or an ensemble.
- Do not attribute the revision gain to Pyright or compilation; there is no iteration-only control.
- Do not infer internal model reasoning from label changes, and do not claim trust or over-trust.
- Do not merge the three settings or add their effects.
- Do not quote subtype rates with support of 17 or fewer without the count.
- Do not present the compile 17/17 as complete Syntax detection; state the grammar/contract caveat.

## 7. Unresolved items requiring approval

- The grammar/contract boundary (16/1 vs 14/3) and whether to report it.
- The two-candidate Phase 5/Phase 7 pipeline difference.
- Which five cases to retain.
- Whether the union analysis appears in the main text or as a negative-result paragraph.
