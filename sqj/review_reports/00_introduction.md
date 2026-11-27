# Section Revision Report

Owner: `conc-intro` (Introduction editor, exclusive writer of `sqj/sections/00_introduction.tex`)
Owned source file: `sqj/sections/00_introduction.tex`
Baseline snapshot: `sqj/review_reports/baseline.txt` (981 words, pages 25) and the
flattened draft `sqj/submission-draft.zip` (`main.tex`, Introduction section), used only
to re-measure the pre-edit prose because the source file was overwritten in place.
Revised file: this edit. No table, figure, bibliography entry, `main.tex` line, or other
section was modified.

Skills actually read:
- `scientific-argumentative-writing` (installed skill, `/home/rublima/.agents/skills/scientific-argumentative-writing/SKILL.md`)
- `latex-anti-slop` (installed skill, `/home/rublima/.agents/skills/latex-anti-slop/SKILL.md`)
- `sqj/guia/18-parallel-manuscript-concision-review-guide.md` sections 0-2, 4, directive B, section 8
- `sqj/guia/16-introduction-writing-guide.md` sections 1-2, 4, 5 (paragraphs 1-7), 8.3
- `sqj/guia/03-writing-contract.md` sections 0-1
- `sqj/review_reports/EVIDENCE_REGISTRY.md`

Actionable rules taken from the skills: (i) every empirical sentence carries a number,
citation, or defined condition, otherwise it is deleted; (ii) a Results-style paragraph
states pattern, decisive contrast, inference, and only consequential qualification;
(iii) no em dash or en dash as punctuation, no `\texttt`, no repository paths, no
venue-advertising; (iv) causal verbs only where the design supports causation; (v) the
prose must survive without its table and must not recite it; (vi) no generic benefit
stacking and no restatement of the Abstract.

## Word counts

| Measure | Before | After | Cut |
|---|---|---|---|
| Raw file, `wc -w` (the method recorded in `sqj/review_reports/baseline.txt`) | 981 | 737 | 24.9% |
| Extracted prose, `detex \| wc -w` | 926 | 682 | 26.3% |
| Prose excluding the verbatim RQ block (comparable to the 857-word estimate in the task) | 878 | 634 | 27.8% |

The brief's 857-word figure matched no single raw measure of this file; it is consistent
with `detex` prose minus the RQ list (878 here). On that scale the body is now 634 words,
inside the 600-660 target, and every measure except the raw `wc -w` (which counts the
header comment block) exceeds 25%. The RQ wording accounts for 48 words and is unchanged.
ProseQA (`proseqa_audit`, EN, tex): **score 11/100, grade B**, 692 words, 32 sentences,
mean sentence length 22.3, CV 0.431, 10 numbers, 0 intensifiers.

## Claim and evidence preservation

| Claim | Surviving location (Introduction) | Authoritative source |
|---|---|---|
| A non-informative always-Correct rule matches 72.41% of held-out label sets | L72-74 | Table 6; `04_results_rq1.tex` L292-295 |
| Most general-purpose detectors fall below that floor | L73-74 | Table 6 ("eleven SLMs fall below that rule") |
| Detection and diagnosis are distinct; Runtime failures draw few alerts; unanimous agreement can still be wrong | L74-76 | `04_results_rq1.tex` L102-153 (classes), L209-290 (blind spots); Figures 1-2 |
| Specialization is associated with fewer false alarms and more missed failures, 95/343 vs 24 for the base | L76-78 | Table 8; Table 9; `05_results_rq2.tex` L204-211 |
| Static feedback both corrects (1,631) and regresses (1,896) exact judgments | L79-80 | Table 11; Figure 4; `06_results_rq3.tex` L80-117 |
| Revision is net positive inside its cohorts, with no iteration-only control | L80-81 | Table 12; `06_results_rq3.tex` L148-204, L211-216 |
| Agreement, coverage, false alarms and functional correctness are different outcomes | L81-84 | Conclusion; RQ1-RQ3 bounded answers |
| Gap: existing work does not jointly establish the three trade-offs on matched candidates with execution-derived labels | L38-44 | `01_background_related_work.tex` L157-163 |
| Dolcetti and colleagues combine generation, assessment, static analysis and repair (no priority claim) | L35-37 | `01_background_related_work.tex` L134-145 |
| Oracle boundary: Correct means passing the available tests, not universal correctness | L63-65 | Taxonomy/Setup; Threats |
| Revision cohort is not the 1,243-candidate detector cohort | L69-70 | RQ3 protocol |
| Three contributions of knowledge (reliability profile; matched specialization trade; bounded tool/feedback account) | L88-99 | as stated in `16-introduction-writing-guide.md` section 5 |

