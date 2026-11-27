# 23 — Final build report

## Build

```bash
cd sqj && latexmk -pdf -interaction=nonstopmode main.tex
```

**Exit:** 0.
**PDF:** `sqj/main.pdf`, **18 pages** including references.
**Class:** `sn-jnl`, options `pdflatex,iicol,sn-apa`, unchanged.

## Checks

| Item | Result |
|---|---:|
| LaTeX errors | 0 |
| Overfull boxes | 0 |
| Underfull boxes | 84 (two-column line breaking) |
| Undefined references | 0 |
| Undefined citations | 0 |
| Missing bibliography entries | 0 |
| Bibliography entries | 37, all cited |
| Tables | 8 |
| Figures | 2 |
| Abstract | 234 words, 5 labels, 6 keywords, quantitative Results sentence |
| MBPP/249 in manuscript | absent |
| MiMo V2.5 / 310B in manuscript | absent |
| Hosted revision row/claims | absent |

## Layout

- Title page: title, single author, affiliation placeholder, structured
  abstract, six keywords.
- Section order: Introduction, Background and Related Work, Methodology,
  Experimental Setup, Results (RQ1-RQ3), Threats to Validity, Conclusion and
  Future Work, References.
- Tables 1-8 and Figures 1-2 are referenced; no orphan floats.
- Table 8 (revision) now has two rows: Single-agent and Dual-agent.
- Table 7 (tools) labels the compile row "Archived compile vs Syntax" and its
  caption states the historical extraction.
- Visual inspection: pages 1, 7, 10, 12-15, 18; no text overlap, clipped
  caption or unreadable table.

## Declarations and metadata

The PDF does **not** contain Statements and Declarations. `main.tex:75` keeps
the declarations input commented, and the scaffold is unfilled. Author
affiliation and corresponding e-mail remain placeholders. Adding the mandatory
declarations would require a nineteenth page or a further cut; without
author-confirmed content they cannot be added truthfully.

**Status:** `BLOCKED_AUTHOR_METADATA`.

## Page gate

The scientific body and references fit in 18 pages under the same `iicol`
geometry as the baseline. The 18-page target **including declarations** is not
met because the declarations are author-blocked. No font, margin, spacing or
column change was used to reach the page count.
