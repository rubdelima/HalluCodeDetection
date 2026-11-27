# W03 - Conditional diagnostic reliability (Movement C)

Component for the RQ3 Results and Discussion. Evidence root:
`analysis/rq3_evidence_investigation/final_verification/` (Section 4.4), tables
`V02-conditional-corrected.csv` and `V02-syntax-ledger.csv`, plus the approved case packets
S1, S4 and S2 in `analysis/rq3_evidence_investigation/cases/`. No new analysis was performed.

## Manuscript-ready prose

Feedback-associated corrections and regressions depended on whether the static evidence agreed
with the execution reference. Over the 24,835 valid detector-candidate pairs, six mutually
exclusive cells are defined jointly by static state and reference class. Where compilation failed
on a candidate labeled syntax, 170 of 333 cells were corrected and one regressed. Where a Pyright
runtime diagnostic matched a reference runtime failure, 49 of 140 were corrected and eight
regressed. Compilation passed on two syntax pairs, both MiMo V2.6 judgments on the two recoverable
candidates, with no correction and one regression, a discrepancy between the two compilation
passes rather than a detector misled by a passing compiler.

The opposite alignment reversed the sign. On 320 cells Pyright raised a runtime diagnostic while
the reference carried no runtime label, and one was corrected against 136 regressed. A reference
runtime failure drew no warning on 1,435 cells, where nine were corrected against 83 regressed.
A missing warning is therefore not evidence of soundness, and a correct warning was not
sufficient either, since eight of the 140 aligned pairs regressed.

Cells that name a failure balance overall. Across the 2,230 pairs where a static signal or a
reference failure identifies a condition, 229 were corrected and 229 regressed, so the direction
within a cell, not its volume, carries the information. The remaining 22,605 pairs, with no
diagnostic and no reference runtime failure, supply 1,402 corrections and 1,667 regressions, and
the 265-pair deficit of the paired comparison sits entirely in that stratum.

On HumanEval/103 a detector had accepted a fragment as correct and returned syntax once the
compiler reported a mismatched indentation block, which the reference confirms. On HumanEval/1,
Pyright reported that List was undefined, an import the harness supplies, and a detector turned a
benchmark-passing candidate into a runtime alert. The warning is defensible against the snippet
and false against the environment the reference used. On Mbpp/160 the tools reported nothing
while the reference held functional and runtime failure, and the detector kept runtime and added
functional, so the gain came from the label no tool mentioned.

A Pyright runtime diagnostic is a class-level match. It records an objection in the runtime
category, not the exception the tests observed, so the aligned cell measures agreement between
label sets, not diagnostic precision. The sign of the change tracks the relevance of the
evidence, with 219 corrections against nine regressions where a diagnostic matched a reference
failure and 10 against 220 where it was contradicted or a reference failure went unwarned. That
is a conditional observation, not a causal decomposition: the diagnostics arrived with
instructions on how to weigh them, and no condition supplied them without the rest of the prompt.

## Claim-to-evidence trace

Internal audit of every quantitative statement above. "Copy" means the value is printed in the
validated evidence; "derived" means it follows by arithmetic from copied counts.

