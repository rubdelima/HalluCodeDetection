# Guide 24 — Final Scientific Writing and SQJ Submission Closure

## 0. Binding scope: final writing pass only

The author has closed evidence exploration and experimental work. This guide is the final instruction for the writing agent, superseding Guide 23's exploration and verification stages and all earlier open-ended revision requests. Use the existing 15-page manuscript as the working version and the preserved pre-Guide-23 manuscript as a reference for restoring accidentally lost content. Do not start from scratch.

Apply the demonstrated numerical corrections explicitly listed below when the author sends this guide for execution. Preserve all original experimental records, labels, predictions, cohorts, checkpoints, source datasets, and historical outcomes. Only correct manuscript transcription errors and replace demonstrably erroneous derived statistics with the supplied corrected values. Do not reinterpret this permission as permission to recompute anything else.

**No further exploration, statistical calculations, bootstrap runs, model inference, candidate execution, compiler/Pyright/EvalPlus runs, training, ablations, or new experiments.** Do not delegate any further task to an exploration or verification agent. Ordinary LaTeX compilation and textual/visual submission checks are permitted. Read the already delivered tables, reports, and scripts only as documentary evidence, not as an invitation to execute them. If a supplementary result is unsupported or ambiguous, omit it or narrow the claim. Record the limitation briefly if scientifically material. Do not stop the writing pass or request another investigation.

Complete the scientific manuscript now, even if author-specific metadata remains outstanding. Do not invent author information. The only acceptable remaining submission blocker is genuinely missing author-confirmed information or source files. Do not label a manuscript with placeholders as submission-ready.

## 1. Evidence precedence

Use these local sources, in descending precedence for the matters they cover:

1. `analysis/supervisor_feedback_corrections/writing_handoff_corrected.md` and its `tables/`, `06-INDEPENDENT-VERIFICATION.md`, `discrepancy_ledger.csv` and `verification/ci_checks.csv`. The portable archive is `supervisor_feedback_corrections_2026-11-25.zip`, SHA-256 `4934ad4eb02a98ab4be986397ae3345fee4c061ab1e95c5b62c8e6ad9083dcbc`.
2. `analysis/supervisor_feedback_existing_data/` from Guide 23 for validated findings not superseded by the correction package (including the original false-alarm category decomposition, exact-label transition details, and the response ledger).
3. The preserved pre-revision manuscript and previous methodological audit for unchanged historical results, definitions, and protocol details.
4. `Review Assessment.md` and the author's approved editorial decisions for presentation and scope, not as sources of experimental numbers.

The correction archive confirms the original manuscript was not edited by the final analytical pass. Its independent report verifies 20 selected interval checks with separate implementation and seed; this is not a claim that every conceivable analysis has been verified. Do not cite internal guides or audit files as scholarly references.

## 2. Central thesis and scientific framing

Keep the title and the three research questions. Define reliability operationally as agreement with execution-derived reference outcomes, including failure interception, category diagnosis, and unsupported alerts. It is not a claim of software-system reliability, universal correctness, or run-to-run reproducibility.

The unifying thesis is that exact-set accuracy alone does not characterize the reliability of code-validation judgments. Specialization can improve exact agreement, precision, and informedness at evaluated operating points while reducing failure recall. Static diagnostics can complement or mislead detection; acting on such evidence in revision is a related but separate evaluation.

Explain the application as prospective triage before reference test outcomes are available to the detector, not as a replacement for accessible, inexpensive tests. EvalPlus is the evaluation reference, not an argument that model inference is cheaper. No latency, operational cost, computational efficiency, or deployment benefit was measured. State the gap in empirical knowledge about these decisions, rather than claiming novelty merely from combining previously studied techniques.

Use SLM as the study's operational designation for 14 general-purpose local configurations with reported parameter counts up to 35B. The two larger hosted models are comparison points, not a controlled study of scale. Do not infer superiority due to size or efficiency.

Avoid absolute claims that model agreement is no evidence of correctness, that specialization does not improve reliability, or that detecting and repairing require different evidence. Say instead that agreement does not guarantee correctness; improvements differ across metrics; and clearing static warnings does not establish functional correctness.

## 3. Structure and length

Keep the existing simplified structure, with no third-level headings in Results:

