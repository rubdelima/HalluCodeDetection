# Introduction Writing Guide: Scientific Positioning, Research Gap, and Empirical Contributions

**Manuscript:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Target journal:** *Software Quality Journal* (Springer Nature), Original Paper  
**Target collection:** *Artificial Intelligence and agentic-based automation for software testing*  
**Audience:** The manuscript-writing agent  
**Output language:** Academic English  
**Task:** Write and integrate the actual `\section{Introduction}` in the current LaTeX manuscript, following the seven-paragraph scientific argument approved by the author. This document is an authoring specification, not text to paste directly into the paper.  
**Authorized scope:** Introduction only. Do not perform experiments or independently rewrite other sections.

## 1. Editorial objective and non-negotiable decisions

Produce an Introduction that gives the reader a **specific reason to care about the reliability of SLM-generated code-failure judgments as components of automated validation**. The paper is not a generic comparison of code generators, a celebration of SLM efficiency, a standalone hallucination taxonomy, or an implementation report for a new testing agent. It investigates what happens when a model judges already-generated code before the reference test suite is executed, how specialization changes that judgment, and whether conventional static diagnostics improve it or introduce new decision errors.

The Introduction must lead to **the journal collection's actual scientific concerns through the article's own question**, not through an explicit declaration of venue fit. The reader should see a concrete connection to intelligent software testing, automated validation and triage, verification signals, static analysis, tool-assisted feedback, and the risks of automated decisions. **Do not write “this paper is appropriate for this special issue”, “in the context of the special issue”, or similar sales language anywhere in the manuscript.** This alignment is achieved by the problem, experimental questions, and implications, not by referencing the call.

The author approved the following structure:

1. **Why the problem matters:** significance of evaluating generated code before an automated workflow accepts or acts on it.
2. **Why it is hard:** distinct errors of detection, classification, and false rejection; different evidence available to models and static tools.
3. **One compact literature-to-gap paragraph:** what closely related studies contribute and the precise evidence they do not establish for *this* question.
4. **Central empirical idea and three explicit RQs:** explain what the study investigates, then give RQ1, RQ2, and RQ3 verbatim.
5. **Important technical details:** sufficiently concrete overview of test oracle, candidates, labels, model conditions, adaptation, diagnostics, and comparison designs.
6. **Evaluation and discriminating findings:** a small number of credible numerical contrasts, followed by what these contrasts mean for testing automation.
7. **Explicit, distinct contributions:** preferably three concise contribution bullets that report *knowledge obtained*, not merely work performed. A final paper-roadmap sentence is optional, not an eighth required paragraph.

This is a **seven-movement Introduction**, not an obligation to produce seven typographical blocks if RQs and contributions appear as lists. Do not add a standalone subsection called `Motivation`, `Research Gap`, `Contributions`, or `Paper Organization` just to label these moves. The reader should experience one coherent introduction.

The author plans to reduce an approximately 30-page draft toward **15 pages overall**. The Introduction should therefore target roughly **700-950 words including displayed RQs and contribution bullets**, adjusting for the final template and the amount of evidence necessary to make the argument credible. This is an editorial budget, **not a journal requirement**. Seven strong moves matter more than a word limit; remove redundant methodological detail and generic motivation before cutting the actual gap, RQs, or findings.

The author also decided there will be **no independent Discussion section**. The Results section contains interpretation, and the Conclusion develops cross-RQ implications. The Introduction must preview that substantive arc without duplicating either section.

## 2. Why this structure is an academically defensible Introduction

Use the user's seven-paragraph template as the local structure, informed by the widely used **Create a Research Space (CARS)** model and field-specific engineering-writing guidance:

- **Establish the research territory (moves 1-2 here):** introduce the real validation problem and why it is important and technically difficult. Avoid opening with broad slogans about AI transforming software engineering.
- **Establish a defensible niche (move 3):** acknowledge what earlier work already demonstrates, then explain the *unresolved measurement question* that matters for applying SLM judgments to automated validation.
- **Occupy the niche (moves 4-7):** provide the empirical objective and RQs, the way the study examines them, the findings that follow, and exactly what knowledge the paper contributes.

The exact seven-paragraph layout is **a project decision**, not an official SQJ article template or an inflexible scientific law. What matters academically is the logical progression and the defensibility of the niche.

### External writing sources for the writer (do not cite these as research evidence in the paper)

