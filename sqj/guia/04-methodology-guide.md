# HalluCodeDetection: Methodology Writing and Scientific Consistency Guide

**Document:** `04-methodology-guide.md`  
**Target:** *Software Quality Journal* (SQJ), special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*  
**Manuscript title:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Status:** Approved methodology decisions and source-grounded writing instructions. This document is **not** a claim that new experiments were conducted.  
**Primary source:** the 16-page `main.pdf`, especially Sections 3 and 4, supplemented by the principal investigator's explicit methodological confirmations on 23 November 2026.  
**Companion guides:** `01-research-strategy.md`, `02-sqj-writing-guide.md`, `03-related-work-guide.md`.

> **Binding update for all companion guides:** The study has **three error classes** (Syntax, Runtime, Functional) plus the mutually exclusive *Correct* outcome. **Delivery/Contract Mismatch is a subtype under Syntax, and Timeout/Performance Failure is a subtype under Runtime.** They are not separate top-level detector labels. This hierarchical classification supersedes any five-top-level-category formulation elsewhere in the guides. Keep the article internally consistent with these four detector outputs.

---

## 1. Mission and limits for the writing agent

Write an empirical research paper, **not** a chronological project report. Present one coherent, fully specified experimental protocol. Report the adopted generation temperature as **0.0** throughout. Do **not** narrate previous temperature values, earlier runs, missing generations subsequently completed, corrections, dataset revisions, prior versions, or the history of the research process. Do not invent steps to make the protocol seem more polished than it is.

The manuscript investigates when small language models can support **automated validation of generated code**, especially through their **complementarity with conventional static analysis**. It evaluates error judgments against execution-observed outcomes, the effects of specialized detector training, the consequences of giving static feedback to a detector, and the behavior of tool-assisted iterative revision.

**Do not convert the research into a claim that the authors automated software testing end to end.** EvalPlus supplies an evaluation oracle; SLM judgments and static diagnostics are candidate signals in automated validation. The paper does not generate new test suites or demonstrate a production testing platform.

Use the journal's live guidelines when formatting: https://link.springer.com/journal/11219/submission-guidelines. Follow `02-sqj-writing-guide.md` for writing and typesetting requirements. Do not use em dashes in the prose.

### Approved research questions

- **RQ1 — Reliability:** *How reliably can small language models detect different types of failures in AI-generated code?*
- **RQ2 — Specialization:** *To what extent does specialized fine-tuning improve the reliability of code-failure detection?*
- **RQ3 — Static analysis and feedback:** *How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?*

**Contribution emphasis:** complementary evidence and risk of incorrect judgments, not just the number of correctly flagged faulty programs. The original generation-performance and scale comparisons serve as empirical context, not separate primary RQs. The existing iterative revision experiment belongs under RQ3.

---

## 2. Responsibilities of Methodology versus Experimental Setup

The paper must distinguish **research design and measurement definitions** from **concrete execution settings**. Avoid repeating full paragraphs in both sections.

| Methodology should establish | Experimental Setup should specify |
|---|---|
| Research questions and their measured constructs | Exact evaluated model names, parameter sizes, and model variants |
| Benchmark and units of observation/analysis | Inference backend, hardware, quantization and versions if documented |
| Corpus creation logic | Prompts, generation settings, extraction implementation |
| Hierarchical outcome taxonomy | Implementation of the checker and evaluator |
| How reference labels are assigned | Versions and command configurations of Python and Pyright |
| How detectors are evaluated without seeing oracle evidence | JSON schema and invalid-output handling implementation |
| How specialized training is conceptually used | Teacher models, QLoRA, Optuna, hyperparameter search, selection protocol |
| Evaluation metrics and appropriate statistical comparison | Feedback text, invocation order, cycle limit and stopping protocol |

Do not move an operational rule out of Methodology if the reader needs it to understand what a metric means. For example, the use of a **30-second timeout** is central to the operational definition of *Performance Failure* and should be stated in the labeling procedure, with other execution configuration in Experimental Setup.

---

## 3. Research design and unit of analysis

### Source-supported facts to preserve

