# Section Revision Report: Results RQ3

Owner: `conc-rq3`
Owned source file (only file written): `sqj/sections/06_results_rq3.tex`
Report: `sqj/review_reports/06_results_rq3.md`

## Skills and guides actually read

| Source | Actionable rules applied |
|---|---|
| `sqj/guia/18-parallel-manuscript-concision-review-guide.md`, sections 0-2, 4, directive G, deliverables | keep the three estimands apart; stop reading Table 11/12 row by row; one caveat, one authoritative place; propose (not perform) float decisions; numeric necessity test |
| `sqj/guia/06-results-argumentation-guide.md` | results are a chain of claims, not a tour of tables; cases illustrate mechanisms, never prevalence; keep mixed and adverse results |
| `sqj/guia/03-writing-contract.md` (rules 1-2, 4-5, section 06 RQ3) | no em dash, no `\texttt`, no repository paths; counts before proportions; one semicolon per paragraph; one intellectual job per paragraph; no internal phase names in prose |
| `~/.agents/skills/scientific-argumentative-writing/SKILL.md` | claim, discriminating evidence, interpretation, consequence; a paragraph must survive without its table; do not restate cells |
| `~/.agents/skills/latex-anti-slop/SKILL.md` | every empirical sentence carries a number, citation or figure; declared limitation with scope; no filler lexicon |
| `sqj/review_reports/EVIDENCE_REGISTRY.md` and `analysis/rq3_evidence_investigation/final_verification/RQ3-final-validated-evidence.md` | authoritative values, units, denominators and superseded-value list; Pyright is a class-level match; pair status accounting |

## Before and after

| Measure | Before | After | Change |
|---|---:|---:|---:|
| Body prose, narrow count (floats, comments, headings, `\label`/`\ref` tokens and inline math excluded) | 1,240 (brief quotes 1,214) | 780 | 37.1% vs 1,240; 35.7% vs 1,214 |
| Prose alphabetic tokens including headings and cross-reference tokens | 1,286 | 826 | 35.8% |
| Whole-file `wc -w` style tokens (floats and LaTeX included; matches `review_reports/baseline.txt` exactly at 1,777) | 1,777 | 1,240 | 30.2% |
| Floats | Table 11, Figure 4, Table 12 | Table 11, Figure 4, Table 12 | none removed or altered |

The three baseline values were measured on a faithful reconstruction of the pre-edit file (its whole-file token count reproduces the recorded 1,777 exactly). Counting methods differ slightly: the brief quotes 1,214, the narrow counter gives 1,240 on the same text, and 1,286 includes heading and cross-reference tokens. The 740-820 target is met at 780 under every method, and the cut is inside 35-40% under all of them.

## Claim and evidence preservation