1. [MIT EECS Communication Lab, Paper: Introduction](https://mitcommlab.mit.edu/eecs/commkit/journal-article-introduction/). An effective Introduction answers the problem, its importance and difficulty, the approach, and the new contribution. The MIT guide explicitly recommends working backward from genuine contributions to the problem and using only the technical details needed for motivation.
2. [University of Waterloo Writing and Communication Centre, Creating a Research Space (CARS)](https://uwaterloo.ca/writing-and-communication-centre/creating-research-space-cars-model). Introductions establish context, identify a defensible niche, then present the objective, research questions, methods, and sometimes principal findings.
3. [Lund University, Academic Writing in English: Structure of Introductions](https://www.awelu.lu.se/writing/writing-stage/structuring-the-text/structure-of-introductions/). A gap must lead naturally to the specific contribution rather than appear as a generic unaddressed area.
4. [Evidence-based understanding of introductions of research articles](https://link.springer.com/article/10.1007/s11192-020-03475-9). A scholarly examination of CARS moves; the pattern includes establishing a territory, establishing or extending a niche, and introducing the research. This is a rhetorical model, not proof that every article must use the same number of paragraphs.
5. [Original special-issue call](https://link.springer.com/collections/fhbcieibih). The collection encompasses AI for testing tasks and its combination with traditional automation; agentic systems are relevant but **not a precondition** for a contribution. The paper need not claim to build an autonomous testing platform.
6. [Official SQJ submission guidelines](https://link.springer.com/journal/11219/submission-guidelines). Consult the journal's current instructions before integrating LaTeX and before final submission. Do not infer a 15-page mandate or a requirement to name the special issue in the introduction.

The communication and writing references above guide the manuscript's rhetoric. **Only the relevant software-engineering and code-evaluation research belongs in the paper's bibliography.**

## 3. Source-of-truth and manuscript-reading protocol

**Before writing a sentence, read the current manuscript**, particularly the actual title, existing `\section{Introduction}` (which may be empty in an older rendered PDF), the latest `Background and Related Work`, Methodology, Experimental Setup, all three Results subsections, Threats to Validity, and current Conclusion. Avoid assuming that `main.pdf` or an older exported PDF is the current source. Find the actual LaTeX project and read the live `.tex`/`.bib` files.

### Scientific evidence precedence

1. **Final validated experiment evidence**, actual source tables, and signed audit handoffs, when available.
2. **Current authoritative manuscript wording**, provided it agrees with the validated evidence. If not, identify the discrepancy instead of changing another section without authorization.
3. **Current related-work section and verified bibliography**, especially what prior papers genuinely studied.
4. **Author-approved research strategy and writing guides**, only when consistent with the current dataset and labels.
5. **Earlier JSERD article and historical manuscript versions**, as background or conceptual lineage, not a source for superseded numerical claims.

Read the following local/project materials if present:

- `01-research-strategy.md`, `02-sqj-writing-guide.md`, `03-related-work-guide.md`, and the manuscript's current `.bib`.
- `08-RQ1-parallel-writing-agent-prompt.md` and current RQ1 Results, especially final validated outcomes and denominator rules.
- `analysis/rq2_evidence_investigation/RQ2-final-validated-evidence.md` and `RQ2-writing-handoff.md`, or their real project locations.
- `analysis/rq3_evidence_investigation/final_verification/RQ3-final-validated-evidence.md`, `RQ3-writing-handoff-validated.md`, and verification sign-off, or their real locations.
- `14-threats-to-validity-writing-guide.md` and `15-conclusion-and-future-work-writing-guide.md` for narrative continuity and correct claim boundaries.

**Critical precedence example:** An *older* research-strategy guide discussed five standalone outcome categories. The **current verified study** uses four **top-level detector outputs**: `Syntax Error`, `Runtime Error`, `Functional Error`, and `Correct`. Delivery-contract mismatch is a **Syntax subtype**; a timeout-based performance failure is a **Runtime subtype**. Neither is an additional top-level classifier key. Follow the current manuscript and validated evidence, **not the older five-output design**. `Runtime` and `Functional` may coexist, whereas `Correct` is exclusive.

**Never treat missing data as empty predictions.** RQ3 has 24,860 attempted detector-candidate pairs, of which 24,835 are valid, with 19 majority ties and six missing/error responses. Do not use the superseded 24,841 as the valid denominator. There is normally no reason to put these accounting details into the Introduction at all.

**No new research is authorized by this writing task:** no new model calls, fine-tuning, testing campaigns, statistical comparisons, changes to the data pipeline, or unapproved corrections of reported counts. The writer should use verified facts and focus on argumentation. If an apparent discrepancy cannot be resolved from the final evidence, avoid the disputed numerical claim or record the issue for the author.

## 4. The core intellectual argument the Introduction must establish

The Introduction's central question is **not** “Can SLMs write correct code?” It is **“Can their judgments about generated code be relied on when used as automated validation signals?”** These are different objects of evaluation.

A generated candidate may fail a reference test even when it compiles. A model can inspect the code and the task description before that test is run and claim `Correct` or assign one or more failure categories. In a hypothetical validation process, that claim might trigger an investigation, a rejection, or a revision. However, the claim is itself fallible. A missed failure permits a bad candidate to pass an early check; an unsupported alert interrupts a candidate that the reference tests would accept; a wrong failure category may direct debugging toward an unrelated issue. This is why a model-judgment benchmark is relevant to **the reliability of intelligent testing and validation decisions**, not just a code-generation leaderboard.

Two additional questions follow naturally from this premise. First, **does specialization improve all kinds of reliability, or merely different kinds of mistakes?** Second, **does introducing deterministic diagnostic information into the judgment make the combined decision better, or can the model use an irrelevant warning and become less accurate?** The experiments measure these questions without claiming to have developed or deployed an end-to-end autonomous testing system.

A useful conceptual division for all seven paragraphs:

| Concept | Concrete meaning in this study | Why the distinction matters |
|---|---|---|
| Generation quality | Whether a candidate passes the available execution tests | A generator success rate is **not** a detector's trustworthiness |
| Binary alert coverage | Whether any failure label is raised for a failing candidate | Determines which defective candidates an alert stage intercepts |
| Exact-set diagnosis | Whether the entire predicted label set matches the reference label set | Captures error-category accuracy, including co-occurring failures |
| False alarm | A failure alert on a program labelled `Correct` by the finite test oracle | Relevant to rejected or unnecessarily revised code |
| Specialization | Matched base vs retained fine-tuned checkpoints on the same candidates | A metric gain may be accompanied by worse failure interception |
| Standalone tool signal | Compilation status or selected Pyright diagnostics | Deterministic within scope, but not a proof of functional correctness |
| Feedback-conditioned judgment | Same detector and candidate with added compiler/Pyright information | Measures changes in the detector's output, including regressions |
| Iterative revision | A model can submit or revise a candidate in a tool-assisted loop | Net improvement belongs to the **combined protocol**, not to a tool's isolated causal effect |

### A required problem-to-contribution inference

The narrative must make the link explicit: **if an automated validation stage relies on judgments rather than executing its reference tests immediately, its relevant reliability criteria are not only agreement with reference labels but also false approvals, false rejections, and incorrect diagnostic categories.** The paper provides empirical evidence about these distinct failures and what happens when model adaptation or static diagnostics change them.

This is a bounded scientific insight, not a claim that the paper has optimized release policies, reduced testing cost, guaranteed safety, or proved the superiority of a hybrid architecture.

## 5. Detailed, paragraph-by-paragraph drafting specification

### Paragraph 1: Why is the problem important?

**Rhetorical function:** Establish a concrete software-validation decision that matters to quality assurance.

**Opening situation:** AI-generated source code may be syntactically valid yet fail when tested for its intended behavior. Automated coding and code-review workflows need signals about whether a generated candidate should be accepted, investigated, or revised. Those signals matter because the validator's error is not just another model prediction: it can determine which code proceeds without further examination and which valid code is unnecessarily stopped.

**Build an argument, not a slogan:** Introduce a specific tension: the usefulness of early validation depends on both detecting defects and avoiding unsupported rejection. Make clear that the *reference* for this study is observed execution outcome on available tests. If the first paragraph mentions automated review/testing workflows, do so as an application motivation, not as a deployment setting already evaluated.

**Suggested logical progression:** generated code can be behaviorally wrong -> a validation step is valuable -> an automated judgment can itself be wrong -> confidence in that judgment is therefore a measurable software-quality problem.

**Do not:** begin “Artificial intelligence has revolutionized software development,” state unmeasured adoption or cost statistics, claim that LLM-generated code is generally insecure, or confuse programs that pass a benchmark with mathematically proven correct programs.

**Ending obligation:** Set up Paragraph 2 by suggesting that deciding program correctness *without test execution* is difficult for reasons beyond syntax checking.

### Paragraph 2: Why is the problem technically difficult?

**Rhetorical function:** Explain the different forms of uncertainty and why the familiar proxies for code quality are insufficient.

A useful sequence is:

1. **Incomplete evidence:** a detector sees a task description and candidate code; it does not see the held-out test oracle, expected outputs, or failing traces at inference time.
2. **Different failure categories:** syntax/format compliance, runtime exceptions/timeouts, and functional deviations demand different evidence. A single `Correct` vs `Incorrect` metric conceals diagnostic mistakes.
3. **Asymmetric decision errors:** wrongly approving a failing program differs from wrongly accusing one that passes tests. Exact agreement and fault-alert recall are not interchangeable.
4. **Tool mismatch:** compilation answers a constrained question about source code; a type checker's warnings may not reflect the benchmark's execution environment or the actual runtime failure. Passing these checks does not imply passing functional tests.

The paragraph should make the later three RQs feel necessary **before listing them**. It is not a miniature Methodology: do not detail the JSON schema, tool versions, normalization algorithm, p-values, or training hyperparameters here.

**Ending obligation:** Lead the reader to ask which of these difficulties has already been examined in prior research and which combination requires empirical study.

### Paragraph 3: What does existing research establish, and what is the precise gap?

**Rhetorical function:** A single tight paragraph of selective literature engagement, ending in a testable gap. This is not a second Related Work section.

**Use the actual related-work findings in the manuscript, without misrepresenting them:**

- **Generated-program failure characterization and execution references:** CodeHalu and EvalPlus help define and observe failures in generated artifacts. They do not, by themselves, measure whether a separate SLM accurately diagnoses the same artifact before execution.
- **Model-as-judge and overcorrection:** CodeJudge evaluates semantic correctness via model judgments. Jin and Chen and Zhan et al. discuss limitations of model evaluation, including unjustified rejections/patch assessment. Do not claim that false positives or model judges have never been studied.
- **Specialized detectors:** Andriushchenko et al. examine a lightweight detector at a different granularity and from different representations. Hsieh et al. motivate rationale-based supervision but did not establish that teacher rationales improve our code-failure classification task. Do not suggest that specialization itself is new.
- **Tool-assisted code evaluation and repair:** Dolcetti et al. already study LLM-based assessment and revision with testing and static-analysis feedback. Chen et al. study self-debugging with feedback. Therefore **do not** claim to be the first to combine LLMs and static analysis or the first to attempt agentic repair.

**Preferred literature selection for a single paragraph:** cite approximately **3-5 targeted sources**, representing judge reliability, specialization, and feedback, plus one oracle/benchmark paper if needed. Do not force every reference above into this paragraph. Use the exact citations from the current `.bib`; examples of keys available in the project's reference bundle include `tong2024codejudge`, `jin2026reviewers`, `andriushchenko2026efficient`, `dolcetti2026feedback`, `liu2023evalplus`, `tian2025codehalu`, and `hsieh2023distilling`. Confirm keys against the live bibliography instead of inserting a guessed key.

**The niche to articulate, with appropriate qualification:** The reviewed studies provide evidence for individual tasks such as judging program correctness, training specialized detectors, or revising code with tool feedback. They do **not jointly establish**, under *this controlled candidate-level design*, how SLMs trade failure interception against false alarms and exact diagnosis, how matched specialization changes that trade, and how predictions change when the same models receive selected static diagnostics.

**Construct the gap as a concrete missing comparison**, not as “few studies exist” or “this important problem remains unexplored.” Narrow claims are stronger. A defensible model of the gap is:

> The unresolved issue is not whether language models can produce correctness judgments or whether feedback can assist code repair, but whether their failure diagnoses provide sufficiently reliable additional evidence for automated validation when unsupported alerts, missed failures, and changes under static feedback are measured on comparable programs.

This is a **logic example for the writer**, not mandatory verbatim manuscript prose.

**Originality test:** After writing, could a reviewer cite Dolcetti or CodeJudge and directly refute a novelty claim? If yes, rewrite the claim at the level of the **specific evidence, comparison, and evaluation target** introduced here.

**Ending obligation:** Point to the empirical question the current study was designed to answer.

### Paragraph 4: What is the central research idea, objective, and what are the RQs?

**Rhetorical function:** State the study's actual contribution type: an empirical evaluation of SLM-based failure judgments as prospective pre-execution validation signals, not a new classifier architecture or autonomous testing engine.

**Core idea:** Assess the **trustworthiness of the decision** rather than only the quality of code generation or the number of detected defects. Organize the evaluation around three linked perspectives: baseline failure detection across categories, specialized fine-tuning on matched examples, and model-tool complementarity and feedback.

The objective should follow naturally from the literature gap:

> The study evaluates how reliably SLMs can identify observable failures in generated Python candidates and whether specialization and static-analysis feedback alter that reliability, considering both the defects they flag and the incorrect judgments they produce.

This is a *conceptual formulation*, not prescribed wording. Prefer a sentence that flows organically from Paragraph 3.

**Insert the three exact, approved RQs verbatim** (as a short enumerated or itemized block if the format allows):

- **RQ1:** How reliably can small language models detect different types of failures in AI-generated code?
- **RQ2:** To what extent does specialized fine-tuning improve the reliability of code-failure detection?
- **RQ3:** How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?

Keep the current manuscript's official wording if its exact text differs only in spelling of the expanded acronym. Do not split, add, or reformulate RQs without approval. No standalone generation-only RQ, no fourth RQ for self-detection, no independent RQ for iterative repair.

**Make the link between RQs argumentative:** RQ1 asks if the original judgment is dependable; RQ2 asks how supervised adaptation changes its errors; RQ3 asks what happens when tool signals are supplied or combined. If this progression is already clear in the preceding sentences, do not tack on an extra formulaic recap after the RQ block.

**Teaser figure rule:** The user's original academic template allowed pointing to a teaser figure. Do so **only if a suitable, existing figure actually illustrates the research design or key reliability trade-off**. Never invent or require a new figure to satisfy an outline. With a 15-page editorial goal, a new teaser usually needs a strong justification and may duplicate Results figures.

### Paragraph 5: What technical details are essential to understand the study?

**Rhetorical function:** Show the paper is an *actual controlled empirical study* that can answer the RQs. Make methodological choices intelligible without reproducing Methodology or Experimental Setup.

Potential details, prioritized by causal/measurement relevance:

1. **Corpus and oracle:** 563 HumanEval+ and MBPP+ programming tasks supplied by EvalPlus, with execution-derived reference labels, yielding **6,193 generated candidate programs** across the evaluated generator configurations. A held-out subset of **113 tasks and 1,243 candidates** is used for matched detector comparisons. These are **not interchangeable populations**.
2. **Prediction target:** four top-level outcome labels, with `Runtime` and `Functional` able to coexist; a model judges candidate code using task text and code without receiving the reference-test outputs at inference.
3. **Conditions for the three questions:** general SLM judgments (RQ1), a matched base model against four retained specialized Gemma 4 E4B checkpoints (RQ2), and compiler/Pyright outputs alone, retrospectively combined with predictions, or supplied as feedback to the same detectors (RQ3).
4. **Feedback/revision:** tool-assisted revision is a separate protocol capped at five cycles and ultimately evaluated by the reference tests. The revision cohorts are **not identical** to the matched 1,243-candidate detector cohort.
5. **Statistical unit:** the task is the grouping unit for held-out splitting and task-clustered uncertainty; different model judgments of one candidate are not independent programs.

The paragraph **need not contain all five**. Choose the details that answer “how can these claims be tested?” and defer the rest. A coherent compact version will usually mention the oracle, held-out programs, four label categories, and the three families of comparisons. Do not let a table of checkpoint sizes or a catalogue of implementation dependencies swallow the introduction.

**Distinctions the text must preserve:** `1,243` candidates from 113 held-out tasks versus `6,193` full-corpus candidates; `20` detector conditions in RQ3 versus `14` general-purpose SLMs in the RQ1 summary; offline combination versus *actual* feedback conditions; task-clustered uncertainty versus candidate-independent significance. A high-level Introduction often does not need every one of these quantities.

**Training claims:** Teacher-generated explanations were used alongside labels derived from execution. Without a label-only ablation, the Introduction must not say that rationales themselves caused better predictions.

**Tool claims:** Pyright warnings are a restricted diagnostic mapping, not proof of Runtime/Functional failure; compilation does not validate arbitrary functional behavior. Tool-assisted revision outcomes reflect the whole loop, not an isolated “benefit of Pyright.”

**Ending obligation:** The reader should now be prepared for Paragraph 6's quantitative findings without needing full procedural details.

### Paragraph 6: What are the most important findings, and why do they matter?

**Rhetorical function:** Anticipate the *knowledge* generated by the experiments with a few decisive numbers and interpretive sentences. This paragraph should work as a scientific promise to the reader: the Results will justify the story introduced here.

**Choose a small number of discriminating anchors (not a miniature abstract or table):**

**RQ1 anchor, candidate choices:**

- In the held-out cohort, an “always Correct” rule matches **900/1,243 (72.41%)** reference label sets while flagging no defective program. **Eleven of 14 general-purpose SLMs** fall below that exact-set baseline. This exposes why aggregate agreement by itself can misrepresent failure interception.
- **32/79 Runtime-positive candidates** had their Runtime label missed by every one of the 14 SLMs. Do not generalize from this to all runtime faults or all models.
- **Four failing programs** were unanimously accepted as Correct by the 14 SLMs, while **14 programs accepted by the reference tests** were unanimously flagged. Do not claim ensemble methods in general are worthless or that consensus is always wrong.

**RQ2 anchor, highly recommended because it identifies the trade directly:**

- Comparing the Gemma 4 E4B base and best exact-agreement fine-tune on the same 1,243 candidates: false alarms fell from **556/900 to 130/900**, while missed failures increased from **24/343 to 95/343**. The checkpoint with the highest exact agreement is not the checkpoint that intercepts the most defects. Do **not** present the effect as an isolated benefit or detriment of rationales, balancing, or one optimization component.

**RQ3 anchor, choose between feedback and revision depending on coherence:**

- In **24,835 valid matched detector-candidate pairs**, static feedback was associated with **1,631 corrected and 1,896 newly incorrect exact-set judgments**. Mean alert recall rose, but more unsupported alerts were introduced than removed. The direction is heterogeneous across detectors; it is not a universal decline.
- In separate revision protocols, the net correction rates were **+3.64 pp for direct** and **+6.51 pp for agentic** in their respective eligible cohorts; both had regressions, and **there was no matched iteration-only control**. These cannot be described as a causal improvement caused by static tools or a general head-to-head superiority claim for an agentic architecture.
- A fixed retrospective union of tool and SLM predictions increased mean alert recall from **0.712 to 0.722**, with approximately **6.3 additional false alarms per detector**. This is not a deployed combination and should not be confused with tool feedback.

**The preferred argumentative shape:** one discriminating observation from RQ1 -> one paired trade-off from RQ2 -> one qualified RQ3 observation -> one **single** synthesis sentence stating why these findings change how detector reliability should be assessed for automated validation. In approximately **140-185 words**, the writer will likely need only **2-3 numerical contrasts** plus qualitative linkage. Do not print all options above. Do not use p-values or confidence intervals in this short paragraph unless an inferential claim specifically requires them and the interval comes from final validated evidence.

**Examples of interpretation to earn, not merely state:**

- Failure interception, exact diagnostic agreement, and false rejection quantify **different operational consequences** of one judgment.
- An accuracy-oriented fine-tune can reduce incorrect rejections while increasing overlooked defective programs; therefore a checkpoint's suitability depends on what the validation stage is intended to prevent.
- Static feedback may increase the number of failures a model flags without improving its overall exact diagnoses; the signal's relevance to the observed failure matters.
- Improved program correctness after an iterative protocol does not imply that the **static diagnostic alone** produced the improvement.

**Do not** call the evaluated detectors “unsafe,” “ready for production,” or “unsuitable for all testing” on the basis of this benchmark. Do not infer time, compute, labor, or money savings because no operational costs were measured.

### Paragraph 7: What are the article's contributions to knowledge?

**Rhetorical function:** Tell the reader what the field can learn or reuse, **not** simply list experimental steps.

**Preferred form:** a brief lead-in sentence followed by **three compact bullets** corresponding to the three RQs. At most four if an additional claim is genuinely distinct and evidenced. Do not use a long nested list; contribution bullets should remain within the overall Introduction word budget.

**Contribution 1, reliability characterization:** An empirically grounded comparison of SLM-generated failure judgments across error categories, exposing differences between binary defect interception, exact category diagnosis, false alarms, shared mistakes, and self-evaluation under an execution-derived oracle. Its novelty resides in the **specific analysis and findings**, not in inventing “LLMs as judges.”

**Contribution 2, specialization trade-off:** Matched evidence of how a supervised adaptation procedure changes false alarms and missed failures on the *same* candidates, showing that better label agreement may coexist with lower sensitivity. Do not call the dataset a new released benchmark unless an actual release exists, or promise that labels/rationales individually caused the change.

**Contribution 3, static tools and feedback:** Quantify what compiler and selected Pyright diagnostics add or fail to add, how supplying feedback changes SLM judgments, and how tool-assisted revision protocols trade net corrections against regressions. Avoid claiming a new state-of-the-art fusion algorithm, a tested production architecture, or a causal decomposition of tool feedback versus extra iterations.

**A contribution is not:** “We used 14 models,” “we generated 6,193 programs,” “we used QLoRA,” “we integrated Python compilation with Pyright,” “we analyze three RQs,” or “we provide insights into reliability.” Those are methods or vague descriptions unless connected to a specific measured finding or usable evidence.

**Good contribution test:** Can the reader explain what previously uncertain question is now better answered, what comparison establishes it, and the limitation of that answer? If not, revise the bullet.

**Roadmap:** The user's original seven-point template suggested a final paper overview. A **single short roadmap sentence after the contributions** may be added if it helps navigation and the page budget permits. It is not required. If used, reflect the actual current manuscript and its absence of a standalone Discussion: `Background and Related Work`, `Methodology`, `Experimental Setup`, `Results`, `Threats to Validity`, `Conclusion`. Do not refer to a section removed from the actual paper. Do not add an eighth ceremonial paragraph merely to say that the paper is organized into sections.

## 6. How to argue scientific relevance rather than merely declare it

A frequent weak Introduction takes the form “AI is important; validating AI is challenging; existing work is limited; we evaluate models; our results are promising.” The logical defect is that **nothing explains why the particular comparison changes what the community knows**.

For every substantive claim that motivates the study, require an identifiable reasoning chain:

**A. Actual engineering situation** -> Where could this judgment be used? For example, a pre-execution validation stage that directs investigation or revision of generated code.

**B. Failure mode** -> What can go wrong? False approval, false rejection, wrong category, or acting on an irrelevant static warning.

**C. Unresolved knowledge** -> Why do existing generation scores, model-as-judge studies, or tool-assisted repair papers not settle the exact reliability trade evaluated here?

**D. Empirical comparison** -> Which matched observations test that question? Same candidates, reference outcomes from tests, alternative detector configurations, feedback on/off conditions.

**E. Implication** -> Which assessment or design decision changes? A validator cannot be selected solely by exact agreement when failure interception and false rejection move differently.

**F. Boundary** -> What was *not* shown? No repository-scale effectiveness, no independent test-suite quality guarantee, no production adoption, and no isolation of tool-feedback causality during iterative revision.

These are reasoning requirements, **not** six sentences to repeat in every paragraph. Use them to design the narrative and let each of the seven paragraphs do a distinct share of the argumentative work.

### Claim-strength examples (fragments for evaluation, not final manuscript prose)

| Weak or misleading claim | Why it fails | Stronger direction grounded in this study |
|---|---|---|
| “SLMs are becoming essential for reliable software testing.” | Importance is asserted, actual adoption/usefulness is unmeasured | Explain that SLM judgments are prospective validation signals whose missed failures and false alarms must be quantified before being used in automated decisions |
| “Current approaches cannot detect runtime errors.” | Contradicted by existing research and some observed detections | Explain that under this oracle Runtime recognition was particularly weak across the evaluated SLMs, even when other failure categories were frequently flagged |
| “Fine-tuning makes SLMs much more reliable.” | Collapses discordant outcomes and confuses training ingredients | Explain that the retained fine-tunes increased reference agreement and reduced false alarms while also letting more failing programs pass without a failure alert |
| “Static analysis improves code validation.” | Fixed union and feedback did not uniformly improve the measured decision | Differentiate complementarity of signals, changes in model judgments, and correctness after revision, including regressions |
| “Our approach integrates LLMs and static analysis for the first time.” | Related literature already does this | Specify the matched comparisons and failure-category/false-alert analysis rather than asserting exclusive novelty |
| “This work ensures dependable agentic software testing.” | No deployed testing framework, no guarantee, no industrial evaluation | Explain what the results imply for **evaluating** AI-based validation components and feedback-driven repair stages |
| “We contribute a comprehensive benchmark.” | The study uses EvalPlus and generated candidates; public release or broad validity not established | Describe a controlled empirical dataset/protocol and the evidence it provides without an unjustified benchmark novelty or release claim |

### The practical “so what?” must remain inside the experimental boundary

A reviewer should be able to trace every implication to at least one contrast in Results. For example, the move from “specialized accuracy rises while alert recall falls” to “an automated gate should evaluate interception and false rejection separately” is justified by the distinct costs these errors represent. It **does not** establish the best selection threshold for an organization or the financial cost of each error. Keep implications on the level of **evaluation criteria, diagnostics, and design considerations**, not untested operational guarantees.

## 7. Literature positioning: a minimal, defensible comparison

Because Related Work is a separate section, the Introduction needs **one integrative paragraph**, not individual miniature summaries for each cited paper. Prior studies deserve precise credit; the niche should survive even if all cited papers are viewed as relevant and successful.

A useful **contrast matrix for the writer's planning notes** (not necessarily a manuscript table):

| Prior strand | What it contributes | What our paper evaluates differently |
|---|---|---|
| CodeHalu / EvalPlus | Failure taxonomy and/or reference testing of generated artifacts | Correctness of the **separate model's pre-execution judgment**, evaluated against these reference outcomes |
| CodeJudge; Jin and Chen; Zhan et al. | Model-based correctness evaluation and reliability concerns including overcorrection | Error-category labeling with both missed defects and unsupported alarms, measured on matched candidates |
| Andriushchenko et al.; Hsieh et al. | Specialized detection and precedent for rationale-guided training | Matched base/fine-tune transitions in exact labels and binary alerts, without claiming the isolated effect of rationales |
| Dolcetti et al.; Chen et al.; Patcas and Motogna | LLM assessment/revision under compiler, static-tool, or testing feedback | Standalone static evidence, offline combination, within-candidate feedback on/off judgment changes, and separately bounded revision outcomes |

The strongest gap is a **joint evaluation of decision quality** under these different conditions. Be careful: “joint evaluation” does not mean that no one has ever compared multiple signals. It means this study reports particular matched failure-category and alert-risk contrasts, with clear units and negative findings. Do not overstate priority or breadth.

**Citation rule:** cite the original primary works in Paragraph 3 and an appropriate source in Paragraph 1 if the motivational factual claim requires support. Do not cite MIT's authoring guide as research evidence. Do not import unknown BibTeX keys or inflate the citation count to demonstrate scholarship. Verify exact titles and venue metadata against the live bibliography.

## 8. Internal consistency and prohibited shortcuts

### 8.1 Scope boundaries

- **Detection is the primary phenomenon.** The paper studies judgments about already-generated programs. It also examines revision as a qualified RQ3 extension. Do not reposition the paper as primarily a code-generation or repair-success benchmark.
- **The oracle is finite.** `Correct` means “passed the available reference tests under the documented protocol,” not absolute correctness for all inputs. Unsupported alerts are false *relative to this oracle*.
- **Do not promote subtypes to top-level classes.** Four prediction labels only; report delivery-contract mismatch and timeout when relevant as subtypes.
- **Do not manufacture software testing functions.** No test-case generation algorithm, coverage-guided agent, CI/CD deployment, industrial field study, smart tool router, automatic release gate, or test oracle that actually directs the SLM at inference has been demonstrated.
- **Do not turn 20 detector conditions into 20 independent SLM models.** Count model families/conditions correctly, and avoid unnecessary counts.
- **Do not equate a compile signal with the entire Syntax parent label**, particularly with contract-related exceptions. In the Introduction, avoid specific “100% syntax detection” claims without extensive qualification.
- **No mechanism without ablation.** Do not infer that rationales, class weights, balancing, tool text, or any particular feedback sentence caused an improvement. Describe observed contrasts.
- **No causal claim from the revision loop.** The tool-assisted revision protocol combines diagnostics and additional attempts; the study has no matched iteration-only control.
- **No unsupported cost or latency result.** The study did not quantify the economic impact of false alarms, actual review time saved, per-token efficiency, or test execution savings.
- **No repository or industrial validation conclusion.** Such experiments belong in Future Work.

### 8.2 Terminology

Use consistent terms from the current manuscript: `small language models (SLMs)`, `generated code`, `candidate`, `failure detection`, `automated code validation`, `static analysis`, `compilation`, `Pyright`, `execution-derived reference`, `false alarm`, `missed failure`, `exact-set agreement`, `Runtime Error`, `Functional Error`, and `Correct`. Avoid mixing a class label with an informal word that carries a different meaning.

**“Hallucination” terminology:** if used, explain or constrain it. Not every syntax defect, contract mismatch, exception, or timeout is necessarily a semantic hallucination. The manuscript's target is observable candidate failures and the model's judgments of those failures; do not transform the study into an unrestricted theory of code hallucination.

**“Agentic” terminology:** the presence of a revision protocol does not prove autonomous planning, memory, independent tool selection, or advanced multiagent coordination. When agentic configurations are discussed, refer to the actual implemented protocol and observed outcomes. The journal collection is broader than agent systems.

### 8.3 Writing style, explicitly approved by the author

- **No em dashes or en dashes as prose punctuation.** Prefer commas, colons, semicolons, or two sentences. Hyphens inside ordinary compounds such as `task-level` are fine.
- Write scientifically precise and natural **English**, not translated Portuguese syntax.
- Do not chain generic improvements: “increased efficiency, scalability, privacy, and accessibility” or “lower infrastructure requirements and greater control.” These are not measured in this article.
- Avoid formulaic, AI-sounding metadiscourse: “In today's rapidly evolving landscape,” “bridging a critical gap,” “unlocking the potential,” “paving the way,” “holistic framework,” “comprehensive insights,” “this underscores the importance,” “beyond performance alone,” or “Taken together, these findings highlight...”.
- Avoid generic research-purpose padding: “understanding whether,” “assessing reliability,” “providing valuable insights,” without identifying the **specific comparison and risk**.
- Do not give every paragraph the same first sentence structure or end each one with a rhetorical “thus” or “therefore.” Vary the flow; use concrete nouns and measured contrasts.
- Avoid unsupported absolutes (`always`, `never`, `proves`, `guarantees`, `first`, `only`) except when an exact observation requires them with its defined population.
- Avoid “state of the art” unless a directly comparable, complete SOTA analysis exists, which it does not here.
- Use targeted citations for prior-work claims, not citations for the authors' own observed results already shown later in the manuscript.
- Do not repeat Introduction claims verbatim in the Abstract or the concluding section. Maintain continuity of conclusions and RQs, not duplicate phrasing.
- Do not dilute every sentence with a long disclaimer. Place the most important boundaries near the assertions they qualify.

### 8.4 Paragraph transitions

Each paragraph must **inherit one premise** from the previous and create a need for the next:

- P1 -> P2: the need for a validation decision leads to the difficulty of judging without execution.
- P2 -> P3: different sources of evidence lead to what prior research already established.
- P3 -> P4: the missing controlled comparison leads directly to the study's objective and RQs.
- P4 -> P5: the RQs require a common oracle and matched conditions to answer them.
- P5 -> P6: the comparison design produces a small set of decisive empirical findings.
- P6 -> P7: the empirical findings justify distinct scientific contributions.

This is an **argumentative dependency**, not a requirement to insert transitional filler sentences such as “Having established the importance of the problem, we now turn to...”.

## 9. Word-budget and page-economy guidelines

A suggested starting allocation for approximately 700-950 words total, including displayed RQs and contributions:

| Move | Approximate words | Priority if cutting |
|---|---:|---|
| P1 importance | 75-100 | Preserve concrete motivation; remove broad field history |
| P2 difficulty | 90-115 | Preserve binary-alert vs diagnosis and tool limits |
| P3 literature and gap | 115-150 | Preserve precise relation to prior studies; reduce paper-by-paper summaries |
| P4 objective + 3 RQs | 115-160 | Preserve approved RQs verbatim |
| P5 design | 100-135 | Preserve oracle, comparable cohorts and the three comparisons |
| P6 findings | 130-175 | Preserve 2-3 decisive contrasts and one inference |
| P7 contributions | 110-145 | Preserve three nonredundant contributions |

The range is a **heuristic**; the aggregate may vary slightly if the RQ and contribution lists use spacing. Avoid forcing every paragraph to its target. The reader should not need Methodology to understand **why** the comparison addresses the gap, but should need it to reproduce **how** the comparison was carried out.

**Compression order when the complete paper is over 15 pages:** first remove repeated generic introduction material, excessive citation summaries, implementation trivia, duplicate methodology details, and an unnecessary paper roadmap. Do **not** cut the RQs, the true gap, the qualifying negative findings, or the distinctions between error types merely to fit a page target. Never change the font size, margins, or journal template to conceal content.

## 10. A disciplined drafting and review procedure for the agent

### Phase A. Read and map the scientific claims

Before writing, produce a small internal **claim-to-evidence map** with these items:

1. Concrete validation decision motivating P1, supported as a problem framing rather than a measured industrial outcome.
2. Sources and separate evidence types motivating P2.
3. Prior-paper contribution and carefully worded gap for P3, with verified BibTeX keys.
4. Overall study objective and exact approved RQs.
5. Minimum measurements/experimental design needed for P5.
6. At most three discriminating findings with exact units and denominators for P6.
7. Three contributions, each answering a specific previously uncertain question.

If the evidence does not substantiate a claim, reduce its strength or remove it. Do not run a new analysis merely to rescue a preferred sentence.

### Phase B. Write backward from the true findings

The MIT writing guide recommends planning from actual contribution to stated problem. Use this approach in preparation, even if the final Introduction follows P1 to P7:

1. Draft the three *actual scientific contribution statements* privately.
2. Identify the decisive Results comparison behind each.
3. Identify which literature comparison makes that new evidence worth reporting.
4. Write the narrow objective and RQs that correspond to those comparisons.
5. Finally write the problem importance and difficulty as necessary motivation for exactly that objective.

Then compose P1-P7 in reading order. This method prevents generic starting paragraphs that the eventual paper does not substantiate.

### Phase C. Draft and integrate

- Draft the complete Introduction in **academic English**.
- Keep the exact three RQs visible and distinct.
- Use approximately three contribution bullets, each substantive and testable against Results.
- Include only citations already supported by the current Related Work and bibliography; add a missing necessary primary citation only if confirmed, and do not invent its metadata or key.
- Write within the actual LaTeX environment. Escape `%`, `&`, `_`, and other TeX-sensitive characters as needed; do not paste literal percentages without escaping.
- Refrain from modifying Results, Methodology, Related Work, Conclusion, Threats, Abstract, or the reference dataset. If a cross-section contradiction appears, report it separately.
- Do not add a standalone Discussion section or a paragraph explicitly advertising the special issue.

### Phase D. Adversarial scientific review

Read the draft as an exacting SQJ reviewer and answer:

1. **Motivation:** Is the problem a genuine code-validation decision or merely “AI is increasingly used”?
2. **Difficulty:** Is it clear why failure detection is different from code generation and why static-checker success is not correctness proof?
3. **Prior scholarship:** Is the most overlapping work, particularly LLM-based correctness assessment and feedback-driven repair, credited accurately?
4. **Gap:** Can the reader state the **specific unmatched comparison**, rather than only “a lack of studies”?
5. **Question alignment:** Do all three exact RQs follow naturally from the gap, and do their Results sections actually answer them?
6. **Method relevance:** Is it clear why an execution-derived oracle and matched candidates allow the authors to test the promised claims?
7. **Evidence:** Does every headline number have the correct population, comparison and definition?
8. **Nontriviality:** Does P6 demonstrate a contrast that changes an evaluation judgment, rather than declaring a trivial increase/decrease?
9. **Contribution authenticity:** Does every contribution bullet describe **new evidence or an inference**, not a method step or unsupported “first”?
10. **Venue relevance:** Without ever mentioning the call, does the reader see relevance to AI-driven testing and the reliability of feedback-guided validation decisions?
11. **Restraint:** Are limitations respected, with no invented autonomy, production benefits, or causal tool attributions?
12. **Economy and style:** Are the seven moves distinct, clear and well connected, without generic filler, dash punctuation, or repeated summaries?

**Hard fail conditions:** fabricated citation; an added fourth RQ; false claims of first-ever LLM/static integration; mixing the 1,243-candidate held-out cohort with the 6,193-candidate full corpus; wrongly stating five detector-output classes; claiming direct causal effects of rationales or feedback without an ablation; advertising the special issue in manuscript prose; new standalone Discussion section; or results not supported by the final evidence.

### Phase E. Compile and inspect if project access permits

After editing only the Introduction, compile the actual Springer Nature manuscript using its configured engine and bibliography process, provided the project has all required inputs. Check that:

- `\section{Introduction}` renders exactly once and is nonempty.
- RQ enumeration and contribution bullets are visually readable and do not produce awkward overflowing lines or unnecessary vertical space.
- The introduced abbreviations are defined once; the Introduction has no citations missing from the `.bib`.
- There are no unresolved references to removed `Discussion` subsections, nonexistent teaser figures, or old RQ numbers.
- The Introduction's statements align with the current Abstract, Results and Conclusion, even if the agent is not authorized to edit those sections.
- Page count is *reported*, not enforced by shrinking the journal template.

If compilation is blocked by a preexisting environment or unrelated LaTeX error, report the exact blocker and stop rather than silently changing the document class or unrelated files.

## 11. Required deliverables

The writer should finish with:

1. **Completed `\section{Introduction}`**, committed/edited in the actual manuscript source, unless permissions prohibit direct file modification.
2. A brief editorial note identifying the new Introduction's word count and seven rhetorical movements, major literature comparisons, the three selected quantitative anchors, and any unresolved source discrepancies.
3. An optional working note with the mapping `claim -> Results section/evidence file -> scope/qualification`, **outside** the article. This is particularly useful if different agents wrote RQ1, RQ2, and RQ3.
4. Compilation or validation status, with exact path(s) to changed files. No fabricated successful builds.

**Completion standard:** A reader unfamiliar with this project can finish the Introduction and accurately answer: (a) why judging generated code is a meaningful testing-automation problem, (b) what makes that judgment technically difficult, (c) precisely how this study extends rather than erases earlier work, (d) what the three RQs test and how, (e) what unexpected empirical pattern makes the paper worth reading, and (f) why that evidence matters for evaluating AI-assisted validation without overclaiming an autonomous system.

The successful Introduction **earns its scientific relevance from the evidence**. It does not borrow relevance from buzzwords, the number of model checkpoints, or the name of the special issue.