- The empirical basis consists of all **563 EvalPlus tasks**, from **HumanEval+ and MBPP+**, each with a natural-language programming specification and an executable reference test suite.
- The study has **6,193 generated solutions** and **18,579 rationale-expanded records**, as documented in the manuscript and explicitly confirmed by the researcher. Do not confuse the number of rationale records with the number of distinct candidate solutions.
- The task-level split is **366 training / 84 validation / 113 testing tasks**, and the dataset split is organized by task. Confirm the figures against final data tables before publication, but do not fabricate replacements.
- All reported inference protocols use **temperature 0.0**.
- Multiple code generators can produce different candidate programs for the **same task**. Multiple teachers produce different rationales for the **same candidate** while receiving the **same input and reference evidence**.
- Models that supplied incomplete collections were run as necessary to complete the intended inference coverage. **The manuscript should report only the final experimental protocol and final sample counts, not the completion history.**

### Required conceptual distinction: data augmentation versus statistical independence

Using **three different rationale-generating models to vary explanations is methodologically legitimate**. It does not need to be removed or framed as a flaw. The question of dependence concerns **statistical analysis**, not the decision to augment training records:

1. A *task* is one benchmark problem. It can lead to several generated candidates from different models.
2. A *candidate solution* is one generated program for one task by one generation configuration.
3. A *rationale record* is one supervised training example pairing a candidate and its reference label with an explanation produced by a teacher.
4. Three rationales for one candidate are **different supervised examples**, but they are not three independently tested programs. Multiple candidates from the same task also share a task specification.

**Writing rule:** Explain the three-teacher strategy positively as *explanation diversity*. For confidence intervals or significance tests involving repeated candidates, preserve the task-level pairing/clustering described in the paper. Do not multiply the effective sample size by three because of the rationales. The manuscript already states that its bootstrap uses programming-task-level resampling. Do not introduce new statistical methods unless they were actually applied.

### Writing purpose

Present the benchmark as a **controlled source of executable outcome evidence**. Do not imply that passing the available tests is a proof of general correctness or that HumanEval+/MBPP+ represents repository-scale testing.

---

## 4. Hierarchical taxonomy and the meaning of the four detector outputs

### 4.1 Top-level labels

The detector uses **three error labels plus Correct**:

| Top-level label | Operational meaning | Subtypes or descriptive groups |
|---|---|---|
| **Syntax Error** | The returned candidate cannot be accepted as compilable Python code under the documented response/extraction contract | **Python Syntax Error** and **Delivery/Contract Mismatch** |
| **Runtime Error** | Compilable code experiences an execution failure in the reference tests | **Execution Exception** and **Timeout-based Performance Failure** |
| **Functional Error** | An executed test completes but its observed result differs from the expected result | No new subtype required |
| **Correct** | The normalized code compiles and passes **all available EvalPlus tests** without the above observed failures | Not an error label; mutually exclusive with all error labels |

These remain the **same four prediction keys/classes used by the specialized detectors**. The two new categories are **subtype-level interpretations for the corpus analysis**, not new output keys and not new training targets. No retraining is warranted solely by making this reporting distinction.

### 4.2 Syntax branch: distinguish grammar errors and contract mismatch

**Python Syntax Error:** Invalid Python grammar remains invalid after the permitted extraction/normalization steps. Examples grounded in the investigator's audit include incorrect indentation and an unterminated string. A model outputting a `def` with inconsistent indentation is responsible for a genuine syntax failure. **Do not relabel a grammar failure as a harmless parser mistake.**

**Delivery/Contract Mismatch:** A response violates the required code-delivery contract or requested response structure. This can include delivering a full function when only the body is requested or returning other material that conflicts with the extraction contract. However, **a departure from the raw output format is not necessarily a terminal validation failure if the documented parser can legitimately recover the requested code**.

**Permitted parser behavior, verified by the researcher:** extracting code from Markdown fences; removing a recoverable preamble or surrounding prose; accepting an eligible complete function; adapting a returned full function to the requested function body when the benchmark supplies the function signature. These are **code extraction/structural normalization**, not arbitrary code repair.

**Forbidden repair during evaluation:** changing a generated program's Python grammar, inventing indentation, closing a string the model left open, adding missing statements, or rewriting logic to make code pass. Such changes would fabricate a new candidate rather than measure the generated one.

