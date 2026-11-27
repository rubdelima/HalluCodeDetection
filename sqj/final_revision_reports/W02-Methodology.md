# W02 — Methodology

**File:** `sections/02_methodology.tex`.
**Word count:** 1,012 body words (from 989; +23 for the input and statistics
clarifications).

## Changes

1. **Detector input:** "normalized candidate code" replaced by "raw stored
   candidate response"; the execution oracle now explicitly evaluates a
   candidate recovered by extraction and normalization; the text states that
   extraction improves format compatibility and does not repair program logic.
   Evidence: `A-pipeline-syntax.md` §§A.1-A.4.
2. **Revision statistics:** the exact McNemar/Holm sentence was removed and
   replaced by initial-to-final transitions with task-clustered percentile
   bootstrap intervals. Evidence: `D-statistical-evidence.md` §§D.1-D.5.
3. **Compilation wording:** "deterministic for the normalized source" became
   "deterministic for the candidate representation it receives", avoiding a
   claim that the tool always receives the current normalized candidate.

No label definition, cohort, estimate or hypothesis was changed. The
label-only caveat remains a single sentence; it is not repeated in Results.

## Self-review

- Raw versus normalized is now consistent with Threats and RQ3.
- No McNemar/Holm claim remains for the published revision cohorts.
- No new table or bullet inventory.
- No causal claim about rationales or tools.

I read the current writing skills and Guides 18/20, made only evidence-grounded
edits within my assigned file, then reread both guides and my final section to
check for renewed table narration, numerical redundancy, unsupported causality,
generic AI phrasing and excessive qualifications.
