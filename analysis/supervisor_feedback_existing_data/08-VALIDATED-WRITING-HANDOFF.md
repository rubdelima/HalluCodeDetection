# Validated writing handoff

All values below are verified in `verification/06-INDEPENDENT-VERIFICATION.md` (63 PASS, 1
EXPLAINED, 0 FAIL) or reproduced by the exploration scripts. Historical frozen results remain the
primary results; new intervals are post-review exploratory complements.

## Fixed definitions

- Candidate: `task:sha1(code):generator`; 1,243 from 113 tasks; 900 correct, 343 failing.
- RQ1/RQ2 exact: per-label majority (≥2/3); alert: alert of that set (Table 4 anchor 875/319/556).
- RQ3 before: whole-set majority; 19 ties excluded. After: stored single response; 6 missing.
- Bootstrap: task-clustered percentile, 10,000 draws, seed 20261125; feedback resamples tasks and
  detectors. Undefined draws tracked.

## Allowed numerical claims (main text)

| Claim | Value | Placement |
|---|---|---|
| Always-Correct exact | 900/1,243 (72.4%), CI 66.0–78.3 | RQ1, abstract |
| Base E4B exact / precision / recall | 575 (46.3%), 36.5% [29.4–43.7], 93.0% [88.6–96.7] | RQ1 Table 4 |
| Gemma 4 31B vs baseline | +0.4 pp, CI −3.6 to +4.3 (not distinguishable) | RQ1 text |
| Unanimous full sets | 100 candidates, 91 exact, 9 wrong | RQ1 text |
| Binary unanimity | 98 all-alert (84 failing, 14 FA); 69 all-silent (65 correct, 4 missed) | RQ1 text |
| 756 runtime-only judgments | 147 runtime; 435 functional-only; 152 only-Correct; 20 syntax; 2 empty | RQ1 text |
| Repeat agreement | same set 85.1–99.8%; same alert 90.9–99.8%; 0 invalid/empty | RQ1 text |
| Specialization exact | 575→971 (+31.9, CI 24.9–39.1) | RQ2, abstract |
| Specialization precision | 36.5→65.6% | RQ2, abstract |
| Informedness | 0.312→0.579 (+0.229, CI 0.152–0.380); weighted 0.569 (+0.243, 0.152–0.360) | RQ2 Table 5 |
| Recall cost | 93.0→72.3%; missed 24→95; all checkpoints −12.0 to −23.9 | RQ2, abstract |
| False alarms | 556→130; 445→118 Functional-only; 33→7 Syntax-only | RQ2 |
| Transition counts | 469 corrected/73 regressed; 433 clear/33 retype/3 newly exact; 5 new/76 lost | RQ2 Table 6 |
| Decision cost | r=1 Muse 0.168, acc 0.181; r=2 acc 0.257; r=5 weighted 0.436; r=10 base 0.640 | RQ2 text/supplement |
| Compilation | 17/17 archived; 15 grammar/1 unusable/1 contract | RQ3, consistency check |
| Pyright | 7/79, 20 FP/1,164, 0/17 timeouts | RQ3 Table 7 |
| Union | 0.712→0.722, +6.3 FA; tools alone 26/343; AND 0.756/0.066 | RQ3 Table 7 |
| Feedback exact | −1.07 pp, CI −4.48 to +1.63 (not distinguishable from zero) | RQ3, abstract |
| Feedback recall/FPR | +5.15 (1.30–10.22); +4.49 (−0.09–10.23) | RQ3 |
| One-response sensitivity | −0.96 / +5.26 / +4.42 | RQ3 |
| Pyright groups | 23 candidates/460 cells; 140 matched, 320 unsupported; name-binding 260 (100 reg/18 corr); attribute 40 (26 corr/1 reg) | RQ3 |
| Revision | 5,962: 472/255 +3.64 (2.55–4.81); 5,957: 533/145 +6.51 (5.24–7.94); 542 tasks | RQ3 Table 8 |
| Cycles | 1.854/1.534; caps 985/405 | RQ3 |

## Prohibited claims

- Any causal effect of rationales, weighting, balancing, static diagnostics, or agent architecture.
- Any "first to combine" novelty claim.
- Any claim that exact accuracy is a validation-quality threshold.
- Any claim that static tools validate functional correctness.
- Any claim of measured latency, cost, or deployment benefit.
- Any claim that revision repaired code semantically; transitions are reference-outcome changes.
- Any claim that the 460 Pyright cells are 460 independent observations.
- Any reintroduction of hosted revision, MiMo V2.5, or MBPP/249.
- Any claim of run-to-run reliability from temperature-0 repeats.

## Supplement placement

Full per-model CIs, the cost grid, the diagnostic-group table, unanimity details, parse rates, and
the one-response sensitivity are in `tables/` and referenced from the text. Main text keeps one
figure for the alert frontier and one for feedback transitions, plus eight tables.
