# W04 - Iterative revision outcomes (Movement D)

Component for the RQ3 Results and Discussion. Evidence root:
`analysis/rq3_evidence_investigation/final_verification/` (Section 5), tables
`V05-revision-cohorts.csv` and `V05-transition-checks.csv`, bootstrap intervals from
`analysis/rq3_evidence_investigation/validation/RQ3-revision-bootstrap.csv`, and case
packets R1 and R3 from `analysis/rq3_evidence_investigation/cases/RQ3-case-analysis.md`.
No new analysis was performed.

## Manuscript-ready prose

The revision protocol asks whether tool-assisted iteration changes the validity of the final
candidate. Each run starts from a fresh generation, is shown compilation and Pyright output,
and may submit or revise for at most five cycles. The reference tests are applied only
afterwards to score the initial and final programs and are never shown to the model. The
unit is one model-task run. Direct and agentic both draw on the 11 local models with 6,193
attempts each, while hosted covers two models with 1,126, so the three variants are not
identical runs.

Coverage is 5,962 evaluable direct runs of 6,193 attempted, 5,957 agentic runs (five without
a stored final code) and 1,084 hosted runs of 1,126. All three are limited to 542 of the 563
benchmark tasks: 21 MBPP tasks were absent from the cached release, removing 231 local and
42 hosted runs before evaluation.

Within those cohorts, failing programs became correct more often than correct programs
failed. Direct recorded 472 corrections against 255 regressions, a net of +217 or +3.64 pp
(95% CI 2.55 to 4.81); agentic recorded 533 against 145, +388 or +6.51 pp (5.24 to 7.94);
hosted recorded 67 against 4, +63 or +5.81 pp (4.06 to 7.56). The intervals are percentile
bootstraps clustered over the 542 tasks. The final candidate was recorded correct in 4,384,
4,464 and 885 runs respectively.

The average conceals both the amount of revision and the spread across models. Mean cycles
were 1.854 direct, 1.534 agentic and 1.143 hosted, yet most runs never revised: 70.5%, 76.0%
and 93.4% of evaluable runs submitted their first candidate, and the five-cycle cap was
reached in 985, 405 and 10 runs. The net change is also not uniform. In the direct protocol
`glm-4.7-flash` gained 91 net programs and `muse-glimmer` gained 90, whereas `gemma3:4b`
lost 97. A positive protocol mean therefore does not imply that every model improved.

Two cases bound the mechanism. In R1 (HumanEval/0, `gpt-oss:20b`, direct, two cycles) the
initial program failed at runtime because `from typing import List` was missing. The
revision added the import and left the function body unchanged in logic, and the candidate
became correct. In R3 (HumanEval/100, `ornith-1.5:35b`, direct) the initial program carried
a syntax defect. The final candidate compiled cleanly and drew no Pyright warning, yet it
remained functionally wrong. The reviewer receives no functional test feedback, so clearing
the visible static diagnostics can exchange one failure for another that no static tool
observes.

The design has no iteration-only control, which limits what these numbers support. The net
changes belong to the complete protocol, which bundles diagnostics, reliability instructions
and the opportunity to retry. Nothing here separates the contribution of compilation, of
Pyright, or of iteration by itself. Cycle counts are counts, not costs, and no latency,
token or cost saving is established. What the protocol delivers is a higher rate of valid
final candidates on its own eligible cohorts, together with regressions on individual models
and residual functional defects after a clean static report.

*Prose length: 497 words. Sections owned by other components (§2-4, the case-vignette bank
and the display artifacts) are deliberately absent here, by instruction.*

## Claim-to-evidence trace

Internal audit of every quantitative statement above. "Copy" means the value is printed in
the validated evidence or a validated table; "derived" means it follows by arithmetic from
copied counts.