All nine citations of the original paragraph are retained: `tian2025codehalu`,
`liu2023evalplus` (x2), `tong2024codejudge`, `jin2026reviewers`, `zhan2026judge`,
`andriushchenko2026efficient`, `hsieh2023distilling`, `dolcetti2026feedback`,
`chen2024selfdebug`. Every key resolves in `sqj/refs.bib`. The RQ block is byte-identical
to the approved wording (verified by hash comparison).

## Redundancy removed

| Original location (pre-edit) | Problem | Action | Surviving location |
|---|---|---|---|
| L16-20, "The decision is consequential in both directions ... software-quality property" | Restates the Abstract's consequence sentence and the generator/judgment distinction twice | Deleted the closing sentence; kept the two-direction consequence once | Abstract; L46-48 ("trustworthiness rather than the generator's pass rate") |
| L26-29, "The errors are also asymmetric ... different consequences" | Second statement of the same asymmetry | Deleted | L16-18 |
| L35 "Prior work supplies pieces of this picture." | Generic transition carrying no evidence | Deleted; paragraph opens on the first cited claim | L30 |
| L67-69, "RQ1 asks whether ... RQ3 asks what happens ..." | Restates the three RQs immediately after their verbatim list | Deleted | L50-58 only |
| L71-86 design paragraph (563/6,193/113/1,243, label subtypes, four checkpoints, five-cycle protocol, cohort caveat) | Method section content reproduced at introduction scale; generic "three contrasts" framing | Compressed to one conceptual account: corpus and oracle, held-out cohort, four labels, three condition families, one sentence on the separate revision cohort | L60-70; details in Setup (L03) and Methodology (L02) |
| L88-102 findings paragraph (900/1,243 inventory, 11/14, 32/79, 575→971, 556→130, 24→95, 24,835 pairs, 0.712→0.722, +3.64/+6.51) | Table narration and a miniature abstract | Replaced by three interpretive findings, one decisive paired contrast per RQ | L72-84; Tables 6, 8, 9, 11, 12 |
| L95-99 "Static feedback and revision are similarly qualified ... without an iteration-only control" | Caveat cluster repeated from RQ3 answer and Threats | Reduced to one clause ("net positive within its cohorts without an iteration-only control") | L80-81; Threats; RQ3 answer |
| L104 "Three contrasts frame the findings." | Generic transition | Deleted; the finding paragraph opens on the baseline contrast | L72 |
| L118-119 roadmap sentence | Ceremonial meta-text; section headings already navigate | Deleted (guide 16 makes it optional) | Table of contents / section headings |
| L46-51 "These works establish ... They do not jointly establish ..." | Two sentences where one contrast suffices | Merged into one sentence built on "What they do not establish jointly ... is" | L38-44 |

Deliberate repetition that remains: the RQ list (this is the designated full listing per
directive B.3) and the "agreement vs coverage vs correctness" synthesis (legitimate
anticipation of the Conclusion, no shared numbers).

## Numbers and displays

Retained in prose:

| Number | Why it is necessary |
|---|---|
| 72.41% | The only quantitative anchor for RQ1; it makes the counterintuitive "do nothing" baseline interpretable and is the premise of every later comparison |
| 95 of 343, against 24 | Paired anchor for RQ2: without both sides, "fewer false alarms and more missed failures" is an unsupported direction claim. One contrast, not a table row |
| 1,631 / 1,896 | Paired anchor for RQ3 showing feedback is not a monotone improvement; the near-even exchange is the finding |
| 563, 1,243, 113 | Minimum scale and denominators for the findings; the 1,243 cohort is the denominator of 72.41% and of 343, and 113 fixes the held-out unit |
| four (checkpoints), five (cycles) | Condition design, needed to read "specialization" and "revision" as named protocols |

Dropped from prose, retained in displays: 6,193 corpus candidates (Setup); 900 of 1,243
(Table 6, stated as 72.41%); 11 of 14 detectors (Table 6, stated qualitatively as "most");
32 of 79 Runtime positives (RQ1 classes); 575→971 and 556→130 (Table 8, stated
qualitatively); 24,835 valid pairs (RQ3 feedback; denominator not needed for the ratio);
0.712→0.722 and 6.3 false alerts (Table 11); +3.64 and +6.51 points (Table 12); 5.19
points self-detection (RQ1 blind spots, carried by contribution 1); 991 best exact score
(RQ1 answer).

