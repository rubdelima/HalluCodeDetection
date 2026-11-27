# RQ3 final investigation report

RQ3: *How do static-analysis tools complement SLM-based failure detection, and how does their
feedback affect automated code validation?*

This is an evidence dossier, not manuscript prose. Three settings are analysed separately:
standalone static diagnostics, the same detector with and without static text, and iterative code
revision. No `.tex` file was edited; no model inference or training was run. The only execution was
re-running the study's existing EvalPlus harness on stored initial revision code to derive paired
initial labels.

## 1. Executive evidence statement

1. **Compilation is a near-perfect grammar detector and a poor total Syntax detector.** On the
   1,243 held-out candidates it detects 17 of 17 reference Syntax candidates with 0 false positives,
   but the reference includes 1 contract-recoverable case that compiles after normalization, and the
   label is broader than grammar. Pyright detects 7 of 79 reference Runtime candidates (recall
   0.089) with 20 false alerts on 1,164 negatives (FPR 0.017, precision 0.259). Files:
   `static/RQ3-tool-metrics.csv`, `static/RQ3-static-tool-audit.md`.
2. **As offline evidence, static tools add little to a competent detector.** The OR of detector and
   tools adds 0.8 recall points (0.683 to 0.691) and a small precision loss for local models; tools
   alone cover 26 of 343 failures (0.076). The union is dominated by compilation on Syntax; Pyright
   adds almost nothing for Runtime. Files: `complementarity/RQ3-combinations.csv`,
   `RQ3-incremental-value.md`.
3. **Showing static text changes decisions in both directions and does not improve exact
   agreement on average: 1,631 corrected against 1,899 regressed decisions, mean exact delta
   -1.08 pp.** Across 20 detectors and 24,860 paired judgments, 1,631 decisions were
   corrected and 1,899 regressed (mean exact delta -1.08 pp), while mean alert recall rose 5.06 pp.
   Eight detectors worsened; one collapsed by 25.3 points. Files: `feedback/RQ3-condition-metrics.csv`,
   `feedback/RQ3-paired-changes.md`.
4. **The sign of the feedback effect is explained by the quality of the diagnostic.** When
   compilation correctly flags a Syntax candidate, 138 corrections follow 4 regressions; when
   Pyright correctly flags a Runtime candidate, 49 follow 8. When Pyright raises a false alert,
   136 regressions follow 1 correction; absence of a Pyright warning on a runtime positive still
   yields 83 regressions against 9 corrections. Files: `feedback/RQ3-conditional-reliability.csv`.
5. **Iterative revision improves net correctness with substantial regressions (472 corrections
   against 255 regressions in the direct protocol), and the improvement cannot be attributed to
   the static tools because no iteration-only control exists.** Direct protocol: 472 failing-to-correct against 255
   correct-to-failing (net +3.64 pp, 95% CI 2.55 to 4.81); agentic +6.51 pp (5.24 to 7.94); hosted
   +5.81 pp (4.06 to 7.56). One model loses 97 net programs. There is no iteration-only control.
   Files: `revision/RQ3-initial-final-transitions.csv`, `revision/RQ3-revision-effects.md`.
6. **Ten audited cases show the mechanisms and their limits (five are recommended for the paper).** A compiler text corrects a missed
   syntax failure (S1, S5); a false `List` warning turns a correct judgment into a runtime alert
   (S4); Pyright uniquely adds one runtime detection (S3); a revised program passes both tools and
   still fails the tests (R3); another revision introduces a syntax error (R2). Files:
   `cases/RQ3-case-analysis.md`, `cases/evidence/`.

## 2. Provenance and scope

| Setting | Source | Rows | Unit |
|---|---|---:|---|
| Standalone static | `phase5/static_analysis_results.jsonl` | 37,158 | 6 tools × 6,193 candidates; test subset 7,458 |
| Paired feedback | `evaluation_results.jsonl` + two Phase 7 files | 74,580 + 24,860 | 20 detectors × 1,243 candidates |
| Revision | three Phase 6 files | 13,512 | model × task, 1 to 5 cycles |

