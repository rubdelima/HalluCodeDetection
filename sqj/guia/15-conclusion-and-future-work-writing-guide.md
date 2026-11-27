# Conclusion and Future Work: Evidence-Based Academic Writing Guide

**Target journal:** *Software Quality Journal*, Springer Nature  
**Special issue:** *Artificial Intelligence and agentic-based automation for software testing*  
**Manuscript:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Audience:** The manuscript-writing agent. This is a writing and editorial synthesis task, not an experimental investigation.  
**Scope of the deliverable:** `\section{Conclusion}` followed by `\subsection{Future Work}` within it.  
**Language:** Academic English.  
**Status:** Research directions and paragraph architecture approved by the author. Write the actual section, not another outline.

## 1. What a scientifically valid conclusion must accomplish

The Conclusion must provide the intellectual result of the paper, not another synopsis of how the experiment was conducted. This distinction is essential because this manuscript intentionally has a **Results** section that already includes interpretation and no standalone **Discussion** section. Consequently, the Conclusion has to close the argument built across RQ1, RQ2, and RQ3, explain what the combined evidence changes about our understanding of SLM-based code validation, and connect the contribution specifically to intelligent and agentic software testing.

**The indispensable question is:**

> *Can Small Language Models Reliably Detect Failures in Generated Code?*

Answer directly in the opening paragraph. The most defensible answer is **conditional and qualified**: SLMs can supply useful failure signals on some programs and categories, but the evidence does not support trusting their judgments as standalone correctness gates under the evaluated function-level Python protocol. They make both false approvals and false rejections, diagnose certain failure types poorly, and do not become uniformly reliable through specialization, static feedback, or repeated revision. This is an empirical conclusion about the tested models, tasks, prompts, oracle, and protocols, not a universal prohibition on using SLMs in software testing.

A strong conclusion must meet **all six requirements**:

1. **Answer** the title's question without a delayed, formulaic recap of the methodology.
2. **Derive** substantive answers to each RQ, rather than listing percentages or reiterating Results takeaways verbatim.
3. **Integrate** RQs to identify a discovery that would not be visible from only one experiment.
4. **Justify** why each inference follows from particular comparisons, including counterexamples and unfavorable findings when they matter.
5. **Translate** the empirical findings into bounded implications for AI-supported validation and testing automation.
6. **Extend** the research through three future studies, each motivated by an observed limitation and specified as a testable research design or question.

The Conclusion should sound like the final assessment of a researcher who has examined contrary evidence, not a sales pitch for SLMs and not an abstract written in past tense.

### Academic writing guidance underpinning this approach

The following materials are **guidance for the authoring agent**, not works to cite in the Conclusion:

