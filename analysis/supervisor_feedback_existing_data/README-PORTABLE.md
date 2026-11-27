# Portable evidence package: supervisor-feedback revision

This package contains the post-review existing-data analyses, the independent verification, the
review-response ledger, the validated writing handoff, the revised LaTeX source and the final PDF.

## Read first

1. `09-FINAL-EDITORIAL-REPORT.md` — what changed and why.
2. `08-VALIDATED-WRITING-HANDOFF.md` — exact values, boundaries, allowed/prohibited claims.
3. `06-INDEPENDENT-VERIFICATION.md` — independent recomputation (63 PASS, 1 EXPLAINED, 0 FAIL).
4. `07-REVIEW-RESPONSE-LEDGER.csv` — every review point and its disposition.
5. `10-SQJ-BUILD-AND-SUBMISSION-CHECK.md` — build and compliance, including the metadata blocker.

## Reproduction

All analyses use stored records only; no model, compiler, Pyright, EvalPlus or candidate execution.

```
python3 scripts/explore.py
python3 scripts/pyright_groups.py
python3 verification/v00_split_map.py
python3 verification/v01_recompute.py
python3 verification/v02_sensitivity.py
python3 verification/v03_invariants.py
python3 verification/v04_edge_cases.py
python3 verification/v05_emit_checks.py
```

`baseline/` preserves the pre-revision source and PDF hashes. `tables/` holds machine-readable
outputs; `provenance/` and `verification/` hold the independent checks.

## Manuscript

- Source: `sqj/main.tex`, `sqj/sections/`, `sqj/refs.bib`, `sqj/figures/`, `sqj/sn-jnl.cls`.
- Final PDF: `sqj/main.pdf` (15 pages, 0 overfull, 0 undefined references).
- Status: `BLOCKED_AUTHOR_METADATA`. Declarations and author metadata are not present; the
  manuscript is otherwise revised and builds cleanly. The page target of 18 pages is met without
  declarations; re-check after adding them.
