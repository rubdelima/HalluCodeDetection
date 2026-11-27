# Section Revision Report

Owner: `conc-rq1` (exclusive editor)
Owned source file: `sqj/sections/04_results_rq1.tex`
Skills and guides actually read: `sqj/guia/18-parallel-manuscript-concision-review-guide.md` (sections 0-2, directive E, section 4, deliverables); `sqj/guia/06-results-argumentation-guide.md`; `sqj/guia/03-writing-contract.md` (rules 1.1-1.4, evidence contract, prose, section 04, gates); installed `scientific-argumentative-writing` (SKILL.md and its Results, Discussion, Conclusion and self-review rules) and `latex-anti-slop` (SKILL.md). Read-only context: Introduction RQ1 paragraph, Conclusion RQ1 paragraph, Table 6/7 captions, `EVIDENCE_REGISTRY.md`, `RQ1-CLAIM-EVIDENCE-LEDGER.md`.

Baseline words: prose body with comments, table/figure environments and LaTeX commands stripped, alphabetic tokens = **1,504** (whitespace-token count of the same body = 1,718). The delegation estimated 1,539, within tokenizer variance.
Revised words: same method = **907** alphabetic tokens (whitespace tokens = 985). Cut: **39.7%** by the first method, **42.7%** by the second. Body paragraphs 19 to 14. Raw file words 2,911 to about 1,900.

ProseQA (EN, tex): baseline 0/100 grade A; first installed draft 6/100 grade A with two sentences flagged as unevidenced result claims; final 0/100 grade A, zero flagged sentences, zero hedges, CV 0.696. One flagged sentence was rewritten and the other was replaced by opening the paragraph with its case evidence; neither change was made to chase the score.

Compile check (read-only build to a temporary output directory, nothing written to `sqj/`): `latexmk -pdf` exit 0, 22 pages, 0 overfull boxes, no undefined references or citations from this section. Two tables and two figures are byte-identical to the pre-edit section file; the submission zip differs only in flattened image filenames, and no float was edited.

## Claim and evidence preservation

1. **The always-Correct rule makes exact agreement misleading.** Survives in Results ¶2-3 and the rule row plus columns of Table 6: 900 of 1,243 (72.41%), macro-F1 collapse because three classes are never predicted, 11 of 14 SLMs below the floor, best score clears it by 91, and Gemma 3 4B alerting on nearly nine in ten failing candidates despite less than half the top exact score.
2. **Runtime diagnosis is the systematic weakness, with alert versus clearance and wrong unanimity.** Survives in Results ¶4-6: no SLM above 26 of 79, 32 of 79 named by none and none by all 14 against 43 of 272 Functional named by all 14 (Figure 1), 147 named Runtime, 435 renamed as Functional, 152 only Correct on the 54 Runtime-only candidates, C02's renaming, and the one-clause timeout boundary. Wrong unanimity survives in ¶10-11 with 4 + 14 = 18 and the two opposite cases C03/C04.
3. **False alarms versus intercepted failures is the operating trade-off.** Survives in ¶7-9: 8,486 alerts, 40.71% alert precision, 71.95% alert recall, the 1,347 no-label versus 656 wrong-category split, the two operating points (319 of 343 at 556 of 900; 68 of 900 at 202 of 343), their consequences, and the hosted comparators inside the same band.
4. **Self-detection is not better than peer detection.** Survives in ¶12: 218 of 343 own failures flagged (63.56%), 5.19 percentage points below the peer mean of 68.8% with the task-clustered interval, the exact-set null kept qualitatively, and the prompt limitation.
5. **Bounded RQ1 answer.** Survives as ¶13, now interpretive and without re-listing the numbers.
6. **Distinction between a wrong category with an alert and a false Correct clearance** survives at both scales (435 versus 152 on Runtime-only candidates; 656 versus 1,347 pooled).
7. **No prevalence claim from cases.** Retained explicitly: "the cases illustrate mechanisms rather than their frequency."

## Redundancy removed

