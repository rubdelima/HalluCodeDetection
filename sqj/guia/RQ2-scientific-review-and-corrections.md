# RQ2 Scientific Review and Targeted Revision Instructions

**Scope:** Review of `rq2_evidence_investigation.zip` and `rq2_writing.zip` as delivered on 24 November 2026. This review does not revise the source evidence, rerun models, or request new training. It independently inspects the RQ2 dossier, case packets and draft; it also directly reaggregates the raw RQ1 canonical CSV supplied with the earlier evidence archive to cross-check a small number of important statements.

**Overall decision: revise before integration.** The core trade-off between false alarms and missed failures is supported and scientifically interesting. Several explanations and numeric statements need qualification or correction. Do not treat this memo as an instruction to discard the results.

## A. Core verified argument

On the same 1,243 held-out code candidates (900 oracle-correct, 343 oracle-failing), the base Gemma 4 E4B obtains 575/1,243 exact matches, and the highest-accuracy fine-tune obtains 971/1,243. The latter reduces oracle-correct candidates incorrectly flagged from 556/900 to 130/900, but increases failing candidates receiving no failure alert from 24/343 to 95/343. The best Macro-F1 belongs to the weighted-Macro-F1 variant (0.5466 rather than the accuracy-optimized variant's 0.5255). This is a change in the balance between types of error, not an across-the-board improvement in failure-detection sensitivity.

**Important comparator:** an always-`{correct}` detector achieves 900/1,243 = 72.405% exact-set accuracy and **0.209986 (about 0.2100) Macro-F1** under the four-label definition. The best fine-tune improves on this trivial reference by **71/1,243 = 5.712 percentage points** in exact accuracy; the weighted variant improves by **15/1,243 = 1.207 percentage points**. The two balanced variants are below the trivial reference on exact accuracy. The base-to-fine-tune gain of 31.86 points is real, but should not be confused with improvement over the trivial benchmark. The RQ2 independent audit currently claims Macro-F1 **0.25** for the trivial detector, which is incorrect because the Correct class itself has F1 = 1,800 / (1,800 + 343) = 0.839944, not 1. Corrected four-label Macro-F1 is 0.839944 / 4 = 0.209986. The same mistake was already caught in the earlier RQ1 audit.

## B. Critical corrections

### B1. Differentiate exact-set correction from newly detected failure

The 469 corrected decisions of `ft-best` are **exact-set corrections**. Among those 469, 433 remove a false alarm on an oracle-correct candidate, 33 repair the type of a failure already flagged, and **3** correct an initially missed failure to the exact reference set. That does NOT mean that only three previously silent failing candidates receive *any* new alert. I reaggregated `canonical_rq1_rows.csv` at candidate level and found the following binary alert changes on reference-failing candidates:

| Variant | Newly signalled failures (base silent, variant alerts) | Previously signalled failures now cleared (base alerts, variant silent) | Net change in alerted failing candidates |
|---|---:|---:|---:|
| Best Accuracy | 5 | 76 | -71 |
| Weighted Macro-F1 | 10 | 51 | -41 |
| Balanced Macro-F1 | 6 | 86 | -80 |
| Balanced Accuracy | 11 | 93 | -82 |

The lower figures in `RQ2-transitions.json` (for instance, 3 newly detected and 60 lost detections for `ft-best`) are **subsets of exact-set corrections/regressions**, not complete binary alert transitions. The distinction should be made explicit in both the ledger and the manuscript. The main claim that alert sensitivity falls is unchanged.

### B2. Correct the trivial-baseline macro-F1

Change the statement in `validation/RQ2-independent-audit.md` that says an always-correct detector obtains Macro-F1 = 0.25. The correct value is about 0.2100. Cross-check the remaining audit's claims of independence and 106 reproduced checks; the presence of one arithmetic error does not invalidate all checks but qualifies claims of error-free validation.

### B3. Clustered statistical uncertainty is primary

Exact McNemar p-values treat the 1,243 paired candidate observations as if they were independent. Eleven candidates share each of the 113 programming tasks, so this assumption is not met. Keep task-clustered paired bootstrap confidence intervals as the primary inferential evidence; characterize the raw McNemar tests as descriptive/exploratory sensitivity tests and avoid presenting the tiny p-values as decisive cluster-valid inference. All four candidate-level directions are also supported by the reported cluster bootstrap intervals. Document that the 2,000-draw analyses are exploratory and unadjusted for multiple comparisons.

### B4. Do not infer an internal mechanism from prediction rates

Phrases such as "not changing the detector's evidence use so much as its propensity to accuse", "precision is a consequence of predicting runtime far less often, not of better runtime evidence", and "the gain reflects a shift toward approval rather than improved reasoning" can overstate what output labels demonstrate. Data establish a **change in diagnostic behavior and alert frequency**, not whether representations, reasoning, discriminative quality or the internal operating threshold changed. Use conditional interpretation, e.g. "The precision gain occurs alongside substantially fewer runtime predictions and lower runtime recall; these observations cannot establish an improvement in underlying failure recognition."

### B5. Resolve the response-contract versus normalization question

Case C01 is a fenced code response that the oracle strips before Python execution, then labels `{correct}`. Case C02 and other cases are also fenced. The study separately defines a contract-mismatch subtype under Syntax even when recoverable. Before calling C01 a clean false syntax alarm, verify the **actual generation prompt and label rule**: is a Python Markdown fence allowed, or is it a contract violation by definition? A fenced *valid* code block is not necessarily a Syntax Error, but if the explicit task contract prohibits it and labels it Syntax, `{correct}` is inconsistent with that rule. Do not silently reinterpret the ground truth. If there is a mismatch, either document the operational distinction or select a non-fenced example; do not relabel the corpus without authorization.

### B6. Handle the verified harness artifact honestly

Case C03 has genuine base-stage counterexamples to the generated `a.*b` regular expression, supporting Functional Error. But the recorded plus-stage evidence for empty input is a harness artifact caused by `out is not None`. Do not quote that artifact as if it were a reproduced behavioral failure. Only use the genuinely reproduced base inputs and note any material limitation in the case packet. If the affected wrapper applies to additional examples, run an inexpensive sensitivity analysis using existing artifacts before making a broad oracle-fidelity claim.

### B7. Distinguish syntactically valid but off-vocabulary outputs

`invalid_output=False` for all 18,645 stored RQ2 rows is not equivalent to every prediction being semantically valid. Three rows of the Balanced Accuracy model contain the out-of-vocabulary label `range` (one candidate, all three replicas); vocabulary filtering produces an empty label set. Say "zero parser-invalid or missing responses; one candidate with an out-of-vocabulary prediction", rather than "all responses valid". Keep the case and denominator; show the one-case sensitivity if needed.

### B8. Training provenance remains incomplete

The RQ2 ZIP identifies the five models and describes weighting/balancing objectives but contains no actual training configurations, Optuna logs, retained checkpoint paths, optimizer/loss settings, or selection traces. These may be in the repository rather than the ZIP. Verify against source scripts/configs before claiming particular design choices were implemented as stated. If they are unrecoverable, clearly distinguish documented manuscript settings from directly verified artifacts. This does not invalidate evaluation of the retained detector predictions, but limits training reproducibility and causal attribution.

## C. Targeted manuscript fixes

1. **Opening paragraph:** Do not give away almost every result before the evidence. Start with a focused claim and one distinctive contrast. Use the table to support the next paragraph; reserve the rest for the mechanisms and cases.
2. **Trivial comparator:** Add one sentence comparing best and weighted exact-set accuracy with the always-correct rate of 72.41%. Explain why Macro-F1 and alert sensitivity are necessary checks against that favorable prevalence.
3. **Section 2:** Distinguish `3 newly exact-correct failure classifications` from `5 newly alerted failures` for Best Accuracy, and `60 regressions involving a lost alert` from `76 total lost alerts` among failing candidates.
4. **Section 3:** Fix the invalid denominator in "On the 900 correct candidates the best variant removes 426 false alarms but adds 71 missed failures". These are changes on different strata: 426 fewer false alarms among 900 oracle-correct, and 71 additional missed failures among 343 oracle-failing.
5. **Section 3, C06:** The current sentence suggesting that missing Runtime in C06 contributes to an **improvement in exact agreement** is misleading. All five conditions are wrong in that case. Say that all miss the specific Runtime diagnosis; the fine-tunes additionally suppress the base's incorrect Functional alert.
6. **Case C04:** An empty list would indeed make `max([])` fail, but the stored suite does not test that input. Treat the Runtime accusation as a false alarm **relative to the specified oracle**, not proof the detector hallucinated a failure on all possible valid inputs. Check whether empty lists are allowed by the task specification.
7. **Case presentation:** Keep 2 to 3 particularly explanatory code snippets in the main results and move detailed case packets to supplement. C03 (new recognition of regex defect), C05 (lost `IndexError` diagnosis), and C06 (shared `math.min` mistake) make a strong argument; use C01 only after resolving contract semantics. A compact case table is useful but cannot replace analysis of why each piece of code fails.
8. **Section 4:** Do not say variant design *caused* the observed magnitude because training runs were not replicated. Report only observed differences among retained checkpoints and state inability to isolate ingredients of training.
9. **Concision:** Remove redundant re-reporting of values already shown in Table 1. Keep the narrative focused on evidence and consequences for the RQ, not a tour of columns.
10. **Scope:** Preserve RQ1 and RQ3 separation. Do not describe new experiments, previous versions, repaired data or historical decisions in the article. Those belong in internal provenance only.

## D. Suggested figures and tables

- **Main table, essential:** five conditions with Exact, Macro-F1, failure-alert Precision/Recall, false alarms among correct, missed failures among failing; indicate `n=1,243`, `900` correct, `343` failing. Consider adding the trivial always-correct benchmark as a reference row, with explicitly undefined alert precision (no alerts) and zero alert recall.
- **Figure, high value:** paired candidate-level transition diagram or stacked bars: corrected false alarm, newly correct diagnostic type, newly detected failure, lost detection, newly introduced false alarm. Use disjoint well-defined groups. The exact-set transitions and binary-alert transitions are different analyses and must not be mixed in one stacked total.
- **Figure, complementary:** Precision versus Recall for each retained checkpoint, annotated with which objective retained the checkpoint, with denominators indicated in caption.
- **Case panel, high value:** actual code excerpt plus base and fine-tuned predictions and one verified failing input. Show at least one correction, one newly missed failure, and a persistent error.

## E. Integration gate

Do not integrate into LaTeX until the trivial baseline arithmetic, alert-transition counts, case C01 contract question, and wording of cluster-aware inference are corrected. The key trade-off is already well supported and no additional model inference or fine-tuning is needed. If provenance metadata are unrecoverable, document the limitation and continue with the valid comparison of stored predictions.
