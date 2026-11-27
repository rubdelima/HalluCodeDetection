# Correction and verification package (Guide 23 follow-up)

This package corrects the existing-data analyses, independently verifies the new intervals, and
documents every numerical/provenance discrepancy found by external inspection. The manuscript was
not edited; no model, compiler, Pyright, EvalPlus, candidate or training execution was performed.

## Read first

- `discrepancy_ledger.csv` — ten checks, before/after, status, author approval required.
- `06-INDEPENDENT-VERIFICATION.md` — independent recomputation; 20/20 interval checks PASS.
- `writing_handoff_corrected.md` — exact replacements for a later authorized writing pass.
- `tables/` — corrected machine-readable tables and task-level sufficient statistics.
- `verification/ci_checks.csv` — all interval checks with seeds, draws and status.

## Reproduce

```
python3 scripts/01_corrected_analyses.py
python3 scripts/02_pyright_groups.py
python3 scripts/03_training_provenance.py
python3 scripts/04_independent_ci.py
```

`tables/task_sufficient_statistics.csv` contains detector-by-task counts (n, exact, TP/FP/FN/TN,
per-label and Runtime/Functional counts) so the main intervals can be recomputed without the raw
candidate records. `evidence/empty_aggregate_cells.csv` lists the nine empty per-label aggregates.
`evidence/manuscript-unchanged.sha256` records the untouched manuscript hashes.

## Status

Corrections are demonstrated from frozen records and verified. They require author approval before
any manuscript value changes. The corrected handoff lists the four material corrections: informedness
differences, Table 6 false-alarm count, Pyright name-binding denominator, and training provenance.
