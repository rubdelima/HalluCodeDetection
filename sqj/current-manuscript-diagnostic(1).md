# HalluCodeDetection → SQJ: initial audit of the uploaded PDF

**Snapshot:** 2026-11-12. **Input:** `_JSERD_2027__Rubens.pdf`, 16 pages. **Mode:** PDF-only + human review of the supplied content, *without* the LaTeX tree or raw experimental CSVs. A journal-compliance certification or publication guarantee is impossible from this file alone.

## Confirmed content/form issues

1. **Abstract too long (machine preflight FAIL).** The first-page abstract was extracted at **approximately 346 words**, exceeding the SQJ 150–250 requirement. Recount from final Springer LaTeX after revision. The abstract is also led by generic local-deployment motivations instead of failure-detection reliability.
2. **Current layout is JSERD, not the Springer template.** The PDF header explicitly names the Journal of Software Engineering Research and Development (page 1). Whether an accompanying `sn-jnl` source exists is **not verifiable**; a source build will be needed.
3. **Seven RQs instead of target four (project issue, not official SQJ rule).** The method section enumerates RQ1–RQ7 (page 3). Move code generation and big-model comparison to supporting analyses, prioritizing detection/precision/false positives, ablation, tool complementarity and iteration-only control.
4. **No readily identifiable Data Availability and Competing Interests declarations in extracted PDF** (manual/structural warning). These require explicit journal declarations; absence is not proof that the authors lack a statement in another file.
5. **Keywords count satisfies the formal numeric range (PASS).** Four terms on page 1. Their relevance to the new emphasis on automated validation should be reviewed.

## Scientific gap checklist from the current Results

- **Runtime reliability:** compare not only Pyright 7/79 runtime cases (Table 9) and best no-tool Runtime Recall 32.9% (Table 6), but also precision, true/false positives, and joint rules. Do not claim overall dominance over static analysis from recall alone.
- **Specialization:** original fine-tuning result +32.0 percentage points Accuracy against base (Table 8) is not an ablation of rationale supervision. Add matched label-only training, majority-class baseline, task-grouped inference/uncertainty, especially Runtime/Functional and Correct bias.
- **Feedback as evidence:** Table 10 indicates many Syntax recall gains and frequent Runtime regressions. Distinguish the observed prediction changes from unproven psychological explanations ("trust" in Pyright).
- **Iterative correction:** RQ6 compares initial one-shot and multi-step tool-assisted iterations, so effect of iteration alone is uncontrolled. Add matched no-tools iteration with same initial candidates/budget.
- **Construct validity:** page 8 explains many Syntax failures are response-format deviations rather than Python grammar errors. Report separate subgroup and implications for detection claims.
- **External validity:** function-level Python EvalPlus outcomes are not a formal guarantee of correctness and do not directly imply defect-detection performance on real repositories (Threats section pages 14–15).

## Immediate order of work after 20 November

1. Obtain TeX project and raw record-level predictions; run structural and evidence checkers; freeze schemas/splits.
2. Rewrite abstract, contribution/RQ map, and section hierarchy.
3. Compute FP/precision and tool combinations; add label-only fine-tuning control.
4. Run iteration-only comparison and inspect regressions; isolate contributions.
5. Build figure/table reproducibility package; perform author-led, evidence-anchored Discussion and Conclusion.
6. Compile Springer `sn-jnl` source; insert verified declarations and run all semantic gates with author confirmation before internal delivery on 20 December.

## Status

**NOT READY for SQJ submission** based on the current PDF. This is expected for a pre-adaptation draft. The issues are actionable; their resolution must be verified against the final manuscript, sources, data and journal portal.
