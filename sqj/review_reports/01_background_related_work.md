# Section Revision Report

**Owner:** `conc-related` (subagent, exclusive write access)
**Owned source file:** `sqj/sections/01_background_related_work.tex` (no other file touched)
**Manuscript:** SQJ concision revision, directive C of `sqj/guia/18-parallel-manuscript-concision-review-guide.md`

**Guides read:** `18-parallel-manuscript-concision-review-guide.md` (sections 0-2, 4, directive C, section 8 deliverables), `03-related-work-guide.md` (sections 1, 4, 5, 6), `03-writing-contract.md` (section 6 and rules 1.2-1.4), `review_reports/EVIDENCE_REGISTRY.md`.
**Skills read:** `scientific-argumentative-writing` (SKILL.md, including "Writing other manuscript sections" and the final self-review test), `latex-anti-slop` (evidence contract, lexical blacklist, hedging, gates). `proseqa_audit` executed on the revised file.
**Adjacent files read (read-only):** `00_introduction.tex`, `02_methodology.tex`, `04_results_rq1.tex`, `05_results_rq2.tex`, `06_results_rq3.tex`, `main.tex`, `refs.bib`.

## Word counts

Method: strip full-line `%` comments, then drop `\section`/`\subsection` commands, `\label{...}` and `\cite[pt]{...}` arguments and count whitespace tokens (prose words). A second, broader count (all non-comment source words) is given for verification.

| Measure | Baseline | Revised | Change |
|---|---|---|---|
| Prose words (method above) | 1,446 | 1,082 | -364 (-25.2%) |
| All non-comment source words | 1,495 | 1,131 | -364 (-24.4%) |
| Subsection 2.1 | 391 | 317 | -19% |
| Subsection 2.2 | 347 | 251 | -28% |
| Subsection 2.3 | 243 | 161 | -34% |
| Subsection 2.4 | 465 | 352 | -24% |

The brief's "~1,376" baseline is a different tokenization of the same file (it counts citation arguments differently); the same method applied to both files gives 1,446 to 1,082. The revised text is inside the 1,000-1,100 target on the absolute criterion and inside the 20-30% cut criterion. §2.3 shows the largest relative cut because its content was previously split across §2.2 and §2.3 (the Andriushchenko material appeared twice).

## Claim and evidence preservation

Every prior-work claim and every in-text citation survives; 15 unique keys, 17 `\citep`/`\citet` commands, all present in `sqj/refs.bib`, no new key, no changed key, no changed author-year form.

| # | Claim retained | Surviving location |
|---|---|---|
| 1 | Generated code can be fluent and still fail; CodeHalu frames hallucination and verifies by execution; Lee surveys terminology and mitigation | §2.1 ¶1 (`tian2025codehalu`, `lee2025hallucination`) |
| 2 | Dou derives a bug taxonomy across benchmarks, uses compiler-feedback self-critique, and goes beyond syntax | §2.1 ¶2 (`dou2026wrongcode`) |
| 3 | A generator-level error distribution does not establish detector reliability | §2.1 ¶2, last sentence |
| 4 | EvalPlus is the execution-based reference; strengthened tests expose programs that pass weaker suites; the oracle is finite | §2.1 ¶3 (`liu2023evalplus`) |
| 5 | Efficiency benchmarks separate efficiency from correctness and support timeout as a subtype | §2.1 ¶3 (`liu2024evalperf`, `huang2024effibench`) |
| 6 | Extraction rules belong to the measurement; unrecoverable responses cannot be labeled | §2.1 ¶3 (`kowalczuk2027codetrans`) |
| 7 | Failure definitions depend on coverage, extraction and timeout treatment; contract violation can coexist with an assessable code failure | §2.1 ¶3 |
| 8 | CodeJudge judges semantics without reference tests, via structured error-guided reasoning | §2.2 ¶1 (`tong2024codejudge`) |
| 9 | Jin and Chen report systematic overcorrection, test explanation/repair prompts, filter with executable verification | §2.2 ¶2 (`jin2026reviewers`) |
| 10 | Rejecting usable code costs even at high recall, because it can trigger unnecessary edits; longer explanation is not evidence | §2.2 ¶2 |
| 11 | Zhan: patch correctness, evidence presentation, false-positive rate and explanation reliability; one accuracy value does not describe the risk | §2.2 ¶2 (`zhan2026judge`) |
| 12 | Evidence presentation changes verdicts, so agreement under one presentation need not transfer | §2.2 ¶2 |
| 13 | Andriushchenko: line-level detector on internal representations, beats generic uncertainty baselines; supports the direction of specialization, not a recipe | §2.3 ¶1 (`andriushchenko2026efficient`), granularity contrast in §2.2 ¶3 |
| 14 | Hsieh: teacher rationales beat label-only supervision on natural-language tasks; precedent, not an effect size for code-failure detection | §2.3 ¶2 (`hsieh2023distilling`) |
| 15 | The detector is trained on execution-derived labels plus teacher explanations and compared with a matched base model; no label-only variant was run, so the comparison is the combined procedure | §2.3 ¶2 (scope reduced, limitation kept) |
| 16 | Dolcetti: generate C, model self/cross-assessment, analyzer warnings including false positives, repair with test and static feedback; the overlap precludes a novelty claim for integration | §2.4 ¶1 (`dolcetti2026feedback`) |
| 17 | Difference from Dolcetti: binary verdict on C with test feedback during repair, versus category-level judgment on Python candidates before execution, compared with compiler and type-checker signals on the same candidates | §2.4 ¶1 |
| 18 | Chen: self-debugging with execution feedback improves programs; improvement does not identify feedback as the cause unless attempts are held constant | §2.4 ¶2 (`chen2024selfdebug`) |
| 19 | Patcas: static-report-driven repair and newly introduced problems; validates the consequence of acting on a diagnostic, not the diagnostic's predictiveness | §2.4 ¶2 (`patcas2026codequality`) |
| 20 | Repair pipelines show tool evidence is useful and that acting on a wrong warning has costs | §2.4 ¶3 (three-key `\citep`) |
| 21 | Matched comparison on identical candidates: compiler and type-checker diagnostics, model without diagnostics, same model with diagnostics | §2.4 ¶3 |
| 22 | Complementarity requires common records | §2.4 ¶3 (added: explicit inferential reason, no new citation) |
| 23 | Revision evidence describes a compound protocol because feedback is not separated from further attempts | §2.4 ¶3 |
| 24 | Single gap statement: judging, specialization and feedback are established separately, not the candidate-level trade among failure interception, exact diagnosis, false alarms, specialization and static feedback on matched records | §2.4 ¶4 |
| 25 | Closing points to RQ1 (names the category, and accuses code that passes the tests) | §2.4 ¶4, last sentence |

