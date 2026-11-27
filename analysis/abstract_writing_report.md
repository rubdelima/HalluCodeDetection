# Abstract and keywords writing report

**Date:** 2026-11-24.
**Changed file:** `sqj/main.tex` (abstract and keywords only).
**Guide:** `sqj/guia/17-abstract-and-keywords-writing-guide.md`.

## Final text

Structured abstract with five bold labels: Background, Objective, Methods,
Results, Conclusions. **196 words**, within the 150-250 target. No numerals,
percentages, sample sizes, citations, RQ numbers, or significance claims.
No em dash or en dash.

## Keywords

Exactly six, in the approved order:

`Small Language Models; Automated Software Testing; Code Failure Detection; Code Validation; Static Analysis; AI-Generated Code`

## Content checks

- Background: the accept/investigate/revise decision and the two error
  directions.
- Objective: reliability of detection and diagnosis, specialization, static
  feedback, and revision.
- Methods: execution-verified Python from EvalPlus; general versus specialized
  detectors; with and without diagnostics; tool-assisted revision.
- Results: RQ1 detection versus diagnosis and Runtime difficulty; RQ2 fewer
  false alarms with more missed failures; RQ3 corrected and incorrect feedback
  judgments plus revision gains with regressions.
- Conclusions: accuracy, agreement, and tool silence do not certify
  validation; detection and repair need different evidence.
- No attribution of the revision gain to static tools alone and no claim of
  deployment or repository-level generalization.

## Validation

```text
latexmk main.tex      exit 0, 35 pages
overfull              0
undefined refs/cites  0
ProseQA               8/100, grade A
em dash / en dash     0 / 0
digits                0
labels                5
keywords              6
abstract words        196
```

The single remaining ProseQA flag is the Objective sentence, which is a
research question rather than an empirical claim. The abstract deliberately
contains no numbers, as required by the guide; empirical claims are therefore
phrased as scoped associations rather than numeric results.

## Layout note

The Springer title block could not keep five separated abstract paragraphs and
the keywords on page 1. The labels are therefore bold inline within one
abstract paragraph, which the guide permits. Keywords now follow on page 1.
