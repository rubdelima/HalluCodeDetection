# RQ3 data dictionary

## Units

| Unit | Definition | Where it appears |
|---|---|---|
| task | one EvalPlus task (563 total) | Phase 5, 6, 7 |
| candidate | one generated program for one task by one generator (`task_id`, generator) | Phase 5, 7; 1,243 in the held-out split |
| detector-candidate judgment | one detector's parsed label set for one candidate | Phase 4 (3 replicas) and Phase 7 (1 request) |
| replicate request | one repeated identical detector request | Phase 4: 3 per candidate |
| tool diagnostic | one message emitted by a static tool for one candidate | Phase 5 |
| revision run | one model × task run with 1 to 5 cycles | Phase 6 |
| tool call | one compiler or Pyright invocation in a revision cycle | Phase 6 `rounds[].tool_feedback` |

## Label semantics

- Labels: `syntax`, `runtime`, `functional`, `correct`. Multilabel, compared as sets.
- Binary alert: prediction or reference contains `syntax`, `runtime` or `functional`.
- `correct` is mutually exclusive with error labels in the reference.
- Exact-set agreement requires the predicted set to equal the reference set.
- `undef` means a ratio with zero denominator; never coerced to zero.

## Tool states (Phase 7 feedback)

`compilation_failed` (`compile_ok` false), `compilation_passed` (`compile_ok` true),
`Pyright_diagnostics_present` (`pyright_ok` false), `Pyright_no_mapped_diagnostics` (`pyright_ok`
true), `Pyright_not_run_due_to_compile` (implicit: compile failed, Pyright not informative),
`tool_error` (Phase 5 status not `ok`). No mapped diagnostic is not evidence of runtime safety.

## Status vocabulary

`OBSERVED`, `DERIVED`, `INFERENTIAL`, `EXPLORATORY`, `REFUTED`, `UNVERIFIED`, `BLOCKED` (claim
ledger); `NOT_AVAILABLE` for missing records; `NOT_OBSERVABLE` when the stored evidence cannot
establish a fact.

## Revision categories

- `both_correct`: initial and final both pass all tests;
- `failing_to_correct`: initial failing, final correct;
- `correct_to_failing`: regression;
- `both_failing`: failing at both ends (a category transition may still occur inside it).
- A cycle is one round stored in `rounds`; the cap is five.

## Cohorts

| Cohort | Rows | Unit |
|---|---|---|
| Phase 5, full corpus | 37,158 | 6 tools × 6,193 candidates |
| Phase 5, held-out test | 7,458 | 6 tools × 1,243 candidates |
| Phase 4 (no feedback) | 74,580 | 20 detectors × 3,729 replicas |
| Phase 7 (with feedback) | 24,860 | 20 detectors × 1,243 candidates |
| Phase 6 direct | 6,193 | 11 models × 563 tasks |
| Phase 6 agentic | 6,193 | 11 models × 563 tasks |
| Phase 6 hosted | 1,126 | 2 models × 563 tasks |