1. Introduction
2. Background and Related Work (up to three substantive subsections)
3. Methodology (research design, reference outcomes, evaluation/statistics)
4. Experimental Setup (models, dataset/detection, training, static tools/revision)
5. Results and Discussion (one subsection for each RQ only)
6. Threats to Validity
7. Conclusion (integrate a short future-work paragraph if needed)
Statements and Declarations
References

Do not restore one-paragraph subsections, bold mini-headings that replace every removed heading, or repetitive "bounded answer" paragraphs. Retain the title, three RQs, current template and geometry, eight tables and two figures where practical. Do not add figures just to display auxiliary metrics. Keep figure widths at one column where readable. Restore substantive evidence lost during the Guide 23 rewrite, especially the self-detection result and a small number of illustrative cases, within continuous prose.

The current 15-page layout provides room to restore important evidence and add declarations. Aim for 16–18 pages including references and declarations; 18 is an author target, not a journal-imposed limit. Do not fill pages artificially or reduce font, margins, or spacing. If necessary, remove redundant related-work summaries, repeated caveats, and repeated conclusions before cutting methodological information.

Use direct academic English, concrete subjects and verbs, no em dashes, no generic claims about the benefits of AI. Keep the abstract 150–250 words, six keywords, and a concise conclusion.

## 4. Restore the verified methodological contract

- 563 Python tasks, 6,193 one-shot candidates (11 generators), 18,579 candidate-rationale records. Task-disjoint split: 366/84/113 tasks, 12,078/2,772/3,729 rationale records. Held-out 1,243 candidates: 900 reference-correct, 343 failing; 17 Syntax, 79 Runtime, 272 Functional; 25 Runtime+Functional.
- Four parent labels: Syntax, Runtime, Functional, Correct. They describe observed outcomes rather than root causes. Syntax is the historical composite of grammar and certain delivery/extraction failures, including no usable code; do not equate every extraction failure with invalid Python grammar. Runtime includes exceptions and timeouts. Runtime and Functional can co-occur across inputs. Correct is relative to the available tests, not universal semantic correctness.
- Table 1 and text: 30-second limit per execution process started by the harness, NOT per individual test. Compilation checks normalized Python source; it does not execute imports or verify import availability. Distinguish static compilation from Pyright diagnostics.
- The detector sees task specification and raw stored response; the oracle evaluates recovered/normalized code, without logic repair. Teacher rationales receive reference-derived evidence including compiler information, exceptions, failing inputs, and expected/observed outputs; detectors do not receive oracle outcomes during inference. Rationales are not independently verified ground truth.
- Initial dataset generation temperature 1.0; rationale, detection, feedback and revision 0.0. Quantization, backend, and reasoning settings are configuration-dependent. Do not claim identical hardware or causal architecture comparisons.
- Explain the actual scoring conventions, not an invented universal rule. RQ1/RQ2 exact sets use per-label majority over three stored responses. Table 4 alert is the presence of an error label in that aggregate. Historical binary-majority results may differ; state their convention wherever used. RQ3 original no-feedback baseline uses whole-set majority of three responses; feedback uses one response; 19 ties and six missing feedback responses were excluded. Single-response sensitivity is a separate analysis, not a change to the original protocol.
- Across 74,580 stored individual predictions there are zero empty sets and zero flagged malformed outputs in the canonical records; do not infer that no inference failures occurred. Across 24,860 aggregates there are nine empty per-label sets and 13 Correct+error contradictions. The nine empty aggregates explain the difference between direct binary majority and alert-of-set. Historical 18 error-flagged rows contain nonempty predictions; six feedback responses are missing. Do not recode, discard, or silently unify these records. Keep detailed reconciliation in the evidence package if space is limited.
- Define the statistical estimands and denominators. Task-clustered 95% percentile bootstrap for new marginal/paired RQ1/RQ2 estimates (10,000 draws; 113 tasks); feedback uses two-way task/detector resampling (2,000 draws). Main seed 20261125, independent 777. Report intervals from the corrected main tables, with boundary-sensitive results identified. Retain the existing revision and self-detection interval provenance; do not assert every historical analysis used these seeds or draw counts. Comparisons are exploratory; do not claim multiplicity-adjusted inference. Fixed evaluated detector roster, not a probability sample of all models.
- Keep the actual revision protocols: One-shot Generation is separate; Single-agent Revision and Dual-agent Revision begin from fresh generation; Developer and Analyzer have separate histories in the latter. Each round checks compilation, and Pyright runs only if it succeeds. At most five static-analysis rounds and four applied revisions; at the fifth round single-agent stops before review, dual-agent may record a decision but not revise. Reference tests are not exposed to either loop. Hosted detection comparators are not revision protocols.