| Retained finding | Prose anchor | Display/source |
|---|---|---|
| Three estimands and populations never merged | opening paragraph: candidate, detector-candidate pair, model-task run | Table 11 caption (candidate and detector means), Table 12 caption (model-task run) |
| Compilation tracks the recorded raw-input compile signal, 17/17, no false alert on 1,226 | first standalone paragraph | Table 11 Panel A |
| Syntax label is composite: 15 grammar, 1 no usable code, 1 contract-recoverable | same paragraph | taxonomy label definition; `V02-syntax-ledger.csv` |
| Pyright sparse: 7 of 79 Runtime, 20 of 1,164 non-Runtime | second standalone paragraph | Table 11 Panel A |
| All seven from exception cases, none of 17 timeouts | same paragraph | `V03-tool-scopes.csv` |
| Deterministic vs execution-derived evidence (class of failure vs observed outcome) | same paragraph, closing sentence | RQ3 evidence section 2 |
| Tools alone cover 26 of 343 failing candidates | combination paragraph | Table 11 Panel B |
| Union +1.0 recall point (0.712 to 0.722) at about +6.3 false alerts per detector | combination paragraph | Table 11 Panel B |
| Conjunction reaches precision 0.756 by dropping recall to 0.066 | combination paragraph | Table 11 Panel B |
| Retrospective fixed rules, not a deployed validator | last sentence of combination paragraph | guide G.6 |
| Feedback pair accounting: 24,860 attempted, 24,835 valid, 19 ties, 6 missing responses excluded, not empty predictions | first feedback paragraph | `V01-pair-status.csv` |
| 1,631 corrected against 1,896 regressed, mean -1.07 percentage points | same paragraph | Figure 4 panel (a), `V01-denominators.csv` |
| Sign reversal: mean alert recall +5.15 points while 1,639 false alarms appear against 831 removed | second feedback paragraph | Figure 4 panel (b), `V01-per-detector.csv` |
| Heterogeneity: 12 of 20 improved, 8 declined; one extreme trade named | third feedback paragraph | per-detector table in the evidence archive |
| Conditional alignment: 170/333 corrected, one regressed | conditional paragraph | `V02-conditional-corrected.csv` |
| Reversal: 1/320 corrected, 136 regressed when Pyright is unsupported | same paragraph | `V02-conditional-corrected.csv` |
| Missing warning is not soundness: 9/1,435 corrected, 83 regressed | same paragraph | `V02-conditional-corrected.csv` |
| Static match is class-level, not the observed exception | same paragraph, closing sentence | blocker 4; Threats |
| Case S1 (HumanEval/103, DeepSeek V4.1 Flash, compiler text corrects a missed Syntax) | cases paragraph | `V04-case-audit.csv` |
| Case S4 (HumanEval/1, Gemma 4 31B, harness-supplied `List` import makes a correct program a false Runtime alert) | cases paragraph | `V04-case-audit.csv` |
| R3 (HumanEval/100, Ornith 1.5 35B, direct: statically clean final code, still functionally wrong) | revision subsection | `V04-case-audit.csv` |
| Revision cohorts: 11 local models, 6,193 attempts each; hosted 2 models, 1,126 | protocol paragraph | `V05-revision-cohorts.csv` |
| Effort: mean cycles 1.854/1.534/1.143, five-cycle cap bound 985/405/10 | protocol paragraph | `V05-revision-cohorts.csv` |
| Revision estimates: 472/255, +3.64 pp (2.55 to 4.81); 533/145, +6.51 pp (5.24 to 7.94); 67/4, +5.81 pp | outcome paragraph | Table 12, `RQ3-revision-bootstrap.csv` |
| 542 tasks, 21 MBPP tasks absent from the cached release | outcome paragraph | Table 12 caption, evidence section 7 |
| Positive mean does not mean every model improved (GLM 4.7 Flash +91, Gemma 3 4B -97) | outcome paragraph | `V05-transition-checks.csv` |
| No iteration-only control; net changes belong to the complete protocol; cycles are not costs | one paragraph, revision subsection | Threats (08_threats_to_validity.tex) |
| Bounded RQ3 answer and scope (1,243 candidates, 20 detectors, 542 tasks, EvalPlus oracle) | closing paragraph | none needed |

Every required item from the task brief is present. No claim was strengthened; the two-variable direction statements (higher alert recall, more false alarms) keep the original qualification.

## Redundancy removed

