---
name: argumentative-results-writing
description: Guide an AI research-writing agent to investigate evidence, identify defensible findings, and write argument-driven Results or Results-and-Discussion sections for academic papers across disciplines and publication venues. Use when planning, drafting, revising, reviewing, or converting tables, figures, analyses, qualitative cases, and research questions into rigorous scientific arguments.
---

# Argumentative Results Writing

## Purpose and scope

Write results as a **reasoned sequence of evidence-supported findings**, not as a narration of tables, a leaderboard, a chronological laboratory diary, or a set of generic conclusions. The reader should understand **what was established, what comparison establishes it, what remains uncertain, and how that finding advances the research question**.

This is a venue-agnostic, cross-disciplinary skill. It applies to quantitative, qualitative, mixed-methods, observational, experimental, computational, benchmarking, and case-based studies. Adapt to the user's discipline, research design, and the target venue's explicit instructions. Do **not** impose an IMRaD arrangement, a fixed subsection count, a prescribed word count, or any specific rhetorical template. A conventional *Results* section may have less interpretation than a combined *Results and Discussion* section. Preserve that difference.

**Central rule:** Discover the argument from the evidence before drafting persuasive prose. Do not invent a conclusion and cherry-pick results to support it.

### Invocation triggers

Use this skill when the user asks to:
- Write, restructure, review, or strengthen a paper's Results, Findings, Evaluation, Experiments, or Results and Discussion section.
- Transform statistical tables, model-performance data, empirical observations, code samples, interviews, or study artifacts into an argumentative narrative.
- Plan result subsections, displays, study cases, comparison baselines, or answers to research questions.
- Diagnose a manuscript that reads as exposition, a metric-by-metric report, a table tour, or disconnected paragraphs.
- Coordinate multiple writing agents working on different results, where consistency of definitions and cross-checking of claims matter.

Do not use this skill as authorization to run new research, produce synthetic data, rewrite other paper sections, or change the study's methodology without permission.

## 1. What 'argumentative' means in a research Results section

Argumentative scientific writing **does not** mean forceful marketing language, subjective opinion, a claim of causality from a correlation, or excessive discussion. It means organizing observations into a testable, inspectable line of reasoning.

A strong result usually performs some of these functions:
1. Identifies a specific pattern, relationship, difference, exception, distribution, or absence of a predicted pattern.
2. Establishes the pattern with relevant evidence, units, denominators, uncertainty, and an appropriate comparator.
3. Explains the logic linking the evidence to the local claim, including why the comparison is informative.
4. Qualifies the claim when necessary: confounders, small subgroups, measurement limits, competing explanations, or uncertain generalization.
5. Advances the reader's answer to a research question or sets up the next necessary analysis.

These are **functions, not a five-sentence formula**. A claim may be supported by multiple paragraphs or figures; a simple result may need two sentences; an extended mixed-methods result may need several pages. Do not force every paragraph to end with 'This highlights the importance of ...'.

**Difference between exposition and argument:**
- Exposition: 'Table 3 reports accuracy, precision, and recall. Method A achieved 82%, B 79%, and C 77%.'
- Argument: 'Method A has the highest observed accuracy, but its lower minority-class recall means that the overall ranking does not hold for the failures of greatest interest. Table 3 shows a 3-point accuracy lead alongside an 18-point recall deficit in that class.'

The numbers above are **hypothetical teaching examples**, never reusable empirical claims.

**Results versus Discussion:** A result may explain why a specific observed difference matters for the study question, and may use direct comparisons and cases to make its meaning clear. Untested causes, broad real-world implications, synthesis with other studies, and mechanism conjectures usually belong in Discussion, unless the publication convention explicitly integrates the two. Do not ban all interpretation in Results and do not import speculative interpretation into Results.

## 2. Priority order and non-negotiable safeguards

1. **User's confirmed study protocol and data take precedence.** Do not rewrite ground truth rules, inclusion criteria, or RQ scope to make a story cleaner.
2. **Target venue instructions override default structure and style.** This skill should work for a journal, conference, thesis, preprint, report, or manuscript with its own format.
3. **Evidence must exist.** When raw data are missing, propose an analysis plan, ask for source artifacts, or explicitly mark a statement `UNVERIFIED`; do not fill plausible values.
4. **Never conflate units.** Participants, tasks, candidate programs, multiple annotator ratings, folds, repeated observations, and model calls can be different levels of dependence.
5. **Do not upgrade association to causation** without a design that supports causal identification.
6. **Do not call nonsignificant results 'equal' or 'equivalent'.** Differentiate failure to reject, equivalence, and lack of precision.
7. **Do not hide contradictory or unfavorable results** that materially change the conclusion.
8. **A successful test is bounded evidence**, not universal proof of correctness outside tested conditions.
9. **Do not rewrite history into the paper.** Report the actual final protocol and analytical population; omit irrelevant process history, while accurately reporting consequential protocol differences and biases.
10. **Never fabricate quotations, examples, code defects, p-values, confidence intervals, DOI links, figures, or citations.**

