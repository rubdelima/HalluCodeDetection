# Section Revision Report

**Owner:** `conc-rq2` (sole editor)
**Owned source file:** `sqj/sections/05_results_rq2.tex`
**Revision type:** concision, no new experiments, no display edits
**Date:** 2026-11-24

## Skills and guides actually read

- `sqj/guia/18-parallel-manuscript-concision-review-guide.md`, sections 0-2,
  4, directive F, section 5, and section 8 templates.
- `sqj/guia/06-results-argumentation-guide.md`, sections 1-7.
- `sqj/guia/03-writing-contract.md`: evidence contract (2.1-2.4), no em dash
  (1.2), no `\texttt` (1.4), no repository paths (1.3), punctuation and
  paragraph rules (4.1-4.3), lexicon (5.1-5.3).
- Installed skill `scientific-argumentative-writing`
  (`/home/rublima/.agents/skills/scientific-argumentative-writing/SKILL.md`):
  Results as analysis rather than numerical transcription; lead with the
  informative contrast; state essential numbers once; keep negative/mixed
  results; the prose/tables dual test.
- Installed skill `latex-anti-slop`
  (`/home/rublima/.agents/skills/latex-anti-slop/SKILL.md`): evidence contract,
  lexical blacklist, scoped hedging, paragraph thesis + evidence + implication,
  ProseQA gate.
- Evidence: `sqj/review_reports/EVIDENCE_REGISTRY.md` (RQ2 block, units,
  editing rules) and `analysis/rq2_writing/RQ2-CLAIM-EVIDENCE-LEDGER.md`
  (L1-L18).
- Read-only cross-checks: Introduction RQ2 item (`00_introduction.tex`),
  Conclusion RQ2 paragraphs (`09_conclusion.tex`), Table 8/9/10 captions and
  Figure 3 caption.

## Before/after word counts

**Method:** comments removed; `table*`, `figure`, and `tabular` environments
removed; heading commands removed; text passed through `detex`; alphabetic
tokens counted. This is the prose-only count, not the whole extracted text.

| Measure | Before | After | Change |
|---|---|---|---|
| Prose words (method above) | 1,147 | 632 | -515 (-44.9%) |
| Target band 620-720 | outside | inside | - |
| ProseQA extracted words (includes floats) | not archived | 911 | - |
| ProseQA sentences / paragraphs | - | 70 / 25 | - |

The brief estimated the body at ~1,118 words; the same method gives 1,147 for
the pre-edit file, so the reported reduction is computed against the measured
baseline.

**ProseQA audit (EN, tex):** score 0/100, grade A, 0 of 2 result claims without
number/statistic/citation, number density 82, sentence-length CV 0.605.
**chktex:** six warnings, all inside floats (trailing space after four
`\label`s; `Qwen 2.5 Coder 32B` intersentence spacing). No warning in edited
prose; floats were not touched.

## Claim and evidence preservation

Each RQ2 claim retained in prose and its surviving source:

| Claim | Surviving evidence |
|---|---|
| Specialization changes the error profile rather than raising detection uniformly | Opening; Table 8 |
| Exact agreement rises from 575/1,243 to 971/1,243 | §5.2.1 and Table 8 |
| Best is only 5.71 points above the always-correct rule; two checkpoints remain below it | §5.2.1 and Table 8 |
| False alarms fall 556 to 130 while missed failures rise 24 to 95 | §5.2.1 and Table 8 |
| Alert recall falls 93.0% to 72.3% | §5.2.1 and Table 8 |
| Macro-F1 does not follow exact agreement (0.5466 vs 0.5255) | §5.2.1 and Table 8 |
| Clustered exact change +31.9 [24.9, 39.1]; recall change -20.7 [-29.8, -12.5]; all four lose 12.0 to 23.9 points | §5.2.1; bootstrap ledger L7, L11 |
| Task clustering: eleven candidates per task, ICC 0.3995, design effect 4.995, 16 exploratory contrasts | §5.2.1; L8 |
| Corrections are mostly withdrawn alarms: 469 corrected / 73 regressed; 433 clear an alarm, 33 retype, 3 newly exact | §5.2.2 and Table 9 |
| Binary view differs: 5 gain / 76 lose an alert, 60 of 76 were exact, 16 mislabelled; 5/76 is not 3/60 | §5.2.2 and Table 9 |
| The change is broad: 93 of 113 tasks, all 11 generators | §5.2.2; L12 |
| Highest exact agreement does not preserve the most failing candidates (Weighted loses 39, Best 60) | §5.2.2 and Table 9; §5.2.4 |
| Runtime is not recovered; no checkpoint exceeds base 26/79 | §5.2.3; L13 |
| Functional recall falls, Correct recall rises | §5.2.3; L15 |
| Syntax is design-dependent (12/17 with 50 false positives; balanced variants emit none) | §5.2.3; L14 |
| Case C01R: recovered false alarm (105/105 tests, base Syntax, all Correct, unfenced response) | §5.2.3 and Table 10 |
| Case C05: lost Runtime detection (IndexError, base Runtime, all Correct) | §5.2.3 and Table 10 |
| Case C03: newly found failure (50 failing inputs, base Correct, Best/Weighted Functional) | §5.2.3 and Table 10 |
| Measurement stability: 6,215 unanimous cells; one out-of-vocabulary prediction changes nothing | Opening; L17 |
| Bounded answer: exact agreement and failure coverage rank checkpoints differently; selection consequence | §5.2.4 |
| Limits: four non-replicated runs, one model family, 113 tasks, EvalPlus oracle, no label-only/rationale-only ablation | §5.2.4; L18 |

