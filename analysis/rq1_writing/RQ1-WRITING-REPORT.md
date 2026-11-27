# RQ1 WRITING REPORT

**Owner:** W07 (single integration agent for RQ1). **Date:** 2026-11-24.
**Repository:** `/home/rublima/Voxar/HalluCodeDetection`.

## 1. Files changed or created

| Path | Status | Role |
|---|---|---|
| `sqj/sections/04_results_rq1.tex` | rewritten | The only manuscript file edited. `\section{Results}` and `\subsection{RQ1: Detection Reliability}` kept verbatim; the four `\null` placeholders and the four TODO comment blocks were removed and replaced by a four-part argument. |
| `sqj/figures/rq1-consensus.pdf` | created | Figure `fig:rq1-consensus`, vector PDF, fonts embedded (`pdffonts`: DejaVu Serif, CID TrueType, subset, embedded). |
| `sqj/figures/rq1-alert-tradeoff.pdf` | created | Figure `fig:rq1-tradeoff`, vector PDF, fonts embedded. |
| `analysis/rq1_writing/plots/make_rq1_figures.py` | created | Reproducible figure and aggregation script. Rebuilds the candidate-level majority label sets from `canonical_rq1_rows.csv`, writes the derivation tables, and **aborts** if the consensus, runtime-only cut, exact-set blindness or pooled alert cells drift from the audited values. |
| `analysis/rq1_writing/plots/check_rq1_claims.py` | created | Independent recomputation of the secondary counts (no-label cells, wrong-type cells, blindness composition, task clustering, per-class medians, floor membership, per-model alert cells). |
| `analysis/rq1_writing/plots/out/rq1-consensus-k.csv` | created | k-histogram per reference class, 14 SLMs. |
| `analysis/rq1_writing/plots/out/rq1-alert-cells.csv` | created | TP/FP/FN/TN, precision, recall, FPR, alerts per 100 for the 16 conditions. |
| `analysis/rq1_writing/plots/out/rq1-runtime-only-cut.csv` | created | The 756-cell Runtime-only cut. |
| `analysis/rq1_writing/RQ1-CLAIM-EVIDENCE-LEDGER.md` | created | 23 claims with numerators, denominators, sources and case IDs. |
| `analysis/rq1_writing/RQ1_OPEN_POINTS.md` | created | Unresolved items only. |

Nothing else was edited. Methodology, Experimental Setup, RQ2, RQ3, Discussion,
Threats, Conclusion, `refs.bib` and `main.tex` are untouched, and the W01-W06
Markdown drafts and ledgers were left in place.

## 2. Structure of the section

Four thematic subsubsections, in the order required by the brief:

1. `sec:rq1-cohort`, "The cohort and the accuracy floor": cohort, unit,
   reference composition, the 72.41% trivial floor, the three SLMs above it, and
   the exact-set inversion that motivates everything else.
2. `sec:rq1-classes`, "Recognition by failure type": per-class recall, the k/14
   consensus asymmetry between Runtime and Functional, the 756-cell
   Runtime-only cut (renaming versus clearance), the Syntax caveat, and the
   timeout sensitivity.
3. `sec:rq1-fp`, "The price of alerting": pooled alert cells, the two failure
   modes merged by a pooled miss count, the precision-recall trade-off, and the
   hosted comparators.
4. `sec:rq1-blindspots`, "Shared blind spots, case evidence, and self-detection":
   exact-set blindness, four cases (C01-C04) with six-case table, the C06/C07
   counterexample, self-detection, and the bounded answer to RQ1.

No generic closing paragraph: the last paragraph opens with the answer and ends
with scope limits and the handoff to RQ2.

## 3. Visuals