**Operational writing precaution:** Because the manuscript uses the umbrella label *Syntax Error*, the agent must report subtype counts separately, and **must never imply that a Delivery/Contract Mismatch is a Python grammar error**. If a particular extracted candidate exhibits both a contract deviation and invalid Python grammar, follow the original annotation records; do not assert mutually exclusive subtype assignment without checking the audit protocol.

**A narrow classification detail not yet explicitly settled:** exactly which *recoverable* format violations are merely logged as ancillary response properties versus counted within the Syntax umbrella. The researcher has confirmed the hierarchy but not an exhaustive rule for all such examples. The agent must use the actual annotations and parser's pass/fail decision, **not invent a universal precedence rule**. Do not claim that every response with a Markdown fence is a Syntax Error; the parser is explicitly designed to handle fences.

### 4.3 Runtime branch: exceptions and timeout-based performance failures

**Execution Exception:** A compilable candidate raises an exception during a reference test. Examples can be types of Python exceptions, if present in the records. Do not guess a specific breakdown.

**Timeout-based Performance Failure:** A compilable candidate exceeds the **30-second execution limit** in the EvalPlus harness. For the top-level supervised detector and metrics, this remains **Runtime Error**. For descriptive analysis, label or tabulate timeouts separately from exceptions.

The researcher reports **67 timeouts across 23 tasks** in the final temperature-0.0 investigation. Several investigated examples show algorithms that are unsuitable for large adversarial inputs (such as a linear loop over approximately one billion values or combinatorial enumeration), while the corresponding canonical solutions finished within the same timeout. This provides concrete examples for discussing the subtype, **not evidence of universal algorithmic inefficiency beyond the observed tests**.

**Do not introduce a broad performance benchmark.** The subtype means *observed time-limit failure*, not a comprehensive runtime-ranking or asymptotic-complexity classification of every candidate. Do not claim that every observed timeout has been individually proven to be algorithmically suboptimal unless a traceable full-case audit supports this.

**Reporting precaution:** The unit behind the number 67 (test occurrences, candidate-level timeouts, or model-task cases) should be verified against the stored inventory before assigning the count to a table column. Do not invent subtype percentages or denominators.

### 4.4 Functional and Correct

**Functional Error:** Compilable candidate produces an output that disagrees with the expected outcome on at least one **completed** test. Keep the distinction between failure to terminate and wrong returned value.

**Correct:** All available reference tests pass. The term is *test-suite-relative correctness*, not formal verification.

### 4.5 Multilabel behavior and observable precedence

- **Syntax Error** prevents execution-based classification because the candidate does not reach executable code under the established normalization and compilation conditions. The source protocol returns after a Syntax verdict.
- For **compilable candidates**, the evaluation aggregates outcomes over the test suite. A candidate can receive **both Runtime Error and Functional Error** if different tests observe these outcomes. The researcher explicitly confirmed that overlap remains permitted.
- One candidate may have an exception on one test, a timeout on another, and an incorrect completed result elsewhere, depending on what the stored test records expose; do not fabricate combinations that the actual runner does not preserve.
- **Correct** is mutually exclusive with any observed error.
- Calculate top-level labels using unique candidates and the union of their respective subtype events. Never double-count a candidate as two separate top-level Runtime positives because it raised an exception and also timed out.

### 4.6 Recommended updated presentation

Use one **table of operational definitions** and one **revised algorithm or flow diagram** that distinguishes (i) delivery and extraction, (ii) compilation, (iii) test execution, (iv) aggregation across test cases. The article must show the four top-level labels explicitly and denote the two subtype pairs in the definitions or annotations. **Do not claim that a specific new algorithm was executed if it differs from the actual pipeline.**

A conceptual pseudocode outline to verify against implementation, rather than paste blindly:

```text
For each returned response:
    normalize/extract candidate using the documented, non-repairing parser
    record eligible delivery/contract mismatch information where observed
    if candidate cannot be compiled under the evaluation protocol:
        assign Syntax Error; record the supported subtype(s); stop
    for each available reference test:
        execute under the established timeout
        if timeout: assign Runtime Error; record Performance Failure subtype
        else if exception: assign Runtime Error; record exception subtype
        else if output differs: assign Functional Error
    if no error labels were assigned: assign Correct
```

For a response that cannot be extracted, the researcher must confirm its exact route in the implementation; **the agent must not invent whether it fails at normalization, at compilation, or both**. The published method should accurately express that route without adding a fictitious repair stage.