| # | Claim in prose | Value | Source | Type |
|---|---|---|---|---|
| 1 | attempts per protocol | 6,193 local (11 models), 1,126 hosted (2 models) | V05 `attempted`; evidence §5; `AGENTS.md` corpus sizes | copy |
| 2 | evaluable runs | 5,962 / 5,957 / 1,084 | V05 `evaluable`; evidence §5 table | copy |
| 3 | agentic runs without final code | 5 affecting the cohort (6 recorded in `missing_final`; one overlaps an absent task) | V05 `missing_final`; V05 `evaluable`; evidence §5 note | copy, overlap derived |
| 4 | task coverage | 542 of 563 tasks | V05 `evaluable_tasks`; evidence §7 qual. 6 | copy |
| 5 | runs removed by 21 missing MBPP tasks | 231 local, 42 hosted | V05 `missing_task`; evidence §5 note (21 x 11 and 21 x 2) | copy |
| 6 | direct corrections / regressions / net | 472 / 255 / +217 | V05-transition-checks row `direct` | copy |
| 7 | direct net rate and CI | +3.64 pp (2.55 to 4.81) | V05-transition-checks `net_rate` 0.036397; bootstrap 0.025495 to 0.048138 | copy |
| 8 | agentic corrections / regressions / net | 533 / 145 / +388 | V05-transition-checks row `agentic` | copy |
| 9 | agentic net rate and CI | +6.51 pp (5.24 to 7.94) | V05-transition-checks 0.065133; bootstrap 0.052375 to 0.079362 | copy |
| 10 | hosted corrections / regressions / net | 67 / 4 / +63 | V05-transition-checks row `hosted` | copy |
| 11 | hosted net rate and CI | +5.81 pp (4.06 to 7.56) | V05-transition-checks 0.058118; bootstrap 0.040590 to 0.075646 | copy |
| 12 | cluster bootstrap design | 542 clusters, 2,000 draws, seed 20261124 | evidence §5 note; guide §3.5 | copy |
| 13 | final candidates recorded correct | 4,384 / 4,464 / 885 | V05 `final_correct` (with `final_failing` 1,578 / 1,493 / 199 summing to evaluable) | copy |
| 14 | mean cycles | 1.854 / 1.534 / 1.143 | V05 `mean_cycles` (1.854029 / 1.534313 / 1.142984) | copy |
| 15 | single-cycle shares | 70.5% / 76.0% / 93.4% | V05 `single_cycle` 4,205 / 5,962; 4,525 / 5,957; 1,012 / 1,084 | derived |
| 16 | five-cycle caps | 985 / 405 / 10 | V05 `capped` | copy |
| 17 | direct model extremes | `glm-4.7-flash` +91, `muse-glimmer` +90, `gemma3:4b` -97 | evidence §5; guide §3.5 | copy |
| 18 | R1 repair | HumanEval/0, `gpt-oss:20b`, direct, 2 cycles, missing `from typing import List`, `{runtime}` -> `{correct}`, body logic unchanged | case analysis R1 | copy |
| 19 | R3 residual defect | HumanEval/100, `ornith-1.5:35b`, direct, `{syntax}` -> `{functional}`, final compile and Pyright clean | case analysis R3 | copy |

Cross-check: `V06-claim-checks.csv` records C7 (direct net rate 0.036397), C8 (agentic and
hosted net 388 / 63) and C9/C10 (R3 final clean) as PASS, which corroborates rows 7, 8, 10 and
19 above.

## Caveats and counterexamples

- **The three net rates are not a ranking.** Direct and agentic share 11 local models but not
  precisely the same runs (five agentic runs lack a final candidate), and hosted is a different
  model set of two models with 1,126 attempts. No random assignment to protocol exists, so
  the differences between protocols, including the non-overlap of the direct interval with
  the other two, are not interpreted as protocol superiority. Report each rate with its own
  cohort.
- **No iteration-only control.** The gain cannot be attributed to compilation, to Pyright, or
  to iteration. A matched revision-without-tools arm was not run; the approved phrasing is
  "after tool-assisted revision", never "because of Pyright".
- **Coverage is 542/563 tasks, and the missingness is structural.** The 21 absent MBPP tasks
  removed 231 local and 42 hosted runs; the protocol says nothing about them. Extension beyond
  this 96.3% task base is inference, not measurement.