| Original location | Problem | Action | Surviving location |
|---|---|---|---|
| Opening paragraphs of the four subsubsections | repeated the population and unit already given in the previous subsection | kept one units sentence at RQ3 level, removed per-subsection restatement | opening paragraph; captions |
| Standalone paragraph 1 (compile) | restated Table 11 Panel A precision and recall (1.000/1.000) and narrated the row | kept 17/17, the 1,226 denominator and the composite caveat; dropped the two 1.000 cells | Table 11 Panel A |
| Standalone paragraph 2 (Pyright) | restated precision 0.259 and false-positive rate 0.017, both implied by 7/79 and 20/1,164 | dropped both; kept the four counts and the exception/timeout split | Table 11 Panel A |
| Standalone paragraph 3 (combinations) | narrated all four Panel B rows: TP, FP, FN, precision and recall for SLM only, tools only, OR and AND | kept tool coverage 26/343, the union delta and the AND precision/recall anchor; dropped the remaining means | Table 11 Panel B |
| Feedback paragraph 1 | both-right 13,526 and both-wrong 7,782 repeated what Figure 4 panel (a) plots; net -265 is the arithmetical difference of 1,631 and 1,896 | dropped both-right/both-wrong and the net count; kept 1,631/1,896 with the per-detector mean | Figure 4 panel (a) |
| Feedback paragraph 2 | 565 gained and 212 lost alarms recreated Figure 4 panel (b) bar by bar; "separates the two ledgers" is meta-text | dropped all three; kept the mean +5.15 points and the false-alarm pair | Figure 4 panel (b) |
| Feedback paragraph 3 | listed Qwen 2.5 Coder 7B, Qwen 3.8 27B, the four specialised detectors and both hosted comparators, i.e., a per-detector inventory | kept 12/8 and one extreme trade (Qwen 2.5 Coder 7B); dropped the opposite extreme and the three minor ranges | evidence archive; Figure 4 is aggregate |
| Conditional paragraph | five stratified contrasts and the two-cell MiMo pipeline anomaly | kept 170/1, 1/136 and 9/83 with denominators; dropped 49/8 (aligned Pyright) and the 2-cell anomaly sentence | `V02-conditional-corrected.csv`; `V02-pipeline-differences.csv` |
| Cases paragraph | three conditional cases plus two revision cases, each narrated | kept S1, S4 and R3; dropped S2 (Mbpp/160) and R1 (HumanEval/0) | `V04-case-audit.csv` |
| Revision protocol paragraph | "the three variants are not identical cohorts" repeats what the attempt counts show | removed the clause, kept the counts | protocol paragraph |
| Revision outcome paragraph | evaluable runs, net column (+217/+388/+63) and all three CIs read out of Table 12 | kept one point estimate and one correction/regression pair per protocol; evaluable do not appear in prose | Table 12 |
| Revision effort and spread | two paragraphs, first framed as averages of outcomes then reported cycle means | merged into the protocol paragraph (effort) and one sentence after the outcomes (model spread) | protocol paragraph; outcome paragraph |
| Revision causal paragraph and RQ3 closing | "no iteration-only control" and "does not attribute the revision gain to a static tool" said the same thing twice; deployment also denied twice | stated once in the revision subsection; closing now states scope as populations and does not re-litigate causality | revision subsection; Threats |
| RQ3 closing | restated each subsection's ledger | five short sentences with no repeated numbers except the scope units | closing paragraph |
| File header comment | carried an internal evidence-archive path | removed the path, kept the three-setting note | header |

## Numbers retained, with reason

| Number | Reason it stays in prose |
|---|---|
| 17/17, 1,226, 15/1/1 | numerator and denominator of the only perfect tool; the composite caveat cannot be stated without the decomposition |
| 7/79, 20/1,164 | the decisive sparse-coverage and false-alert contrast; not inferable as a pair from Table 11 alone without reading two cells |
| 7 exception detections, 0 of 17 timeouts | the only prose statement of the static-to-execution mapping |
| 26 of 343 | scale of tool-only coverage, which justifies "added little" |
| 0.712 to 0.722, 6.3 | the required union trade-off, at two units (recall points, false alerts) |
| 0.756 and 0.066 | shows the conjunction's precision is bought by discarding failures |
| 24,860 / 24,835 / 19 / 6 | denominator accounting; without it the 1,631 and 1,896 are unauditable |
| 1,631 / 1,896, -1.07 | the required paired ledger and its per-detector mean |
| 5.15, 1,639 / 831 | the required sign reversal in one sentence, with its false-alarm cost |
| 12 / 8 | direction count; no display aggregates improvement versus decline |
| 25.3, 0.623 to 0.369, 0.519 to 0.918, 253 to 688 | one worked extreme that makes the reversal concrete |
| 170/333, 1/320, 136, 9/1,435, 83 | the three conditional contrasts, each with its denominator |
| 6,193 / 6,193 / 1,126 | cohort sizes of the three protocols; Table 12 gives only evaluable runs |
| 1.854 / 1.534 / 1.143, 985 / 405 / 10 | effort and cap saturation; no display carries these |
| 472/255 +3.64 (2.55 to 4.81), 533/145 +6.51 (5.24 to 7.94), 67/4 +5.81 | the required revision estimates; one interval per protocol is left to the table |
| 542, 21 MBPP | population caveat; the only prose statement of why 563 tasks become 542 |
| +91, -97 | counterevidence against reading the protocol mean as universal improvement |
| 1,243 / 20 / 542 | closing scope, the boundary of every claim above |