Pairing: Phase 4 and Phase 7 share all 1,243 candidate keys for all 20 detectors; Phase 5 covers the
same test candidates. Revision initial labels are derived by executing stored round-1 code with the
study harness; final labels are stored Phase 6 labels. Coverage limits: 231 direct, 236 agentic and
42 hosted revision runs are not evaluable because 21 MBPP tasks are absent from the cached release;
6 Phase 7 rows are errors and 6 are empty predictions. Phase 5 has 81 CrossHair execution errors.
Fingerprints and cohort tables are in `provenance/`.

## 3. Standalone tool validity

Compilation: TP 17, FP 0, FN 0, TN 1,226 on the held-out cohort (corpus: TP 73, FP 2). Caveat: the
whole Syntax label includes contract mismatch; 16 of 17 candidates fail after normalization and one
compiles, so the label boundary is definition-sensitive and compilation runs on raw text. Pyright:
TP 7, FP 20, FN 72, TN 1,144; recall 0.089, precision 0.259, FPR 0.017, NPV 0.941. Pyright detects
7 of 62 exception-runtime candidates and 0 of 17 timeouts. Ruff and Pylint are weaker on the same
target; Semgrep and CrossHair produce no runtime positives.

## 4. SLM–tool complementarity

For 11 local detectors: SLM-only TP 233.9, FP 308.9, FN 108.6 (precision 0.471, recall 0.683);
tool-only TP 26.0 (recall 0.076); OR TP 236.6, FP 315.1 (precision 0.467, recall 0.691); AND is
precise but insensitive. HF Gemma: recall 0.854 to 0.859 under OR. Fine-tuned: 0.730 to 0.751,
precision 0.547 to 0.542. The union's value is concentrated in Syntax, where compilation covers 17
of 17, and is nearly absent in Runtime, where both the detector and Pyright miss 54 of 79 positives.
No combination is defined for Functional. These are offline combinations of fixed predictions, not
deployed ensembles.

## 5. Paired detection with and without feedback

| Transition (20 detectors) | Count |
|---|---:|
| both exactly right | 13,526 |
| both wrong | 7,785 |
| corrected | 1,631 |
| regressed | 1,899 |

Alert transitions: 565 failing candidates newly flagged, 218 lost; 1,639 false alarms introduced,
831 removed. Heterogeneity is the headline: 12 detectors improve and 8 worsen; the range is +6.4 pp
(`qwen3.8:27b`, CI 3.6 to 9.6) to -25.3 pp (`qwen2.5-coder:7b`, CI -32.7 to -18.1, with false
alarms rising 253 to 688). Fine-tuned models: -2.9 to +2.2 pp. Conditional cells: correct compiler
evidence 138 corrections to 4 regressions; correct Pyright evidence 49 to 8; false Pyright alerts 1
to 136; no Pyright warning on runtime positives 9 to 83. The prompt bundles diagnostics and
instructions, so the observed effect is of the feedback block, not of a specific sentence.

## 6. Iterative revision outcomes

| Protocol | Evaluated | Both correct | Both failing | Failing→correct | Correct→failing | Net (95% CI) |
|---|---:|---:|---:|---:|---:|---|
| Direct | 5,962 | 3,912 | 1,323 | 472 | 255 | +3.64 pp (2.55 to 4.81) |
| Agentic | 5,957 | 3,931 | 1,348 | 533 | 145 | +6.51 pp (5.24 to 7.94) |
| Hosted | 1,084 | 818 | 195 | 67 | 4 | +5.81 pp (4.06 to 7.56) |

Cycles: direct mean 1.85, 15.9% cap, 67.9% single; agentic 1.53/6.5%/73.1%; hosted
1.14/0.9%/89.9%. Per-model extremes in the direct protocol: `glm-4.7-flash:latest` +91,
`muse-glimmer:30b` +90, `gemma3:4b` -97. Warning disappearance occurred in 637 direct runs; 232
submitted with a failing static status. No iteration-only control exists, so these are protocol
effects.

## 7. Qualitative program analysis

Ten cases were audited (S1, S2, S3, S4, S5, S6, S10, R1, R2, R3), each with code, stored evidence,
tool text and raw responses. Recommended five for the paper: S1 or S5 (compiler corrects a syntax
judgment), S4 (false static warning harms), S3 (unique Pyright contribution), R3 (static clean,
functional failure), and R2 or R1 (revision regression or correction). S2 and S10 are the
counterexamples. The codebook distinguishes observed mechanisms from hypotheses.

## 8. Statistical and robustness assessment