| Label | Type | Roster | Content |
|---|---|---|---|
| `tab:rq1-reliability` | table | 14 SLM rows, a separated trivial-rule row, a separated 2-row hosted block | Exact-set n/1,243 (and %), macro-F1, Runtime recall n/79, Functional recall n/272, alerts, alert precision n/alerts |
| `tab:rq1-cases` | table | 14 SLMs, hosted excluded | C01, C02, C03, C04, C06, C07: task, reference label, executed behaviour, 14-SLM split |
| `fig:rq1-consensus` | figure | 14 SLMs | 100% stacked bars for Runtime (79), Functional (272), Syntax (17) split into none / some / all of 14 |
| `fig:rq1-alert-tradeoff` | figure | 14 SLM circles + 2 hosted squares | Alert recall (343 failing) against false-alarm rate (900 correct) |

Redundancy was checked: the consensus figure carries only the k-histogram, the
trade-off figure only the operating points, and per-class recall appears in the
table because the table is the roster map. No comparison is repeated in three
visuals.

Encoding: grayscale-safe throughout (dark gray / mid gray / white with hatch for
the consensus bars; filled circles versus open squares for the roster blocks).
Figures are set at `0.74\textwidth`, no titles inside the figures, 6-8 pt type,
lines at 0.4-0.9 pt.

## 4. Word count

- Running text, floats excluded, LaTeX markup stripped: **1,814 words**
  (target 1,800-2,400).
- ProseQA total including captions, table cells and headings: **2,357 words**,
  108 sentences, 35 paragraphs, mean 22.02 words per sentence, CV 0.647.

## 5. Compile status

Command: `cd sqj && latexmk main.tex`.

- Exit code 0; PDF produced: **`sqj/main.pdf`, 24 pages**.
- Overfull boxes: **0** (both tables were narrowed with `\tabcolsep` 2 pt and
  `p{}` columns until the log was clean).
- Undefined references or citations: **0**.
- `pdftotext`/`pdftoppm` inspection of pages 14-19 confirms the section, both
  tables and both figures typeset at full text width with no clipping.
- Known, pre-existing log noise, not introduced here: (a) `destination with the
  same identifier ... duplicate ignored` is emitted for all seven tables and
  both figures of the document, including Methodology and Setup tables, so it is
  a class/hyperref artifact of this `sn-jnl` setup; (b) eight biber warnings
  about `others` in APA 6th-edition style, all in `refs.bib` entries not used by
  RQ1.
- Float placement leaves whitespace at the foot of pages 14 and 16 because the
  reliability table and the consensus figure are taller than the space
  remaining on those pages, and the case table sits at the top of page 19 with
  the self-detection paragraph continuing beneath it. Pagination will change
  once RQ2/RQ3 receive body text; nothing was forced with `\newpage` or
  `\clearpage`.

## 6. Numerical anchors used in the section

| Anchor | Value | Where |
|---|---|---|
| Cohort | 113 tasks, 1,243 candidates, 3 replicas, 3,729 requests per detector | opening paragraph |
| Reference | 900 Correct (72.41%), 343 failing (27.59%); Functional 272, Runtime 79 (17 timeouts), Syntax 17; 25 Runtime plus Functional | opening paragraph |
| Floor | 900/1,243 exact (72.41%), macro-F1 0.2100, zero alerts | floor paragraph |
| Floor membership | 11 of 14 SLMs; 12 of 16 general conditions | floor paragraph |
| Above floor | 905 Gemma 4 31B, 942 GPT-OSS 20B, 991 Muse Glimmer 30B; margin 91 | floor paragraph |
| Inversion | Gemma 3 4B 410 exact with 301/343 alerts; Muse Glimmer 30B 991 with 202 | floor paragraph |
| Runtime consensus | 32/79 k=0, 47 partial, 0/79 k=14; max k=11 | movement 2, figure 1 |
| Functional consensus | 4/272 k=0, 225 partial, 43/272 k=14 | movement 2, figure 1 |
| Runtime-only cut | 147 Runtime, 435 Functional, 152 only Correct, 22 other of 756 | movement 2 |
| Pooled alert cells | TP 3,455, FP 5,031, TN 7,569, FN 1,347; precision 40.71%, recall 71.95%, FPR 39.93% | movement 3 |
| Trade-off | E4B IT 319/875 at 556/900; Muse 202/270 at 68/900; GPT-OSS 216/327 at 111/900 | movement 3, figure 2 |
| Hosted | DeepSeek 191/279, 191/343, 88/900, 948/1,243 exact; MiMo 232/428, 232/343, 196/900, 877/1,243 exact | table 1, movement 3 |
| Blindness | 56/1,243 (24/17/14/1); 4 failing cleared by all 14; 14 correct alarmed by all 14; 83 failing flagged by all 14 | movement 4 |
| Self-detection | 218/343, 161/343, 125/343; peers 68.8%; -5.19 pp (CI -9.34 to -1.07); exact -3.21 (CI -6.99 to 0.39) | movement 4 |

