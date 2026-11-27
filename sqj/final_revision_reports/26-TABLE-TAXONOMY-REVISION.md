# 26 — Table and taxonomy revision (final layout)

**Guide:** `sqj/guia/24-decisoes-tabelas-e-taxonomia.md`.
**Final PDF:** `sqj/main.pdf`, **16 pages**.
**Source package:** `sqj/submission_source.zip`.
**Status:** `BLOCKED_AUTHOR_METADATA` for declarations only.

## Table decisions

| Table | Decision |
|---|---|
| Operational-label table | Removed. The four labels, composite Syntax, per-process timeout, multilabel rule, finite-test scope and hallucination distinction now appear as continuous prose. |
| Table 1 | Model roster is **one column**. A compact **Source** column is back, using the real author-year citations; the table remains one column and the full source entries are cited in place. |
| Table 2 | Task-level split kept unchanged. |
| Table 3 | Training **search space only**, one column: rank/alpha, dropout, learning rate, bias, epochs. Class balance and Syntax exclusion are in the prose. |
| Table 4 | Trial-records table **removed** as requested. The states (54 trials, 41 complete, 9 pruned, 1 failed, 3 running) are one sentence in the text. |
| Table 4 (new) | General-model reliability: percentages, Macro-F1 two decimals, no per-cell counts/intervals, bold maxima. |
| Table 5 | Specialized performance: percentages, false alarms, missed failures, J; bold best observed values. |
| Table 6 | Paired transitions; bold best values by direction. |
| Table 7 | Static tools; bold only in Panel B. |
| Table 8 | Revision outcomes, unchanged. |

Final order: 1 models, 2 split, 3 training search, 4 general reliability,
5 specialized performance, 6 transitions, 7 static tools, 8 revision.

## Consistency fixes

- All eight tables now use **\footnotesize**, including Tables 4-6, so no table
  is visibly larger than another.
- Notes were shortened to one or two lines; no table carries a long explanatory
  footnote.
- Tables 1-3 are single-column. Tables 4-8 are full-width because of their
  column count; their font size matches the single-column tables.
- The removed trial table no longer leaves an orphan reference; the training
  text carries the states.
- Automatic table numbering is used everywhere; no hardcoded table number
  remains.

## Validation

```
latexmk main.tex      exit 0, 16 pages
overfull              0
undefined refs/cites  0
tables / figures      8 / 2
abstract              235 words
```

- `proseqa_tex`: 16 pages, 0 errors, 0 undefined refs, 0 overfull.
- ProseQA whole manuscript: 11/100 grade B.
- Experimental Setup: 4/100 grade A.
- Methodology: 30/100 grade C; flagged items are the required split, metric and
  stage enumerations, not table narration.
- No `MBPP/249`, no broken float, no `tab:outcomes`, no trial-table label.

## Author metadata

Declarations remain outside the PDF; `main.tex:75` keeps the input commented.
With a compact declaration block the document should reach 17-18 pages, inside
the 18-page target. Required: author list/order, affiliations, e-mail, ORCID if
available, competing interests, funding, contributions, data availability with
a real route/licence, ethics/consent, publication consent, editorial AI-use
disclosure, and confirmation of the deadline/layout.