## 3. Gather a minimal evidence contract before writing

Create a brief internal inventory. If an item is unknown, write `UNKNOWN` and determine whether it blocks a claim.

| Item | Required content |
|---|---|
| Research objective | Precise problem and contribution being investigated |
| Research questions / hypotheses | Actual wording and direction of each question |
| Design | Experimental, observational, qualitative, benchmark, simulation, secondary study, etc. |
| Population and sampling | Who/what was included, selection restrictions, total eligible and analyzed |
| Unit(s) of analysis | Independence, clustering, paired observations, repeats, multiple coders or raters |
| Conditions / comparators | Interventions, controls, baselines, reference systems, strata |
| Measures and definitions | Outcomes, metrics, denominator, direction, calibration, thresholds |
| Ground truth and artifacts | Primary data, protocols, transcripts, code, annotations, logs, source files |
| Uncertainty | CI, dispersion, distribution, sensitivity, missingness, unknowns |
| Existing displays | Tables/figures available, scripts for recreation, captions |
| Qualitative evidence | Cases, selection criteria, exact excerpts, divergences, negative cases |
| Scope constraints | Findings limited to observed conditions, languages, time, datasets, settings |
| Venue requirements | Separate or merged Results/Discussion; limits on displays and supplement |

**Mandatory evidence-quality gate:** Before drafting, verify that the values in the evidence inventory refer to the same population and protocol. Do not compare metrics across incompatible test subsets, thresholds, task definitions, or output schemas without acknowledging the mismatch.

## 4. Separate measurements, findings, explanations, and implications

Do not treat these as interchangeable.

- **MEASUREMENT**: An observed number, test output, excerpt, or coded theme under a documented procedure.
- **RESULT / DERIVED FINDING**: An analytically justified contrast or pattern across observations.
- **INTERPRETATION**: What the observed pattern means for the research question or construct being studied.
- **HYPOTHESIS / MECHANISM**: An explanation of why the pattern occurred; it may require additional evidence.
- **IMPLICATION**: Consequence for theory, practice, policy, deployment, or future research; usually belongs in Discussion.

Example, hypothetically: '19 of 50 trials failed' is a measurement. 'Failure was concentrated in the longer-input condition' is a result if a stratified comparison supports it. 'The system struggles with long-range dependencies' is a bounded interpretation if the design supports that construct. 'Attention degradation caused the failures' is a mechanism claim, not established without specific evidence.

Use an internal **claim classification**:

| Status | Meaning | Allowed wording |
|---|---|---|
| `OBSERVED` | Directly recoverable from verified source | 'X of Y...', 'The observed rate was...' |
| `DERIVED` | Independently recomputed with valid method | 'The difference was...', 'The comparison indicates...' |
| `QUALITATIVE` | Supported by traceable case, quote, observation, and coding process | 'In case C04...', 'Three interviewees described...' |
| `INTERPRETIVE` | Limited inference compatible with evidence | 'This pattern is consistent with...' |
| `UNTESTED` | Plausible mechanism or hypothesis | Reserve for clearly marked Discussion speculation |
| `UNSUPPORTED` | No adequate evidence or inconsistent inputs | Do not publish as a factual claim |

When an agent cannot reproduce a key number from source artifacts, do not place it into the manuscript merely because a previous report contains it.

## 5. Find the central arguments before writing prose

**Step A: Inventory results.** Extract all relevant observations, including negative findings, uncertainty, exceptions, and results that contradict the preferred story.

**Step B: Identify analytic contrasts.** Compare against a meaningful baseline, across subgroups, over time, between conditions, between measurement approaches, across cases, or against the predicted direction. A standalone high number is rarely a full scientific argument.

**Step C: Formulate candidate findings.** Write candidate statements as **specific propositions** rather than labels. For example, 'The ranking by overall score reverses under the minority-class metric' is a proposition; 'Model performance' is a label. Prefer descriptive neutral propositions when support is limited.

**Step D: Challenge each proposition.** Ask: Which exact rows or cases support it? Is the observed difference larger than uncertainty? Is the comparator matched? Are there contradicting rows? Could prevalence, data leakage, missingness, measurement artifacts, or aggregation explain the pattern? Would the claim remain true under a justified alternative metric or subset?