---

## 5. Ground truth and data access: keep three information flows distinct

1. **Reference construction:** A candidate is normalized/compiled, then executed against the designated EvalPlus test suite to produce observable outcome labels (including the two descriptive subtypes).
2. **Detector inference:** The SLM receives **the programming task specification and normalized candidate code**, plus the detection instructions; **it does not receive reference labels or results from executing EvalPlus tests**. It must independently classify the candidate.
3. **Teacher-rationale creation for specialization:** Three rationale-generating models receive **the same material and the same reference-derived evidence** relevant to the candidate and are asked to justify its known label. They produce different explanations because the teachers differ, **not because they were given different factual inputs**.

This separation is central to validity. Do not conflate (2) with (3), or call the teacher's explanations independently verified ground truth. Labels are derived from the deterministic test protocol; explanations are model-generated supervision.

There is a **separate tool-feedback condition** under RQ3 in which a detector receives compiler/Pyright information. Clearly distinguish that condition from the no-feedback baseline. The tool does not expose EvalPlus test outputs unless the experiment explicitly says so; the confirmed protocol does not.

---

## 6. Specialized detector training: describe the actual procedure, not a new ablation

### Confirmed procedural statements

- The study constructs supervised training records by pairing generated code and a task specification with **reference-derived class labels** and **teacher-generated rationales**.
- Three teacher models receive equivalent information for each candidate. Their outputs are used to **vary the explanations for the same target label**.
- The training corpus, task-level partitions, and specialized detector configurations **remain as described in the study**; no additional fine-tuning is being performed simply because subtype annotations are now reported.
- The manuscript already describes QLoRA with NF4, adapter training, the Optuna search, and selection by validation objectives. Do not change exact algorithms or hyperparameter values absent source evidence.
- **Model evaluation never uses the test split for selecting hyperparameters**, as defined by the documented split protocol.

### How to justify rationales

Cite and accurately contextualize **Hsieh et al., *Distilling Step-by-Step!* (2023)** as a precedent for exploiting model-generated rationales to supervise smaller models. This supports **the methodological choice** and its plausibility; it does **not** prove that rationales caused any observed improvement in HalluCodeDetection.

**Permitted claim:** The specialized detector trained with execution-derived labels and teacher-generated rationales outperformed its base configuration on a particular metric, **when final result tables verify that finding**.

**Forbidden claim:** Rationales outperform label-only supervision in this study. No matched label-only experiment has been conducted. Do not invent its results; the lack of such an ablation may be disclosed as a limitation.

The dataset's rationale multiplicity is not an inferential independence defect by itself. Do not suggest the three teacher explanations are three distinct ground-truth judgments or code candidates.

### What belongs in Experimental Setup instead

Teacher model names and exact configurations; prompt/target schema; QLoRA ranks, dropout, learning-rate and epoch search values; validation-selection procedure; objectives and class weighting; hardware and quantization. Refer to the actual manuscript for values. The later `05-experimental-setup-guide.md` should document them precisely, without changing the study.

---

## 7. Evaluation measures

### Required definitions

**At the candidate level**, define multilabel exact-set accuracy: predicted set must equal the reference label set. For each of the **four main labels**, define TP, FP, TN and FN, and from those precision, recall, F1 and, if used, false-positive rate. Define macro-averaged metrics as unweighted means across the specified main labels. A correct solution is a positive instance of the *Correct* label, not a negative example omitted from evaluation.

The researcher confirmed that individual predictions and confusion counts **TP/TN/FP/FN are available**. Recalculate and verify the final reported values, rather than reusing numerical tables from the existing PDF without checking the final result export.

**Do not compute a five-class Macro-F1** from the four-output detector. Delivery/Contract Mismatch and Timeout/Performance Failure are **descriptive subtypes** unless the existing predictions support a separately validated subtype evaluation. They do not automatically become additional classifier outputs.

### Invalid detector responses

The documented detector protocol treats an **unparseable JSON prediction as an empty prediction set**, and this decision remains unchanged. It keeps malformed judgments in the evaluated population rather than dropping hard cases.

Methodology must state this rule neutrally and acknowledge its effect: an empty set will create missed positive labels (including *Correct* when appropriate). If parse-success statistics are available, report them descriptively; do not fabricate them.