No number, denominator, unit, model name, label definition, or citation was
changed. No claim was strengthened.

## Redundancy removed

| Original location | Problem | Action | Surviving location |
|---|---|---|---|
| §5.2.1 | Per-checkpoint exact range (797-915), base/ Best precision counts (319/875, 248/378), balanced MF1 0.3580 | Removed | Table 8 |
| §5.2.1 | Effective sample 248.8; repeated "exploratory/unadjusted" caveat | Compressed to one clustering sentence | §5.2.1; §5.2.4 scope |
| §5.2.2 | Other checkpoints' ledger rows (407/67, 321/99, 373/102; lost 70/74) | Removed | Table 9 |
| §5.2.2 | Generator concentration 10.87% and top-five tasks 11.3% | Removed | Analysis ledger L12; breadth kept as 93/113 and 11 generators |
| §5.2.2 | Separate "denominators" paragraph restating 556/900 and 24/343 | Removed | §5.2.1 counts |
| §5.2.3 | Per-checkpoint Runtime recalls (32.91, 27.85, 13.92, 15.19) and Functional/Correct raw counts | Compressed to direction plus two anchors | §5.2.3 |
| §5.2.3 | Case C06 (second lost-Runtime case) | Removed from prose | Table 10 row (see display recommendation) |
| §5.2.3 | C03 input strings and empty-input harness-artifact note | Removed | Case table and case ledger |
| §5.2.3 | Standalone "operating points" paragraph (Weighted MF1, balanced recall loss, Best misses) | Merged into §5.2.1 CI/MF1 clauses and §5.2.4 | §5.2.1, §5.2.4 |
| §5.2.3 | Standalone "measurement stability" paragraph | Merged into opening | Opening |
| §5.2.3 | Standalone Figure 3 recital sentence | Merged into the recall sentence as a parenthetical pointer | §5.2.1 |
| §5.2.4 | Closing summary re-listing 575→797-971, 556→130-279, 319→237-278, 24→65-106, Runtime/Syntax profile | Removed | Table 8 and §5.2.1-§5.2.3 |
| §5.2.3 | "The cases illustrate mechanisms, not prevalence" duplicated the Table 10 caption verbatim | Removed | Table 10 caption |

## Numbers retained in prose, with reason

| Number | Why it survives |
|---|---|
| 1,243 candidates, 113 tasks, 900 correct / 343 failing | Unit and denominators; every proportion depends on them |
| 6,215 cells | Makes the unanimity claim inspectable (5 conditions x 1,243) |
| 575/1,243 (46.3%) and 971/1,243 (78.1%) | The exact-agreement gain, the section's first decisive contrast |
| 5.71 points; 900/1,243 rule; two below | Prevents reading the gain as informative over a no-failure rule |
| 556 to 130 false alarms; 24 to 95 missed | The trade the RQ turns on; denominators in the same clause |
| 93.0% to 72.3% recall | The alert-sensitivity loss, stated once |
| 0.5466 vs 0.5255 Macro-F1 | Shows metric disagreement; a balanced variant descends further in Table 8 |
| +31.9 [24.9, 39.1]; -20.7 [-29.8, -12.5] | Primary clustered uncertainty for the two main effects |
| 12.0 to 23.9 points | Shared direction of the recall loss across four checkpoints |
| ICC 0.3995; design effect 4.995; 16 contrasts | Keeps the clustering and multiplicity auditability without a methods essay |
| 469 / 73; 433 / 33 / 3 | The correction ledger's mechanism; 433 is the withdrawn-alarm core |
| 5 / 76; 60 exact / 16 mislabelled; 3/60 | Separates binary alert change from exact-set change; prevents conflation |
| 93/113 tasks; 11 generators | Breadth of the correction, guards against an idiosyncratic reading |
| 39 vs 60 detections lost | The selection consequence: best exact is not best failure-preserving |
| 26/79 and 22/79 (27.9%); 22/31 | Runtime blind spot and the precision/recall confound |
| 87.1% to 66.5-77.9%; 38.2% to 69.0-85.6% | Direction of Functional and Correct recall shifts |
| 12/17; 50 false positives; no Syntax | Design dependence of Syntax, not a uniform gain |
| 105/105; 50 failing inputs | Case fidelity anchors for C01R and C03 |
| 95/343 vs 65/343 | The single selection contrast in the bounded answer |

## Displays: proposals (main agent decides; no float edited)