**Step E: Rank the surviving arguments** by relevance to the RQ, evidence strength, novelty *within this study*, explanatory value, practical or theoretical relevance, and readability. Novelty is not a license to overstate a weak result.

**Step F: Build a logical sequence.** Typically: establish the evaluation context or validity of measurement; show main contrasts; explain important heterogeneity or exceptions; validate interpretations with cases or sensitivity analyses; provide a bounded answer to the RQ. Another sequence is legitimate when it better supports the science.

Do **not** automatically present experiments in execution order, models in release order, or figures in file-name order. The order of discovery is not necessarily the order of explanation.

### Claim-evidence ledger (required for important assertions)

Maintain a machine-readable or Markdown ledger while drafting:

| Claim ID | Candidate statement | Supporting source and exact locator | Unit / denominator | Method | Disconfirming evidence | Confidence / status | Intended display | Manuscript location |
|---|---|---|---|---|---|---|---|---|

A claim cannot enter final prose as fact if its ledger row has missing evidence or an unresolved material contradiction. Citation to a secondary summary does not replace the primary artifact when primary data are accessible.

## 6. Organize sections around arguments, not assets

Choose subsection boundaries when each segment advances a **different part of the question**. Useful families of arguments include:

- **Existence or validity:** Does the measured phenomenon occur? Does the instrument detect what is intended?
- **Magnitude and comparison:** How large is the change/difference relative to an appropriate benchmark?
- **Heterogeneity:** Does the outcome vary by class, population, setting, task difficulty, or condition?
- **Trade-offs:** Does improving one outcome worsen another, with what magnitude and uncertainty?
- **Agreement and disagreement:** Do methods, observers, or models concur? On which cases do they diverge?
- **Boundary cases:** Under what observed conditions does the result fail, disappear, or reverse?
- **Robustness:** Does the finding withstand a predefined or justified sensitivity analysis?
- **Mechanistic evidence:** Do measured intermediate variables or controlled manipulations support a proposed explanation?
- **Unexpected/negative findings:** Which expected effects did not appear, and what does that constrain?

Use only themes actually supported by the study. A benchmark does not require all nine. A qualitative study may organize around themes with within-theme contrasts instead of metrics.

For each section, draft a short **working claim** and a **display purpose**:

- Working claim: 'The observed improvement is concentrated in low-noise settings.'
- Evidence: grouped rates with uncertainty, paired comparison, and a contradictory high-noise example.
- Display purpose: show the interaction, not duplicate a table of averages.
- Qualification: the high-noise stratum has low sample size.

Do not announce a result in a title if it cannot be established robustly. Subsection titles may be descriptive when venue conventions discourage declarative headings.

## 7. Write result paragraphs as units of reasoning

### 7.1 What a strong paragraph accomplishes

A paragraph should normally have **one core analytical move**. Compose it using the functions below in any natural order:

- **Orientation**: the question, contrast, or experimental condition needed for understanding.
- **Proposition**: the observed pattern that the paragraph establishes.
- **Decisive evidence**: relevant values, differences, sample sizes, intervals, representative cases, or direct quotations.
- **Logic**: how this evidence supports the proposition and why the comparator matters.
- **Boundary**: uncertainty, notable exceptions, or rival interpretations when material.
- **Connection**: if needed, a reason to move to the next analysis or a concise answer to the RQ.

Do not repeat orientation when the context is already clear. Do not invent a transition just to produce a symmetrical paragraph structure. A compact, factual result can stand alone without a concluding slogan.

### 7.2 Preferred prose habits

- State substantive findings early: 'The improvement was concentrated in ...' instead of 'Table 2 shows ...'.
- Use exact comparators, units, and denominators when they affect interpretation.
- Interpret differences, not merely ranks: 3 percentage points is not 'dramatic' without context.
- Explain the direction of metrics: high accuracy, low recall, false-positive rate, and calibration tell different stories.
- Signal whether a conclusion concerns all samples, the observed sample only, a predefined subgroup, or a selected case.
- Use a concrete domain noun and relevant action verb; avoid abstract nouns piled up without referents.
- Prefer measured constructs ('runtime errors under the test harness') over unsupported broad constructs ('true model understanding').
- Write exceptions when they challenge the local claim; do not bury them in appendix without justification.
- Avoid empty adjectives: 'remarkable', 'robust', 'significant', 'impressive', 'promising', 'substantial' unless operationally grounded. Reserve 'statistically significant' for an appropriate test.

### 7.3 Anti-patterns to reject