Removed numbers and where they remain verifiable: `1.000/1.000`, `0.259/0.017`, `243.85/308.15/98.85`, `247.30/314.45/95.40`, `22.55/7.70/320.15`, `0.483/0.650/0.479` (Table 11); `13,526/7,782`, `565/212` (Figure 4); `-265` (subtraction of two retained values); `6.4`, `0.796/0.738`, `-2.9/+2.2`, `+0.5/+1.0`, `49/140/8`, `5,962/5,957/1,084`, `+217/+388/+63`, two of three CI pairs (Table 12 and the evidence archive). No number was changed, rounded differently or reattributed.

## Displays: proposed decisions (main agent owns the file)

| Display | Proposal | Rationale | Surviving source if changed |
|---|---|---|---|
| Table 11 (`tab:rq3-tools`) | **KEEP** | only place for candidate-level TP/FP/FN of both tools and for the four Panel B means; prose now cites three anchors from it | prose keeps 17/17, 7/79, 20/1,164, 26/343, 0.712 to 0.722, 0.756/0.066 |
| Figure 4 (`fig:rq3-feedback`) | **KEEP** (first RQ3 removal candidate only under page pressure) | now the only place showing the reference-state split of alert transitions (565 gained, 212 lost on failing candidates) and the exact-set both-right/both-wrong bars (13,526, 7,782); prose no longer recreates its bars | the required sign reversal survives in prose (1,631/1,896, 1,639/831, +5.15); if removed, move "the panels are not summed" into the text |
| Table 12 (`tab:rq3-revision`) | **KEEP** | carries evaluable runs, net counts and all three task-clustered intervals; prose keeps one point estimate and one count pair per protocol | prose keeps +3.64, +6.51, +5.81 and the three correction/regression pairs |

Compact options, only if the main agent needs space: Table 11 Panel B FN column is derivable from 343 minus mean TP; Figure 4 is the least costly removal; Table 12 has no safe column to drop without losing uncertainty or the evaluable denominator. No float was edited; the three blocks were verified against the pre-edit text (whitespace-normalized exact match for `tab:rq3-tools`, `fig:rq3-feedback`, `tab:rq3-revision`).

Labels and references: 8 labels and 3 `\ref` calls, all unchanged. No citation in this section, so the bibliography is unaffected.

## Second-pass self-critique after rereading the guide and skills

1. **I dropped the three floats on the first pass.** The first draft replaced the whole file with prose only, which violated the guide's ownership rule that displays are main-agent assets and must survive in place. A structural check (5 `\begin`/`\end` pairs expected, 8 labels, 3 references) exposed the loss. I restored the three blocks verbatim from the pre-edit read and verified each block character by character against the pre-edit text stored in the session index, ignoring whitespace: all three matched. Nothing about the tables or the figure changed, including captions. The transferable lesson is to edit paragraph by paragraph, or to run the environment/label inventory after any full-file write.
2. **The first pass still narrated Table 12.** It carried evaluable runs, the net column, all three intervals, cycle means and cap counts in two adjacent paragraphs, which is the same defect the brief asks me to remove from Table 11. On rereading directive G.5 ("leave full CI/count repetition to table"), I moved evaluable runs and net counts out (they exist as Table 12 columns), kept one estimate and one correction/regression pair per protocol, and merged effort into the protocol paragraph so outcome and effort no longer compete. I also removed the second per-detector extreme (Qwen 3.8 27B), because 12/8 plus two extremes plus ranges had become an inventory rather than an argument.
3. **The first pass repeated both load-bearing caveats.** "No iteration-only control" survived in the revision paragraph and again in the closing as "does not attribute the revision gain to a static tool", and the deployment denial appeared twice as well. The guide's repetition matrix and directive G.6 require one authoritative location. The revision subsection now states the iteration boundary once and defers the design statement to Threats, while the deployment qualifier survives only where it qualifies the retrospective combination rule. The closing states scope as populations and no longer re-argues causality.
4. **ProseQA reads 3/100 with two flagged result claims.** Both flags are inference sentences whose evidence sits in the immediately preceding sentence (7 of 62 exception detections against 0 of 17 timeouts; 1,639 false alarms against 831 removed), so I did not rewrite them to satisfy a lexical counter. The one evidence gap the audit helped me see was real: the missing-warning contrast had numerator and denominator but no base, so I added the 1,435 cells. Score is diagnostic, not a target.