- **One agentic run reconciles only once.** `missing_final` records 6 attempts, but
  5,962 - 5,957 = 5, so one of those six lies on a benchmark task already absent from the
  cached release. The evaluable denominator is unaffected; only the verbal attribution of the
  five-run gap changes.
- **Mean cycles overstate how often revision actually occurred.** Between 70.5% and 93.4% of
  evaluable runs submitted the first candidate, and 985 direct runs hit the five-cycle cap.
  Cycle counts are not latency, token or cost measurements, and a shorter mean is not a
  cheaper protocol.
- **Model-level sign reversal is a counterexample, not noise.** `gemma3:4b` lost 97 net
  programs in the direct protocol while two other models gained 90 and 91. Any sentence of
  the form "iteration improves generated code" requires the qualifier "on average, within
  these cohorts, for most evaluated models".
- **R3 shows the limit of a clean static report.** Compilation and Pyright were both silent on
  a functionally wrong final candidate. The reverse counterexample also exists: R2 (Mbpp/585,
  `muse-glimmer:30b`) turned an initially correct program into a syntax failure, so revision
  can also introduce a visible defect. Static cleanliness is neither necessary nor sufficient
  for task correctness.
- **Within-cohort dependence.** The 5,962 direct observations are repeated model-task runs
  over 542 tasks and 11 models; task clustering addresses the task dimension, but runs within
  the same task are not independent programs, and the model dimension is not resampled.
- **The final-correct counts are descriptive.** 4,384 / 4,464 / 885 are recorded final
  statuses. No model-level paired test of initial versus final correctness was computed for
  this component, and none is claimed.

## Proposed visual (optional)

**Table D1, revision cohort and transition balance (preferred).** One table with the three
protocols as rows and two blocks of columns: attempted / evaluable / tasks / mean cycles /
five-cycle caps, then corrections / regressions / net / net rate with its clustered interval.
Every cell is printed in `V05-revision-cohorts.csv`, `V05-transition-checks.csv` or
`RQ3-revision-bootstrap.csv`, so W06 can assemble it without deriving anything, and the
attempted-versus-evaluable columns make the cohort difference visible next to the net rates.
This is the display that establishes the movement's main claim and its main limit at once,
which is why it outranks a chart.

**Figure D1, model-level net change in the direct protocol (not currently buildable).** A
diverging bar chart sorted by net change, annotating `glm-4.7-flash` +91, `muse-glimmer` +90
and `gemma3:4b` -97, would show the heterogeneity that the aggregate mean hides. No validated
per-model revision table exists in `final_verification/tables/`; the three extremes are
printed only in prose (evidence §5). W06 must therefore not reconstruct the per-model counts.
Render D1 only if the evidence owner publishes a validated per-model table; until then, the
three values stay in the prose of paragraph four and in the caveat, and the display set is
Table D1 alone.

**If a second display is demanded,** a stacked correction/regression bar per protocol is the
buildable compromise: it shows sign composition but not heterogeneity, so it cannot substitute
for the model-level evidence.

## Cross-review questions

1. **W05 (cases).** R1 and R3 are quoted here as two sentences each. Does the vignette bank
   keep the "body unchanged in logic" qualifier for R1 and the "compile and Pyright clean"
   condition for R3, or does one get dropped in condensation?
2. **W06 (displays).** Does any figure place the three net rates side by side without marking
   the differing cohorts and attempted denominators? If so, the display itself would assert
   the cross-protocol comparison the prose refuses.
3. **W07 (unified outline).** Movement D follows W03's conditional evidence and precedes the
   RQ3 answer. Is the "no iteration-only control" sentence best placed here, or does the
   answer paragraph carry it and risk repeating it twice?
4. **W08 (integration).** The forbidden phrasings are "Pyright caused a 6.51 pp
   improvement", "agentic is conclusively superior to direct", "all failures were corrected"
   and "static-clean means correct". Confirm none survives translation into the manuscript
   text, captions or table notes.
5. **Author decision.** Should the protocol labels be named as such (direct, agentic, hosted)
   or expanded once into "single-pass reviewer", "separate Developer/Analyzer agents" and
   "hosted-model revision"? The current literature section names the hosted models elsewhere;
   consistency across RQ3 needs one choice.