### Comparative evaluation

- Report the relevant **class supports and denominators** with percentages, especially for rare categories.
- Comparisons should be on **matched candidates**, when the experimental protocol supplies that pairing.
- For static analysis, evaluate the chosen diagnostic mapping, not an imaginary claim that Pyright was designed to predict every Runtime failure.
- The existing study includes self-detection as a model-matched subset. Describe its selection and unequal denominators transparently.
- Generation *pass@1* and error frequencies are contextual properties of the generated corpus, not substitutes for detector precision/recall.

---

## 8. Statistical analysis and dependence

The manuscript reports:

- **Task-level paired bootstrap** for the performance difference between a specialized detector and its matched base configuration.
- **Two-sided exact McNemar** comparison for paired correct-versus-not-correct outcomes in the iterative revision experiment, with model-wise Holm adjustment described in the Results.

Maintain these procedures **only to the extent that the current result files substantiate the statistics**. The researcher has not yet explicitly confirmed whether the confidence intervals and adjusted p-values have been recomputed against the completed final outputs. If values are not available, do not copy unverified significance statements; instead mark them as needing verification outside the article.

**Why repeated training explanations do not invalidate the experiment:** The three explanations are training augmentation. An independence requirement pertains to the **unit used to estimate uncertainty**, not a ban on repeated code with different rationales. Clustering or pairing by programming task is appropriate for the comparisons stated in the original Methodology. Do not imply that the three teacher responses were different experimental tasks.

Do not claim statistical significance from overlapping percentages alone. Do not turn paired observational comparisons into causal evidence of tool-feedback effects.

---

## 9. Static analysis and feedback in the design

### Tool roles

- **Python compilation** is used for deterministic syntax checking of the **normalized source** within the documented protocol.
- **Pyright** identifies a selected set of static diagnostics associated with **potential Runtime problems**, particularly name/binding errors, call/argument errors, type inconsistencies, indexing/attribute/operator issues, and optional-value misuse. The original manuscript describes **Pyright 1.1.414** and **Python 3.13.15**. The investigator confirms the mapping rules have not changed; check the final environment metadata before printing versions.
- Neither lack of a Pyright diagnostic nor an SLM's positive judgment constitutes proof that code will pass the test suite.
- A **timeout-based Performance Failure** is not a failure class Pyright is necessarily designed to detect. Avoid using the tool's inability to detect those outcomes as evidence of defective static checking.

### RQ3 has three distinct comparisons

1. **Standalone tools versus SLM judgments:** Evaluate their predictions against the same available reference candidates, using the specific diagnostic-to-label mapping and clearly stating tool scope.
2. **SLM classification with static feedback:** A model reads compiler/Pyright diagnostics and makes a new judgment. Contrast that with its no-feedback judgment, without presenting the feedback as the execution oracle.
3. **Tool-assisted iterative revision:** Up to **five cycles** using compiler/Pyright feedback; the reference test suite is **not** provided during the revision loop. Present it as the observed behavior of the complete protocol, not as an isolated estimate of the feedback's causal effect.

**Do not introduce a no-tool iterative control that was not performed.** Acknowledge the absent controlled comparison only where scientifically relevant, especially in limitations. Do not rewrite Methodology as though a new ablation was run.

If predictions for tools and SLMs are available for the same candidates, overlap, unique detections, union/intersection, and false-positive accounting can be **derived analyses**; only include analyses actually completed and checked. No new inference is required just to calculate confusion counts from stored judgments.

---

## 10. Proposed structure of the manuscript's Methodology section

### 3 Methodology (short opening)

State the empirical purpose in one grounded paragraph: assess the reliability of SLM failure judgments as a potential validation signal, compare specialized detectors to base models, and evaluate their relationship with static-analysis evidence. Then present the **three approved RQs**. Do not spend multiple paragraphs reintroducing generic benefits of SLMs.

### 3.1 Research Design and Benchmark

Explain EvalPlus, the **563 tasks**, task specifications, candidate programs, execution-based reference and task-level split. Define task, candidate and rationale record without conflating them. Mention that code generation supplies study material, while **detection is the substantive subject**. Avoid generation-model leaderboards in this subsection.

### 3.2 Reference Outcomes and Failure Taxonomy