## 5. RQ1: detection reliability

Preserve Table 4 and the distinction between exact agreement, alert recall/precision, and class-specific diagnosis. Use the corrected `rq1_metrics_ci.csv` if printing the new exact/precision intervals; use the corrected `rq1_exact_vs_always_correct.csv` for paired baseline differences. Never mix a marginal interval with a paired difference.

Always-Correct: 900/1,243 (72.41%); 11 of 14 SLMs fall below this observed exact-set score. This baseline illustrates class prevalence, not a universal threshold of utility. For example:
- Muse Glimmer: +7.32 pp versus Always-Correct (95% CI 3.54 to 11.18).
- Gemma 4 31B: +0.40 pp (-3.62 to 4.26).
- GPT-OSS: +3.38 pp (-0.24 to 7.08), if mentioned.
- Accuracy-oriented specialized checkpoint: +5.71 pp (0.72 to 10.94).
- E4B base: -26.15 pp (-35.24 to -16.49).

Do not imply that all three general SLMs exceeding the baseline are demonstrably superior.

Unanimity: 100 candidates had unanimous full label sets; 91 were exact and nine were wrong. For binary unanimity use the set-alert convention consistent with Table 4: 97 all-alert, 83 reference-failing; 69 all-silent, 65 reference-correct. If retaining the historical direct binary-majority analysis, explicitly identify it: 98 all-alert, 84 failing; 69 all-silent, 65 correct. Do not combine the two conventions or confuse exact-set unanimity with binary unanimity. Prefer the set convention for the main text and a brief note on the alternative if needed. Agreement can be informative but does not guarantee correctness.

Runtime-only: 54 candidates x 14 general SLMs = 756 judgments. 147 included Runtime, 435 included Functional without Runtime, 152 were only Correct, 20 Syntax, two empty aggregated sets. These are the five reconciled categories. Runtime is rarely diagnosed as such, not necessarily rarely alerted on. This is an outcome-category prediction task under incomplete input evidence, not root-cause localization.

Restore self-detection from the pre-revision manuscript: 218/343 own failing candidates flagged (63.56%), 5.19 pp below the peer mean (68.8%; task-clustered 95% CI -9.34 to -1.07). Scope to observed model-matched subsets, not a causal claim about self-recognition. Restore a compact illustration of shared wrong decisions if space permits (MBPP/427 or HumanEval/103). Describe programs as reference-correct or passing available tests.

## 6. RQ2: specialization

### Mandatory corrected numbers

Use the accuracy-oriented label, not an unqualified "Best". Preserve the four configurations and original confusion counts.

| Configuration | Exact | Precision | Recall | FP | FN | J |
|---|---:|---:|---:|---:|---:|---:|
| E4B base | 575 | 36.5% | 93.0% | 556 | 24 | 0.312 |
| Accuracy-oriented | 971 | 65.6% | 72.3% | 130 | 95 | 0.579 |
| Weighted Macro-F1 | 915 | 56.2% | 81.0% | 217 | 65 | 0.569 |
| Balanced Macro-F1 | 797 | 46.1% | 69.7% | 279 | 104 | 0.387 |
| Balanced accuracy | 846 | 50.9% | 69.1% | 229 | 106 | 0.437 |

Informedness J = TPR - FPR, a single-operating-point measure. It is not AUROC, threshold-independent discrimination, or a proof of semantic reasoning. Paired differences versus E4B:
- Accuracy-oriented +0.266 (95% CI 0.147 to 0.380).
- Weighted +0.257 (0.147 to 0.361).
- Balanced Macro-F1 +0.075 (-0.044 to 0.189), no clear difference.
- Balanced accuracy +0.124 (0.002 to 0.243); independent seed interval -0.002 to 0.245. Borderline, not a robust gain.

Replace erroneous +0.229 and +0.243 everywhere. Use marginal J intervals from corrected `rq2_informedness.csv` only if needed. The two leading checkpoints have the highest observed J among the evaluated configurations, not demonstrated statistical superiority to every comparator. Mention the positive gains explicitly. Recall decreases, and missed failures increase; suitability depends on the validation objective.