Scope claims: nothing in this section reports a result of the present study, so no number was added or removed. The label-only ablation is no longer explained here; the authoritative statements remain `02_methodology.tex:164-166`, `05_results_rq2.tex:214`, `08_threats_to_validity.tex:28`.

## Redundancy removed

| Original location (baseline lines) | Problem | Action | Surviving location |
|---|---|---|---|
| 23-25 "This study adopts the outcome perspective for a different object" | repeated "this study differs" formula | rewritten as one contrast clause | §2.1 ¶1 |
| 31-35 "The question asked here is narrower... Instead of characterizing..." | second meta-difference formula in two paragraphs | deleted; replaced by two factual sentences | §2.1 ¶2 |
| 40-42 finite-oracle explanation (4 lines) | oracle limitation also in Methodology and RQ1 | compressed to one clause | §2.1 ¶3; full statement in Methodology + Threats |
| 53-58 delivery-contract mismatch and timeout reporting | label-subtype definitions owned by Methods | moved out; motivation only | `02_methodology.tex:64-89` |
| 66-70 "The present study differs in unit and comparison: it predicts..." | restates this section's methods after a citation | deleted | — |
| 85-91 Andriushchenko paragraph in §2.2 | duplicate of §2.3 treatment | merged into one clause in §2.2 ¶3; full treatment in §2.3 | §2.2 ¶3, §2.3 ¶1 |
| 93-98 "Two observations shape RQ1... RQ1 therefore measures reliability by failure category..." | mini-conclusion that restates the method and duplicates the §2.1 closing | deleted; one synthesis sentence on the class-specific error profile | §2.2 ¶3 |
| 102-108 "The setting differs from the one studied here in granularity, in the supervision signal..." | third "differs" scaffold | compressed to one comparative clause | §2.3 ¶1 |
| 113-117 "Their experiments establish... They do not evaluate... The citation therefore justifies a design choice..." | three-sentence scaffold around one claim | reduced to two sentences | §2.3 ¶2 |
| 119-125 full paragraph on the missing label-only variant | repeated limitation; guide places it in protocol + threats | one clause | Methodology, RQ2, Threats |
| 127-130 "Both lines of work above motivate evaluating... Those are empirical questions that RQ2 addresses." | redundant RQ pointer and summary | deleted; factual difference kept | §2.3 ¶2 |
| 169-184 grand synthesis (16 lines) re-describing the whole paper | duplicates Introduction and Conclusion | replaced by one gap sentence and one RQ1 sentence | §2.4 ¶4 |
| Recurring "This study differs...", "the question here is narrower", "The comparison is therefore..." | flagged constructions in directive C | all removed | — |

## Numbers and displays