Use one table showing **Syntax (Python syntax / delivery-contract mismatch); Runtime (exception / timeout-performance); Functional; Correct**. Explain that detector outputs remain the four labels. Define the **30-second** limit and multilabel aggregation over tests. Include the permitted normalization boundary and explain why the evaluator does not repair model-generated Python grammar.

### 3.3 Evaluation Protocol and Measures

Explain blind-to-oracle detector input; exact-set and per-label metrics; invalid prediction handling; self-detection subset; matching of static-tool comparison; class supports and false-positive reporting. Provide only the level of mechanics needed to define measured constructs. Refer to Experimental Setup for prompts and software details.

### 3.4 Specialized Detector Study Design

Describe deterministic labels and the **three teachers using identical evidence to produce diverse rationales**. State training and evaluation remain separated by task. The actual optimization procedure and hyperparameters belong to Experimental Setup. Explain the method's precedent and its limit concerning the unperformed label-only ablation, without making the omission the core narrative.

### 3.5 Static-Tool Comparison and Assisted Validation Protocols

Describe standalone checker decisions, SLM-with-feedback classification, and iterative tool-assisted revision as **distinct conditions**. State that compiler feedback is deterministic only for syntax checking and that Pyright covers selected diagnostic patterns. Make the causal limits clear.

### 3.6 Statistical Analysis

Describe the paired/task-level procedures **that were actually used** and what null comparison each supports. The original study uses bootstrap and McNemar/Holm; verify current outputs before retaining any significance claim. Do not include statistical machinery not run.

**Alternative acceptable structure:** Keep the original arrangement (3.1 Benchmark, 3.2 Ground Truth, 3.3 Metrics, 3.4 Statistics, 3.5 Specialized Detectors) if editorial constraints favor fewer headings. The important requirement is correct content and separation from Section 4, not rigid numbering.

---

## 11. Revised assets and what each should communicate

| Asset | Core scientific message | Verification before publishing |
|---|---|---|
| **Operational definition table** | Four detector outputs, two error-subtype branches, correct definition | Same terminology in text, labels and results |
| **Ground-truth algorithm / pipeline figure** | Extract without repairing grammar, compile, execute with 30 s, aggregate error labels | Reflect actual branch and aggregation semantics |
| **Corpus/split table** | Tasks, distinct candidate solutions, rationale records and split | Correct denominators; do not inflate sample counts |
| **Detector experiment diagram** | Detector sees specification/code, not EvalPlus results | No inference-time oracle leakage |
| **Static-feedback diagram** | Standalone checker vs feedback-to-SLM conditions | Clear difference between tool output and model judgment |
| **Iterative revision diagram** | Five cycles, feedback types and when final EvalPlus evaluation occurs | No inserted imaginary no-feedback comparison |

Figure text must remain legible in the journal's layout. Follow SQJ artwork guidance; do not rely solely on color to encode categories. Do not add diagram boxes that imply a pipeline component not present in the implementation.

---

## 12. Claims and language to avoid

### Do not write

- "We changed the temperature from 1.0 to 0.0." The paper presents **one study**, using **0.0**.
- "We completed missing GPT-OSS instances after earlier execution failures." Report only final model coverage and evaluation conditions.
- "All syntax failures are caused by Markdown or parser limitations." The qualitative audit identified genuine model-generated grammar errors, including indentation and unclosed strings.
- "The parser fixes indentation or code errors." It only performs justified extraction/normalization; **it does not fabricate code**.
- "Delivery mismatch is a fourth error class" or "Timeout is a fourth error class." They are **subtypes** under Syntax and Runtime, respectively.
- "There are five detector classes." There are **three error labels plus Correct**.
- "The specialized model was trained to predict performance separately." No such output was defined.
- "Every independent rationale is an independent code solution." Rationales diversify supervision for the **same** candidate.
- "Teacher rationales are verified explanations." The reference labels are test-derived; rationales are generated.
- "Rationale supervision caused the improvement." There is no matched label-only ablation.
- "SLMs are better than Pyright at runtime analysis in general." Only a limited diagnostic mapping is evaluated against observed runtime failures.
- "Static feedback caused correction gains." The existing iterative revision comparison does not isolate iteration from feedback.
- "All timeouts reveal asymptotic algorithmic inefficiency." Report observed timeouts and supported qualitative examples.
- "Correct means mathematically proven correct." It means all available reference tests pass.