In Table 6, change Balanced accuracy false alarms cleared from 339 to **340**. Preserve the other transition counts and distinct exact versus alert definitions. Preserve 469 corrected/73 regressed exact decisions for the accuracy-oriented model, 433 false alarms cleared, and the binary 5 new versus 76 lost failing alerts.

False-alarm decomposition from the original validated exploration: 445 to 118 Functional-only; 33 to 7 Syntax-only. This shows that the reduction is not confined to Syntax; it does not prove that formatting had no influence on Functional predictions or that code reasoning improved. Use only the existing verified decomposition; no new attribution.

Decision-cost illustration: L = FP + r*FN, where r is a hypothetical missed-failure/false-alarm cost ratio. Clarify total units per 1,243 candidates versus per-candidate normalized values in the CSV. Illustrative preferred evaluated configurations: r=1 Muse 209; r=2 accuracy-oriented 320; r=5 weighted 542; r=10 base 796. No measured costs, optimal deployment policy, or new cost curve needed. Full grid may remain supplementary.

Training provenance: three databases, four studies, 54 recorded trials (41 complete, 9 pruned, 1 failed, 3 recorded as running). Main database 29/21 complete; balanced database 24/19; accuracy retrain 1/1. All four checkpoints have local records. Validation objectives and recorded values: accuracy-oriented 0.6665 accuracy, weighted 0.5239 macro-F1, balanced Macro-F1 0.4381 macro-F1, balanced accuracy retrain 0.6970 accuracy. Database trial IDs 15, 28, 17, 1 respectively; distinguish database IDs from zero-based trial numbers. Keep hyperparameter ranges and training/validation split. Do not claim these are independent replications or that the retrain is a full hyperparameter search. No label-only or rationale-only control.

## 7. RQ3: static analysis and complementary revision

Identify all 20 configurations (14 general local, two hosted, four specialized) on first use. Rename Table 7 rows Detector only, Detector OR tools, Detector AND tools. Precision/recall are means of condition-level ratios, not ratios of mean confusion counts, as documented in the existing exploration. Preserve the original table values.

Compilation 17/17 is a historical consistency check with construct overlap, not independent validation of Syntax. One historical Syntax candidate compiles under the current extractor. Do not claim reproducibility with the current extractor or imply compilation detects delivery-contract violations or missing imports. Retain the sparse Pyright Runtime coverage (7/79, 20 false alerts among 1,164 reference non-Runtime).

Feedback: 24,860 attempted detector-candidate pairs; 24,835 valid (19 ties, six missing). 1,631 exact corrections and 1,896 regressions; 565 newly flagged failures and 212 lost alerts; 1,639 new false alarms and 831 removed. Corrected estimates and 95% intervals:
- Exact -1.07 pp (-4.58 to +1.56): no clear difference, not equivalence.
- Recall +5.15 pp (+1.23 to +9.85): positive in both verified seeds.
- FPR +4.49 pp (+0.08 to +10.33); independent seed approximately -0.16 to +10.57 pp. Borderline, not a robust increase. Report observed increase with seed sensitivity explicitly.
Do not present feedback as a uniquely isolated causal treatment.

Single-response sensitivity: matched n=24,835, repetition indices 0/1/2: exact -0.96/-1.07/-1.05 pp, recall +5.26/+5.15/+5.14, FPR +4.42/+4.48/+4.49. All available n=24,854 (includes former ties): exact -0.95/-1.06/-1.05, recall +5.22/+5.12/+5.09, FPR +4.40/+4.44/+4.48. A concise range plus both denominators is sufficient; keep the complete table supplementary. Do not invent CIs for this sensitivity or claim it removes all confounding.

Pyright diagnostic breakdown: 23 distinct candidates, 460 detector-candidate cells, 140 supported / 320 unsupported, 560 diagnostics. Name/binding: 13 candidates, 260 cells, 60 supported / 200 unsupported; the unsupported subset contains undefined List warnings in 10 candidates. Across the name/binding group, 18 corrected and 100 regressed; attribute/index group 2 candidates, 40 cells, 26 corrected / 1 regressed. These are group-wide transition counts, not unsupported-only counts. The 460 cells are not independent programs. Use descriptive phrasing and the existing HumanEval/1 example; differences in static context versus harness can introduce unsupported warnings. No re-execution.