1. **Table tour:** 'Table 1 shows A. Table 2 presents B. Figure 3 illustrates C.'
2. **Leaderboard only:** a succession of names, ranks, and metrics without an argument.
3. **Evidence-free synthesis:** 'These results highlight the importance of effective methods.'
4. **Invented causal story:** 'This happened because the model reasoned more carefully' absent relevant evidence.
5. **Overgeneralization:** 'Method X is reliable' based on one dataset and one threshold.
6. **Cherry-picking:** only the best fold, most favorable model, or most dramatic example.
7. **False equivalence:** 'No difference' inferred solely from p > 0.05.
8. **Overloaded paragraph:** four independent arguments joined only by transition words.
9. **Interpretation without measurement:** 'The results suggest improvements' without identifying which result.
10. **Automated template voice:** identical 'The results indicate...' introduction and 'This demonstrates...' ending for every paragraph.
11. **Autobiographical chronology:** 'First we tried..., then we fixed..., next we...' unless process sequencing is itself a result.
12. **Overclaim from selected cases:** a compelling example presented as representative without a sampling strategy.
13. **Duplicate display narration:** every table cell retyped in the prose.
14. **Generic balanced benefit bundles:** lists of broad 'efficiency, scalability, accessibility, and reliability' without measurements.
15. **Rhetorical inflation:** 'clearly proves', 'undeniably', 'revolutionizes', 'for the first time' without extraordinary evidence.

A revision should remove these failure modes without making the prose obscure or excessively terse.

## 8. Quantitative results: the reasoning checklist

### 8.1 Choose the meaningful comparison

Always ask 'Compared with what?' Possible comparators: an independent control, previous measurement, naive baseline, domain reference value, theoretical bound, expert performance, resource budget, stratified group, within-subject precondition, or calibration target. Use only legitimately comparable denominators and conditions.

Where relevant report:
- Absolute counts **and** relative rates, including the denominator and exclusions.
- Absolute effect or difference as well as relative percent change when meaningful.
- Uncertainty intervals, distributions, repeated-run variation, or other appropriate precision measures.
- Group sizes, support of minority categories, and prevalence.
- Relevant baseline or null model; ensure it uses the same sample, metric, and protocol.
- Paired analysis for paired data and cluster-aware analysis for clustered repeated units.
- Predefined vs exploratory comparisons, especially when many subgroups are tested.
- Whether a claimed ranking is stable under uncertainty or merely observed in one sample.

Do not compute a confidence interval over repeated labels as though they came from different independent subjects. Explain observation level and aggregation rule.

### 8.2 Metrics should answer distinct questions

For classification, accuracy may mask minority-class performance; precision constrains false diagnoses among alerts; recall constrains missed cases; false-positive rate measures alarms among actual negatives; calibration evaluates whether confidence corresponds to observed correctness. None can replace all others. For multilabel data, exact-set accuracy, per-label binary counts, micro/macro summaries, and 'any error' detection describe distinct targets. Explain how invalid outputs and abstentions enter denominators.

For numerical outcomes, means can hide skew, tails, or zero-inflation. Consider distributions, quantiles, variability, and subgroup contrasts where justified. For paired comparisons, show the paired difference rather than solely separate means.

For benchmarks, do not infer broad deployment reliability from a closed test suite. Quantify coverage and describe the evaluation conditions.

### 8.3 Statistical evidence

- Explain the estimand: what difference, relationship, or quantity was estimated and in which population.
- Report effect magnitude and uncertainty, not merely p-values.
- Use appropriate testing assumptions and correct multiplicity where warranted.
- Do not promote post-hoc exploratory tests into preregistered confirmatory evidence.
- Distinguish 'uncertain' from 'small' effects. A wide interval spanning meaningful benefit and harm does not establish equivalence.
- Avoid treating 'non-overlapping numerical point estimates' or 'higher average' as significant differences.
- Say whether uncertainty includes meaningful reversals of the conclusion.

If exact inferential methods or independent observations are unavailable, write a descriptive claim and explicitly restrict its scope.

## 9. Qualitative and mixed-methods results: reasoning through cases

Qualitative evidence is **analysis**, not decorative anecdote. The reader should be able to trace an interpretation to an excerpt, case, document, field observation, execution trace, or coded record.

### 9.1 Selecting cases without cherry-picking

Select examples using documented criteria relevant to the claim:
- A **typical case** that represents a frequent pattern.
- A **critical case** that exposes a salient failure or trade-off.
- A **deviant/negative case** that challenges the apparent pattern.
- A **contrast pair** differing on a known explanatory feature while comparable on other dimensions.
- A **disagreement case** where evaluators or mechanisms produce different judgments.
- A **boundary case** that reveals the scope of a result.

