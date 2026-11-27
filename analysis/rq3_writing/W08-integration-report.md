# W08 integration report

**Date:** 2026-11-24.
**Changed manuscript file:** `sqj/sections/06_results_rq3.tex`
**New figure:** `sqj/figures/rq3-feedback-transitions.pdf`
**Scope:** RQ3 only. RQ1, RQ2, Methodology, Experimental Setup, Discussion,
Threats, Conclusion, `main.tex` and `refs.bib` were not edited.

## Integration

The section uses the validated `final_verification` package only. It keeps the
three settings separate and applies the four movements from the guide:

- static tools and fixed combinations (Table 11);
- paired feedback (Figure 4);
- conditional evidence and five verified cases (S1, S4, S2, R1, R3);
- iterative revision and the bounded RQ3 answer (Table 12).

## Displays

| ID | Content | Source |
|---|---|---|
| `tab:rq3-tools` | candidate-level compile/Pyright; mean per-detector SLM-only, tools-only, OR, AND | `V03-tool-scopes.csv`, `V03-combination-aggregates.csv` |
| `fig:rq3-feedback` | two panels: exact-set and binary-alert transitions over 24,835 pairs | `V01-denominators.csv` |
| `tab:rq3-revision` | evaluable runs, tasks, corrections/regressions, net, 95% CI, mean cycles | `V05-revision-cohorts.csv`, `V05-transition-checks.csv` |

## Checks

```text
latexmk main.tex      exit 0, 31 pages
overfull              0
undefined refs/cites  0
ProseQA               2/100, grade A
em dash / en dash     0 / 0
\texttt               0
repository paths      0 in prose
body words            1,150
```

Only `06_results_rq3.tex` has a 2026-11-24 mtime; the other sections retain
their previous dates.

## Remaining limits

- No iteration-only control; revision gains belong to the full protocol.
- The feedback prompt bundles diagnostics with reliability instructions.
- Syntax grammar/contract split is definition-sensitive; only the parent count
  and the 15/1/1 composition are reported.
- Pyright runtime recall is exception-only; 17 timeouts have no stored input.
- 21 MBPP tasks are absent from the cached release; revision covers 542/563.
- Conditional cells pool 20 detectors over the same candidates; counts are not
  independent programs.
- The feedback figure carries a font-descriptor warning in `pdffonts` but
  renders correctly; regenerate with one font family if production requires it.
- No case table is used; the five cases are integrated in prose to keep the
  section compact.