Revision is a complementary evaluation of full protocols, not the trained detector integrated into an agent loop. Preserve:
- Single-agent: 5,962 evaluable, 472 corrections / 255 regressions, +3.64 pp (2.55 to 4.81).
- Dual-agent: 5,957 evaluable, 533 / 145, +6.51 pp (5.24 to 7.94).
- 6,193 attempts each, 542 paired tasks, 21 MBPP tasks absent from retrospective cache, five additional dual-agent runs without usable final code.
- Mean static-analysis rounds 1.854/1.534; cap reached 985/405. Rounds are checks, not edits, model calls, or costs.
- Initial outcomes retrospectively reconstructed, final outcomes archived, extraction versions differ; no iteration-only control, no causal architectural comparison.
Use "failure-to-Correct" transitions or reference-outcome corrections, not semantic repairs for every case. Restore the HumanEval/100 case if useful: clean static report can coexist with functional failure. Keep Table 8 and compact discussion. Do not add hosted revision.

## 8. Threats to validity and reference cleanup

Consolidate existing caveats instead of repeating them throughout the paper. Include the finite oracle, raw versus recovered code, outcome labels dependent on unobserved test inputs, potential format-related learning, lack of mechanism/discrimination isolation, heterogeneous inference configurations, no independent training replications/ablation, differing aggregation and sensitivity, harness context versus Pyright, small diagnostic sample, retrospective extraction mismatch, stopping rules and lack of iteration-only control, and unmeasured deployment cost. Restore external validity: function-level Python only, one specialization family, possible benchmark exposure in model pretraining, no repository/deployment generalization. Do not introduce MBPP/249. Keep the section concise. For issues that require experimental re-execution, this is the final disposition; do not request follow-up work.

Fix all prior writing regressions listed in the review: timeout per process, correct aggregation, teacher evidence and roles, all checkpoints documented, no import-execution claims for compilation, Table 6 count, Pyright supported subset, favorable direction of Figure 1 (upper left: high recall, low FPR), and benchmark pretraining exposure. Define all abbreviations, units, CI and pp. Caption wording should match actual metrics, and figure captions should have no terminal punctuation as required by the journal. Use exact identifiers of models from existing provenance. If the Qwen 3.8 27B source is not established, do not cite a Max card as checkpoint-specific evidence; narrow attribution or remove the misleading citation. For MiMo, use the actual verified variant if available; otherwise do not assert RL identity from URL alone. Retain Kowalczuk 2027 if the bibliographic record assigns that volume year. No new research cycle for references.

## 9. Final writing and submission gate

Read the current abstract, introduction, all RQ paragraphs, tables, and conclusion together. Ensure they share the same thesis, corrected results, denominators, terminology and scope. In the abstract attribute 556 to 130 and 24 to 95 specifically to the accuracy-oriented checkpoint. If including the new J result, distinguish observed gains from recall losses. Conclude with implications rather than another full recitation of results.

Include Statements and Declarations before References using only confirmed author facts (authorship/order, affiliations, corresponding email, ORCID when available, funding, competing interests, contributions, data/code availability, applicable ethics/consent, generative AI editorial assistance). Do not claim public data availability unless established. Do not conceal substantial AI drafting/revision. If metadata is unavailable, leave a clearly identified author-only scaffold outside the submission-ready PDF or in a draft as appropriate, and list missing fields once. Complete all scientific and editorial edits regardless.

Compile LaTeX, verify <=18 pages including declarations if supplied, no undefined references/citations, no overfull boxes, readable captions and tables. Check final PDF visually. Do not run analysis scripts or candidate code as part of build. If the full declaration block cannot be filled, report actual page count without it and `BLOCKED_AUTHOR_METADATA`; no fabricated certification.

Deliver the final PDF, editable source package, and one concise closure report listing applied corrected values, restored content, remaining author-only metadata and actual page count. Preserve both analytical evidence packages. Update the existing reviewer-response ledger with final dispositions if available, but do not create another research plan or seek another verification round. Unsupported optional claims are omitted, not escalated.

**STOP. This is the final writing pass. No further exploration, no further experiment proposals, and no new guide.**
