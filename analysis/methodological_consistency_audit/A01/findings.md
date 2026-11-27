# A01 — Findings: generation strategy, infrastructure and revision semantics

## Direct answers

**(a) Is one-shot generation present?** Yes, as the Phase 1 corpus (`dataset_base.json`, 6,193
candidates, one generation per task/model, no review). It is **not** the Phase 6 `direct` cohort.

**(b) What does Phase 6 `direct` mean?** A single-agent protocol: one fresh generation, then up to
five tool-check/review rounds. The same model reviews the code with compiler/Pyright text and may
return whole-code replacements; it submits or revises. At the fifth round the loop breaks **before**
review, so the last stored decision may be `null` and the run is cap-terminated, not model-terminated.
4,232 of 6,193 runs never changed code; 1,961 changed it at least once.

**(c) What is agentic?** The same outer loop with two roles and isolated histories: a developer
generates/revises full code, an analyzer reviews the candidate plus tool text and decides
submit/revise. At the fifth round the analyzer still decides, but no developer revision follows.
363 agentic runs end with a stored `revise` decision that could not be executed.

**(d) What does Hosted encode?** It is the **direct** code path (no `interaction_mode` in the hosted
config, default `direct`) executed on two API models (`deepseek-v4.1-flash`, `mimo-v2.5`). It is a
model/backend cohort, not a third interaction strategy. Cross-mode differences therefore confound
protocol with model identity and backend.

**(e) What is a cycle?** One stored `rounds` entry: the candidate is checked with compile/Pyright
(compile failure short-circuits Pyright). `len(rounds)` is the count. Direct round 5 is check-only;
agentic round 5 includes a decision but no revision. "Cycles" are checks, not revision opportunities.

**(f) Are within-run metrics valid?** The initial and final programs come from the same run and the
final code equals the last stored round in 100% of rows. Pairing is valid. However, **initial labels
are not stored**: they were produced after the fact by re-executing `rounds[0].code` with the current
harness (RQ3 E07), while final labels are historical stored outcomes. The 472/255 and 533/145 counts
are therefore a **derived** paired comparison, not a historical oracle record.

**(g) Are cross-mode comparisons identifiable?** No. Direct vs agentic share the 11 local models but
differ in agent architecture; hosted differs in models and backend. There is no iteration-only
control. The three net gains (+3.64, +6.51, +5.81) describe cohorts, not protocol effects.

**(h) What is affected if a claim fails?** The per-cohort counts and intervals are arithmetically
correct; the interpretation "protocol X is better" is not supported. The table caption "by protocol"
and any text implying protocol effects should be restricted. The direct label needs a definition.

## Issues

| ID | Severity | Evidence status | Issue |
|---|---|---|---|
| A01-F1 | P1 | CONFIRMED_DIVERGENCE | Phase 6 `direct` is a revision protocol, not one-shot; the author's recollection matches Phase 1. No manuscript sentence explicitly calls it one-shot, but the label is ambiguous and undefined. |
| A01-F2 | P1 | CONFIRMED_DIVERGENCE | Hosted is the direct code path on two API models, not a distinct protocol; the table caption "by protocol" invites an invalid comparison. |
| A01-F3 | P2 | CONFIRMED_DIVERGENCE | Agentic empty-revision bug: 6 `muse-glimmer:30b` runs end with empty code; the empty-revision guard exists only in the direct branch. Exclusion is correct, but the asymmetry is undocumented. |
| A01-F4 | P2 | CONFIRMED_DIVERGENCE | Cap semantics differ: direct has no decision at round 5; agentic records `revise` but cannot revise. Cap counts are correct; "decision" at cap is not comparable. |
| A01-F5 | P1 | CONFIRMED_DIVERGENCE | Initial revision labels are audit-derived post hoc, not stored by the experiment; final labels are historical. The manuscript presents the transitions without this provenance. |
| A01-F6 | P2 | UNVERIFIED_RISK | Oracle-version asymmetry: initial labels evaluated with the current extractor, final labels with the historical one; at-risk fence shapes are 3 direct, 4 agentic, 63 agentic finals, 0 hosted. Direction of bias unknown without re-evaluation (not run). |
| A01-F7 | P3 | SUPPORTED_NO_DIVERGENCE | 5,957 = 6,193 − 231 missing-task − 6 missing-final + 1 overlap. The reported evaluable count reconciles exactly. |
| A01-F8 | P2 | CONFIRMED_DIVERGENCE | The hosted revision rows use `mimo-v2.5`, while the manuscript roster names MiMo V2.6 Flash; no hosted row may be attributed to V2.6 without author decision. |

## What the numbers support

- Attempted/evaluable counts, cycle means, cap counts and net rates are arithmetically correct.
- Corrections/regressions are correctly computed **conditional on** the derived initial labels.
- The stored `RQ3-revision-effects.csv` has 13,003 paired rows; no missing initial label.

## What remains unknown

- Whether the historical final harness would score the initial candidates differently under the
  pre-fix extractor; no re-execution was performed (proposal only).
- Whether the 6 empty agentic runs would have succeeded under the direct guard; no rerun allowed.
- The author's intended definition of `direct` and whether "hosted" should remain a protocol row.