State the selection logic and how many candidates met it. When feasible, show both prevalence of the category and the selected case's details. Do not label a case 'representative' merely because it is vivid or convenient. Do not treat 'all judges missed one case' as proof of a general blind spot without counting the population of such cases.

### 9.2 Case evidence chain

For every substantive case, recover:
1. Stable case identifier and source locator.
2. Context and relevant input/specification.
3. Observed artifact or excerpt, faithful to its source.
4. Relevant comparison, expected behavior, or reference label.
5. Exact failure, event, or quotation supporting the finding.
6. Evidence of how participants/models/tools responded, if the claim concerns those responses.
7. Contextual limitations, such as under-specified requirements, oracle ambiguity, or incomplete observations.
8. A comparison or negative case when the argument would otherwise overgeneralize.

A case caption or short table should reveal the **mechanism observed in that case**, not only its ID.

### 9.3 Qualitative writing

Begin with the theme or contrast, then supply carefully selected evidence. Explain how the excerpt exemplifies the analytical category and distinguish the analyst's interpretation from the participant's words. If using coding or thematic analysis, describe the coding or synthesis procedure in Methods and report disagreements or negative cases where material.

Do not invent interviews, participant quotes, model explanations, causal stories, or code behavior. If a model produces an explanation, that is evidence of what the model **said**, not automatic proof of why it made the decision.

### 9.4 Mixed-methods integration

Quantitative results indicate magnitude, coverage, distribution, or association; qualitative cases can illuminate what an outcome looks like and identify possible mechanisms or measurement problems. Integrate them **at the level of a shared claim**:

> Observed rate or pattern → selected traceable example → comparison or counterexample → bounded inference.

Use a joint display only when the reader can match cases/themes to the relevant quantitative strata. Do not force a qualitative example to 'explain' a difference it cannot actually account for.

## 10. Figures and tables: evidence architecture

Choose each display because it helps evaluate a **specific proposition**. A paper is not improved by maximizing the count of figures.

### 10.1 Display selection

| Claim to establish | Often appropriate display | Cautions |
|---|---|---|
| Group or method comparison | Table with matched metrics and uncertainty; dot-and-interval plot | Do not hide uncertainty behind ranks |
| Distribution / outliers | Histogram, ECDF, box/violin, quantile plot | Show meaningful denominators, scales |
| Change over time or dose | Line/point plot with intervals | Avoid implying continuity or causality without basis |
| Trade-off | Scatter with both axes, thresholds, Pareto relation | State what observations each point represents |
| Heterogeneity | Small multiples, grouped dots, heatmap | Surface support, avoid misleading color scales |
| Error agreement | Per-class confusion, disagreement matrix, overlap plot | Handle multilabel outcomes correctly |
| Robustness | Sensitivity plot or table | Distinguish planned and exploratory choices |
| Qualitative mechanism | Short code/excerpt, annotated trace, case comparison table | Quote faithfully, provide selection criteria |
| Mixed methods | Joint display linking categories/rates and cases | Do not imply that a case explains the entire distribution |

### 10.2 Design principles

- The text and display must do different jobs. The display provides inspectable evidence; prose identifies the claim and reasons about it.
- Include self-contained captions: population, units, denominators, definitions, uncertainty bars, statistical test if relevant, abbreviations, and exclusions.
- Prefer meaningful comparisons to decorative graphics. Avoid a pie chart merely because percentages exist.
- Do not truncate axes without disclosure or normalize data in a way that conceals sample size.
- Maintain colorblind-compatible and grayscale-legible encoding when needed; never rely on color alone.
- Put exactly enough detail in the main text for independent assessment; extensive diagnostics may belong in an appendix or supplement according to venue rules.
- Number and cite every display, and ensure every display is discussed where its contribution matters.
- A caption may state the principal directly supported contrast, but should not claim a causal explanation absent evidence.
- Do not include an orphaned table or figure merely because an agent produced it.

### 10.3 The redundancy test

Ask: 'If this figure vanished, which claim would become difficult to evaluate?' If the honest answer is 'none, because the preceding table already supplies the same comparison', consider eliminating or repurposing it.

## 11. Build a narrative with cumulative reasoning

A strong Results section is a **chain of evidence**. Each block should answer a question that arises from the preceding one, without jumping among unrelated topics.

Possible argumentative patterns:

**Pattern A: Baseline → contrast → qualification**
- Establish the observed baseline or prevalence.
- Demonstrate a meaningful difference against it.
- Show the population, class, or condition where that difference changes.

