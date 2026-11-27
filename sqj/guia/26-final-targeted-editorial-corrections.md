# Guide 26 — Final Targeted Editorial Corrections

## 1. Scope and precedence

Apply this checklist once to the current SQJ LaTeX manuscript corresponding to `main(9).pdf` (17 pages, including author metadata and declarations). This is the final copy-editing and submission-preparation pass, not a new research task. It supersedes Guide 25 only where the present instructions differ, particularly the statistical presentation and the narrowly authorized transition-count check.

Preserve the title, three research questions, eight tables, two figures, author-confirmed declarations, existing concise structure and all validated scientific results. Do not revert to `main(7).pdf` or the original JSERD manuscript. Keep the Springer Nature template and the author's maximum of 18 pages including references and declarations. Aim to eliminate the nearly empty final page through ordinary prose and bibliography cleanup, not altered margins, font sizes or artificial spacing.

The only permitted analytical operation is a bounded reconciliation of the disputed Weighted Macro-F1 transition count using existing stored predictions, if documentary inspection alone is insufficient. No new inference, training, benchmark execution, candidate compilation, Pyright execution, bootstrap, metric search, broad audit or exploration agent. LaTeX compilation is allowed. Do not reintroduce the previously excluded benchmark-specific discussion.

### Evidence sources (read only)

- `main(9).pdf` and its current LaTeX sources; page numbers below refer to this PDF.
- `Review Assessment.md` and Guides 10, 24 and 25.
- `analysis/supervisor_feedback_corrections/writing_handoff_corrected.md`, `06-INDEPENDENT-VERIFICATION.md` and `tables/` (portable archive `supervisor_feedback_corrections_2026-11-25.zip`).
- `analysis/supervisor_feedback_existing_data/02-COHORT-SCORING-CONTRACT.md` and existing analysis/replication records, only as needed to establish the scoring convention or documented provenance.

Do not use an obsolete handoff to overwrite a corrected result. If a nonessential detail cannot be confirmed immediately, omit or qualify it rather than reopening the investigation.

## 2. Verify the disputed 51 versus 39 in Table 6

**Location:** p. 10, Table 6, Weighted Macro-F1 row; associated discussion on p. 9.

The corrected CSV `tables/rq2_transitions_both_conventions.csv` explicitly reports the following for both `set_alert` and `binary_alert`:

| Checkpoint | Both exact | Corrected exact | Regressed exact | Both wrong | New failure alerts | Lost failure alerts | False alarms added | False alarms removed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weighted Macro-F1 | 508 | 407 | 67 | 261 | 10 | 51 | 25 | 364 |

Guide 10 distinguishes **39** failures within exact-set regressions from **51** failing candidates that lose a binary alert. Likewise, Accuracy-oriented has 60 versus 76 under the respective definitions. These are different events, not competing estimates of one metric.

Perform the following bounded check before editing:

1. Read the original transition table/records supporting Guide 10 and the corrected CSV. Inspect the definition in `scripts/01_corrected_analyses.py` (`if ya: ... lost_alerts += (ba and not pa)`). Confirm that the manuscript column denotes binary alerts on reference-failing candidates, not exact-set regressions.
2. Reconcile the existing marginal counts in Table 5: base catches 319 failures, Weighted catches 278, and 10 newly gain alerts. Therefore `319 + 10 - 51 = 278`. Substituting 39 would produce 290 and contradict the frozen marginals. For Accuracy-oriented, `319 + 5 - 76 = 248`.
3. If needed, perform one read-only recount of these two transition types from existing matched candidate predictions, using the full task-and-generator candidate key, the same 343 reference-failing candidates and the frozen aggregation convention. Never execute candidate code. Do not expand the check to other endpoints.
4. If the records agree with the above, restore **51** in the Lost alerts column and retain **39** only if explicitly described as the exact-set regression subset (not the total binary losses). Make the distinction equally clear for 60 and 76. If the 39 subset cannot be confirmed, omit that optional sentence; keep the validated binary count. Restore a compact Table 6 note distinguishing exact-set transitions from binary-alert transitions. Retain 340 cleared false alarms for Balanced accuracy.
5. If genuinely contradictory source records remain, report the exact discrepancy to the author in the final short report; do not choose a number by intuition or initiate a new audit. The prior corrected CSV is the default authority for the binary column.

Record the consulted artifact, definition and reconciliation in two or three lines of the final report. No new evidence package or separate exploration stage.

