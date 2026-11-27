# A05 — Paired feedback contract

## What is paired

Phase 4 (no tools) and Phase 7 (tools) judged the same 1,243 candidates with the same 20 detectors.
The candidate code is raw in both; the tool text is added only in Phase 7. The Phase 4 side is the
whole-set majority of three repeated calls (see A04); Phase 7 is one call per detector-candidate.

## Denominator

24,860 potential pairs − 19 Phase 4 ties − 6 Phase 7 missing responses = **24,835 valid**. The 6
missing are `Mbpp/638` (5 detectors, empty stored response) and `Mbpp/260` (1 detector). They are
missing responses, not empty predictions. Excluding them changes 3 regressions and 3 both-wrong cells.

## Results (verified)

- Exact: 13,526 both right, 7,782 both wrong, 1,631 corrected, 1,896 regressed; mean exact delta
  -1.07 pp.
- Alert: 565 newly flagged failing candidates, 212 lost alerts, 1,639 false alarms introduced,
  831 removed; mean alert recall +5.15 pp.
- Conditional (corrected table, 24,835 cells): compile fail on syntax 170 corrected / 1 regressed
  (333 cells); compile pass on syntax 0/1 (2 cells, both MiMo V2.6); Pyright diagnostic on runtime
  49/8 (140); no diagnostic on runtime 9/83 (1,435); false alert on no-runtime 1/136 (320); no
  diagnostic no-runtime 1,402/1,667 (22,605).

## Tool provenance caveats

- The Phase 5 compile row (17/17) was produced by the pre-fix normalizer on 2026-09-20; the current
  normalizer compiles the contract candidate (Mbpp/638), so the row is a frozen recorded signal, not
  a current-pipeline result.
- Phase 7 tool feedback used the current normalizer for the hosted MiMo rows and the older result for
  the other 19 detectors on exactly two candidates: 2 of 24,835 cells. This is run-version drift.
- "Correct Pyright diagnostic" is a class-level runtime match (any mapped runtime diagnostic), not
  identification of the particular exception.

## Phase separation

- Static standalone, paired feedback and revision are three different interventions.
- The offline OR/AND union is a retrospective rule, not a deployed policy.
- No iteration-only control exists; the feedback block includes diagnostics and reliability
  instructions, so the effect is of the block.

## Findings

| ID | Severity | Status | Note |
|---|---|---|---|
| A05-F1 | P2 | CONFIRMED_DIVERGENCE | 17/17 compile row comes from a pre-fix normalizer; described as "raw-input" in the manuscript. |
| A05-F2 | P3 | CONFIRMED_DIVERGENCE | Two MiMo cells reflect extraction-version drift, not model behavior. |
| A05-F3 | P1 | KNOWN_LIMITATION | Feedback prompt bundles diagnostics and reliability instructions; no sentence-level isolation. |
| A05-F4 | P2 | REPORTING_AMBIGUITY | "Correct diagnostic" is class-level; the text may imply exception-level. |