## 7. Case traceability

All six cases come from `analysis/rq1_evidence_investigation/cases/A07-case-registry.csv`
and keep the registry identifiers. Vote counts are candidate-level (per-label
majority of three replicas), and the last table column counts models, not
judgments.

| Case | Task | Reference | 14-SLM split | Use in the argument |
|---|---|---|---|---|
| C01 | HumanEval/112 | Syntax (grammar) | 7 Syntax, 4 Functional, 3 Correct | A deterministic compile failure that still splits the roster |
| C02 | MBPP/780 | Runtime (exception) | 9 Functional, 4 Correct, 1 no majority | Renaming: the failure is noticed, the mechanism is not |
| C03 | MBPP/427 | Functional + Runtime | 14 Correct | Unanimous clearance of a failing program |
| C04 | HumanEval/103 | Correct | 14 Functional | Unanimous false alarm on a passing program |
| C06 | MBPP/608 | Runtime (exception) | generator Correct; 8 Functional; 3 Functional + Runtime; 1 Runtime; 1 Syntax | Self-judgment failure, peer flagging |
| C07 | HumanEval/108 | Functional (mismatch) | 14 Functional, 2 adding Runtime | Counterexample to the Runtime narrative |

C05 (`HumanEval/163`, timeout) is deliberately absent from the table; the
timeout subset is handled at class level (17 of 79) with the missing failing
input stated as the reason.

## 8. Style and compliance checks

- U+2014 and U+2013: `0` occurrences in the section file.
- `\texttt`: `0` occurrences.
- Repository paths, file names, scripts and CLI flags: none in prose; the only
  path strings are in the header comment block, which is not typeset.
- `\null` placeholders and TODO comments: removed.
- No sentence opens with "Table X shows"; table and figure references are
  embedded in claims. Sentence "Figure~\ref{fig:rq1-tradeoff} shows" was
  rewritten to "none in Figure~\ref{fig:rq1-tradeoff} pairs ...".
- ProseQA `audit` on the final file: **score 0/100, grade A**, 0 of 5 result
  claims without evidence. Flags fixed during revision (all real): a
  table-pointer sentence, two topic sentences without evidence, and a rhetorical
  closing claim; the generic closing opener "Taken together, the evidence
  supports..." was deleted.

## 9. Remaining limits (scientific, not editorial)

1. Label semantics: Correct means passing stored EvalPlus tests. No claim is
   made about unobserved faults, and the section says so once, in the
   interpretation clause of the opening paragraph.
2. Pooled counts are candidate-detector judgments over 1,243 programs; the
   section states the unit before the first pooled number and never calls the
   requests independent samples.
3. Syntax is a 17-candidate class; the section refuses a grammar-diagnosis
   claim and reports the unresolved pooling with output-contract mismatches.
4. The Runtime-only cut excludes the 25 co-occurring Runtime plus Functional
   candidates; marginals and exclusive categories are never mixed in one
   sentence.
5. The 17 timeouts change the estimand (79 to 62) and are reported that way.
6. Self-detection pools 11 pairs, uses a task-clustered bootstrap and is
   explicitly not a ranking comparison.
7. Hosted comparators differ in provider, precision control and scale; they are
   reported as a separated block and never pooled with the 14 SLMs.
8. Setup-level inconsistencies that RQ1 cannot resolve are recorded in
   `RQ1_OPEN_POINTS.md` and were not edited elsewhere.