## 3. Statistical presentation — keep it selective

The author explicitly prefers argumentative scientific prose rather than a catalogue of percentages and intervals. Preserve the current simplified Tables 4 and 5 and the CI-free abstract and introduction. Do not restore marginal confidence intervals throughout the text or add new analyses.

### 3.1 Main text and tables

- Remove the remaining marginal interval for the always-Correct prevalence (72.4%, 66.0–78.3) from the RQ1 prose. The observed 900/1,243 is sufficient for that descriptive point. Retain its full uncertainty in the supplementary evidence.
- Retain existing paired contrasts that materially support interpretation: Muse and Gemma 31B against always-Correct; self-detection versus peers; accuracy-oriented exact-set improvement and recall loss; the two leading checkpoints' informedness gains; feedback differences; and the within-protocol revision intervals in Table 8. Do not repeat them in the conclusion.
- Keep the rounded point-estimate-only Table 4 and Table 5. Restore binary failure-alert recall to Table 4 using the existing verified results (`rq1_metrics_ci.csv` and frozen metrics), since detection versus diagnosis is a central distinction. If necessary, use compact headers and explain denominators in the note. No need for additional marginal intervals or a new main-text table.
- The supervisor explicitly requested CIs for Table 4. Meet the substance of this request by supplying the existing full uncertainty table as a supplementary table/file and citing its actual location in the main text. Include the already calculated exact-set/alert precision intervals and any other available verified metrics, not invented or newly calculated ones. Do not claim supplementary availability until the file is packaged and accessible. Retain the existing paired baseline contrasts in the prose.
- Remove the inaccurate sentence on p. 9 that Table 5 contains task-clustered intervals for informedness. Table 5 reports point estimates; selected paired differences and their intervals appear in the prose. Define J (binary informedness = alert recall minus false-alarm rate). Always-Correct precision is undefined; J is zero.
- Replace `the intervals overlap at the top of the roster` with a direct description of the existing paired comparisons and the absence of a demonstrated universal ranking. Overlap of separate marginal intervals is not a valid test of a paired difference.
- For the balanced checkpoints, keep the concise interpretation: the Balanced Macro-F1 gain is not clearly established; Balanced accuracy is borderline and sensitive to resampling seed. Full values remain in the supplement. No need to print both sets of limits again.

### 3.2 Methodology and resampling

**Author instruction:** do not explicitly report the 2,000 feedback resampling draws in the manuscript. Keep the count and seeds in the existing analysis scripts and supplementary documentation for reproducibility. Do not imply all analyses use 10,000 draws. For example:

> Uncertainty is estimated using percentile 95% bootstrap confidence intervals. For detector comparisons, tasks are resampled with replacement and all candidates of a sampled task are kept together; paired contrasts use the same resampled tasks. The exploratory RQ1 and RQ2 analyses use 10,000 draws. Feedback intervals additionally resample detector conditions. Resampling settings and implementation details are available in the replication package.

Adapt this wording to the actual records. Historical self-detection and revision intervals retain their original provenance; avoid claiming they use the same number of draws. Explain the clustering, pairing and handling of undefined ratios accurately. Do not mention the feedback draw count in main-text tables, captions or notes. Preserve the existing seed-sensitivity caveat for feedback FPR; the original exact-set interval includes zero and the recall gain is supported. No new statistical test or bootstrap is authorized.

## 4. Correct measurement and protocol descriptions

### 4.1 Aggregation (pp. 4–5)

The current text incorrectly presents direct binary majority as the universal RQ1/RQ2 rule. Use the frozen scoring contract:

- RQ1/RQ2 exact-set predictions: per-label majority (at least two of three stored predictions include the label).
- Main detector tables: alert presence is derived from the resulting majority label set. Direct majority of individual binary alerts is a distinct historical convention used where specifically documented, including the historical unanimity count. Nine of 24,860 aggregated cells differ; these have empty majority label sets despite nonempty individual sets. Do not silently recompute or merge historical conventions. The RQ2 transition table agrees under both.
- RQ3 feedback: whole-set majority for the no-feedback baseline, single stored response for the feedback condition. Exclude 19 three-distinct-set ties and six missing feedback responses, leaving 24,835 paired cells. Retain the single-response sensitivity across indices 0/1/2 and the all-available 24,854-pair comparison.
- Do not imply that detector calls were supplied with the three teacher rationales. The detector receives task and stored candidate response; the rationale-expanded records organize training/repeated judgments, not additional inference evidence.