- [MIT EECS Communication Lab, Paper: Discussion/Conclusion](https://mitcommlab.mit.edu/eecs/commkit/journal-article-discussion/): connect findings to the original question, explain engineering implications, acknowledge scope, and point toward the next consequential research question.
- [Verdecchia and Bogner, *Notes On Writing Effective Empirical Software Engineering Papers: An Opinionated Primer*](https://robertoverdecchia.github.io/papers/Technical_Report_2025.pdf): a conclusion should convey the lesson learned and the essence of the entire study, not simply rehash the results. The primer explicitly allows Results and Discussion to be integrated when space is tight.
- [PLOS, How to write effective discussions and conclusions](https://explore.plos.org/author-resources/how-to-write-effective-discussions-and-conclusions): make evidence-based implications, distinguish results from speculation, retain negative findings, and avoid overstatement.
- [Official SQJ special issue call](https://link.springer.com/collections/fhbcieibih): the target is AI for testing tasks, AI combined with other automation techniques, and agent-based approaches to intelligent testing automation.
- [Official SQJ author instructions](https://link.springer.com/journal/11219/submission-guidelines): **do not put bibliographic citations in the Conclusion**. This also applies to the Future Work subsection contained within it. Build on citations and evidence already provided in the manuscript.

Do not import a general writing guide's preference for a very short conclusion as an inflexible rule. The author explicitly chose a more developed, nine-paragraph concluding section because no standalone Discussion will be included.

## 2. Source-of-truth protocol: read before writing

Read the **current LaTeX manuscript** first, especially its title, Introduction if present, Methodology, three RQ sections, and Threats to Validity. Locate the real project source files instead of assuming that the last PDF or earlier draft is definitive.

Then consult the **final validated findings** and the writing handoffs from the exploration agents. The primary sources are:

- RQ1: the final evidence investigation and the RQ1 Results text, including class-specific recognition, alert quality, unanimity, and self-detection.
- RQ2: `analysis/rq2_evidence_investigation/RQ2-final-validated-evidence.md` and `RQ2-writing-handoff.md` (or their exact location in the current repository), plus the validated transition and metric tables.
- RQ3: `analysis/rq3_evidence_investigation/final_verification/RQ3-final-validated-evidence.md`, `RQ3-writing-handoff-validated.md`, and the final verification sign-off.
- Original earlier paper: the JSERD article, specifically its original `Future Work` subsection, **only to preserve the research direction**, not to copy obsolete conclusions or numerical results.
- Existing academic writing skills: `argumentative-results-writing`, the SQJ writing guide, and the concise Threats to Validity guide, wherever available in the repository.

**Precedence:** Current verified study evidence and current manuscript > signed final evidence/handoffs > earlier drafts and JSERD. When the manuscript and validated final findings conflict, do **not** silently choose a version or quietly change experiment numbers in other sections. Report the discrepancy in the editorial note; either avoid that exact numerical claim or flag it for the author's review. You may write a valid, qualified Conclusion without reopening the scientific investigation.

**No experimental work is authorized:** no inference, tests, training, new significance tests, recalculated metrics, new benchmarks, new model comparisons, or data changes. Avoid editing Results, Methodology, References, or other sections while drafting this section.

## 3. The core reasoning technique: observation -> warrant -> interpretation -> implication

Writing **a conclusion that happens to follow a result** is not the same as **showing why the conclusion is warranted**. Each substantive paragraph must include a visible reasoning chain. It need not use formulaic signposting, but the logical ingredients must be present.

**Step A: Observation.** Which verified contrast or pattern anchors the claim? Choose a *discriminating* observation, not a collection of every result. For example, specialized fine-tuning substantially reduced false alarms while missed failures increased.

**Step B: Warrant.** Why does that observation support the proposed inference? Explain the logical link: in a validation gate, clearing additional faulty programs is a different operational outcome from reducing incorrect rejections; overall label agreement obscures this distinction. Do not merely add the phrase "this highlights the importance of reliability".

**Step C: Interpretation.** What has been learned that was not known from the metric alone? For example, specialization changes the observed balance between rejecting benchmark-passing programs and approving benchmark-failing ones; the best checkpoint by exact agreement is not necessarily best for failure interception.

**Step D: Engineering implication.** What judgment, design choice, or evaluation practice should now be reconsidered? For example, checkpoint choice for a code-validation gate requires separate reporting of false alarms and missed failures. This is a *design implication*, not a claim that a deployed workflow was evaluated.

**Step E: Boundary or challenge.** Under which conditions could the inference fail, or what cannot be distinguished from the present experiment? Here the model family and test oracle are constrained, and no rationale-only ablation identifies training mechanisms.

A paragraph should **not** mechanically announce all five steps. Write natural, cohesive argumentative prose. When space is limited, a single precise sentence can combine the warrant, interpretation, and implication. Conversely, when the warrant is not obvious, devote more than one sentence to it.

### Four tests for every proposed conclusion

**Nontriviality test:** Would the claim still be true without the study? "Testing AI-generated code is important" is true before the study and therefore is not a scientific finding. "The checkpoint with the highest exact agreement also releases more erroneous candidates than another tested checkpoint" is established by the actual comparison.

**Discrimination test:** Which two plausible interpretations does the result distinguish? For example, does higher accuracy mean fewer false alarms or better detection of actual failures? The paired transition data distinguish them.

**Counterevidence test:** What finding would undermine the broad version of this claim? If some models detect many Functional failures, do not conclude that SLMs never detect errors. If tool-assisted revision has positive aggregate gains, do not conclude that feedback universally makes code worse.

**Scope test:** Could a reader reasonably misinterpret this as a universal claim about all models or deployed systems? If so, narrow it to the task-level Python experiments, tested detectors, observed oracle outcomes, and compared protocols.

### Examples: a weak statement versus a defensible scholarly inference

**Weak:** "SLMs sometimes make mistakes and therefore need more reliable evaluation."  
**Better reasoning:** A rule that approves every candidate obtains high exact agreement from class prevalence while detecting no failure. Several general-purpose SLMs fall below this reference despite raising failure alerts. Consequently, exact agreement cannot by itself determine whether a detector is suitable for the *alerting* operation that automated validation actually requires.

**Weak:** "Fine-tuning significantly improves the detector but there is still room for improvement."  
**Better reasoning:** The best fine-tuned checkpoint raises exact agreement and removes many false alarms, while the same held-out faulty programs show more missed detections. Its improved accuracy therefore characterizes a different balance of validation errors, not a uniformly more capable failure detector. Discuss what this changes about checkpoint selection rather than only reporting the gain.

**Weak:** "Pyright complements LLMs and feedback improves code quality."  
**Better reasoning:** The static tool covers a limited share of observed Runtime failures, the offline union adds only marginal recall, and the feedback condition both recovers and corrupts judgments. The **presence of an additional diagnostic source does not establish that its use improves the resulting decision**. Later revisions can remove tool warnings without satisfying functional tests. Preserve the distinction between static evidence, changed judgment, and final executable behavior.

These examples demonstrate the inference process. **Do not copy them verbatim** or repeat the same conclusion in multiple paragraphs.

## 4. Approved architecture: exactly six substantive Conclusion paragraphs

Use a single `\section{Conclusion}` and write **six prose paragraphs**. Do not create six subsubsections or label them "RQ1", "RQ2", and so on. Each paragraph should make an identifiable intellectual move and connect naturally to the next. The sequence below is deliberate.

### Paragraph 1. Answer the title and the paper's central objective

**Question to answer:** Can SLMs reliably detect failures in generated code, in the role and setting actually studied?

Open with a meaningful, direct answer, not "This paper presented a comprehensive empirical study..." and not a generic statement about the proliferation of generated code. Make the answer qualified: some models provide informative signals and some models have useful alerting behavior, but the studied detectors do not establish reliable standalone acceptance/rejection of code across the observed failure categories.

**Reasoning:** A detector's operational reliability concerns both what it catches and what it incorrectly rejects or lets through. The results across all three RQs do not support collapsing those outcomes into a single score or treating the model as an execution oracle. Introduce this analytical distinction immediately, leaving the detailed warrant to the next paragraphs.

**Avoid:** universal "SLMs are unreliable" language; claiming code accepted by EvalPlus is formally correct; recapping model lists, dataset collection, QLoRA, or the whole pipeline; reproducing the Abstract.

### Paragraph 2. RQ1: recognition, diagnosis, and the cost of alerts are different outcomes

**Intellectual contribution:** The tested general-purpose SLMs demonstrate an asymmetry between flagging a faulty program and diagnosing the actual failure class, especially Runtime. The experiments also reveal that model agreement and self-checking do not guarantee an accurate verdict.

**Discriminating evidence to draw on:**

- Always-`Correct` has 900/1,243 exact agreement (72.41%) but detects zero failing programs; 11/14 general-purpose SLMs fall below it by exact agreement.
- Runtime recall is comparatively low: no SLM exceeds 26/79; 32/79 Runtime positives are not named by any of the 14 general-purpose SLMs.
- On Runtime-only candidates, classifying a failure as Functional can trigger an alert while failing to identify the exception class; approving it entirely is a separate, riskier decision.
- Four failing candidates received unanimous approval and 14 benchmark-passing candidates unanimous rejection among the 14 SLMs; self-detection showed no general advantage.

**Warrant to develop:** The task of deciding "requires investigation" is not identical to "the failure is Runtime", and neither is identical to deciding "safe to release". High agreement can also arise from majority-class prevalence or shared errors. In a software-validation workflow, the consequences of those mistakes differ.

**Implication:** Evaluate a detector's alert-level performance and label quality separately. Consensus between LLM judgments is not a substitute for independent executable evidence. Express this as an implication drawn from observed incorrect consensuses, not as a blanket theorem about all ensemble methods.

**Avoid:** listing every model's ranking or reprinting the RQ1 summary, overusing numbers, describing model mental states, or implying that an inaccurate label always means the program was approved.

### Paragraph 3. RQ2: specialization trades rejection errors against overlooked defects

**Intellectual contribution:** Specialization achieved substantial agreement gains largely by eliminating alarms on benchmark-passing code, while allowing more benchmark-failing code to go unflagged. This is a measurable trade-off between two operational errors, not a universal improvement in defect-detection ability.

**Discriminating evidence:**

- Gemma 4 E4B base to the accuracy-oriented tuned checkpoint: 46.26% -> 78.12% exact agreement.
- False alarms: 556/900 -> 130/900; missed failures: 24/343 -> 95/343; alert recall: 93.0% -> 72.3%.
- The 469 exact-set corrections include 433 removed false alarms, 33 retipified already-alerted failures, and only 3 newly exact failing detections. In binary alert terms, 5 failing programs gain an alert while 76 lose an alert. **Never interchange these definitions.**
- Best and Weighted checkpoints rank differently: the latter has lower exact agreement but misses 65/343, compared with 95/343 for Best. Two fine-tunes do not exceed the trivial 72.41% exact floor.

**Warrant:** An optimization or checkpoint selection process maximizing overall agreement may favor reducing false accusations on the majority correct class. Its reward can conflict with the goal of intercepting defective code. The paired comparison distinguishes those outcomes on the same held-out candidates.

**Implication:** The preferable checkpoint is **task- and policy-dependent**. A release-blocking gate would need to consider the cost of missed defects; a developer-assistance signal might weigh false alarms differently. The study does **not** quantify financial costs or implement and evaluate those deployment policies.

**Boundary:** Four non-replicated fine-tuned configurations from one model family; no label-only/rationale-only ablation. Do **not** claim teacher rationales, loss weighting, balancing, training-induced thresholds, or internal reasoning caused any particular effect.

**Avoid:** calling a movement in precision alone "more reliable", or assuming the same choice is optimal for every deployment.

### Paragraph 4. RQ3: a tool's information is not the same as a correct decision or successful repair

**Intellectual contribution:** More evidence and more chances to revise do not translate mechanically into more dependable validation. The three RQ3 settings reveal different relationships between diagnostic coverage, changed judgment, and actual execution outcomes.

**Discriminating evidence:**

- Pyright marks 7/79 observed Runtime positives and 20/1,164 negatives. The offline SLM-or-tools union changes mean alert recall from 0.712 to 0.722 at the expense of additional false alarms; this is a retrospective combination, not an evaluated deployed workflow.
- Of 24,835 valid feedback detector-candidate pairs, 1,631 exact decisions are corrected and 1,896 regress. Mean alert recall increases while false alarms also increase; detector responses are heterogeneous.
- Tool-assisted revision yields positive net changes within its evaluable cohorts: 472 corrected against 255 regressed for direct and 533 against 145 for agentic. These two protocols are not identical tests of isolated feedback components.
- In verified case R3, compilation/Pyright warnings disappear but the final candidate still fails functional tests.

**Warrant:** A tool can produce diagnostically relevant text that is incomplete relative to the reference behavior; a detector can change its answer in response; and a subsequent code revision can eliminate a static symptom without fixing the functional defect. These are separate levels of measurement. R3 illustrates the logical limit, not a prevalence estimate.

**Implication:** Validation of an automated revision loop must look at **initial-to-final functional outcomes and regressions**, not only whether the model performed iterations or stopped receiving static warnings. The work cannot attribute the observed net gain *specifically* to Pyright because there is no matched iteration-without-tools control.

**Avoid:** claiming that Pyright "caused" every regression, that feedback increases accuracy on average (it did not), that the experiments measured economic/latency costs, or that the revision result proves agentic reliability in production.

### Paragraph 5. Cross-RQ synthesis: what new generalizable insight emerges from their combination?

This must be the **most intellectually consequential paragraph**. Do not merely restate that RQ1, RQ2 and RQ3 have limitations. Join the contrasting findings into a coherent conclusion that neither RQ demonstrates alone.

**Potential central insight:** The performance of an SLM-based validator is not a one-dimensional property of model competence. It is an observable profile of decisions under a specific evidence and decision protocol. On the same kind of candidate, a change can increase exact agreement, change alert coverage, or improve final generated programs, while adversely affecting other relevant outcomes.

Develop **why this conclusion is supported**, explicitly contrasting the three experimentally observed shifts:

- RQ1: class prevalence makes a high exact score compatible with zero detection.
- RQ2: adaptation improves agreement while increasing missed failures.
- RQ3: feedback increases alert coverage while adding false alarms, and iterative revisions can improve net correctness while breaking some initially correct code.

This cross-experiment convergence means that **the sign of an apparent improvement depends on the validation question being asked**, and optimizing one criterion does not establish that the whole validation process is safer or more useful. This is an empirical measurement and decision insight, not a proven universal impossibility theorem.

**What is distinctive about this paper:** It traces multiple types of mismatches on execution-labeled programs, from model judgments to specialized decisions to external diagnostic input and revision outcomes. Do **not** claim that the general idea "accuracy is insufficient" or integrating Pyright and LLMs is novel. The contribution lies in the specific **paired empirical evidence and operational consequences** across these conditions.

**Avoid:** assembling a vague pile of benefits such as low cost, local deployment, privacy, scalability, greater control, and trustworthiness. None of those is measured here. Avoid speculative explanations about why a model internally trusts a diagnostic.

### Paragraph 6. Specific implications for intelligent and agentic software testing

**Bridge to the special issue:** Show how the synthesis should inform the **design and evaluation** of AI-supported validation steps, especially systems that automatically decide whether to accept code, raise an alert, request additional verification, or revise it.

Do not say merely "this work is relevant to software testing automation". Explain **how** the findings bear on a concrete decision:

- A model judgment can be used as an **auxiliary triage signal**, not as a formal guarantee that a candidate meets its specification.
- If a system uses a detection model to stop or release code, it should report the cost-bearing error categories separately, including failure releases and unsupported rejections.
- If a system incorporates compiler and Pyright feedback, it must distinguish the diagnostic's scope from the execution behavior that the pipeline ultimately needs to establish.
- If a system revises code autonomously, it should check the consequences of the revision with an independent functional oracle or executable tests where available, because static-clean output can remain wrong.

**Crucial limitation:** These are **design recommendations and implications suggested by the observed results**. The paper did not deploy an industrial validation gate, measure the consequences of approvals in production, compare uncertainty-aware policies, or demonstrate that a proposed architecture eliminates failures. Use appropriately bounded modal verbs such as "suggests", "indicates", or "would require", while making the evidence-based conclusions themselves direct.

Close this paragraph with a specific, affirmative scientific lesson about how AI-assisted testing should be assessed, **not** a generic "future research is necessary" or an exaggerated claim that the study "paves the way".

## 5. A separate `\subsection{Future Work}` with exactly three developed paragraphs

These paragraphs are **not** three bullet points written as prose. Each should form a short argument: (1) which finding/limitation creates an unresolved question, (2) why that question matters scientifically and for automated testing, (3) the proposed experimental design, and (4) what the study could discriminate between. They should propose feasible comparisons, not guarantee their outcome.

### Future Work paragraph 1. Repository-level failure detection and realistic development contexts

**Origin:** Preserve the strongest future-work direction already identified in the original JSERD paper, updating it to the current **failure-detection** question rather than simply improving generated code. EvalPlus controls tasks and gives executable references, but its isolated Python functions do not represent repository-wide dependencies, project configuration, multiple files, interactions with internal APIs, integration tests, or evolving environments.

**Why this matters:** The failures that challenge a detector may change when the evidence necessary to understand them is distributed across a repository. The observed difficulty with Runtime and with missing or misleading static evidence raises a concrete question: which failures become detectable only with repository context, and which remain missed even when appropriate context is provided? This cannot be answered by extending the same function-level table.

**Research design to suggest:** Adapt real-repository issues or code-change benchmarks with executable tests to distinguish successful generation/repair from **correct identification of faults**. Separate conditions with limited snippets, retrieved context, and verified sufficient context; inspect nonexistent APIs, unresolved imports, cross-file contracts, environment-dependent exceptions, and integration failures. State that repositories bring extra confounders, such as context selection, environment setup, and tool access, which should be controlled instead of treating repository-level scores as directly comparable to EvalPlus.

**Potential contribution to the special issue:** Establish whether an AI-based validation component remains informative when used in the more realistic environments where intelligent testing agents operate.

**No unsupported promise:** Do not claim that any named repository benchmark is ready-made for our exact multilabel taxonomy or that repository-level evaluation will necessarily worsen performance.

### Future Work paragraph 2. Controlled attribution of tool feedback and iterative opportunities

**Origin:** RQ3 evaluates a compound revision protocol without a matched baseline that allows the same number of revisions without tool feedback. It also includes diagnostic instructions bundled with the tool output. Therefore the observed positive net improvements cannot be allocated causally to compilation, Pyright, extra attempts, or their presentation.

**Why this matters:** A testing automation workflow has to decide whether another tool interaction provides useful information or merely consumes another cycle and adds another opportunity for regression. If improvements result mainly from additional attempts, a tool-heavy architecture is not justified by this study's results alone. If a particular evidence type contributes, controlled experiments can reveal when it helps and when it harms.

**Research design to suggest:** Use matched candidates, models, prompts, and revision budgets across: (a) equal-budget revision without tool feedback; (b) compiler-only feedback; (c) Pyright-only feedback; (d) combined static feedback; and (e) executable test feedback where feasible. Consider independent measurement of feedback correctness, diagnostic class, changes in alert decisions, final functional outcomes, regressions, and measured time/token costs. The goal is to **isolate contributions**, not assume any condition will win.

**Potential contribution to the special issue:** Clarify which interactions in an agentic validation loop create additional checking value and which do not, under controlled conditions.

### Future Work paragraph 3. Reliable specialization and uncertainty-aware validation policies

**Origin:** The RQ2 specializations reduce false alarms while increasing missed failures; RQ1 includes shared false decisions across detectors. The present training bundle combines execution-derived labels and teacher rationales without a matched label-only arm, and the study evaluates mandatory label decisions rather than selective, uncertainty-aware routing.

**Why this matters:** Increasing a classification metric does not settle how a validation system should use the judgment. A developer-assistance tool and an automated acceptance gate face different consequences when they reject correct code or approve a faulty implementation. Moreover, agreement between multiple models cannot be assumed to resolve uncertainty.

**Research design to suggest:** First, independently replicate specialization with a controlled comparison of label-only, label-plus-rationale and alternative sampling/objective configurations, analyzing missed failures and false alarms by class. Then evaluate clearly defined **selective validation** strategies, such as calibrated abstention, requesting execution when evidence is insufficient, or requiring corroboration for specific error categories, including the rate at which incorrect candidates are released and the additional execution/review burden. Do not imply that model-supplied confidence scores have already been proven calibrated.

**Potential contribution to the special issue:** Move from measuring the detector in isolation toward evaluating when and how an automated testing agent should act on a fallible AI judgment.

**Discipline:** Do not invent new empirical findings about confidence, abstention, tool routing or training components. These are **research hypotheses/designs**, not demonstrated solutions. Do not start an entirely separate fourth future-work theme on quantization merely because the original JSERD mentioned it; it is lower priority than the three author-approved themes. It may be acknowledged in supporting working notes only if the author later wants to broaden the subsection.

## 6. Connecting the work to the SQJ special issue without artificial claims

The special issue explicitly welcomes AI in software testing, combinations of AI with other automation techniques, and intelligent/agent-based automation. Position this paper **precisely** at the intersection:

| Special issue concern | This paper's defensible contribution | What the paper does not establish |
|---|---|---|
| AI for software testing and validation | How SLM detectors classify execution-derived code failures, including false approvals, false alarms, and label mismatches | A complete industrial or safety-certified testing platform |
| AI combined with traditional automation | Measured coverage and error profile of model judgment, compiler signals, Pyright signals, and their offline combination/feedback | Automatic superiority of hybrid approaches |
| Intelligent/agentic iterative workflows | Measured corrections, regressions, and functional residual failures under bounded revision protocols | That static feedback alone caused net gains, or that agents safely deploy code |
| Evaluation and technical quality | Evidence that accuracy, alert recall, precision, exact labels and end-state correctness can disagree | A universal performance or cost standard for all contexts |

The relevance to the special issue should be **earned in paragraphs 5 and 6**, where a specific evaluation or design consequence follows from the observed contrast. Mentioning "agentic AI" several times is not evidence of a connection. Do not present SLMs as inherently cheaper, faster, greener or more private without measurements of those properties.

## 7. Mandatory academic style and editorial rules

### Content and integrity

- **Never add new results** in the Conclusion. All numerical facts and comparative statements must already be supported by Results and by the finalized evidence dossiers.
- When using a number, carry the correct denominator and unit. Keep candidate-level, detector-candidate, and model-task results distinct. Use at most a few decisive numerical anchors; this is not a compressed Results table.
- **Do not use bibliographic citations in `\section{Conclusion}` or `\subsection{Future Work}`.** This is an explicit SQJ instruction. References may already appear in Related Work and Results, but do not insert `\cite`, `\citet`, `\citep`, or named scholarly citations here.
- The reference "Correct" means **passed the available EvalPlus tests**. Never equate it with a mathematical proof of correctness.
- Preserve the distinction between an **incorrect failure type** and **no failure alert**. Preserve exact-set versus binary-alert counts.
- Do not infer internal confidence, thresholds, mechanisms, motivations, attention, or trust from model output labels.
- Do not make causal assertions about rationale supervision, weighting/balancing, or tool feedback without the controlled comparisons absent from this paper.
- Distinguish **empirical finding**, **bounded interpretation**, **engineering implication**, and **hypothesis for future work**. Be decisive about findings while restrained about inference beyond the study.
- Do not overemphasize "small" as an established efficiency advantage or imply comparisons with hosted models are controlled size ablations.

### Language and argumentation

- **No em dashes** anywhere in the manuscript text. Use commas, semicolons, colons, parentheses, or separate sentences.
- Use prose paragraphs, not manuscript bullet lists or numbered takeaways.
- Avoid formulaic openings such as "In this paper, we investigated...", "The findings highlight the importance of...", "The results underscore...", and "This study paves the way for..." when they merely assert importance without a grounded consequence.
- Avoid generic strings of benefits: "cost efficiency, privacy, local deployment and scalability". The study did not measure these benefits.
- Avoid abstract stacked nouns such as "enhanced trustworthiness and comprehensive reliability of automated AI-enabled ecosystems". Prefer exact referents: a false alert, a missed Runtime exception, a passing test suite, a revision-induced regression, a compiler warning, a held-out candidate.
- Do not end every paragraph with the same paraphrase of "therefore, execution testing remains important". Different paragraphs must deliver distinct insights.
- Do not assume more adjectives make an argument stronger. The warrant should carry the force, not terms such as "remarkable", "groundbreaking", "significant" without statistical or substantive support.
- Limit methodology recaps to what the reasoning requires. No model roster or paragraph about collecting 18,579 rationale records in the Conclusion.
- Use natural paragraph transitions: RQ1 establishes judgment ambiguity; RQ2 asks whether adaptation resolves it; RQ3 examines what external evidence and revision add; synthesis draws out the common decision problem; implications identify what testing workflows should measure.

### Extent and page economy

The author's editorial target is **approximately 15 pages for the whole article**, not a journal-imposed maximum. The current manuscript is substantially longer, so every sentence should justify its space. However, the author explicitly rejects a three-paragraph Conclusion. Preserve the **six plus three** agreed paragraphs.

Suggested **soft target: approximately 750 to 950 English words in total**, with roughly 500 to 650 words for the six Conclusion paragraphs and 250 to 350 for the three Future Work paragraphs. This is a planning target, not a quota. A well-supported argument may be slightly longer; cut redundancy before cutting necessary reasoning. Do not pad paragraphs to a fixed word count.

Do not add figures or tables to this section. Do not build a separate Discussion. Do not split Future Work into three named subsections. One subsection with three connected paragraphs is the approved architecture.

## 8. Workflow for the writing agent

### Phase A: evidence-to-claim planning (private/intermediate, not manuscript text)

Before drafting, construct a compact nine-row **argument ledger**. One row per paragraph, with fields:

`paragraph_id | central_claim | supporting_result_reference | warrant | strongest_qualification | distinct_takeaway | relation_to_special_issue`

For the three Future Work paragraphs, use:

`research_gap | why_it_matters | controlled_next_study | what_competing_explanations_it_could_separate | limitations`

The purpose is to **prove that every paragraph earns its place**. Do not just turn the ledger into nine template paragraphs. A sentence-level evidence trace can stay in a separate author-facing working file, where citations and source references are permitted; the submitted Conclusion itself should contain none.

### Phase B: compose the six-paragraph Conclusion as a connected argument

Draft the opening answer to the title first. Then draft RQ1/RQ2/RQ3 individually, ensuring each explains a **different** inference. Draft the synthesis **after** the three RQ paragraphs, so it genuinely emerges from their contrasts. Draft the automation implications last, anchored in decisions a testing workflow would make.

Do not write all paragraphs concurrently and paste them together without checking continuity; that commonly produces duplicated opening and closing sentences. If using subagents, allow parallel **evidence reviews and candidate warrants**, but appoint one lead writer to produce and harmonize the final prose. No new analyses are needed.

### Phase C: compose Future Work as three arguments

For each paragraph, explicitly connect an unresolved limitation to a feasible, discriminating research question. Explain what the new design reveals that the current dataset cannot reveal. Preserve the JSERD's priority on real repositories, and integrate the newly identified needs for controlled feedback comparisons and uncertainty-aware specialization.

### Phase D: perform an adversarial editorial review

For each paragraph, answer:

1. What exact claim does this paragraph defend? Can the reader find its evidence in Results?
2. Where is the inference explained, instead of merely pronounced?
3. What alternative interpretation or boundary is relevant? Is the claim too broad?
4. Is the takeaway **new relative to other paragraphs**, not just differently worded?
5. What does this teach a researcher or designer of AI-based testing automation, specifically?
6. Does the paragraph read like the end of an empirical study rather than an Abstract, Introduction, Results summary, or proposal?

Then **remove repetition**. The overall thesis should appear in the opening answer, develop through the RQs, and mature in the synthesis; it should not recur as a nearly identical generic sentence nine times.

### Phase E: integrate in the manuscript

1. Find the real main `.tex` source and any `\input` or `\include` files it uses.
2. Replace only the existing Conclusion placeholder or draft with `\section{Conclusion}` containing six paragraphs and `\subsection{Future Work}` containing three paragraphs.
3. Do not create a standalone Discussion. If an empty Discussion placeholder exists and the author already approved its removal, remove **only that empty placeholder**, not RQ discussions or other content. If the Discussion contains substantive manuscript text, do not remove it without permission.
4. Preserve existing labels, styling, and the Springer Nature `sn-jnl` document structure. Do not alter the Introduction, Abstract, Related Work, Results, threats, tables, figures, declarations, or references as part of this task.
5. Check that there are no `\cite*` commands in the two sections and no em dashes in their text.
6. Compile if the existing project tooling is available. If it is not, deliver the complete LaTeX section and report why integration or compilation could not be performed. Never claim compilation without a successful build.
7. Report the section's approximate word count and any **specific** source discrepancy that affected a claim. Do not use a generic self-congratulatory quality report.

## 9. Acceptance checklist: pass/fail

The writing is ready for author review only when all checks pass:

- [ ] The first paragraph directly and correctly answers the manuscript title's question, with a bounded conclusion.
- [ ] Exactly six substantial Conclusion paragraphs, followed by one Future Work subsection with exactly three developed paragraphs.
- [ ] The RQ1, RQ2, and RQ3 paragraphs each provide a warrant and an insight **beyond** the Results summary.
- [ ] At least one synthesis conclusion depends on **more than one RQ**, rather than merely adding three findings.
- [ ] The Conclusion communicates concrete implications for AI-enabled and agentic testing automation, without pretending the paper built a fully validated automated testing system.
- [ ] Quantitative examples, if used, have correct denominators and do not mix incompatible RQ3 units or RQ2 transition types.
- [ ] Both negative and positive evidence are retained; nothing is called a uniform improvement where exceptions contradict it.
- [ ] Future Work 1 motivates repository-level fault diagnosis; Future Work 2 motivates controlled tool-feedback attribution; Future Work 3 motivates training ablations and selective/uncertainty-aware validation.
- [ ] Each future direction says **why** it matters and **what the new study could establish**, not merely that it "should be investigated".
- [ ] No fresh results, unsupported generalizations, internal-mechanism narratives, or untested claims of safety/cost advantage.
- [ ] No references or citation commands in Conclusion or Future Work; no em dashes; no generic AI-sounding benefit lists.
- [ ] No new Discussion section and no unrequested edits to other sections of the manuscript.
- [ ] Concise in relation to the overall 15-page editorial goal without reducing the agreed structure to short, empty paragraphs.

## 10. Required deliverables

1. **The complete English, LaTeX-ready Conclusion and Future Work text**, not merely an outline.
2. **A paragraph-to-evidence ledger** kept outside the manuscript, identifying the exact RQ results supporting each interpretive claim and the limitation that bounds it.
3. **A short editorial audit** reporting paragraph counts, approximate word count, logical overlaps removed, and whether the manuscript was successfully integrated and compiled.

**Final instruction:** Write conclusions that the experiments earn. Explain **why** they follow from the observed comparisons, **what competing reading they rule out**, and **what they imply for validation and agentic testing practice**. Strong conclusions are not broad declarations. They are the most informative claims that remain defensible after considering the data, contradictory evidence, and the limits of the research design.