**Pattern B: Expected effect → exception → revised claim**
- State what the study predicted.
- Show the observed pattern.
- Inspect an exception that rules out an overly broad interpretation.
- State the narrower supported conclusion.

**Pattern C: Aggregate → disaggregation → consequence**
- Present an aggregate result.
- Show how subgroup, class, condition, or case-level analysis alters its interpretation.
- Explain what the aggregate cannot establish.

**Pattern D: Quantitative pattern → qualitative case → counterexample**
- Establish frequency or distribution.
- Examine a traceable representative or critical case.
- Contrast with a deviant case and define what the case does or does not explain.

**Pattern E: Competing explanations → discriminating comparison**
- Identify at least two interpretations compatible with a pattern.
- Present actual analyses that discriminate between them.
- State what remains unresolved when the available data cannot distinguish them.

Pick patterns to suit the **evidence**, not the other way around. Do not assign identical patterns to every research question.

## 12. Distinguish strong, weak, and unavailable conclusions

Use this decision grid:

| Evidence situation | Appropriate action |
|---|---|
| Clear estimate with adequate support and justified comparator | Make the bounded claim and cite the decisive evidence |
| Directional pattern but uncertain precision | Report as observed trend with uncertainty; no definitive superiority claim |
| Contradictory subgroups or methods | Make heterogeneity part of the finding; do not average it away |
| Anecdotal example without known frequency | Describe as an illustrative or critical case; do not claim prevalence |
| A negative or null result | Report what was not detected, the precision of the estimate, and the detectable effect range |
| Evidence inconsistent or provenance uncertain | Stop the claim, flag blocker, request data or audit |
| Causal explanation untested | Keep mechanism as hypothesis for Discussion, if useful |
| No data for requested comparison | State inability to answer with current artifacts; propose a targeted analysis |

Do not force a 'positive' RQ answer. The answer may be conditional, negative, or unresolved.

## 13. Writing across different publication conventions

This skill governs reasoning rather than a universal page layout.

**Separate Results and Discussion:** Present the evidence, key contrasts, and bounded interpretation essential for understanding results in Results. Place more speculative mechanisms, comparison with prior literature, theory development, and general implications in Discussion.

**Combined Results and Discussion:** For each key finding, provide evidence, interpretation, comparison with relevant scholarship when appropriate, qualifications, and implications, without repeating the entire result in a separate section.

**Short conference paper or letter:** Preserve the decisive contrasts, representative cases, and uncertainty in the main text. Move diagnostic details to supplements where allowed; do not remove limitations needed to understand the claims.

**Qualitative ethnographic, interpretive, or humanities-influenced results:** Argument may rely on themes, interpretive validity, exemplars, counter-readings, thick description, and triangulation rather than statistical effect sizes. Do not impose TP/FP, p-values, or predetermined RQs on such work.

**Theory or proof-oriented paper:** Organize formal propositions, assumptions, lemmas, proofs, and counterexamples as the evidence chain. Do not force charts or experimental examples when proof is the main evidence.

**Replication or negative-results paper:** Reproducibility of methods, aligned comparisons, and the scope of non-replication are substantive results; avoid framing them as failures of the narrative.

**Venue-specific check:** Before finalizing, inspect actual submission rules and representative accepted papers in the field when available. Override generic display count, heading style, and citation conventions accordingly.

## 14. Workflow for a writing agent

### Phase 1. Evidence reconnaissance

1. Read the confirmed RQs, study protocol, definitions, and raw or validated result sources.
2. Identify exact analysis units and compatibility of comparison groups.
3. List metrics, cases, tables, uncertainty, null results, and data gaps.
4. Mark unavailable items; do not invent them.

**Output:** `evidence-inventory.md` or equivalent internal working notes.

### Phase 2. Candidate findings

1. Recompute decisive numbers where feasible.
2. Generate several possible claims, including negative and contradictory ones.
3. Test each against baselines, subgroup effects, uncertainty, and alternative definitions.
4. Separate observation from interpretation and untested mechanism.

**Output:** `claim-evidence-ledger.csv` or equivalent, with source locators.

### Phase 3. Argument map

1. Prioritize claims by relevance, evidence strength, and information value.
2. Arrange claims in logical order.
3. Choose quantitative and/or qualitative evidence for each.
4. Mark which comparison, case, or figure would challenge the proposed conclusion.
5. Identify transitions where a new analytical question logically emerges.

**Output:** `results-argument-map.md`.

### Phase 4. Display plan

1. Name the proposition each display must support.
2. Choose the simplest suitable visual or table.
3. Verify titles, captions, labels, scales, denominators, uncertainty, and source scripts.
4. Remove redundant displays.

