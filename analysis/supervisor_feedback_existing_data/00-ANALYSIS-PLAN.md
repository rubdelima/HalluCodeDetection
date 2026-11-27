# Analysis plan (post-review, existing data only)

**Status:** exploratory; not preregistered or confirmatory. The experimental phase is closed.

## Fixed endpoints and rules

- Candidate unit: (task_id, generator, code hash); 1,243 held-out candidates from 113 tasks.
- Detector unit: 20 conditions (11 local general, 3 HF Gemma base, 4 specialized, 2 hosted detection).
- RQ1/RQ2 aggregation: per-label majority over the three stored requests; alert = binary majority
  of requests containing any failure label. This reproduces Table 4 and Table 5 anchors.
- RQ3 feedback: historical whole-set majority for the before arm (19 ties excluded), historical
  Phase 7 single response for the after arm (6 missing responses excluded).
- Reference endpoints: exact set; binary alert; Runtime recall (n=79); Functional recall (n=272);
  macro-F1 over four labels; false-alarm rate among 900 reference-Correct.
- Bootstrap: task-clustered percentile interval, 10,000 draws, seed 20261125, 95% two-sided.
  Undefined draws (zero denominator) are tracked, not coerced to zero.
- New analyses are complementary/sensitivity; historical results remain primary.

## Analyses

1. RQ1: task-clustered CIs for Table 4 metrics; paired difference vs always-Correct; unanimity
   denominators (binary, only-Correct, full set); 756-judgment reconciliation; parse/error and
   within-cell agreement.
2. RQ2: binary informedness (TPR-FPR) with task-clustered CIs and paired differences vs E4B base;
   false-alarm decomposition by predicted label; parametric decision-cost curves over
   miss:false-alarm cost ratios.
3. RQ3: feedback exact/alert deltas with task-clustered CIs; one-response no-feedback sensitivity;
   Pyright diagnostic-group decomposition (stored rule IDs, five groups); compilation as
   consistency check; revision summary unchanged.
4. Verification: independent recomputation from raw JSONL on a separate path; frozen-anchor check.

## Reporting policy

Negative and null results are reported. No causal claim from observational contrasts. No new model,
tool, compiler, benchmark or candidate execution.