### 4.2 Feedback setup (p. 7)

Replace `Each detector judged a candidate once without tools and once with ...` with a concise description of the actual aggregated baseline and single feedback judgment. State that single-response sensitivity was retrospective. Avoid asserting the comparison isolates the causal effect of diagnostics: the added block also contains instructions about diagnostic reliability.

### 4.3 Invalid output and Runtime-only breakdown (p. 8)

Replace the assertion that no detector produced invalid or empty responses with the documented distinction: no stored individual prediction had an empty label set, but 18 historical inference-error-flagged records carried nonempty predictions and nine per-label aggregates were empty. Six feedback responses are missing; 19 whole-set ties are separate from malformed responses. Canonical invalid-output flags were zero; do not infer all calls succeeded. If mentioning the 13 Correct-plus-error contradictions, state the aggregate denominator and retain the historical scoring policy. Full details belong in the replication package, not another large table.

Describe the 756 Runtime-only judgments directly: 147 included Runtime, 435 Functional without Runtime, 152 only Correct, 20 Syntax, and two empty **aggregated predictions**. Remove the redundant reference to `the earlier 734`. Preserve 91/100 exact unanimous sets and the two binary conventions (97 all-alert / 83 failing under alert-of-set; 98 / 84 historical binary majority; 69 all-silent / 65 correct). Do not claim that unanimous correctness is guaranteed or that agreement has no evidential value.

### 4.4 Training provenance and teacher evidence (p. 6)

The present manuscript correctly restores local records for all four checkpoints. Preserve that correction and validation values. Restore the compact context `54 recorded trials across three databases and four studies` (41 complete, 9 pruned, 1 failed, 3 marked running); the IDs 15, 28, 17 and 1 are database trial IDs, not necessarily zero-based Optuna trial numbers. Avoid implying four independent replications. Keep the hyperparameter table.

Fix `Training pair a candidate` to `Training examples pair a candidate`. Restore the documented reference-derived evidence given to teachers (as applicable: compiler details, exceptions, failing input and expected/observed outputs), distinguishing these from direct access to the entire test suite and from detector inputs. Preserve the label-only/rationale-only ablation limitation. Recover previously documented Python/Pyright versions, split seed/grouped allocation and JSON schema in short prose only if missing and immediately supported by existing records (no investigation into new settings).

## 5. Scientific interpretation and academic style

Make only the following localized changes across abstract, introduction, results, threats and conclusion. Keep the numerical evidence and current RQs.

| Current issue | Required correction |
|---|---|
| `not because format handling improves` and `a formatting explanation accounts for a minority` (p. 9; related sentence in Threats p. 13) | Report that most of the net false-alarm reduction occurs among Functional-only predictions (445 to 118), rather than Syntax-only (33 to 7). The influence of response formatting cannot be isolated. Predicted category is not evidence of mechanism. |
| `moves along the ... frontier` (pp. 3, 9) | Use `changes the observed operating point` or `different observed recall–false-alarm trade-offs`. No established optimal frontier or full ROC analysis. |
| `The shift is not an artifact ...` (p. 11) | State that the direction persisted under single-response aggregation at all three indices. This is a robustness check, not elimination of all confounds. |
| `part of the harm is attributable to` / `regressions trace to warnings` (pp. 12–13) | State that regressions occurred in cases involving diagnostics unsupported by the Runtime reference, including cases with missing harness context. The effect of supplying imports was not tested. Do not assert causal attribution. |
| `without improving exact agreement` / `does not make exact diagnosis better` | Describe a negative observed estimate with an interval including zero; no clear improvement or deterioration established. Do not claim equivalence or absence of effect. |
| `static feedback is not a free improvement` (abstract) | Replace with a precise synthesis: higher observed alert recall did not establish a gain in exact agreement. Keep abstract concise, without CIs. |
| Informedness interpreted as general discrimination | Add one concise Threats sentence: observed informedness improvements do not establish discrimination across alternative thresholds. Do not add curves or tests. |
| Unmeasured review burden or deployment usefulness | Avoid claims that false alarms necessarily overwhelm a queue or that a particular checkpoint is operationally optimal. Discuss hypothetical costs and potential triage implications, not measured savings. |
| Motivation for pre-test validation | Add a short sentence explaining candidate triage when test outcomes are unavailable, and that SLM judgments complement rather than replace accessible execution-based checks. |

