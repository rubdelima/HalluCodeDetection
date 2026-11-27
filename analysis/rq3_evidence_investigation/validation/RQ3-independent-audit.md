# RQ3 independent audit

The ten workstreams were executed sequentially after a failed parallel fan-out. This audit
recomputes the core metrics with separate code paths and records divergences.

## 1. What was recomputed

| Area | Primary artifact | Independent artifact | Result |
|---|---|---|---|
| Tool metrics | `static/RQ3-tool-metrics.csv` | `validation/RQ3-metric-crosschecks.csv` | 4 of 4 metric groups identical (TP/FP/FN/TN) |
| Feedback alert metrics | `feedback/RQ3-condition-metrics.csv` | `validation/RQ3-feedback-crosschecks.csv` | 20 of 20 models match; maximum recall difference 0.0 |
| Feedback exact deltas | `feedback/RQ3-condition-metrics.csv` | `validation/RQ3-statistical-results.csv` | maximum difference 0.0008, caused by grouping (see below) |
| Revision arithmetic | `revision/RQ3-initial-final-transitions.csv` | `validation/RQ3-revision-crosschecks.csv` | 3 of 3 protocols reconcile; transition sums equal evaluated runs |
| Revision labels (sample) | `revision/RQ3-revision-effects.csv` | 150-row re-evaluation with the existing harness | 0 mismatches |
| Tool execution status | `static/RQ3-diagnostic-exceptions.csv` | recount from Phase 5 | 81 errors, all CrossHair |

## 2. Grouping difference, not an error

The independent feedback recomputation groups Phase 4 replicas by `(model, task, code_sha)` (1,116
groups) while the primary analysis uses `candidate_key` `(task, sha, generator)` (1,243 candidates).
Two generators that emit byte-identical code are merged in the former. Exact deltas differ by at
most 0.0008; no direction changes. The primary analysis is retained because `candidate_key` matches
the study's candidate definition.

## 3. Discrepancy found and corrected

The first independent bootstrap (`RQ3-statistical-results-E10a-superseded.csv`) computed the alert
recall delta with the wrong sign semantics and is superseded. The corrected bootstrap is
`RQ3-statistical-results.csv`; for example `qwen2.5-coder:7b` now shows +39.9 pp recall
(CI 32.4 to 48.3), not -20.5. The exact deltas were unaffected (maximum difference 0.0008 from
grouping).

## 4. Statistical results

- Feedback: task-clustered paired bootstrap, 113 tasks, 2,000 draws, seed 20261124, percentile.
  8 of 20 exact-delta intervals and 12 of 20 recall-delta intervals exclude zero; the analyses are
  exploratory and unadjusted for multiplicity.
- Revision: task-clustered bootstrap over 542 tasks, 2,000 draws, seed 20261124. Direct +3.64 pp
  (2.55 to 4.81), agentic +6.51 pp (5.24 to 7.94), hosted +5.81 pp (4.06 to 7.56).

## 5. Validity risks

1. **No iteration-only control** for the revision setting: net gains are before/after effects of the
   combined protocol, not a causal effect of static tools.
2. **Feedback prompt changes are bundled**: the model receives compiler/Pyright text plus
   instructions about tool reliability. The paired comparison holds the candidate fixed but does not
   isolate which part of the prompt caused a change.
3. **Two static pipelines**: Phase 5 compiles raw text; Phase 7 reports `compile_ok` on normalized
   code. They disagree for 2 of 1,243 candidates (Mbpp/638, Mbpp/249). This affects 40 cells in the
   conditional table.
4. **Sparse supports**: 17 syntax and 79 runtime positives, 17 timeouts without stored inputs.
5. **Pooled conditional cells** are not independent: 20 detectors judge the same candidates.
6. **Derived initial labels**: initial revision code was executed with the study harness, not with a
   fresh model run; the timeout rule is the study's 30 s.

## 6. Verdict

Tool metrics, feedback directions and revision transitions are reproducible. The two numeric defects
found (superseded bootstrap; grouping difference) are documented and do not change any direction.
The evidence is ready for a writing handoff, with the causal limitation stated.