- Prose numbers: none. A Related Work section here carries no quantitative result of the study, and none was added.
- Tables/figures: none in this file; nothing deleted, moved or altered. No floats are affected.
- Labels unchanged: `sec:background`, `sec:bg-taxonomies`, `sec:bg-judgment`, `sec:bg-specialization`, `sec:bg-feedback`. No other section references them (`grep` over `sqj/sections` and `main.tex`), so the cut cannot orphan a `\ref`.
- LaTeX: no em dash, no `\texttt`, no repository path. Standalone compile of the section (article + natbib wrapper in `/tmp`) exits 0 with zero errors; no new warnings are attributable to this file. A full `latexmk` was not run because parallel agents are editing other sections and the build writes shared artifacts.

## Second-pass self-critique after rereading guide and skills

1. **Over-cut that broke an argument.** The first pass reduced §2.3 to 147 words and, in doing so, deleted the sentence describing what the specialized detector is trained on. "No label-only variant was run" then had no referent: the reader could not tell what was combined. The related-work guide (§6) requires the implementation relationship to be stated briefly, and the argumentative-writing skill requires a claim's interpretation to survive without its display. Restored one sentence on execution-derived labels plus teacher explanations and the matched base model, and restored "line-level" for Andriushchenko so the granularity contrast is specific rather than gestural.
2. **Repetition surviving inside one subsection.** §2.2 ended up with two statements of the same lesson: "one accuracy value does not describe the risk of using the judge" and "the volume of detections alone does not say whether a validator is safe to use." That is exactly the mini-conclusion rhythm directive C asks to remove, and it read as a rewording rather than an argument. The weaker clause was deleted and replaced with the substantive Jin/Zhan point that the same candidate can receive a different verdict depending on the evidence supplied, which also motivates the matched comparisons later.
3. **Signpost formulas survived the first pass.** Three variants of the same move remained ("What specialization leaves unresolved", "The open question", "What remains open"), each ending a subsection. After rereading the skill's ban on "a sequence of repetitive mini-conclusions", §2.3 now closes on a factual difference ("Neither line evaluates category-level reliability on this task, or its recall on the least frequent classes"), and the only remaining forward-looking sentence is the single gap statement plus the RQ1 pointer. A fourth, smaller repair came from `proseqa_audit`: the connective "thus" in §2.2 was removed by rewriting the sentence.

## Style audit

`proseqa_audit` on the revised file: score 11/100, grade B (1,143 words by its tokenizer, 55 sentences, 22 paragraphs, CV 0.552, no intensifiers, hedge density 0.9/1k).
One real hit was fixed: the connective `thus` (rewritten).
Seven "empirical claim without evidence" flags remain and are false positives for this section: the auditor reports "citacoes 0" although the source contains 17 `\cite` commands, and its TeX extraction drops author-year citation macros. Each flagged sentence was checked by hand and carries its citation: `dou2026wrongcode` (absence claim about that work), `liu2024evalperf`/`huang2024effibench`, `kowalczuk2027codetrans`, `andriushchenko2026efficient` (twice, including the interpretive sentence about the direction of specialization), `chen2024selfdebug`, and one design claim ("a loop that improves its output does not identify feedback as the cause") that is an inference, not an empirical result. No sentence was rewritten to satisfy the detector.

## Cross-file requests and factual blockers

1. **Introduction gap wording.** `00_introduction.tex:40-49` already contains the full gap statement with nearly the same five terms. §2.4 now states it once, more compactly. Request: keep the Introduction version as the authoritative long form and do not let a later pass re-expand §2 into a second synthesis; the two must not share a verbatim sentence.
2. **Label-subtype authority.** §2.1 no longer defines delivery-contract mismatch or timeout; `02_methodology.tex:64-65` and `:82-89` are now the only definitions, and `:102-107` owns extraction. Request: confirm Methods does not lean on a Related Work definition (no `sec:bg-*` reference exists today).
3. **Finite-oracle clause.** One clause is deliberately kept in §2.1 although Methodology and RQ1 also qualify the oracle. If the master review wants it single-sourced, remove it from Methodology or here, not both.
4. **RQ numbering.** Edits assume the `sqj` numbering (RQ1 detection, RQ2 specialization, RQ3 static analysis and feedback), confirmed in `00_introduction.tex:58-68` and `03-related-work-guide.md:34-36`. This differs from the `article/` numbering described in `AGENTS.md`. Request: no cross-manuscript harmonization without an explicit decision.
5. **Compilation ownership.** I did not run the manuscript build (`latexmk`) or the project gates, because `main.pdf`/`main.aux` are shared artifacts while other section agents are active. Request: main agent compiles, checks the page count, and reruns `checkcites` after integration.
6. **Not a blocker, recorded for the master report.** `proseqa_audit` cannot see author-year citations in TeX output; its evidence flags in a Related Work section should not be treated as missing support.

## Deliverable status

Edited file compiles standalone, keeps all 15 citation keys and all 5 labels, adds no claim, no number, no table, no figure. Blockers for this file: none.
