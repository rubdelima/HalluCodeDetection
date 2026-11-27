# 24 — SQJ final compliance checklist

**Manuscript:** `sqj/main.pdf`, 18 pages including references.
**Status:** `BLOCKED_AUTHOR_METADATA` (mandatory declarations and author metadata
are not author-confirmed; the PDF is not submission-ready).

## Required corrections

| # | Requirement | Status | Location |
|---|---|---|---|
| 1 | Table 1 Runtime timeout defined as a 30-second execution-process limit | PASS | `02_methodology.tex`, Table 1 |
| 2 | Syntax described as archived composite of grammar and certain delivery/extraction failures | PASS | `02_methodology.tex` §3.2, Table 1 |
| 3 | Ambiguous pronouns replaced by detector or oracle | PASS | `02_methodology.tex` §3.3 |
| 4 | "Only change" removed; aggregated baseline vs single-response feedback distinguished | PASS | `03_experimental_setup.tex` §4.6.1 |
| 5 | Pyright runs only when compilation succeeds | PASS | `03_experimental_setup.tex` §4.6.2 |
| 6 | Internal-validity sentence on response aggregation | PASS | `08_threats_to_validity.tex` |
| 7 | Teacher roles of the three rationale models in Table 2 | PASS | `03_experimental_setup.tex`, Table 2 |
| 8 | "Different stopping rules" replaced by "different outcome definitions" | PASS | `05_results_rq2.tex`, Table 6 caption |
| 9 | Conclusion unanimity scoped to the 14 general-purpose SLMs | PASS | `09_conclusion.tex` |

## Journal compliance

| Check | Status |
|---|---|
| Springer `sn-jnl`, `pdflatex,iicol,sn-apa` | Retained |
| Two-column layout | Retained |
| Title | Retained |
| Three RQs | Retained |
| Six keywords | Retained |
| Two figures | Retained |
| Eight tables | Retained |
| Abbreviations at first use | SLM, RQ, QLoRA, LoRA, JSON defined; LLM heading removed |
| Figure captions without terminal punctuation | Both figures pass |
| Reference formatting | 37 entries, all cited and present, BibTeX resolves, no undefined citations |
| Figure sources | Both vector PDFs; editable source tree present |
| Abstract 150-250 words | 234 words |
| Abstract quantitative Results | 900/1,243; 556→130 of 900; 24→95 of 343 |
| No MBPP/249 | Absent from manuscript and threats |
| Declarations | **BLOCKED_AUTHOR_METADATA** |

The official instructions were checked against the archived
`pre_submission_exploration_v2/E-sqj-compliance.md` (retrieved from the SQJ
submission-guidelines page on 2026-11-25); a live fetch was unavailable in this
environment. No reference metadata or figure source was altered.

## Page count

- Scientific body + references: **18 pages**.
- Declarations: **not included**, so the 18-page count **excludes** mandatory
  declarations.
- Adding a declarations section is expected to require a nineteenth page or a
  further evidence-preserving cut. No font, margin, column or spacing change
  was used.

## Remaining author-dependent requirements

1. Full author list and order.
2. Department, institution, city and country for each author.
3. Corresponding author e-mail.
4. ORCID, if available.
5. Competing interests, or explicit "none".
6. Funding sources and grant numbers, or verified "not applicable".
7. Authors' contributions.
8. Data availability statement with a real access route and licence.
9. Ethics approval and consent status, or explicit "not applicable".
10. Consent for publication, or explicit "not applicable".
11. Editorial AI-use disclosure, if applicable.
12. Confirmation of the collection deadline and the `iicol` layout.

No affiliation, e-mail, funder, conflict, contribution, repository or ethics
statement was invented. The declarations input remains commented at
`main.tex:75`.

## Build

```
latexmk main.tex      exit 0, 18 pages
overfull              0
undefined refs/cites  0
underfull             84 (two-column line breaking)
```