| Original location | Problem | Action | Surviving location |
|---|---|---|---|
| ¶1 cohort | Re-listed 563-task corpus, eleven per task, 3,729 requests, four class percentages, 30-second budget | Kept denominators, majority-collapse rule and class supports; dropped percentages and corpus restatement | Results ¶1; Setup split table; Methods for the timeout definition |
| ¶1 oracle caveat | Re-defined Correct and the unobserved-fault boundary inside Results | Removed as a duplicate; the definition and the boundary already exist twice | Introduction label paragraph; Threats construct validity |
| ¶2 floor | Named 905/942/991 with percentages, added "12 of 16 general conditions", printed macro-F1 0.2100 | One floor statistic, 11 of 14, 91-candidate margin | Results ¶2; Table 6 rule row and columns |
| ¶3 inversion | Repeated the inversion explanation already implied by ¶2 | Deleted the duplicate explanation; mechanism stated once after the contrast | Results ¶3 |
| ¶4 class recall | Runtime median 12, range 2-26; Functional median 178, range 110-237; "Runtime F1 below Functional F1 in all 14" | Removed distributions; kept the class ceiling | Table 6 Runtime/Functional recall columns |
| ¶5 consensus | 47 named by 1-11, 4 of 272 named by none, 225 by some | Kept the decisive 32/0/43 asymmetry | Results ¶4; Figure 1 |
| ¶5 Runtime-only cut | 756 judgments, 147/435/152 plus 22 "other" with percentages | Kept the three interpretable cells; dropped the residual and percentages | Results ¶5 |
| ¶6 timeout | Recalculated recall after removing timeouts (22/79 to 21/62; 26/79 to 22/62) and re-argued the estimand | Removed the recomputation; one boundary clause remains | Results ¶5; Threats for the boundary |
| ¶7 Syntax | Recall range 1-16 of 17, median 8, precision 3/34 to 1/2, 5.9-point sensitivity | Kept 16 of 17 and the sensitivity point that bounds the claim | Results ¶6 |
| ¶8 pooled alerting | 3,455/5,031, 40.71%, 39.93% FPR, 71.95%, "outnumber by 1,576" | Kept precision, recall and the two error kinds; dropped FPR and the surplus | Results ¶7; Figure 2 |
| ¶9 taxonomy | 1,347 (28.05%), 1,344 only Correct, 656 (13.66%) | Kept 1,347 and 656; dropped percentages and the empty-response subcount | Results ¶7 |
| ¶10 operating points | Three-model leaderboard (Gemma 4 E4B IT, Muse Glimmer, GPT-OSS middle row) with recall, FPR and precision for each | Kept two opposite operating points, dropped the middle row | Results ¶8; Figure 2 |
| ¶11 hosted | Per-model exact, precision, recall and false alarms for both comparators | Kept the band claim and the two disqualifying facts without cells | Table 6 hosted rows; Figure 2 |
| ¶13-14 cases | Re-described all six cases, including C01 counts, C06 label split, C07 715/1,008, and the base-versus-plus pair | Narrated C02, C03, C04 only | Table 7 |
| ¶10 unanimity | 56-candidate composition (24/17/14/1) and a second statement of the 18 verdicts | Kept 56 and 4 + 14 = 18 | Results ¶10 |
| ¶12 self-detection | 161 exact (46.94%), 125 no label (36.44%), exact-set CI endpoints | Kept alert-level result and interval; exact-set null kept as a clause | Results ¶12 |
| Closing answer | Quantitative abstract of the whole section (900, 991, 91, 11, 26, 32, 152/756, 40.71) | Rewritten as bounded synthesis without repeated cells | Results ¶13 |
| Headings | "Shared blind spots, case evidence, and self-detection" (four topics) | Renamed to "Agreement and self-detection" | Section structure |

## Numbers and displays

Retained decisive prose numbers, with reason:

- 1,243 candidates from 113 tasks, 900 (72.41%) Correct, 343 failing, 79 Runtime, 272 Functional, 17 Syntax, 25 Runtime plus Functional: unit, support and every later denominator.
- 72.41% floor, 11 of 14 below it, 91-candidate best margin: the finding itself, not a table read-out; 91 is derived from 991 minus 900 and gives the floor its height.
- 26 of 79, 32 of 79 named by none, 0 named by all 14, 43 of 272 Functional named by all 14: the unique class asymmetry; the k-histogram alone does not state which class is at k=0.
- 147 / 435 / 152 of 756 on 54 Runtime-only candidates: separates diagnosis error from clearance, the distinction the section exists to make; absent from every table.
- 17 of 79 timeouts: denominator boundary for the Runtime estimate, stated once.
- 16 of 17 Syntax: bounds the class claim and shows one condition reaches it.
- 8,486 / 3,455 / 5,031, 40.71%, 71.95%: the operating point in one cohort.
- 1,347 and 656: silence versus misnaming at roster scale.
- 319 of 343, 556 of 900, 68 of 900, 202 of 343, 61.78%, 41.11%: the trade-off in both directions.
- 56 of 1,243; 4 of 343; 14 of 900; 18: shared failure and wrong unanimity.
- 63 of 123, 109 of 115, 951 of 951: the three narrated cases.
- 218 of 343 (63.56%), 68.8%, 5.19 points, 95% CI -9.34 to -1.07: the only inferential interval in the section.

