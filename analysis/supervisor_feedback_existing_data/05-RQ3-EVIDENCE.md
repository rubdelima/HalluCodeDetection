# RQ3 evidence: static tools, feedback, revision

Sources: `tables/rq3_feedback_ci.csv`, `rq3_one_response_sensitivity.csv`,
`rq3_pyright_groups.csv`; verified by the independent verifier (§4.5–4.6).

## Standalone

- Compilation: 17/17 archived Syntax positives, 0 FP. Consistency check, not independent
  validation: 15 grammar, 1 no usable code, 1 contract-recoverable; the archived signal used an
  earlier extractor.
- Pyright: 7/79 Runtime (8.9%), 20 FP/1,164 (precision 25.9%), 0/17 timeouts.

## Fixed combinations

Detector-only mean recall 0.712; tools-only 0.076; OR 0.722 (+1.0 point) with +6.3 false alarms;
AND precision 0.756 at recall 0.066. Tools alone cover 26/343 failing candidates. Retrospective
rules, not a deployed system.

## Feedback (24,835 valid pairs)

| Endpoint | Estimate | 95% CI |
|---|---:|---|
| Exact-set change | −1.07 pp | −4.48 to +1.63 |
| Alert recall change | +5.15 pp | +1.30 to +10.22 |
| False-alarm-rate change | +4.49 pp | −0.09 to +10.23 |

1,631 corrected, 1,896 regressed; 1,639 false alarms introduced, 831 removed. The exact change is
not distinguishable from zero; the alert shift is positive for recall and borderline for false
alarms. One-response sensitivity: exact −0.96, recall +5.26, FPR +4.42 (direction unchanged).
This is a sensitivity check, not a new randomized comparison.

## Pyright diagnostic groups

23 candidates produce warnings; identical across 20 detectors, hence 460 cells (140 reference-
runtime, 320 unsupported).

| Unique group | Candidates | Cells | Unsupported | Corrected | Regressed |
|---|---:|---:|---:|---:|---:|
| Name/binding | 13 | 260 | 200 | 18 | 100 |
| Call/argument | 5 | 100 | 60 | 5 | 24 |
| Type consistency | 2 | 40 | 40 | 1 | 16 |
| Attribute/index | 2 | 40 | 0 | 26 | 1 |
| Optional value | 1 | 20 | 20 | 0 | 3 |

200 cells (10 candidates) mention undefined `List`, a harness-context artifact. Effective sample
is 23 programs; descriptive only. Attribute/index is the one group with a positive correction
balance. Pyright was not rerun with harness imports.

## Revision

Single-agent: 5,962 evaluable, 472 corrections, 255 regressions, +3.64 pp [2.55–4.81]; dual-agent
5,957, 533/145, +6.51 [5.24–7.94]; 542 tasks; mean rounds 1.854/1.534; caps 985/405. Initial
outcomes are retrospective evaluations of stored first candidates; final outcomes are recorded.
Different extraction versions and no iteration-only control; cap semantics differ. Revision is a
complementary evaluation, not a detector comparison or causal tool effect.