### Prefer precise formulations

- "We classify observable outcomes of generated Python candidates using compilation and execution-based tests."
- "The detector predicts Syntax, Runtime, Functional, and Correct labels without access to reference execution results."
- "Delivery-contract mismatch and timeout-based performance failures are distinguished as subtypes in the corpus analysis while retaining the same top-level classifier outputs."
- "Three teacher models generate different rationales from the same task, candidate code, and reference-derived evidence."
- "The static checker is compared within the scope of the selected mapped diagnostic rules."
- "The tool-assisted revision results characterize the complete feedback protocol and do not isolate the effect of feedback from iteration."

---

## 13. Acceptance checklist for the agent

### Scientific design

- [ ] The main aim is reliability/complementarity in automated validation, not generation ranking.
- [ ] The manuscript contains exactly three research questions.
- [ ] All evaluation uses the final validated results; reported generation temperature is **0.0**.
- [ ] The benchmark contains **563 EvalPlus tasks** and the corpus count is checked against the final files.
- [ ] The split is grouped by task; distinct solutions and rationale records have distinct denominators.
- [ ] The main prediction vocabulary is **Syntax, Runtime, Functional, Correct**.
- [ ] Contract/Delivery Mismatch appears **under Syntax**, and Timeout/Performance under **Runtime**.
- [ ] The parser is characterized as extraction/normalization, not syntax repair.
- [ ] Model-created invalid indentation and strings remain model-origin syntax faults.
- [ ] Multilabel Runtime + Functional coexistence is preserved.
- [ ] Correct is test-suite-relative and exclusive.
- [ ] The execution cutoff is reported as **30 s**.

### Inference and training

- [ ] Detector inference uses task + normalized code, without reference test outcomes.
- [ ] Invalid JSON from a detector is counted as an empty prediction set.
- [ ] Three teachers receive identical reference evidence and vary **explanation text**.
- [ ] No claim of demonstrated superiority to label-only rationale-free training appears.
- [ ] Subtype reporting does not pretend that the trained detectors output subtype predictions.

### RQ3 and statistics

- [ ] Pyright diagnostic mapping is described without pretending it predicts full runtime correctness.
- [ ] No-feedback detector and with-static-feedback detector are clearly distinguished.
- [ ] Iterative revision is described as actually performed, without an invented control.
- [ ] TP/FP/FN/TN and selected statistics are checked against final traceable outputs.
- [ ] Paired comparisons treat tasks/paired observations appropriately.
- [ ] No unverified p-value or causal claim is carried over automatically.

### Writing and presentation

- [ ] There is **no narrative of previous experiments, previous versions or earlier methodological corrections** in the manuscript.
- [ ] Section 3 addresses scientific method; Section 4 addresses implementation details.
- [ ] All class names, algorithms, tables, figures and results use the same definitions.
- [ ] The writing is specific, does not stack abstract benefits, and avoids em dashes.
- [ ] The manuscript remains aligned with the SQJ submission instructions.

---

## 14. Narrow verification items before finalizing the Methodology LaTeX

These are **not invitations to invent new experiments**. They are checks against already existing records or code:

1. **Contract mismatch boundary:** For responses that depart from the requested format but are successfully recovered by the parser, do the saved annotations record a Syntax subtype, an auxiliary delivery attribute, or neither? The general hierarchy is fixed, but the exact rule for recoverable outputs has not been specified exhaustively.
2. **Timeout counting unit:** Confirm whether the reported 67 are candidate solutions, test-case events, or model-task occurrences before publishing a denominator.
3. **Statistical update:** Confirm the source files and effective dataset underlying the reported confidence intervals, McNemar results, and Holm-adjusted p-values. Recalculate from final data if needed; otherwise omit unverified inference.
4. **Subtype reproducibility:** Confirm that subtype counts for genuine Python syntax errors versus delivery mismatches are derived from the qualitative audit using recorded criteria.
5. **Final code metadata:** Verify the model table, actual runtime versions and final artifact references against the execution environment. Do not fill missing values by guessing.

If any of these items remains open, keep it as an agent-facing verification item, not as a speculative statement in the article. The final paper must present a single accurate method and results consistent with it.
