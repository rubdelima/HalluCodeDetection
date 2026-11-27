# 05 — LaTeX build report

## Command

```bash
cd sqj && latexmk -pdf -interaction=nonstopmode main.tex
```

**Exit:** 0.
**Class:** `sn-jnl`, options `pdflatex,iicol,sn-apa` (unchanged).
**PDF:** `sqj/main.pdf`, **18 pages**.

## Warnings and errors

| Check | Count |
|---|---:|
| LaTeX errors | 0 |
| Overfull boxes | 0 |
| Underfull boxes | 84 |
| Undefined references | 0 |
| Undefined citations | 0 |
| Missing bibliography entries | 0 |

The underfull boxes are two-column line-breaking warnings, not content
overflow. No overfull table, figure or paragraph remains.

## References and displays

- 37 bibliography entries, all cited and all present.
- Tables 1-9: taxonomy, model roster, split, training ranges, RQ1 reliability,
  RQ2 conditions, RQ2 transitions, RQ3 tools/combinations, RQ3 revision.
- Figures 1-2: RQ1 alert frontier; RQ3 feedback transitions.
- Every retained float has a `\ref`; no orphan labels.
- The archived compilation row is labeled "Archived compile vs Syntax" and
  the caption states the historical extraction.

## Visual QA

Pages inspected: 1 (title/abstract), 7 (roster and temperature), 10 (RQ1 table
and figure), 12-13 (RQ2 and RQ3 transitions), 14 (RQ3 tables and Threats),
15 (revision table and Conclusion), 18 (references). Tables fit the two-column
geometry; no text overlaps or clipped captions. Figure 1 and Figure 2 are
legible in grayscale.

## Page gate

- Baseline under the same `iicol` geometry: 18 pages.
- Final: 18 pages including references.
- Mandatory Statements and Declarations are **not** in the PDF because their
  content is author-blocked; enabling them may push the count past 18.
- No template geometry, font size, margin or citation style was changed to
  meet the page target.

## Build artifacts

The working tree contains the compiled `main.pdf` and the final `.tex`/`.bib`
sources. Build auxiliaries are transient. The final source revision is the
current `sqj/` working tree; no commit was created by this pass.