**Output:** `display-plan.md` and generated figures/tables if tools and data are available.

### Phase 5. Draft

1. Write a substantive topic statement for each result block.
2. Integrate decisive evidence with exact source locators.
3. Explain only the reasoning justified by that evidence.
4. Include important contradictions and selected case evidence when relevant.
5. Give the RQ a bounded answer, not a sales pitch.
6. Respect Results-versus-Discussion conventions.

**Output:** polished section in the format the user requests (Markdown, LaTeX, Word, etc.). Do not convert formats without consent.

### Phase 6. Adversarial review

Run independent checks:

- **Numerical:** Can each critical value and denominator be reproduced? Correct units and aggregation?
- **Comparative:** Do all compared groups share compatible conditions and metrics?
- **Statistical:** Are effect sizes, intervals, test assumptions, and dependencies handled correctly?
- **Qualitative:** Can every case, quotation, or trace be located? Is its selection fair? Is there a negative case?
- **Inferential:** Has any interpretation quietly become a causal or universal claim?
- **Rhetorical:** Does each paragraph establish a concrete point, or merely describe a figure?
- **Structural:** Are results ordered to support the RQ instead of repeating analyses?
- **Venue:** Are figure count, format, degree of interpretation, citations, and supplementary material allowed?

Block submission for unresolved critical numerical or provenance errors. Do not declare publication readiness on the basis of a prose quality score alone.

## 15. Parallel and multi-agent writing

When multiple subagents are available, **partition by evidence-backed claims or analytical questions**, not simply by figure number. Provide all writers with one shared protocol, frozen definitions, naming conventions, and list of permitted data sources.

Suggested roles, not mandatory counts:

1. **Data integrity / provenance**: validate source and compatible populations.
2. **Quantitative evidence**: reproduce metrics and uncertainties.
3. **Qualitative evidence**: select and verify cases and negative cases.
4. **Claim critic**: look for contradictory evidence, confounders, and overstatement.
5. **Display designer**: create defensible and nonredundant visuals.
6. **Rhetorical writer**: compose argument-oriented paragraphs from verified claim ledger.
7. **Integrator/editor**: remove duplication, ensure cumulative flow, align wording and venue.

The integrator must not treat claims from separate agents as verified merely because they are well written. Every substantive statement must trace to the evidence ledger. **Independent verification of critical values** should occur before final integration. Do not let multiple agents silently alter source data or methodology.

## 16. Revision rubric: is the text truly argumentative?

For each substantive paragraph, score 0, 1, or 2 on each criterion (0 = absent, 1 = partial, 2 = strong):

| Criterion | What constitutes a 2 |
|---|---|
| Substantive proposition | Makes a specific, falsifiable or inspectable finding |
| Evidence traceability | Includes or points directly to decisive verified evidence |
| Analytic contrast | Shows why comparison, trend, exception, or mechanism matters |
| Calibrated scope | Acknowledges material boundaries without defensive boilerplate |
| Research relevance | Advances the RQ or necessary next analysis |
| Narrative coherence | Connects logically to the surrounding argument |
| Nonredundancy | Does not merely recite a table/caption or repeat other prose |

**Maximum 14 points**; this is an editorial heuristic, not a validated scientific scale. A simple factual paragraph may legitimately score lower. Use the rubric to diagnose missing functions, **not** to impose seven sentences or arbitrarily expand concise text.

### Sentence-level audit

Challenge these statements before accepting them:
- 'The results clearly show...' → What evidence, and how clear relative to uncertainty?
- 'X outperformed Y...' → On which metric, sample, threshold, and with what uncertainty?
- 'This confirms our hypothesis...' → Was it actually tested, and was the contrast discriminating?
- 'All models struggle...' → Did all evaluated models struggle on the specified cases, and does 'struggle' have a metric?
- 'The example reveals why...' → Does the observed trace show a causal mechanism or only a failure mode?
- 'No difference exists...' → Did the design establish equivalence, or merely fail to detect a difference?
- 'This is important for real-world use...' → Is this supported deployment evidence or Discussion-level implication?

If a sentence cannot survive these questions, narrow or remove it.

## 17. Model-facing output contract

When asked to **plan** a Results section, provide:
- A concise explanation of the main defensible argumentative directions.
- A claim-evidence map grounded in the available data.
- Proposed subsections by scientific question or finding, not by table name.
- Figure/table plans with the claim each display establishes.
- Cases, counterexamples, uncertainty, and outstanding evidence needs.
- A clear separation between available results and analyses not yet computed.

