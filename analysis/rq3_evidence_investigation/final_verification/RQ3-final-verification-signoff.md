# RQ3 final verification sign-off

## Verdict

**READY_FOR_WRITING_WITH_EXPLICIT_QUALIFICATIONS.** All six gates pass with numerical
reconciliation. The central quantities reproduce; the remaining limitations are properties of the
study design (no iteration-only control, missing timeout inputs, definition-sensitive subtype
split), not open arithmetic defects.

## Gate report

| Gate | Result | Evidence |
|---|---|---|
| G1 Data scope | PASS | 1,243 test + 4,950 non-test = 6,193; revision attempted 6,193/6,193/1,126 and evaluable 5,962/5,957/1,084; `V03-tool-scopes.csv`, `V05-revision-cohorts.csv` |
| G2 Pairing | PASS | 24,860 attempted = 24,835 valid + 19 Phase 4 ties + 6 missing responses; `V01-denominators.csv`, `V01-pair-status.csv` |
| G3 Taxonomy/pipeline | PASS WITH QUALIFIER | parent Syntax fixed; 15 grammar + 1 no-usable + 1 contract; two MiMo cells traced; `V02-syntax-ledger.csv`, `V02-pipeline-differences.csv` |
| G4 Metrics/inference | PASS | every central number linked to input, script and denominator; clustered intervals; pooled conditional cells flagged as non-independent |
| G5 Qualitative evidence | PASS | five core cases with code, tool text, oracle evidence; S3 excluded from core for the float/int versus IndexError mismatch; counterexamples S2 and R3 included |
| G6 Publication handoff | PASS | four argument blocks, selected tables and figures, claim ledger with qualifications; writer needs no new calculations |

## Resolved inconsistencies

1. 24,860 versus 24,841 pairs: 19 Phase 4 ties plus 6 missing Phase 7 responses; paired metrics now
   use 24,835 valid pairs.
2. Six error rows had been parsed as empty predictions; they are missing responses and are excluded.
3. `corpus` meant 4,950 non-test candidates; all-corpus metrics are now 90/2 (compile) and
   45/135/363 (Pyright).
4. Conditional compile cells were built with a candidate-level feedback overwrite; corrected cells
   are 333/170/1 and 2/0/1. Pyright cells are unchanged.
5. The "40 cells" and "2 candidates" pipeline claim was a row-mapping artifact; the actual difference
   is 2 detector-candidate cells, both MiMo V2.6, plus 5 error rows for Mbpp/638.
6. The Syntax 16/1 and 14/3 splits use different criteria; the parent count is fixed and the subclass
   split is marked definition-sensitive.
7. S3 is not exact exception detection: the Pyright warning is float/int, the oracle failure is
   `IndexError`; it is removed from the five core cases.
8. S4 is a false positive relative to the oracle namespace (the prompt supplies `List`), not an
   intrinsically baseless warning.
9. R3 is reported as "static clean, functional failure", not as a correct or useless revision.
10. Revision denominators are evaluable runs (5,962/5,957/1,084 over 542 tasks), not attempted runs.

## Outstanding limitations

- No iteration-only control: revision gains are protocol effects.
- The feedback prompt bundles diagnostics with reliability instructions.
- The grammar/contract boundary is definition-sensitive; no subclass rate may be quoted.
- 17 timeouts have no stored failing input; Pyright's runtime recall is exception-only.
- 21 MBPP tasks are absent from the cached release; revision covers 542 of 563 tasks.
- Conditional cells pool 20 detectors judging the same candidates.
- Detector-level comparisons are exploratory and unadjusted for multiplicity.
- S3 remains available only as a qualified class-level example.

## Freeze manifest (SHA-256 prefixes)

| Artifact | Prefix |
|---|---|
| `RQ3-final-validated-evidence.md` | f349c772ccf8a5f9 |
| `RQ3-writing-handoff-validated.md` | 6946cac7e500c92c |
| `tables/V01-denominators.csv` | 6b856976142382df |
| `tables/V02-conditional-corrected.csv` | d3b1d6617775ab52 |
| `tables/V03-tool-scopes.csv` | c6deabf667de2eb6 |
| `tables/V05-transition-checks.csv` | 92c48a6b24c84543 |

Raw data fingerprints are in `provenance/file-fingerprints.csv`. No raw results, labels, taxonomy,
prompts or configuration were modified. No new LLM inference, fine-tuning, generation or revision
run was executed. No `.tex` file was touched and the writing agent was not invoked.

## What the writer may claim

- Compilation's recorded raw-input signal covers all 17 held-out Syntax candidates (0 FP), while the
  Syntax label also includes one no-usable-code and one contract-recoverable case.
- Pyright detects 7/79 Runtime candidates (0.089) with 20 false alerts (precision 0.259); timeouts
  are invisible to it.
- The offline union adds about one recall point (0.712 to 0.722) and about six false alarms.
- Feedback corrected 1,631 and regressed 1,896 decisions over 24,835 valid pairs; mean exact -1.07 pp,
  alert recall +5.15 pp.
- Effects range from -25.3 to +6.4 pp; correct diagnostics help, false diagnostics harm, and absence
  of a warning is not protective.
- Revision is net positive under the protocol (+3.64, +6.51, +5.81 pp) with model-level regressions
  (gemma3:4b -97) and no causal attribution to static tools.

## What the writer must not claim

- That static tools are runtime or functional oracles.
- That the revision gain is caused by Pyright or compilation.
- Model-internal trust, reasoning or threshold mechanisms.
- A stable grammar/contract rate.
- Latency, token or cost effects.
- Generalization to unseen repositories, CI/CD or deployment.
