# Section Revision Report: Threats to Validity + Conclusion

Owner: `conc-concl`
Owned source files:
- `sqj/sections/08_threats_to_validity.tex`
- `sqj/sections/09_conclusion.tex`

Skills and guides actually read before editing:
- `sqj/guia/18-parallel-manuscript-concision-review-guide.md` (sections 0-2, 4, directives H-I, section 8 deliverables)
- `sqj/guia/15-conclusion-and-future-work-writing-guide.md` (architecture, Future Work, style rules, extent)
- `sqj/guia/14-threats-to-validity-writing-guide.md`
- `sqj/guia/03-writing-contract.md` (evidence contract, punctuation, hedge, paragraph rules)
- installed skill `scientific-argumentative-writing` (`/home/rublima/.agents/skills/scientific-argumentative-writing`)
- installed skill `latex-anti-slop` (`/home/rublima/.agents/skills/latex-anti-slop`)
- `sqj/review_reports/EVIDENCE_REGISTRY.md`
- read-only: `sqj/sections/00_introduction.tex`, bounded answers at the end of `04_results_rq1.tex`, `05_results_rq2.tex`, `06_results_rq3.tex`, plus `sqj/main.tex` inclusion map

Baseline words (method: `detex <file> | wc -w`, which removes comments and LaTeX commands; this is the same method used for the after counts):
- `09_conclusion.tex`: 1,128 total = 775 six-paragraph Conclusion + 353 Future Work.
- `08_threats_to_validity.tex`: 314 = 3 title words + 311 prose.

The task brief quoted ~986 words for the Conclusion. The file I received measured 1,128 with `detex`; I report both so the discrepancy is visible rather than hidden. Under the brief's baseline the delivered text is a 29% cut; under my measured baseline it is a 38% cut.

Revised words:
- `09_conclusion.tex`: 700 total = 447 six-paragraph Conclusion + 253 Future Work (−38.0% overall; Conclusion paragraphs −42.3%; Future Work −28.3%).
- `08_threats_to_validity.tex`: 268 (−14.6%).

Structure preserved: exactly six Conclusion paragraphs and three Future Work paragraphs; exactly three labeled Threats paragraphs (Construct, Internal, External) under one `\section`; labels `sec:conclusion`, `sec:future-work`, `sec:threats` unchanged; no citations, no em dash, no `\texttt`, no repository paths, no display or table reference added or removed.

## Claim and evidence preservation

Conclusion:
- Direct answer (informative signals, not standalone correctness gates) survives in paragraph 1, including the "profile of decisions under a particular oracle and prompt" formulation.
- RQ1: always-Correct floor, most detectors below it, Runtime blindness, alert versus diagnosis, and erroneous unanimity survive in paragraph 2. The 72.41% and 900/1,243 figures were removed because Table 6 and the Introduction already carry them; the sentence now states the floor relation without the percentage.
- RQ2: agreement up with false alarms down while missed failures rise; correction direction (alarms removed from passing programs, very few missed failures recovered); two checkpoints below the silent floor; selection as an operating-policy decision. All survive in paragraph 3 without the counts (Table 8, Table 9, Figure 3).
- RQ3: Pyright catches few Runtime failures and false-alarms; fixed union buys little recall at the cost of false alarms; sign of the effect follows diagnostic relevance (compile on Syntax versus unsupported Pyright Runtime); revision net positive within its cohorts but static-clean candidates can still fail functional tests. Survive in paragraph 4; the conditional counts (170/1, 1/136) and the paired ledger (1,631/1,896) remain in Results.
- Cross-RQ synthesis survives in paragraph 5 as the four observed shifts plus the estimand list; it is tied to the observed comparisons, not to a generic "accuracy is insufficient" statement.
- Implications survive in paragraph 6: triage rather than certificate; report failure releases and unsupported rejections separately; scope of compiler/Pyright evidence; independent functional check after autonomous revision; explicit "implications, not deployments" boundary.
- Future Work: repository-level context (dependencies, configuration, multiple files, internal APIs, integration tests; snippet versus retrieved versus verified sufficient context; control of context and environment); controlled attribution (bundled diagnostics, no iteration-without-tools arm, equal budgets, compiler-only, Pyright-only, combined static, executable-test feedback, final functional outcomes and cost); specialization and selective validation (no label-only or rationale-only arm, shared false decisions, label-only versus label-plus-rationale, alternative objectives or sampling, abstention, execution on demand, corroboration, released incorrect candidates versus added burden).

Threats:
- Construct: fixed prompts and one protocol; finite oracle and parsing/compilation labels; composite Syntax (grammar plus output contract) and Runtime (exceptions plus timeouts); an unexposed fault can survive as Correct; raw generation versus normalized scoring retained as is.
- Internal: quantization and backend differences; one sample per task and model, reruns are not replications; one model family, four retained checkpoints; teacher rationales not verified truth; no label-only or rationale-only ablation, so differences attach to the bundled procedure; Pyright reports classes of possible failure, not execution outcomes; no matched iteration-without-tools control; some benchmark tasks unavailable.
- External: function-level Python in HumanEval+ and MBPP+, not repositories, other languages, or deployed workflows; paired comparisons with fixed complexity do not extend to systems with dependencies and build environments; parameter count does not determine behavior.

## Redundancy removed