Preserve the existing substantive positive findings of specialization, with the recall loss, and the complementary role of revision. Preserve limits of the finite oracle, composite Syntax, unknown test inputs, task-disjoint split versus pretraining exposure, heterogeneous model settings, absent training ablations, Pyright context, aggregation, extraction drift, stopping rules and absent iteration-only control. Do not add more threats merely for completeness.

Remove process-facing phrasing (`earlier 734`, `earlier reading`, `added for this revision`, `post-review complements`, `Phase 5`, `frozen artifact`, `the full grid is not reproduced here`, `the manuscript does not redefine them`). Keep accurate terms such as historical extraction, stored predictions, retrospective analysis and exploratory analysis. Retain any genuinely relevant provenance; do not conceal that analyses were exploratory. Use ordinary paragraphs, no new subsections or repeated caveats. Avoid em dashes. Prefer arguments supported by selected evidence, not prose that recites every number in the table. No whole-section rewrite.

## 6. Compact presentation and reference fixes

- Define remaining abbreviations where they first appear: confidence interval (CI), large language model (LLM), true positive (TP), false positive (FP), true negative (TN), false negative (FN), false-positive rate (FPR), low-rank adaptation (LoRA) and any other actually used shorthand. Do not introduce unused acronyms. CI is no longer needed in the abstract because it contains no intervals.
- Table 4: keep denominators and general/hosted distinction; include the binary recall column as noted above. Table 6: separate exact and binary event definitions in the note. Table 7: preserve mean-of-ratios precision explanation and replace internal `Phase 5` with historical compilation signal. Table 8: preserve interval and retrospective outcome note; avoid repeating the entire row in prose.
- Keep compilation described as source compilability, not import availability. The correction is already present in the current Related Work; do not revert it.
- Confirm Qwen 3.8 27B and MiMo V2.6 Flash(-RL) citations against already documented checkpoint/endpoint identities; do not assert an unverified variant match. If precise mapping is unavailable, use an accurate family-level citation and identify the stored configuration without guessing. Keep Kowalczuk's official volume year if confirmed. Do not start a broad literature audit.
- Preserve the existing eight tables and two figures, legibility, author-date citations and concise table notes. Remove redundant DOI/URL duplication where the bibliography style permits, without deleting bibliographic identifiers or inventing metadata. Page 17 currently contains only the final DOI; recover space by eliminating repetitions and fixing natural bibliography flow. Sixteen pages is desirable, not mandatory; 17 complete pages is acceptable, and 18 is the upper author limit.

## 7. Submission checklist — confirm, do not rewrite

The present PDF already contains the author list, affiliation, corresponding email, ORCID and Statements and Declarations (funding, competing interests, contributions, data/code availability, ethics/consent and AI disclosure). Preserve them unless the authors supply a correction. Do not regenerate declarations or invent missing information. Check author approval, attribution of the ORCID to its actual owner, and consistency with submission metadata. Verify that the AI statement reflects actual assistance and author responsibility; do not remove a reportable disclosure merely to reduce space.

- [ ] Confirm the actual public GitHub link and a stable release/commit, with the corrected evidence, supplementary statistical tables and reproduction instructions. Verify links and access; never claim unpublished artifacts are accessible. Include actual data/code licenses or restrictions where applicable. Preserve original records and distinguish obsolete from corrected derived outputs.
- [ ] Keep abstract 150–250 words, six keywords, two-level numbered headings, author-date citations, legible figures/tables and declarations before references. No citations in the abstract or conclusion. Do not change the title or RQs.
- [ ] Recompile with the existing Springer Nature LaTeX configuration. Confirm zero compilation errors, undefined citations/references or visible overflow; inspect the final pages and figures. Check the 18-page author limit including declarations and references. No font/margin tricks.
- [ ] Update the existing editable source bundle and supplemental files. Confirm the official submission target and portal requirements using Guide 25 and the journal instructions: https://link.springer.com/journal/11219/submission-guidelines and https://link.springer.com/collections/fhbcieibih. The 18-page limit is an author preference, not a stated journal rule. Do not submit without authorization.

## 8. Deliver and stop

Deliver the final PDF, updated editable source bundle and supplement/repository reference, with a short closure report covering only the disputed transition count and source, completion of the listed edits, actual remaining author-dependent blockers, and final compilation/page count. No new research reports, new experiments, additional statistical analyses or further guides. If an optional result remains unsupported, omit or qualify it rather than starting another investigation. The scientific phase remains closed.