- Feedback: task-clustered bootstrap, 113 tasks, 2,000 draws, seed 20261124; 8 of 20 exact intervals
  and 12 of 20 recall intervals exclude zero; unadjusted, exploratory.
- Revision: task-clustered bootstrap, 542 tasks, 2,000 draws; all three protocol intervals exclude
  zero.
- Robustness: excluding the two contract-mismatch candidates changes the compile signal boundary but
  not the direction; excluding the 17 timeouts raises runtime recall; row versus candidate unit does
  not change directions. Pooled conditional cells are not independent (same candidates judged by 20
  detectors) and are reported as counts.
- Causal limits: feedback shows an effect of the feedback block under a fixed candidate; revision
  has no no-tool control, so its +3.64 pp direct gain is a protocol effect; offline OR/AND is not a
  deployed policy.

## 9. Scientific candidate arguments

1. **Static tools are complementary only where their semantics match the label.** Compilation adds
   Syntax coverage; Pyright adds little Runtime coverage. Supporting: 17/17 compiler, 7/79 Pyright;
   contradicting: union gains 0.8 to 2.1 recall points overall.
2. **Feedback is not a reliability improvement; it is an operating-point change.** Exact agreement
   falls on average while alert recall rises. Supporting: 1,631 corrections vs 1,899 regressions;
   contradicting: 12 models improve, and correct diagnostics produce 138 vs 4.
3. **Tool quality, not tool presence, determines whether feedback helps.** False Pyright alerts cause
   136 regressions; correct compiler evidence causes 138 corrections.
4. **Iteration helps on average but is model-dependent and can regress correct programs.** Net
   +3.6 to +6.5 pp; `gemma3:4b` loses 97 net programs; one revision introduces a syntax error.
5. **A clean static report is not validation.** S10 and R3 pass compile and Pyright and fail the
   tests; 272 functional positives are outside the tools' competence.

## 10. Visual proposal

| Priority | Visual | Source |
|---|---|---|
| 1 | Tool validity table (compile/Pyright TP/FP/FN/TN, subtypes) | `tables/RQ3-tool-metrics-validated.csv` |
| 2 | Coverage intersections and OR/AND deltas by block | `tables/RQ3-complementarity-validated.csv` |
| 3 | Feedback transition balance (corrected/regressed, new/lost alerts) | `feedback/RQ3-exact-transitions.csv`, `RQ3-alert-transitions.csv` |
| 4 | Per-detector exact and recall deltas with clustered intervals | `tables/RQ3-feedback-validated.csv` |
| 5 | Revision initial-to-final matrix and cycle histogram | `tables/RQ3-revision-validated.csv`, `RQ3-cycles-validated.csv` |
| 6 | Case panel (S1, S4, R3) | `cases/` |

Avoid Venn diagrams and per-model mini-charts; the tables carry the counts.

## 11. Unresolved and blocked

Blocking: none for the three settings as described. Non-blocking: the exact grammar/contract boundary
(16/1 vs 14/3); the two-candidate pipeline difference in compile signals; missing failing inputs for
17 timeouts; 21 MBPP tasks absent from the cache; no iteration-only control; no rationale ablation
(not applicable here). Details in `rq3-unresolved-questions.md`.

## 12. Independent audit verdict

Tool metrics reproduce exactly; feedback alert metrics reproduce exactly; exact deltas differ by at
most 0.0008 from a grouping difference; revision transitions reconcile and a 150-run re-evaluation
found 0 label mismatches. One audit bootstrap was wrong and was superseded; one pipeline difference
and the subtype boundary are documented. The evidence is ready for a writing handoff with the stated
causal limits. See `validation/RQ3-independent-audit.md` and `RQ3-discrepancies.md`.

## Gates

| Gate | Status |
|---|---|
| G1 provenance | pass: file fingerprints, 20/20 detector pairing, 1,243/1,243 static coverage |
| G2 semantics | pass with documented boundary: grammar vs contract, exception vs timeout, no warning is not safety |
| G3 arithmetic | pass: transition sums, TP+FN=support, crosschecks |
| G4 inference | pass with limits: clustered intervals, no causal attribution |
| G5 qualitative | pass: 10 cases with code, tool text, oracle evidence; counterexamples included |
| G6 independence | pass: separate recomputation, discrepancy register |
| G7 writing boundary | pass: no manuscript edit, no writing agent, no new inference |