| Original location | Problem | Action | Surviving location |
|---|---|---|---|
| Conclusion ¶2 | Re-narrated the always-Correct floor (900/1,243, 72.41%), Runtime ceiling (26/79), unnamed positives (32/79) and the self-detection gap (5.19 pp) | Replaced with the floor relation, Runtime blindness and unanimity in words | Table 6, Table 7, Figures 1-2, Results RQ1, Introduction |
| Conclusion ¶3 | Re-narrated every RQ2 count (575→971, 46.26→78.12%, 556→130, 24→95, 93.0→72.3%, 433/33/3, 5/76, 95 versus 65) | Kept only the direction of each shift and "two checkpoints below the floor" | Table 8, Table 9, Figure 3, Results RQ2 |
| Conclusion ¶4 | Re-narrated RQ3 counts (7/79 and 20/1,164; 0.712→0.722; +6.3; 24,835 pairs; 1,631/1,896; 1,639/831; 170/1 and 1/136; 472/255 and 533/145) | Kept the direction, the relevance condition and "net positive within cohorts" | Tables 11-12, Figure 4, Results RQ3 |
| Conclusion Future Work ¶3 | Repeated the RQ2 base/checkpoint counts (556 to 130-279 of 900; 24 to 65-106 of 343) at the start of a future-work paragraph | Removed; the paragraph now argues from the unresolved supervision question | Results RQ2, Table 8 |
| Conclusion ¶6 and ¶1 | "Not a gate" and "not an acceptance certificate" said twice | ¶1 keeps the answer, ¶6 keeps the design consequence and adds the reporting and re-check implications | Conclusion ¶1 and ¶6 |
| Threats, all paragraphs | Protocol re-description and duplicated caveats (three overlapping sentences on builds of the oracle and prompts) | Compressed to one sentence per threat; each threat stated once | Threats, own paragraph |
| Threats construct | "input while the oracle scored normalized code ... rather than a property of the model" (two clauses with the same content) | One clause, wording kept neutral about cause | Threats construct; RQ3 and Methods untouched |

## Numbers and displays

Retained decisive prose numbers in the Conclusion (all pre-existing; none invented):
- "eleven of fourteen general-purpose detectors" and "four failing candidates approved by every detector": these two carry the floor and the erroneous-unanimity argument, which is otherwise only visual in Figure 1. They are written as words so the paragraph does not read as a table recap.
- "two checkpoints remain below the silent floor": without it, the claim that agreement and coverage rank checkpoints differently is unsupported in prose.

No digits remain in the Conclusion or Threats. No table, figure, caption, or reference was changed. Proposed display changes: none.

## Second-pass self-critique after rereading guide and skills

1. First pass kept "eleven of fourteen" as a number without the floor percentage that makes it meaningful, which the numeric-necessity test in guide 18 §1 forbids ("a number must make a contrast interpretable"). Repair: the sentence now resolves "below it" to the always-Correct rule inside the same sentence, so the contrast is self-contained, and the percentage stays in Table 6 and the Introduction. The residual risk is that a reader who wants the floor value must consult the table; that is the intended division of labour between prose and display.

2. A first compression of the Threats construct paragraph ended with "part of the Syntax boundary is a pipeline artifact". Rereading guide 18 directive H (address raw versus normalized only after checking source evidence; do not harmonize) showed that "artifact" asserts a cause the blocked evidence cannot settle. Repair: reverted to the neutral "reflects that pipeline difference", which documents the boundary without deciding it. The Methods/RQ3 contradiction remains open.

3. The Future Work third paragraph lost the original closing caution "not to assume that a confidence score is calibrated". After rereading guide 15 §5 (do not imply calibrated confidence) I verified that no surviving sentence claims calibration and that abstention, execution on demand and corroboration are framed as policies to evaluate. The explicit caution is nevertheless gone; restoring it costs about nine words, which would put the file at 709. I left it out to hold the 640-700 target and flag the trade here.

## Cross-file requests and factual blockers

- Introduction: it still previews most of the numeric evidence that was removed here (72.41%, 95 of 343, 1,631 corrections against 1,896 regressions). With the Conclusion now number-light, the Introduction's preview is the remaining duplication with Results; the introduction editor may wish to keep the floor and at most one further anchor.
- Results RQ1: keep the 11/14 count (Table 6 or Figure 2) and the "four failing candidates approved by every detector" observation visible, since the Conclusion now cites both in words.
- Results RQ2: keep "two checkpoints below the 72.41% floor" visible in Table 8, since the Conclusion asserts it without digits.
- Results RQ3: keep the conditional contrasts (170 corrections against one regression for compile on a Syntax candidate; one correction against 136 regressions for an unsupported Pyright Runtime warning) in prose or a table, since the Conclusion states only the direction.
- Factual blockers remain unresolved and were not edited through: (1) Methods says the detector receives normalized code while Threats and RQ3 say raw generation; the Threats sentence is unchanged in substance and neutral in wording; (2) temperature 0.0 versus 1.0 for the detection corpus; (3) hosted MiMo V2.5 versus V2.6. No number, unit, denominator, label, model name, caption meaning or citation was changed in either file.

Verification run: `detex` counts, `chktex -q` on both files (no findings), brace balance, paragraph count (9 conclusion paragraphs, 3 threats paragraphs), line length ≤80, no em/en dash, no `\texttt`, no `\cite`, no repository path. `proseqa_audit` scored 11/100 (Conclusion) and 18/100 (Threats); the only evidence flags were two synthesis sentences whose support is the preceding evidence and a word-form count that the checker does not read as a number.