| Display | Proposal | Rationale | Surviving source / impact |
|---|---|---|---|
| Table 8 (performance) | **KEEP** | Authoritative matrix; prose keeps one contrast (Best vs base, plus rule floor) | No change |
| Table 9 (transitions) | **KEEP** | Authoritative ledger; prose keeps only mechanism values 469/73/433/33/3 and 5/76/60/16, plus 39/60 | No change |
| Table 10 (cases) | **COMPACT 4 to 3 rows** (C01R, C03, C05; drop C06) | C06 repeats the lost-Runtime mechanism of C05 and adds an all-wrong variant that prose no longer needs; keeping four rows invites a second lost-detection narrative | Prose names exactly C01R, C03, C05, so a 3-row table matches the text; no label or ref changes |
| Figure 3 (precision-recall) | **REMOVE** | Table 8 already reports exact, precision, recall, false alarms, and missed failures for every condition; the plot adds no estimand, uncertainty, or denominator, and the prose now uses it only as a parenthetical pointer | If removed, delete the parenthetical `(Figure~\ref{fig:rq2-precision-recall})` at the end of the recall sentence in §5.2.1; no other section references the label. If the layout argues for keeping it, the current one-clause reference is sufficient and no text change is needed |

Only Figure 3's caption still says the always-correct rule is omitted; that is
accurate and untouched. No display was deleted or edited by this agent.

## References, labels, and LaTeX integrity

- Labels defined: `sec:rq2`, `sec:rq2-matched`, `tab:rq2-conditions`,
  `sec:rq2-transitions`, `tab:rq2-transitions`, `sec:rq2-classes`,
  `tab:rq2-cases`, `fig:rq2-precision-recall`, `sec:rq2-answer`.
- Labels referenced: all four display labels plus no subsection labels; every
  `\ref` resolves to a defined label.
- No citation commands were present or added; this section carries no
  bibliography dependency.
- Seven `\begin` and seven `\end` environments; braces balanced (79/79).
- No em dash, en dash as punctuation, `\texttt`, or repository path in prose.
  Repository paths survive only in the pre-existing non-rendered header
  comment.
- The three tables and the figure were not edited; the prose rewrap
  skipped float environments, and their rows, captions, and labels are
  unchanged.

## Second-pass self-critique after rereading guide and skills

1. **Over-cut and lost two load-bearing generalizations.** The first pass
   reached 584 words by also dropping "no checkpoint exceeds the base's 26 of
   79" and the breadth statement (93 of 113 tasks, 11 generators). Rereading
   directive F and the argumentative-writing skill, those are not table
   narration: the first is the category claim that makes "the error profile
   changed" more than an aggregate statement, and the second blocks an
   idiosyncratic reading of four runs. Both were restored, bringing the file
   to 632 words.
2. **Two orphan paragraphs survived the first pass.** A standalone Figure 3
   sentence and a standalone measurement-stability paragraph each restated a
   display or a unit already covered elsewhere. The figure pointer is now a
   parenthetical on the recall sentence, and unanimity plus the
   out-of-vocabulary note sit in the opening where the unit is defined. This
   also removed the only ProseQA hit (an evidence-free "Figure ... shows"
   sentence).
3. **Sentence mechanics and one unearned causal link.** The first pass kept
   several 35-45 word sentences and up to two semicolons in the case
   paragraph, against the writing contract's 30-word and one-semicolon limits.
   Clause splitting brought the mean to 13.9 words. I also wrote that C01R was
   a false alarm "because the response is not fenced", which asserts a cause
   the record does not establish; it is now an observation joined by a
   semicolon.
4. **Caption duplication.** The first pass ended the case paragraph with
   "The cases illustrate mechanisms, not prevalence", verbatim in the Table 10
   caption. Removed from prose so the caption remains the single statement.

## Cross-file requests and factual blockers

1. **Conclusion (`sqj/sections/09_conclusion.tex`).** Its RQ2 paragraph repeats
   the ledger almost completely: 575 to 971, 556 to 130, 24 to 95, 93.0% to
   72.3%, 433/33/3, 5/76, 95 versus 65, and the 72.41% floor. Per the repetition
   matrix, the Conclusion may keep one interpretive sentence and at most one
   anchor; request the Conclusion editor reduce it to the selection consequence
   plus the 95-versus-65 contrast, leaving Table 9 as the ledger's home.
2. **Figure 3 decision.** If the main agent accepts REMOVE, delete the
   parenthetical reference at the end of the recall sentence in §5.2.1
   together with the float, to avoid a dangling `\ref`. If the float is kept,
   no change is needed in this section.
3. **Table 10 decision.** If compacted to C01R/C03/C05, prose already matches.
   If C06 is retained, it remains deliberately unnarrated; the table caption
   already says the cases are illustrative.
4. **No factual blocker affects RQ2.** The registry blockers on raw versus
   normalized detector input and on generation temperature are not asserted
   in this section. One wording choice may need main confirmation: the ledger
   calls the outlier "one `range` prediction"; the prose describes it as "one
   out-of-vocabulary range prediction". If the exact token is preferred, edit
   that noun phrase in the opening.