Numbers removed to other owners of the evidence (not lost, just no longer narrated): per-model exact, macro-F1, Functional recall, hosted comparator cells, FPR 39.93%, timeout recalculation, Syntax recall distribution and precision, case counts for C01/C06/C07, exact-set self-detection endpoints. Two of these are no longer in any display (see cross-file requests).

Displays proposed (owned by main agent; nothing here was edited):

- **Table 6: KEEP.** It is the matrix for the first and third findings; the rule row and the separated hosted rows carry claims the prose now states without cells.
- **Figure 1: KEEP.** Only display of the k=0 and k=14 consensus per class; the 32/0/43 asymmetry is its content.
- **Figure 2: KEEP.** Encodes the alert-risk plane, including the empty high-recall/low-false-alarm region that appears nowhere else. If pages become critical it can be COMPACTed, but then the 85%-recall/60-alarm statement must move into prose.
- **Table 7: KEEP, with COMPACT as the fallback.** Six rows are the registry behind C02-C04. If page pressure forces a cut, remove C01 and C06 and keep C02, C03, C04, C07. Do not REMOVE: the prose references C02-C04 and the wrong-unanimity claim needs the case registry.

## Second-pass self-critique after rereading guide and skills

1. **Duplicate mechanism.** The first draft explained twice why exact set is misleading, once at the end of the floor paragraph and again after the contrast. The skill's rule that a paragraph must survive without its table and the guide's "develop the local inference once" both fail when the explanation is split. Repaired by deleting the earlier sentence so the mechanism appears once, immediately after the inversion it explains.
2. **Unearned topic sentence.** The first draft opened the Runtime case paragraph with "One candidate shows the pattern whole", which ProseQA flagged as a result claim with no evidence and which added nothing. Repaired by starting with the case evidence; the numbers now carry the transition. The same audit flagged the closing caveat sentence, which was rewritten to attach the inference to both verdicts rather than to assert it.
3. **Untraceable operating points.** The first draft anonymized the two operating points as "the highest alert recall" and "the fewest false alarms". A reader cannot map those phrases to the unlabeled markers in Figure 2, so the contrast was auditable only by recomputation. Repaired by naming Gemma 4 E4B IT and Muse Glimmer 30B once, which is two names, not a leaderboard.
4. **Count then percentage as if new.** The first draft gave the operating-point counts and then restated them as percentages in the next sentence. Repaired in the second pass so the percentages express the consequence (programs interrupted, failures released) rather than re-describing the same cell.

## Cross-file requests and factual blockers

1. **Conclusion (RQ1 paragraph) still repeats six RQ1 numbers** (72.41%, 11 of 14, 26 of 79, 32 of 79, 4 and 14 unanimous, 5.19 points). The revised Results is now the authoritative place for all six. Request the conclusion editor compress that paragraph to synthesis with at most one anchor; not edited here.
2. **Figure 1 and Figure 2 captions are unfinished.** Both end without a period, and Figure 1 stops mid-clause ("...while 43 of the 272 Functional candidates were"). Floats are owned by the integration pass; please complete them. Table 6 and Table 7 captions are unchanged and consistent with the revised prose.
3. **MiMo version blocker.** Table 6 and this section use "MiMo V2.6 Flash"; the evidence registry records V2.5 elsewhere. I did not harmonize it. Main agent must resolve against the frozen records.
4. **Two removed values are no longer in any display.** The timeout-removal sensitivity (recall falls when the 17 timeouts leave the denominator) and the per-model Syntax recall distribution (1 to 16 of 17, median 8) now survive only in the ledger. If they are needed for verifiability, add one table note or accept the loss; the section keeps the boundary and the 16-of-17 ceiling.
5. **Table 7 compaction is a joint decision.** If the main agent drops C01/C06, the text remains valid because it narrates only C02-C04, but no sentence may then describe "six registered cases".
6. **Optional consistency item.** RQ2 closes with a dedicated "A bounded answer to RQ2" subsubsection; RQ1 folds its answer into the last subsubsection to avoid a fifth heading. If the main agent standardizes the pattern, adding "A bounded answer to RQ1" is safe and needs no prose change.