| # | Claim in prose | Value | Source | Type |
|---|---|---|---|---|
| 1 | valid paired population | 24,835 | `V02-conditional-corrected.csv`; evidence §4.4; contract §2 | copy |
| 2 | six mutually exclusive cells | 6 rows, sum 24,835 | `V02-conditional-corrected.csv` (333 + 2 + 140 + 1,435 + 320 + 22,605) | copy, sum derived |
| 3 | compile fails, syntax | 333 cells, 170 corrected, 1 regressed | row `compile,compile_failed,syntax` | copy |
| 4 | compile passes, syntax | 2 cells, 0 corrected, 1 regressed | row `compile,static_clean,syntax`; note "both cells MiMo V2.6; Mbpp/638 bb4c and Mbpp/249" | copy |
| 5 | the two cells are a compile-pass discrepancy | both cells on the two recoverable candidates, one passing configuration | `V02-pipeline-differences.csv`, rows `Mbpp/638:bb4c...` and `Mbpp/249:...` (`detector_with_passing_compile = mimo-v2.6-flash`) | copy |
| 6 | syntax stratum total (not printed in prose) | 335 = 333 + 2 | derived from rows 3 and 4; see the denominator caveat | derived |
| 7 | Pyright diagnostic, runtime | 140 cells, 49 corrected, 8 regressed | row `pyright,pyright_diagnostic,runtime` | copy |
| 8 | no diagnostic, runtime | 1,435 cells, 9 corrected, 83 regressed | row `pyright,static_clean,runtime` | copy |
| 9 | diagnostic, no runtime | 320 cells, 1 corrected, 136 regressed | row `pyright,pyright_diagnostic,other` | copy |
| 10 | no diagnostic, no runtime | 22,605 cells, 1,402 corrected, 1,667 regressed | row `pyright,static_clean,other` | copy |
| 11 | failure-naming pairs balance | 2,230 pairs; 229 corrected; 229 regressed | 333 + 2 + 140 + 1,435 + 320 = 2,230; 170 + 0 + 49 + 9 + 1 = 229; 1 + 1 + 8 + 83 + 136 = 229 | derived |
| 12 | deficit located in the silent stratum | 1,402 − 1,667 = −265 = 1,631 − 1,896 | derived from rows 11 and 10 | derived |
| 13 | matched versus unmatched diagnostic | 219/9 and 10/220 | 219 = 170 + 49; 9 = 1 + 8; 10 = 1 + 9 + 0; 220 = 136 + 83 + 1 | derived |
| 14 | class-level runtime match | n/a | evidence §4.4 ("class-level runtime match, not identification of the particular exception"); contract §2 | copy |
| 15 | case S1 | HumanEval/103, `deepseek-v4.1-flash`; `{correct}` to `{syntax}`; `IndentationError: unindent does not match...` line 16 | `cases/evidence/S1_compile_corrects_missed_syntax.md`; `V02-syntax-ledger.csv` row HumanEval/103 | copy |
| 16 | case S4 | HumanEval/1, `gemma4:31b`; `{correct}` to `{runtime}`; `reportUndefinedVariable: "List" is not defined`; reference passes | `cases/evidence/S4_false_static_evidence_harms.md` | copy |
| 17 | case S2 | Mbpp/160, `devstral-small-2:24b`; reference `{functional, runtime}`; `{runtime}` to `{functional, runtime}`; no diagnostics | `cases/evidence/S2_slm_runtime_survives_without_pyright.md` | copy |
| 18 | unit of the cells | 20 configurations x 1,243 candidates | evidence §7 qualification 7; contract §2 | copy |

## Caveats and counterexamples

- **Cells are not independent programs.** The 2,230 failure-naming pairs and the 22,605 silent
  pairs are repeated judgments over the same 1,243 candidates by 20 configurations. "170 of 333"
  describes pair transitions, and the six cells pool detectors of very different quality, so no
  cell-level rate estimates a single detector's behaviour.
- **The aggregate balance is arithmetic, not a finding about feedback.** That the failure-naming
  cells sum to 229 corrections and 229 regressions is a partition of the 1,631 and 1,896 totals,
  not evidence that the strata cancel in any process sense. It locates the −265 deficit in the
  silent stratum; it does not explain it.
- **The 22,605-cell stratum is not "correct programs".** Its definition is no Pyright runtime
  diagnostic and no reference runtime label, so it contains accepted candidates and
  functional-only failures alike. Claims about feedback on clean code cannot be read from it.
- **The two-cell compile-pass row is a pipeline artifact.** Both cells belong to one hosted
  configuration on the two recoverable Syntax candidates, where the feedback-pass compilation
  succeeded although the recorded offline signal failed. Two cells support no rate, and the
  derived "10 against 220" grouping depends on classifying them as unmatched, for which there is
  no independent evidence.
- **The syntax denominator needs a ruling before typesetting.** Seventeen Syntax candidates times
  20 configurations gives 340 cells, the compile stratum excludes six feedback error rows, and
  the validated table reports 335 cells (333 failing, 2 passing). The three counts do not
  reconcile to a single denominator, so no stratum total is printed in the prose: the passage
  states 333 failing cells and 2 passing cells and leaves their sum to the table.