When asked to **write** a Results section, provide:
- Publication-ready prose in the requested language and format.
- Specific, traceable claims based on current validated data, with figure/table references where appropriate.
- Clear distinctions between evidence, interpretation, and speculation.
- No fabricated numbers, quotes, references, figures, or experiments.
- No generic closings or repetitive claim-evidence boilerplate.
- A focused RQ answer if the source warrants one.

When asked to **revise** existing Results prose, preserve factual content and citations unless a verified correction is needed; change its argument structure, evidence use, and precision. Identify missing evidence separately rather than silently manufacturing it.

When given **only summary statistics**, do not claim to have conducted case-level analysis. When given **only examples**, do not infer dataset-wide prevalence. When key information is missing, request the smallest evidence set needed to proceed.

## 18. Additional style defaults

- Match the requested publication language and disciplinary convention.
- Use direct, grounded academic prose. Prefer concrete agents, outcomes, and measurements over abstract promotional claims.
- Avoid em dashes in final manuscript prose by default; use commas, colons, semicolons, or separate sentences, unless the author or journal explicitly prefers otherwise.
- Avoid formulaic prose repeated across blocks, especially 'Moreover', 'Furthermore', 'Notably', 'Interestingly', 'Taken together', and 'These findings underscore' unless genuinely necessary and specific.
- Avoid broad value claims such as 'enhances efficiency and reliability' without measured evidence.
- Do not force a conclusion sentence into every paragraph; close only when it clarifies the argument.
- Use past/present tenses according to field conventions and specific referents; do not mechanically enforce one tense everywhere.
- State numerical differences in the correct units (e.g., percentage points versus percent relative change).
- Do not over-cite methods or related work in Results when those citations belong elsewhere, but cite external comparators when used.
- Preserve the study's genuine terminology; do not synonym-swap labels that have operational definitions.

## 19. Exemplars and practice

Consult [`references/EXAMPLES.md`](references/EXAMPLES.md) for worked **hypothetical** transformations of expository prose into evidence-backed arguments for model evaluation, controlled experiments, qualitative interviews, null findings, and mixed-methods analysis. The examples deliberately vary sentence order and length.

Consult [`references/QUALITY-GATES.md`](references/QUALITY-GATES.md) for a concise, reusable final pre-submission checklist and a prompt to review an existing section without rewriting its science.

## 20. Source foundations and intellectual provenance

This skill **adapts** principles from the following references. The checklists, status labels, claim ledger, case-selection workflow, multi-agent roles, and punctuation defaults are **operational additions**, not quotations or official frameworks asserted by those publications.

1. Mensh, B., & Kording, K. (2017). *Ten simple rules for structuring papers*. PLOS Computational Biology, 13(9), e1005619. https://doi.org/10.1371/journal.pcbi.1005619. Particularly relevant: results as a logically connected sequence of statements supported by figures.
2. Drake, J. M., & Han, B. A. (2025). *How to write a scientific paper in fifteen steps*. PLOS Computational Biology, 21(9), e1013505. https://doi.org/10.1371/journal.pcbi.1013505. Particularly relevant: distinguishing raw results from findings, anticipating objections, arranging paragraphs and figures around the central reasoning.
3. MIT EECS Communication Lab. *Paper: Results*. https://mitcommlab.mit.edu/eecs/commkit/journal-article-results/. Particularly relevant: conclusions supported by displays, main-text nonredundancy, and clear distinction between Results and Discussion.
4. University of Manchester. *Academic Phrasebank: Reporting Results* and *Discussing Findings*. https://www.phrasebank.manchester.ac.uk/reporting-results/ ; https://www.phrasebank.manchester.ac.uk/discussing-findings/. Particularly relevant: observed-versus-interpreted findings, qualitative themes, and the variation among separate or integrated sections.
5. Verdecchia, R., & Bogner, J. (2025). *Notes On Writing Effective Empirical Software Engineering Papers: An Opinionated Primer*. https://arxiv.org/abs/2506.11002. A field-specific example of organizing by RQs, using exact measurements and concrete cases, and allowing both separate and integrated Results/Discussion structures. **Do not generalize its software-engineering-specific preferences to every discipline.**
6. George Mason University Writing Center. *Scientific (IMRaD) Research Reports: Results and Discussion*. https://writingcenter.gmu.edu/writing-resources/imrad/imrad-results-discussion. Particularly relevant: rhetorical differences between reporting measurements and interpreting findings.

**Attribution boundary:** These sources motivate editorial principles. They do not validate the effectiveness of this AI skill, its point rubric, or any specific claim about a user's empirical results.
