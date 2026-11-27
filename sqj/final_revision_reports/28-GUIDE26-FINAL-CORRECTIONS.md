# 28 — Guide 26 final targeted corrections

**Status:** `READY_FOR_AUTHOR_SIGNOFF`.
**Final PDF:** `sqj/main.pdf`, **17 pages including declarations and references**.
**Source package:** `sqj/submission_source.zip`.
**Supplement:** `sqj/supplementary/S1-rq1-metrics-ci.csv`.

## Disputed transition count

Verified against
`analysis/supervisor_feedback_corrections/tables/rq2_transitions_both_conventions.csv`:
Weighted Macro-F1 has **51 lost binary failure alerts**, not 39. The marginal
reconciliation is 319 base detections + 10 new alerts - 51 lost = 278, matching
the frozen Weighted recall. The 39 figure is the exact-set-regression subset
that also loses an alert, not the total binary loss. Accuracy-oriented has 76
binary losses and 60 exact-set regressions that also lose an alert.

Table 6 now reports 51 in the Weighted Lost-alerts column and 76 for the
accuracy-oriented row. The note distinguishes exact-set regressions from binary
alert losses and records the 60/39 subset. The prose makes the same distinction.

## Other corrections applied

- **Table 4:** added the binary **alert recall** column from
  `rq1_metrics_ci.csv`; Table 4 retains rounded point estimates and bold maxima.
- **Supplementary S1:** packaged the full RQ1 exact-set/alert-precision
  uncertainty table and cited it in the RQ1 text.
- **Table 5:** removed the inaccurate claim that informedness intervals are in
  the table; selected paired differences remain in prose.
- **RQ1:** removed the marginal always-Correct interval from the prose; kept
  paired contrasts and self-detection intervals.
- **RQ1 invalid output:** now states that no stored individual prediction had an
  empty label set, but 18 records carried inference-error indicators and nine
  aggregates were empty; the two Runtime-only empties are aggregated predictions.
- **Aggregation:** per-label majority for RQ1/RQ2; alert presence from the
  majority set; direct binary majority is explicitly historical. RQ3 baseline
  is whole-set majority and feedback is a single response.
- **Feedback setup:** aggregated baseline vs single feedback judgment;
  retrospective single-response sensitivity, not a claim of causal isolation.
- **Formatting:** false-alarm reduction is described as concentrated in
  Functional-only rather than Syntax-only predictions; formatting influence is
  not isolated.
- **Frontier/attribution language:** replaced with observed operating points,
  robustness under single-response aggregation, and non-causal descriptions of
  unsupported diagnostics.
- **Statistical methods:** 10,000 draws for RQ1/RQ2; feedback resampling settings
  remain in the replication package. The manuscript does not report the 2,000
  feedback draws.
- **Abbreviations:** CI, TP, FP, TN, FN, LoRA defined at first use; LLM phrase
  removed.
- **Process phrasing:** removed “earlier 734”, “earlier reading”, “Phase 5”,
  “frozen artifact”, “full grid is not reproduced here”, “post-review” and
  “the manuscript does not redefine them”.
- **Author metadata/declarations:** retained from the author-confirmed set;
  no declaration was regenerated or invented.

## Validation

```
latexmk main.tex      exit 0, 17 pages
overfull              0
undefined refs/cites  0
tables / figures      8 / 2
references            36 cited / 36 entries
abstract              230 words, no CI
```

- `proseqa_tex`: 17 pages, 0 errors, 0 undefined refs, 0 overfull.
- ProseQA whole manuscript: 11/100 grade B; the remaining flags are repeated
  result phrases and necessary enumerations, not table narration.

## Remaining author-only items

1. Repository license (MIT, Apache-2.0, CC BY 4.0, other, or none yet).
2. Coauthor review and approval; no approval is asserted in the PDF.
3. DOI: not needed at submission; add after a tagged release/Zenodo archive if
   desired.
4. Confirm the author order used: Rubens, Willams, Cristiano, Verônica.