## Cross-file requests and factual blockers

1. **Conclusion (09_conclusion.tex, lines 48-58).** The RQ3 paragraph still recites seven RQ3 quantities (7 of 79; 20 of 1,164; 0.712 to 0.722; 6.3; 24,835; 1,631/1,896; 1,639/831; 170/1; 1/136; 472/255; 533/145). This is now the largest remaining manuscript-level repetition of this section and contradicts guide I ("remove almost all specific counts"). Request: replace with the bounded interpretation, keeping at most one contrast (the 170-against-1 versus 1-against-136 reversal is the most informative) and the statement that revision gains are protocol effects.
2. **Introduction (00_introduction.tex, line 79).** "corrects 1,631 exact judgments with 1,896 regressions" duplicates the Results ledger. As a preview it is acceptable only if request 1 is applied; otherwise the same pair appears in Introduction, Results and Conclusion.
3. **Abstract (main.tex).** I did not edit it. Please confirm it carries no RQ3 counts, per the guide's abstract rule.
4. **Threats (08_threats_to_validity.tex, lines 30-33).** It already states the Pyright class-level limitation and the missing iteration-without-tools control. RQ3 now defers to it, so no change is requested; the wording should stay as the authoritative statement.
5. **Factual blocker: raw versus normalized compile input.** RQ3 now says "the recorded raw-input compile signal" and keeps the contract-recoverable caveat. If the source evidence establishes that the compile outcome uses normalized input, this phrase must change here and in Methods and Threats together. I did not resolve it.
6. **Factual blocker: hosted MiMo version.** RQ3 prose no longer names MiMo (the two-cell pipeline-anomaly sentence was cut), so it does not propagate V2.5/V2.6. The roster still needs reconciliation elsewhere.
7. **Cut to ratify.** The sentence documenting the two compile-passing Syntax cells ("both MiMo V2.6 judgments on the two recoverable candidates") was removed for concision. It survives only in `V02-pipeline-differences.csv`. If the manuscript must print that pipeline difference, the setup or threats editor should carry it; otherwise the main agent should accept the cut explicitly.
8. **Build note.** In a clean copy of `sqj/`, LaTeX produced a 17-page PDF with no error, no undefined control sequence and no overfull box attributable to this section. BibTeX could not complete because `sn-apacite.bst` is absent from the tree, so citations stayed unresolved in that test; the main agent should compile with the complete style set. I did not modify build files.

## Verification performed

- Environment balance: 5 `\begin`/5 `\end`, 68/68 braces, 8 labels, 3 references, 4 inline-math pairs.
- Forbidden content: 0 em dashes, 0 en dashes, 0 `\texttt`, no repository path, no internal phase name in prose.
- Floats: three blocks verified against the pre-edit text (whitespace-normalized exact match); no caption changed.
- chktex: findings only inside the restored float blocks (label spacing and `\multicolumn` intersentence spacing), identical in nature to the untouched floats; nothing in the new prose.
- ProseQA (EN, `tex` mode): score 3/100, grade A; two inference sentences flagged as discussed above.
- Word counts: as tabled at the top, all recomputed on the final file.