Tables/figures: this file contains none, and none was deleted or moved. No references,
labels, or `\ref` targets were changed; the section keeps
`\label{sec:introduction}`. `chktex` reports no warning on the file (exit 0, no
suppression flags); braces,
math delimiters and `itemize` environments balance; all citation keys exist.

## Second-pass self-critique after rereading guide and skills

1. **The first pass kept the label semantics inside the design paragraph** ("Runtime and
   Functional can co-occur; Syntax includes grammar and output-contract violations;
   Runtime includes exceptions and timeouts"). Rereading directive B.1 and the repetition
   matrix ("detailed taxonomic definitions: authoritative in the taxonomy table /
   Methodology") showed this was a mini-table of subtypes the Results and Setup already
   own. I cut it to the label set plus the one boundary a reader cannot infer: Correct
   means the available tests passed, not universal correctness. The reader still knows
   that labels are set-valued and that the oracle is finite.

2. **The first pass wrote causal verbs for a bundled procedure.** Both the finding and
   contribution 2 originally said specialization "raises" agreement and "lowers"
   interception, and the findings paragraph said feedback "corrects" in a way that read as
   an effect of the tool. Rereading safeguard 4 and RQ2's own answer ("the differences
   describe the bundled training procedure, not the causal effect of weighting, balancing
   or rationales"), I changed the RQ2 finding and the contribution bullet to "is
   associated with", kept "corrects ... with 1,896 regressions" as a symmetric description
   of observed transitions, and left revision as "net positive within its cohorts without
   an iteration-only control". No causal claim remains.

3. **The first pass ended paragraph 1 with a sentence restating the Abstract**
   ("The reliability of that judgment is a software-quality property distinct from the
   quality of the generator"). The ProseQA and skill check pushed me to ask what that
   sentence added beyond the Abstract's "SLM reliability a software-quality concern". It
   added only the generator/judgment distinction, which paragraph 4 already states as
   "measuring its trustworthiness rather than the generator's pass rate". I deleted it, so
   paragraph 1 now ends on the consequence of a wrong verdict rather than on a label for
   the problem.

4. **A fourth, smaller correction**: the first pass replaced the original findings
   transition with "Three contrasts frame the findings", which is the same generic
   metadiscourse in new clothing. The paragraph now opens directly on the always-Correct
   contrast, and the only remaining signpost is "Three contributions follow", which the
   guide requires as a lead-in to the bullets.

ProseQA flagged four sentences as result claims without evidence. Its metric line
reports `citacoes 0` although the file carries nine `\citep` keys, so the checker does
not recognise the manuscript's `\citep` convention (sn-jnl/sn-apa); three of the four
flags are therefore parser artifacts. Two of them (the opening sentence and the Dolcetti
and self-debugging sentence) carry citations, and the third is the verbatim RQ2 wording.
The fourth, "These works show that models can judge code, that specialization can help,
and that feedback can guide repair", is a synthesis whose evidence is the three cited
sentences immediately before it; I kept it because it is the "what the literature
establishes" half of the gap and rewrote it from the stronger "These works establish" to
"show". No sentence was rewritten to lower the score, and no number or citation was
altered.

## Cross-file requests and factual blockers

1. **Blocking for the methodology owner**: `sqj/sections/02_methodology.tex` L22-28
   repeats the three RQs verbatim. Per directive B.3 this Introduction is the designated
   full listing, and the second list should become one sentence stating that the study
   has three complementary comparisons. I did not edit that file.
2. **Verification request for the main agent**: confirm that "563 Python tasks from
   HumanEval+ and MBPP+" and "1,243 candidates from a task-held-out subset of 113 tasks"
   match the final Setup wording and Table 2/Table 6 captions, and that "Gemma 4 E4B"
   remains the checkpoint family name used in RQ2. If the Setup adopts a different
   corpus description, the Introduction sentence should be re-pointed rather than
   duplicated.
3. **No new factual blocker** from the registry applies to this file. The registry's
   blockers (normalized vs raw code, temperature, MiMo version, compile scope) are
   Methods/Setup/RQ3 concerns and are not asserted in the Introduction. The text says
   "compiler and Pyright diagnostics", not that compilation is a syntax oracle, and it
   says "available tests", not that passing proves correctness.
4. No display was proposed for removal in this file. The Introduction cites no table or
   figure, so the display gate stays with the main agent.
