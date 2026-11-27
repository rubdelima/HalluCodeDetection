# Introduction writing report

**Date:** 2026-11-24.
**Changed file:** `sqj/sections/00_introduction.tex`.
**Scope:** Introduction only. No other section was edited.

## Structure

Seven movements: importance of pre-execution validation; why the judgment is
difficult; one selective literature paragraph and the specific gap; objective
and the three approved RQs; design and populations; three discriminating
findings; three contribution bullets and a short roadmap.

## Numbers used

- 563 EvalPlus tasks and 6,193 generated candidates from eleven local generator
  configurations.
- 113 held-out tasks and 1,243 candidates for detector comparisons.
- Always-Correct: 900/1,243 (72.41%); 11 of 14 SLMs below; 32 of 79 Runtime
  positives named by none.
- Specialization: 575 to 971 exact; false alarms 556 to 130 of 900; missed
  failures 24 to 95 of 343.
- Feedback: 24,835 valid pairs; 1,631 corrected and 1,896 regressed; fixed
  union 0.712 to 0.722; revision +3.64 direct and +6.51 agentic, no
  iteration-only control.

## Citations

Eight keys, all present in `refs.bib`: CodeHalu and EvalPlus; CodeJudge; Jin and
Chen and Zhan et al.; Andriushchenko et al.; Hsieh et al.; Dolcetti et al.;
Chen et al. No citation was invented. The Introduction credits Dolcetti et al.
for combining assessment, static analysis, and repair and makes no priority
claim.

## Verification

```text
latexmk main.tex      exit 0, 35 pages
overfull              0
undefined refs/cites  0
ProseQA               7/100, grade A
em dash / en dash     0 / 0
\texttt               0
body words            860
total with lists      945
```

The three remaining ProseQA flags are citation-parser false positives: two
sentences carry `\citep` commands that the extractor strips, and one is the RQ2
text.

## Open issue

The abstract in `main.tex` still contains bracketed placeholders (`[number]`,
`[benchmark]`, `[RQ1 result placeholder]`, and others). It was outside the
Introduction scope and should be filled in a separate pass, using the same
validated numbers. The manuscript is also 35 pages against the approximately
15-page editorial target; the Introduction itself is within the 700-950 word
budget.