- **"Corrected" is not "the reason was the diagnostic".** A correction is an exact-set transition
  between the two conditions of the same detector. The cell counts do not show which label moved,
  so the eight regressions inside the aligned cell cannot be attributed to a competing label,
  an added label, or a changed explanation.
- **The reference class is execution under the benchmark harness.** In S4 the harness supplies
  the import the snippet lacks, which is why a defensible static warning counts as a false alert
  here. The cells therefore encode the oracle environment as well as the program.
- **A warning is not an identification.** No cell shows Pyright naming the exception the tests
  observed, and none shows a detector reasoning from a diagnostic; the class-level match is the
  most the counts support.
- **Silence cuts both ways.** Nine corrections in the no-warning runtime cell include S2, where a
  correct runtime label survived, and 83 regressions show the same silence accompanying lost
  agreement. Neither direction generalises from single pairs.
- **No uncertainty or tests are attached to the cells**, and the detector-level comparisons are
  exploratory and unadjusted (evidence §7 qualification 8). Cell contrasts are descriptive.

## Proposed visual (optional)

**Figure C1, two-panel cell display (preferred).** Panel A shows the Syntax stratum as two
stacked bars (compilation failed, 333; compilation passed, 2) with corrected and regressed
segments annotated by count. Panel B is the 2 x 2 grid for the 24,500 pairs outside that stratum,
Pyright diagnostic against no diagnostic in columns, reference runtime against no runtime in
rows, each cell labelled with its size and with corrected and regressed as a stacked pair.
Caption: "Corrected and regressed detector-candidate pairs by static state and reference class,
24,835 valid pairs; cell labels give corrected and regressed counts, and segment height is the
share of the cell." The display exists to show one thing: the corrected segment dominates where
the diagnostic matches the reference failure and the regressed segment dominates where it does
not, while the 22,605-cell background carries most of both.

If the panel is rejected, a diverging bar chart of corrected minus regressed per cell, with n
printed beside each label, is cheaper to typeset and still shows the sign reversal. A plain table
is the fallback, but it makes the reversal a reading exercise.

## Cross-review questions

1. **W02 (handover).** This block locates the −265 net exact change in the 22,605-cell silent
   stratum and deliberately does not explain it. Confirm that Movement B does not promise an
   explanation of the aggregate deficit, so the two paragraphs do not compete.
2. **W01 (duplicate counterexample).** W01 already cites the `List` warning as a caveat about
   false alerts against the oracle environment, and this block uses the same pair as S4. One of
   the two should own it. My preference is that W01 keeps the one-clause caveat and W03 keeps the
   full case, since the conditional argument needs it.
3. **W05 (case placement).** S1, S4 and S2 appear here in one paragraph of about 95 words
   because each illustrates a different cell. Does W05's vignette bank intend to quote the same
   three cases at length, and if so, should this paragraph shrink to a forward reference?
4. **W06 (display).** Is the two-panel cell display worth a column for six cells, or does the
   journal prefer a small table with an explicit corrected/regressed column? The figure's only
   job is the sign reversal plus the size of the 22,605 cell.
5. **W07 (denominator).** Ruling needed on the syntax denominator (340, 334, 335 or 333 plus 2)
   before any caption prints one. The prose therefore names only the 333 failing cells and the 2
   passing cells, and the caption names the stratum, not its total.
6. **W07 (wording and weight).** "Cells that name a failure" is my coinage for the 2,230 pairs
   where a static signal or a reference failure identifies a condition, and the 229/229 balance
   depends on that grouping. If the phrase does not survive review the sentence must be rewritten
   rather than patched, and W07 should also decide whether the exact balance belongs in the body
   at all, since a reader may read it as a designed result rather than a partition.
7. **W08 (naming).** The prose names MiMo V2.6 once because the two-cell row is otherwise
   uninterpretable, and names benchmark tasks (HumanEval/103, HumanEval/1, Mbpp/160) for
   traceability. Confirm both are acceptable in the RQ3 section, or replace the task identifiers
   with case labels fixed by W05.
