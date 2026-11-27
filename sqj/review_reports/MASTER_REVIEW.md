# MASTER REVIEW: parallel concision revision

**Date:** 2026-11-24.
**Guide:** `sqj/guia/18-parallel-manuscript-concision-review-guide.md`.
**Final source:** `sqj/main.tex` plus `sqj/sections/`.
**Final PDF:** `sqj/main.pdf`, **18 pages including references**.
**Compilation:** `latexmk main.tex`, exit 0; 0 overfull, 85 underfull, 0 undefined references or citations.

## Ownership map

| Source | Editor | Report |
|---|---|---|
| `main.tex` abstract/keywords | lead | `analysis/abstract_writing_report.md` |
| `sections/00_introduction.tex` | conc-intro | `review_reports/00_introduction.md` |
| `sections/01_background_related_work.tex` | conc-related | `review_reports/01_background_related_work.md` |
| `sections/02_methodology.tex`, `03_experimental_setup.tex` | conc-methods | `review_reports/02_03_methods_setup.md` |
| `sections/04_results_rq1.tex` | conc-rq1 | `review_reports/04_results_rq1.md` |
| `sections/05_results_rq2.tex` | conc-rq2 | `review_reports/05_results_rq2.md` |
| `sections/06_results_rq3.tex` | conc-rq3 | `review_reports/06_results_rq3.md` |
| `sections/08_threats_to_validity.tex`, `09_conclusion.tex` | conc-concl | `review_reports/08_09_threats_conclusion.md` |

Each editor had exclusive write access to its file(s); the lead owned `main.tex`, displays, the final build and the whole-paper audit. `07_discussion.tex` remains unused; there is no separate Discussion section.

## Skills actually applied

- `scientific-argumentative-writing`: claim-first paragraphs, evidence before interpretation, no table narration.
- `latex-anti-slop`: evidence contract, lexical blacklist, no generic benefit stacking.
- `argumentative-results-writing`: finding, warrant, qualification, bounded answer.
- Project guides 03, 06, 14, 15, 16, 17 and 18; the guide was reread before integration and before the final audit.
- ProseQA was used as a diagnostic, not as an authority over numbers or the approved abstract.

## Word counts

Measured on body prose with floats and LaTeX commands removed.

| Section | Baseline | Revised | Change |
|---|---:|---:|---:|
| Introduction | 857 | 636 | -26% |
| Related Work | 1,376 | 1,039 | -24% |
| Methodology | 1,360 | 989 | -27% |
| Experimental Setup | 1,319 | 703 | -47% |
| RQ1 | 1,539 | 964 | -37% |
| RQ2 | 1,118 | 656 | -41% |
| RQ3 | 1,214 | 786 | -35% |
| Threats | 301 | 255 | -15% |
| Conclusion + Future Work | 986 | 672 | -32% |
| **Total** | **10,070** | **6,700** | **-33.5%** |

## Page count and layout caveat

The baseline PDF was 25 pages. The final PDF is 18 pages, at the upper end of the 15-18 target.

**Caveat:** `main.tex` already carried the `iicol` two-column class option when this task began (source mtime 22:21, before the task). The 25-page baseline PDF was single-column. The 25 to 18 comparison is therefore not like-for-like: part of the page reduction comes from the two-column layout already chosen by the author, not from prose cuts alone. The template geometry was not changed during this revision. If the submission requires a single-column review layout, the page count will be higher and the remaining cuts in `FINAL_REDUNDANCY_AUDIT.md` would be needed.

## Display decisions

| Display | Decision | Reason and surviving evidence |
|---|---|---|
| RQ1 consensus figure | REMOVE | Consensus counts remain in RQ1 §5.1.2 and §5.1.4: 32/79 Runtime named by none, 4/14 failing approved, 14/14 correct rejected, 43/272 Functional named by all. |
| RQ2 precision-recall figure | REMOVE | Table 6 carries exact, precision, recall, false alarms and missed failures for all five conditions; §5.2.1 keeps the operating-point contrast. |
| Pyright diagnostic-groups table | REMOVE | The five groups are inlined once in Methodology and referred to in Setup. |
| RQ1 case table | REMOVE | Prose keeps the three cases used in the argument: MBPP/780, MBPP/427, HumanEval/103. |
| RQ2 case table | REMOVE | Prose keeps Mbpp/238, Mbpp/391 and Mbpp/794, with the reference and transition. |
| Tables 1-4 | KEEP | Taxonomy, model roster, split and training ranges remain the reproducibility record. |
| RQ1 reliability table | KEEP | Principal RQ1 matrix; now Table 5. |
| RQ2 conditions and transitions | KEEP | Principal RQ2 matrix and transition ledger; now Tables 6 and 7. |
| RQ3 tools and revision | KEEP | Only sources for candidate-level tools/combinations and revision intervals; now Tables 8 and 9. |
| RQ1 alert-trade-off figure | KEEP | The only visual for the recall/false-alarm frontier; now Figure 1. |
| RQ3 feedback-transitions figure | KEEP | The only display of the reference-state alert split and both-right/both-wrong bars; now Figure 2. |

No supplement exists, so removed displays were not described as moved. Every removed display's decisive content survives in prose or in a retained table, as recorded in `EVIDENCE_PRESERVATION.md`.

## Scientific coverage verdict

- **RQ1:** preserved. Always-Correct floor, 11/14 below it, Runtime weakness (26/79, 32/79 unnamed, 0/14 unanimous), alert precision/recall trade, 4/14 and 14/14 wrong unanimity, self-detection -5.19 pp, and the bounded answer remain. Table 5 and Figure 1 carry the matrix and frontier.
- **RQ2:** preserved. The 575 to 971 exact gain, 556 to 130 false alarms, 24 to 95 missed failures, 93.0 to 72.3 recall, 469/73 and 433/33/3 transitions, 5/76 binary distinction, 95 versus 65 missed failures, Runtime 22/79, and the four non-replicated runs remain. Tables 6 and 7 carry the matrix and ledger.
- **RQ3:** preserved. Compile 17/17 composite Syntax with the 15/1/1 caveat, Pyright 7/79 and 20/1,164, union +1.0 recall at +6.3 false alerts, 24,835 valid pairs, 1,631/1,896, 1,639/831 false alarms, conditional 170/1 and 1/136 plus 9/83, revision 472/255 and 533/145 and 67/4 over 542 tasks, and the static-clean functional failure case remain. Tables 8 and 9 and Figure 2 carry the evidence.
- **Threats and Conclusion:** the three validity paragraphs and the six-paragraph Conclusion plus three Future Work paragraphs remain, with almost all numeric recaps removed.

## Unresolved

The factual blockers are listed in `FACT_CHECK_BLOCKERS.md`. They are not resolved by guessing: raw versus normalized detector input, temperature 0.0 versus generation 1.0, MiMo V2.5 versus V2.6, author metadata placeholders, and the absent Statements and Declarations. The 18-page count excludes the declarations, so adding them may require one more page or a further cut.
