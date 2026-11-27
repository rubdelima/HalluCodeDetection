# A02 — Findings

## Confirmed

1. **Counts and split reconcile.** 6,193 rows, 563 tasks, 18,579 rationales, 366/84/113 tasks, 1,243
   candidates, 900/343, Syntax 17, Runtime 79, Functional 272. No duplicates. `SUPPORTED_NO_DIVERGENCE`.
2. **Cache drift.** The current EvalPlus cache has 542 tasks; 21 dataset tasks are absent. Phase 7
   nonetheless stored 18 rows for Mbpp/249, so the cache at run time contained it. The 231/236/42
   "missing task" exclusions are reanalysis limitations, not missing experiment runs; final labels
   exist for all runs. `CONFIRMED_DIVERGENCE` — P1 for provenance, no numeric change to final labels.
3. **Frozen labels are not reproducible with the current extractor.** 20 corpus rows (2 test) depend
   on the pre-fix extraction; the current classifier has no contract-mismatch branch and would
   execute recovered code. `CONFIRMED_DIVERGENCE` — P1 for reproducibility, labels unchanged.
4. **Error-row policy differs.** 18 Phase 4 rows carry `predicted=['syntax']` despite recorded errors
   (6 models × 3 indices). RQ2 excludes the 3 indices; RQ1/RQ3 include them. `CONFIRMED_DIVERGENCE`
   — P2, 0.024% of rows but inconsistent handling.

## Unverified / bounded

5. **MBPP set-equivalence.** Local `_match` has no set branch; A07's official SET_EQ claim cannot be
   reproduced from the cached evalplus package (no such constant). Mbpp/249's stored functional
   evidence is order-only. `UNVERIFIED_RISK` — P1 if the official oracle is set-based, unknown
   affected count; no re-execution allowed.
6. **Timeout scope.** 30 s per launched process; 17 test timeouts; failing inputs absent. The
   estimand changes from 79 to 62 if excluded. `KNOWN_LIMITATION` — P2, already disclosed in part.

## What the evidence supports

- The marginal label counts and the multilabel overlaps are correct.
- The test cohort is 1,243 candidates from 113 tasks, not 3,729 independent programs.
- The reference is an execution-derived, test-suite-relative outcome, not semantic correctness.
- The 17/17 compilation row is consistent with the frozen label and the historical signal; it is not
  independent validation (see A05 and the pre-submission audit).

## What cannot be established

- Which 20 rows would change label under the current extractor without re-execution (list exists,
  outcome does not).
- Whether the official EvalPlus oracle would pass Mbpp/249's stored order-only mismatch.
- Whether the missing 21 tasks would change the paired revision estimates; their final labels exist,
  but initial labels were not derived.
