# HalluCodeDetection: Related Work Research and Writing Guide

**File:** `03-related-work-guide.md`  
**Version:** 1.0 — 23 November 2026  
**Target:** *Software Quality Journal* (SQJ), special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*  
**Paper title (fixed):** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Companion instructions:** Read `01-research-strategy.md`, `02-sqj-writing-guide.md`, and the latest corrected manuscript/results before editing this section.  
**Authoritative venue links:** https://link.springer.com/collections/fhbcieibih and https://link.springer.com/journal/11219/submission-guidelines

> **Purpose and evidentiary status.** This is a research-and-writing protocol, not a ready-made literature review or evidence of additional HalluCodeDetection experiments. The paper relationships below were checked against the linked publisher/conference sources, but numerical results must be quoted only after verifying the respective original paper. Do not use the obsolete experiment figures in the old manuscript as if they described the corrected temperature-0.0 corpus. The agent must distinguish what a source says, what our experiments establish, and what is merely a proposed interpretation.

---

## 1. Research positioning and role of Related Work

### 1.1 The problem to which every subsection must contribute

Automated validation of AI-generated code may use execution-based tests, compiler diagnostics, static analysis, and LLM judgments. An SLM can flag a code defect without executing the reference tests, but the judgment may miss defects, accuse correct solutions, or be distorted by diagnostics from a tool with a different scope. The central scientific question is not whether SLMs can generate code or whether tools can perform static checking. It is **when an SLM judgment supplies useful complementary validation evidence, at what false-positive cost, and how specialization and external diagnostic feedback change the judgment**.

### 1.2 Scientific gap — approved positioning

Earlier research has separately or jointly investigated (i) failures in LLM-generated code and execution-based correctness evaluation, (ii) model-based program correctness judgments and hallucination detection, (iii) specialized detectors trained using model-derived supervision, and (iv) using testing and static analysis feedback for code repair. **HalluCodeDetection examines reliability and complementarity from the validator's perspective:** how well SLMs classify observable failure outcomes, whether supervised adaptation changes the error profile, and whether independent static-tool signals or diagnostic feedback improve decisions or introduce erroneous diagnoses.

**Critical correction:** Do **not** claim that no earlier paper combined code generation, LLM-as-judge, tests, static analysis, and repair. **Dolcetti et al. (2026) already combine these elements in a substantial empirical study.** The distinction must be **specific** to HalluCodeDetection's unit of prediction, failure categories, SLM specialization, and the effects of presenting Python compiler/Pyright diagnostics to a code-error classifier. Even those distinctions need careful phrasing and cannot imply novelty if an external paper has evaluated the same protocol.

### 1.3 Venue connection, without inventing a testing technique

SQJ's special issue welcomes applications of AI to software testing and combinations with automation techniques. Position our contribution as an **empirical evaluation of model-based failure detection as a component of an automated code-validation workflow**. The EvalPlus suite supplies an independently obtained execution-based reference against which the detector is assessed. We do **not** propose automated test generation, a new testing framework, a deployed industrial validator, or an autonomous multi-agent test agent.

Use the literature to frame **measurement, risk, and complementary evidence**, not generic benefits of small models. The relevance to software quality is that wrong automated validation judgments can miss defective code or trigger unnecessary revisions.

### 1.4 Three RQs to support

- **RQ1 — Reliability:** *How reliably can small language models detect different types of failures in AI-generated code?*
- **RQ2 — Specialization:** *To what extent does specialized fine-tuning improve the reliability of code-failure detection?*
- **RQ3 — Static analysis and feedback:** *How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?*

Generation success and size comparisons are **context**; iterative revision is a **secondary part of RQ3**, not a separate primary contribution.

---

## 2. Recommended organization and the purpose of every subsection

Use **four focused subsections**. The headings below are suggestions; keep them aligned with the manuscript's exact Springer section hierarchy.

| Subsection | Scientific question in the narrative | Why these studies matter for us | Our contribution relative to this axis | Mainly supports |
|---|---|---|---|---|
| **2.1 Failure Characterization and Execution-Based Validation of Generated Code** | What constitutes a failure in generated code, and how is the reference outcome established? | Taxonomies and benchmark studies ground observable outcome categories and test-based oracles; work on output extraction and efficiency prevents mislabeling. | Operational, auditable classification of candidate-level and test-level failures; attention to Delivery Mismatch and timeout-based Performance Failure. **Do not call the taxonomy intrinsically novel without evidence.** | RQ1; Methodology |
| **2.2 Reliability of LLM-Based Code Evaluation and Error Detection** | Can a model correctly judge another program, and what is the false-alarm risk? | Work on LLM evaluation, code review, patch judging, and line-level hallucination detection demonstrates both capability and limitations. | SLM code-failure classification by observable category, including class-specific errors, self-detection where measured, and false-positive-aware interpretation. | RQ1, links to RQ2 |
| **2.3 Specialized Detectors and Rationale-Based Supervision** | How can a smaller model be adapted to detect code failures, and what is known about rationale supervision? | Dedicated hallucination detectors motivate specialization; rationale distillation motivates our training **choice**, not an unperformed ablation. | Empirical assessment of supervised SLM detector checkpoints against matched bases; category-wise improvements and regressions. | RQ2 |
| **2.4 Combining Language Models with Static Analysis and Feedback** | How do independent tool signals and tool-conditioned LLM decisions behave, and what is known about repair? | Prior testing/static-analysis/repair workflows establish the state of the art and the need to inspect false positives and feedback effects. | Same-case comparison of Python compiler, selected Pyright diagnostics, SLM judgments, combinations where data allow, and feedback-conditioned changes; existing iteration results treated as compound-protocol evidence. | RQ3 |

**Optional material without a fifth subsection:** efficiency studies belong in 2.1; generic LoRA and quantization papers belong in Experimental Setup; static-analysis tool manuals belong with methods; benchmark contamination can be discussed in Threats to Validity. Do not add a standalone *Agentic Testing* subsection without actual agentic experiments.

---

## 3. Full evidence-to-paper matrix

**Relationship labels:** `DIRECT` = a close research question, though protocols may differ; `METHOD` = a basis for our definitions/procedure; `CONTEXT` = motivates or bounds interpretation; `SUPPORT` = auxiliary/optional. A paper may serve multiple roles but should be introduced primarily in one subsection to avoid repeated summaries.

| Work (verified link) | Topic and verified study content | How it complements us / we complement it | Main placement; priority |
|---|---|---|---|
| **Liu et al. (2023), EvalPlus**, [NeurIPS paper](https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract.html) | Enhanced execution-based assessment of LLM-generated code on HumanEval/MBPP derivatives, using stronger tests to expose previously undetected failures. | **METHOD:** establishes the independent test-based reference for our labels. Our SLM detector does not receive the test results at evaluation time. Testing indicates success/failure under covered inputs, not universal correctness. | 2.1, essential; also method section |
| **Tian et al. (2025), CodeHalu**, [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/34717), DOI `10.1609/AAAI.V39I24.34717` | Classifies code hallucinations using execution-based verification and evaluates generators under an operational taxonomy. | **METHOD / DIRECT:** anchors the distinction between code outputs and observed execution consequences. Our main target is **reliability of a separate judge**, not solely characterizing generators. | 2.1, essential |
| **Dou et al. (2026 journal version), What Is Wrong with Your Code...**, [Springer](https://link.springer.com/article/10.1007/s11432-025-4632-8), DOI `10.1007/s11432-025-4632-8` | Empirical study of bugs in generated code, bug taxonomy, different benchmarks, and iterative self-critique aided by compiler feedback. | **DIRECT / METHOD:** very close background for error characterization and corrective feedback. We move emphasis to SLM detector selectivity, false diagnoses, specialization, and Pyright-conditioned judgments. Their reference includes **real-world tasks**, so do not claim our function-level EvalPlus corpus is more representative. | 2.1 primarily; cross-reference 2.4; essential |
| **Lee et al. (2025), Hallucination by Code Generation LLMs**, [arXiv](https://arxiv.org/abs/2504.20799) | Survey/taxonomy of hallucination categories, evaluation, benchmarks, mitigation, and open challenges. | **CONTEXT:** terminology and taxonomy background. Do not treat a survey as experimental proof for our classifier. | 2.1, useful concise citation |
| **Liu et al. (2024), EvalPerf**, [COLM project](https://evalplus.github.io/evalperf.html), [paper](https://arxiv.org/abs/2408.06450) | Differential evaluation of code efficiency using performance-stressing tasks, distinguishing correctness from execution efficiency. | **METHOD / CONTEXT:** supports treating observed timeouts separately from exceptions. **Our timeout label is not EvalPerf's efficiency metric or a formal complexity measurement.** | 2.1, recommended |
| **Kowalczuk et al. (online 2026), CodeTransBenchmark**, [EMSE Springer](https://link.springer.com/article/10.1007/s10664-026-10968-3), DOI `10.1007/s10664-026-10968-3` | Code translation/repair benchmark with flexible extraction of code from inconsistent LLM responses. Published online Nov 2026, assigned to a 2027 journal volume. | **METHOD / SUPPORT:** strong precedent for treating output extraction and delivery contracts as measurement choices. Different task (translation), therefore **not** a direct code-failure-detection baseline. | 2.1, optional if space allows; cite particularly in methods |
| **Tong and Zhang (2024), CodeJudge**, [EMNLP](https://aclanthology.org/2024.emnlp-main.1118/) | LLM-based assessment of semantic correctness of generated code **without reference test cases supplied to the judge**; uses structured reasoning and error-oriented evaluation. | **DIRECT:** a closest conceptual comparator for evaluating programs without tests. Our distinct unit is observable failure categories, with SLM-centric evaluation and static-tool comparison. Do not say CodeJudge does not address error types: inspect its taxonomy. | 2.2, essential |
| **Jin and Chen (2026), Are LLMs Reliable Code Reviewers?**, [ASE Springer](https://link.springer.com/article/10.1007/s10515-026-00638-5), DOI `10.1007/s10515-026-00638-5` | Requirement-conformance judgments without tests; studies **systematic overcorrection**, erroneous rejection of correct code, effect of explanation/repair prompts, and verification filters. | **DIRECT:** provides a concrete rationale for measuring false positives and for avoiding claims that longer explanations guarantee trustworthy decisions. We evaluate a different outcome taxonomy and task population. | 2.2, essential |
| **Zhan et al. (2026), How Reliable Is LLM-as-Judge for Patch Correctness Assessment?**, [ESEM/Dagstuhl](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21), DOI `10.4230/LIPIcs.ESEM.2026.21` | Patch correctness judgments with metadata/evidence presentation controls, FPR, and manually evaluated explanations. | **DIRECT / CONTEXT:** shows why a model judge requires calibration, explicit false-positive accounting, and caution with explanatory text. **Patch validation is not the same task as classifying generated Python solutions.** | 2.2, essential/recommended |
| **Andriushchenko et al. (2026), Efficient Hallucination Detection**, [ACL Findings](https://aclanthology.org/2026.findings-acl.2143/), DOI `10.18653/v1/2026.findings-acl.2143` | Diff-based line-level hallucination annotations and a lightweight Transformer detector using internal LM representations; comparisons with uncertainty methods. | **DIRECT / METHODS CONTRAST:** an actual specialized hallucination detector. Our predictions are at candidate/outcome level using task description and code, not localized source lines or LM internal states. | 2.2 short introduction, 2.3 main comparison; essential |
| **Hsieh et al. (2023), Distilling Step-by-Step!**, [ACL Findings](https://aclanthology.org/2023.findings-acl.507/), DOI `10.18653/v1/2023.findings-acl.507` | Rationale-augmented supervision for compact models; evaluated on **NLP benchmarks** with a multi-task training formulation. | **METHOD:** conceptual justification for including teacher-generated rationales in supervised adaptation. **Not evidence that rationales improved HalluCodeDetection**; exact training mechanism differs and an additional label-only control is not present. | 2.3, essential |
| **Dolcetti et al. (2026), Helping LLMs Improve Code Generation Using Feedback from Testing and Static Analysis**, [Springer article](https://link.springer.com/article/10.1007/s44163-026-01009-5), DOI `10.1007/s44163-026-01009-5` | Integrated pipeline for **C-code generation, correctness/safety self-assessment, and repair**, using MBPP-derived C tasks, tests, Infer static analysis, and feedback. | **VERY DIRECT:** substantial overlap in overall phases. We distinguish Python failure-category classification, specialized SLM detector training, and comparison of independent static signals vs tool-conditioned model judgments. Prior work already studies self/other-code judgments and FP risk. | 2.4 with deliberate linkage to 2.2; **highest-priority new reference** |
| **Chen et al. (2024), Teaching Large Language Models to Self-Debug**, [ICLR](https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html) | Prompted self-debugging and iterative code refinement, with different forms of execution feedback. | **CONTEXT:** distinguishes opportunities for iteration from evidence provided by tools. Our existing iterative protocol **does not isolate tool feedback from additional attempts**. | 2.4, recommended |
| **Patcas and Motogna (2026), An Evaluation Study of LLMs for Addressing Code Quality Issues**, [EMSE Springer](https://link.springer.com/article/10.1007/s10664-026-10858-8), DOI `10.1007/s10664-026-10858-8` | LLM repair of SonarQube issues, with checks that proposed repairs do not create new problems and preserve semantics. | **CONTEXT / SUPPORT:** demonstrates importance of validating downstream consequences of acting on static diagnostics. Different domain (maintainability/quality findings and repair), not direct detection baseline. | 2.4, optional |

**Reading order for the agent:** Dolcetti -> Jin/Chen -> CodeJudge -> Andriushchenko -> Hsieh -> Dou -> CodeHalu -> EvalPlus -> Zhan -> EvalPerf -> Chen self-debug -> optional papers. This order optimizes for the revised scientific narrative, not chronology.

---

## 4. Subsection 2.1 — Failure Characterization and Execution-Based Validation

### Core purpose and how it serves our research

This subsection must establish the **measurement target** before discussing detector performance. A classifier cannot be described as reliable if the meaning of the true label is ambiguous. Literature on code hallucination and testing demonstrates how observed failures can be categorized using generated programs and test outcomes. The new HalluCodeDetection taxonomy refines the operational account by separating (a) raw-response delivery-contract violations from actual Python syntax errors and (b) verified execution timeouts from exceptions. These are **study-specific measurement choices**, not a claim that previous literature never distinguished formatting or efficiency.

### Suggested paragraph sequence

1. **Failure definitions:** Start with CodeHalu and Lee to explain why generated code may appear plausible but exhibit observable failures. Distinguish *code hallucination* as a broader term from *failure outcome label* as the entity measured here.
2. **Empirical failure taxonomies:** Discuss Dou's bug analysis, its use of multiple benchmarks, and its compiler-feedback correction. State how our detector-centric question differs from an investigation primarily describing generated-code bugs.
3. **Execution as reference:** Introduce EvalPlus; explain that reinforced tests identify a larger class of incorrect candidate solutions but remain a finite test oracle, not a proof.
4. **Measurement corrections:** Briefly relate EvalPerf (efficiency) and, optionally, CodeTransBenchmark (extraction). Motivate the separate categories `delivery_mismatch` and timeout-based `performance_failure` while acknowledging task differences.
5. **Closing synthesis (required):** State **why these sources matter to RQ1**: they specify which failures a validator should detect and clarify which examples cannot be labeled after invalid extraction. Do not end with a generic survey sentence.

### What to say, and what to avoid

**Supported proposition:** Tests operationalize observed correctness on covered inputs. Runtime exceptions, functional assertion failures, and timeouts need different treatment. Output-format violations must be separated from source-language grammar when an extraction protocol can recover valid code.

**Do not write:** "We propose the first five-class taxonomy of LLM hallucinations"; "a timeout proves a logically incorrect algorithm"; "passing EvalPlus verifies program correctness"; "format mismatch is always a syntax error"; "all five labels are mutually exclusive." Delivery mismatch can coexist with an assessable code failure; runtime/functional/performance outcomes can coexist across tests, with per-test semantics documented.

**Evidence link to manuscript:** Old Section 3.2 and old generator's reported syntax distribution require recalculation and reinterpretation after response-extraction corrections. **The 67 timeouts reported during the current audit are not reusable from the old PDF and require traceable logs.**

---

## 5. Subsection 2.2 — Reliability of LLM-Based Code Evaluation and Error Detection

### Core purpose and how it serves our research

This is the strongest conceptual bridge from **code generation evaluation** to **an automated validation mechanism that may itself be wrong**. CodeJudge establishes that models can judge program semantics without direct access to a test oracle; subsequent studies expose the danger of false alarms, evidence-dependent judgments, and explanations that sound convincing but fail to ground decisions. HalluCodeDetection evaluates SLMs as classifying validators, where false-positive cost must appear alongside detection recall and class imbalance.

### Suggested paragraph sequence

1. **Evaluating source code without tests at inference:** Introduce CodeJudge, specifying the distinction between a judge's input and tests used externally for evaluation. Note its structured error-guided approach rather than portraying it as mere binary guessing.
2. **Reliability and overcorrection:** Introduce Jin and Chen, focusing on models rejecting conforming code, explanation/repair prompting, and their executable verification filter. Derive the consequence: false-positive metrics matter because a validator's incorrect rejection can trigger unnecessary edits.
3. **Assessment as a measurement instrument:** Introduce Zhan et al. to show the role of evidence presentation, metadata leakage and explanation reliability; state its patch setting is not identical to our candidate-failure setting.
4. **Different detector granularity:** Introduce Andriushchenko briefly (full comparison in 2.3), distinguishing line-level localization/internal representations from candidate-level outcome prediction.
5. **Closing synthesis (required):** Explain **which failure of existing evaluators we measure in our own task**. A model detecting more wrong answers is not necessarily more trustworthy unless it also maintains acceptable false-positive behavior. Link directly to RQ1 and RQ2.

### Specific contrast to preserve

CodeJudge's taxonomy and reasoning prompts have substantive content. Do not claim novelty merely from classifying errors rather than reporting one correctness bit; verify CodeJudge's exact label granularity before contrasting categories. Our defensible distinction is a **controlled comparison of SLMs on named execution-observed outcome categories and with/without tool diagnostics**, using our verified corpus.

Jin and Chen examine **requirement-conformance without oracle tests at judge time** and find systematic unjustified rejections of correct code. Zhan evaluates **patch correctness judgments** with a balanced Defects4J patch set. Their observed FPRs must not be transplanted to our dataset; they motivate metrics and cautious interpretation.

---

## 6. Subsection 2.3 — Specialized Detectors and Rationale-Based Supervision

### Core purpose and how it serves our research

This subsection motivates a **trained code-failure detector** rather than another prompt-only evaluator. Andriushchenko shows that task-specific detectors can outperform generic uncertainty-based methods, but does so at line level using internal LM representations. Hsieh demonstrates that generated rationales can be useful supervision for compact models in other tasks. Our protocol uses **execution-derived labels** and separate **teacher-generated rationales** for supervised adaptation. The literature justifies studying that design; it does not identify the unique causal contribution of rationales in our experiment.

### Suggested paragraph sequence

1. **Specialization as an alternative to prompt-only judgments:** Give the detector-level contribution and labeling granularity from Andriushchenko.
2. **Rationale supervision as methodological precedent:** Describe Hsieh's rationale distillation accurately, including the **NLP-task** setting and multi-task supervision, not as if they had trained a code hallucination detector with the same loss.
3. **Our implementation's relationship:** Briefly describe training targets: verified labels derived from execution, explanatory text generated by teacher models, SLM adaptation, comparison to matched untrained model. Do not reproduce Experimental Setup hyperparameters here.
4. **Closing synthesis (required):** The literature supports evaluating a specialized SLM and motivates teacher rationale as an auxiliary signal. The current empirical results test the **full fine-tuning procedure**, not the isolated value of teacher rationales.

### Required qualification regarding the advisor's label-only suggestion

Do not misrepresent an omitted ablation as an experiment that was implicitly settled by Hsieh. A correct formulation is:

> Prior research motivates rationale-augmented supervision for compact language models. Accordingly, we adopted execution-derived labels paired with teacher-generated explanations when training the specialized detector. Because we did not train a matched label-only variant, the observed differences between the base and specialized models reflect the combined adaptation procedure rather than the independent contribution of rationale supervision.

This limitation belongs in Methods/Threats as well as being consistent with Related Work. We can reduce the **claimed scope**, not erase the limitation.

---

## 7. Subsection 2.4 — Language Models, Static Analysis, and Feedback

### Core purpose and how it serves our research

This subsection makes our paper fit the SQJ issue without falsely claiming we developed a software testing platform. Prior work shows that execution feedback and static analyzer reports can steer automated code repair. A tool report can also be wrong or irrelevant to the target failure. HalluCodeDetection compares the **standalone diagnostic signal**, the **LLM's classification without feedback**, the **LLM's classification after receiving tool feedback**, and **existing iterative correction results**. These four operations need separate descriptions because they answer different questions.

### Main reference: Dolcetti et al. (2026), detailed reading and positioning

**Verified citation:** Greta Dolcetti, Vincenzo Arceri, Eleonora Iotti, Sergio Maffeis, Agostino Cortesi, and Enea Zaffanella. *Helping LLMs improve code generation using feedback from testing and static analysis.* *Discover Artificial Intelligence* **6**, article 314 (2026). https://doi.org/10.1007/s44163-026-01009-5. Published online 5 March 2026.

**Why this is a CENTRAL related paper:**

- **Its problem and workflow:** tests whether models can generate C code, recognize correctness and safety problems in code from themselves or other models, then repair it using feedback. It is **not** only a generative model benchmark.
- **Dataset / task:** 100 MBPP problems adapted to C; code generation and downstream evaluation. A strong contrast to our Python HumanEval+/MBPP+ setting, but not grounds to suggest that ours is categorically more realistic.
- **Models:** Llama 3 8B/70B, Gemma 7B and Mixtral 8x7B in their reported setup.
- **Oracles and tools:** unit-test outcomes for correctness; Meta **Infer** for potential C safety vulnerabilities, including manually investigated false positives. This is a different target from **Pyright**, a Python type checker, and different from our runtime/functional outcome labels.
- **Self-evaluation:** correctness is evaluated as a **binary yes/no model judgment**, with precision, recall, F1 and confusion matrices; their safety task concerns reports of particular vulnerability types. Their results expose one-sided prediction behaviors and weak code self-assessment. They reported **no emergent self-preference trend** under their definition, so do not claim that their work demonstrates self-preference.
- **Feedback and repair:** failed tests guide iterative correctness repair (up to six iterations); Infer findings guide vulnerability repairs. They intentionally examine repair behavior even with false-positive tool warnings. Importantly, they feed **test results to the repair model**, whereas in HalluCodeDetection's **pre-execution classification** the EvalPlus oracle is withheld from the detector. Static diagnostics are separately supplied only in our tool-feedback condition.
- **Reported outcomes, for contextual use only:** the article describes low performance on correctness/safety self-evaluation, repair success for some cases, and possible introduction of new problems. When presenting percentages, first inspect which denominator the paper uses; avoid importing headline success rates into the HalluCodeDetection comparison.
- **Reproducibility:** source paper reports public code/data at https://doi.org/10.6084/m9.figshare.26984716. This is a useful example of an artifact package, not evidence that our own artifacts are available.

**What our paper can reasonably add** (only if supported by corrected results):

1. Study **candidate-level failure-category judgments** instead of only correctness yes/no and C vulnerability-specific queries.
2. Compare the unassisted SLM to **Python compiler and a precisely documented subset of Pyright warnings**, measuring intersection and incremental detection on matched examples.
3. Distinguish combining **independent tool/model decisions** from **conditioning the model's next judgment on tool diagnostics**; characterize any increase or decrease in each outcome's false-positive/false-negative behavior.
4. Report whether **task-specific fine-tuning** changes that profile, using held-out examples. Dolcetti et al.'s model selection/prompting and our training design differ.
5. Keep the corrected **Delivery Mismatch** and timeout-based **Performance Failure** categories operationally transparent; Dolcetti's workflow also has cleaning and timeout considerations, so we must not claim we invented these problems.

**What we must NOT say:**

- "Unlike previous work, we integrate code testing, static analysis, LLM self-assessment, and repair." This is plainly false in light of Dolcetti et al.
- "Unlike Dolcetti et al., we measure false positives"; they already report precision, confusion matrices and discuss analyzer false positives.
- "Dolcetti et al. only use LLMs to generate code"; they explicitly evaluate model-based detection/self-evaluation and iterative repairs.
- "Dolcetti et al. prove that static feedback by itself causes repair improvements"; different information and iterations are involved.
- "Infer and Pyright provide interchangeable ground truth"; their diagnostic domains and assumptions differ.

**High-quality contrast sentence, to adapt with citations:**

> Dolcetti et al. investigate C-code generation, model-based assessment of correctness and vulnerabilities, and test- or analyzer-guided repair in a unified workflow. Our study addresses a complementary question: whether small language models provide reliable, category-specific indications of failure in generated Python programs and how their judgments change when paired with, or exposed to, Python static-analysis diagnostics.

This is a defensible **difference of evaluation emphasis**, not a priority claim. Do not describe the overlap as minor.

### Other papers in this axis

- **Dou et al.**: bug-type characterization and self-critique/compiler feedback. Use it to establish precedent for feedback-guided repair, but cite primarily in 2.1 to avoid repeated descriptions.
- **Chen et al., Teaching LLMs to Self-Debug**: demonstrates iterative refinement strategies with differing feedback. Emphasize why feedback and number of attempts must be separated when attributing gains.
- **Patcas and Motogna** (optional): models respond to SonarQube reports to repair code and need downstream validation. It supports the importance of assessing new problems introduced by repair, not a direct Pyright detector comparison.

### Tool-related conceptual distinctions the agent must retain

| Operation | Actual question | How HalluCodeDetection uses it | Interpretation limit |
|---|---|---|---|
| **Reference execution (EvalPlus)** | What happened when this candidate was tested? | Independent outcome reference and training label source | It is not the evidence available to the unassisted SLM during test inference; finite-test success is not proof. |
| **Standalone static analysis** | Which property did compiler/Pyright report? | Independent comparison / possible complementarity | Pyright warnings are **not** a direct oracle for arbitrary Runtime or Functional Errors. |
| **Decision combination** | What is the union/intersection of independent alert sets? | Matched-record aggregation, only if both outputs exist | May trade false positives for recall; must be computed, not promised. |
| **Feedback-conditioned detection** | How does the **same SLM's prediction** change when reading diagnostics? | Paired without-/with-feedback classifier conditions | A performance change belongs to the combined condition; false information may mislead the model. |
| **Iterative code revision** | Does the full loop end with more passing candidates? | Existing review + tool feedback process | No matched **iteration-without-feedback** arm, so no isolated causal estimate of tool feedback. |

**Closing synthesis for this subsection (required):** Existing work demonstrates that external code-validation evidence is useful in generation/repair pipelines but also warns about unreliable judgments. What remains relevant in **our** data is whether a candidate-level SLM failure detector adds true positives over tools without prohibitive false alerts, and whether reading the tools' diagnostics changes the answer beneficially or adversely. The argument must be phrased conditionally until revised metrics confirm it.

---

## 8. Manuscript-level narrative blueprint (paragraph-by-paragraph)

Use this as a writing scaffold, **not a rigid number-of-sentences template**. A compact journal Related Work is preferable to a lengthy catalog of summaries. Target roughly 4 subsections with 2–4 substantive paragraphs each, adjusted to actual evidence and overlap.

| Paragraph | Purpose | Core works to cite | Ending that connects to our study |
|---|---|---|---|
| **2.1 P1** | Define failure categories and observed effects of hallucinations | Tian; Lee | We classify externally observable outcomes, not model intentions or causes. |
| **2.1 P2** | Establish empirical taxonomies and generator bugs | Dou | A generator-error distribution does not characterize a detector's reliability. |
| **2.1 P3** | Establish testing-based oracle and measurement refinements | EvalPlus; EvalPerf; optional CodeTransBenchmark | Ground truth depends on test coverage, delivery extraction, and timeout policy. |
| **2.2 P1** | Establish LLMs as code judges | CodeJudge | A pre-execution judge can err even when the code runs correctly. |
| **2.2 P2** | Explain false accusations and evidence sensitivity | Jin/Chen; Zhan | Accuracy/recall alone do not characterize validation risk. |
| **2.2 P3** | Contrast levels of hallucination detection | Andriushchenko | Candidate-level, class-specific detection is a distinct assessment target. |
| **2.3 P1** | Ground dedicated detectors | Andriushchenko | Task-specific adaptation requires direct evaluation. |
| **2.3 P2** | Ground rationale supervision | Hsieh | The whole fine-tuning protocol is measured, not rationale-only benefit. |
| **2.4 P1** | Review testing/static-feedback pipelines in code repair | **Dolcetti**; Dou; Chen | These precedents preclude novelty claims for tool-augmented repair itself. |
| **2.4 P2** | Compare different diagnostic oracles and feedback reactions | **Dolcetti**; optional Patcas/Motogna | Reliable automation needs to distinguish tool warnings from execution outcomes. |
| **2.4 P3** | State the residual empirical question and segue to RQs | Synthesize across the four axes | Our RQs measure SLM detector reliability, adaptation, and complementary evidence. |

### Required final positioning paragraph: English draft, revise before use

> Existing research has established execution-based methods for characterizing failures in generated code, proposed language-model evaluators and specialized hallucination detectors, and examined how testing and static-analysis feedback can guide program repair. Dolcetti et al. combine code generation, self-assessment, and feedback-driven repair in a unified workflow, while recent studies of code review and patch assessment highlight the risk of incorrect model judgments. Building on these findings, we evaluate small language models specifically as failure detectors in an automated validation setting. We examine their predictions by observed failure category, the changes associated with specialized training, and the relationship between model judgments and compiler or static-analysis diagnostics. This design allows us to investigate complementary detection and misleading feedback without treating either the model or a static checker as an unrestricted correctness oracle.

**Status of this paragraph:** suggested positioning based on literature, not an abstract of proven new HalluCodeDetection results. After revising RQs and result tables, rewrite the last two sentences to exactly match the empirical outcomes. Do not claim that the literature lacks all unified evaluations, given Dolcetti et al.

---

## 9. Citation and bibliography preparation protocol

### 9.1 Critical metadata corrections

1. **Dou:** The original manuscript may cite `dou2025whatswrong`. The publisher's final article is dated **4 January 2026**: *What is wrong with your code generated by large language models? An extensive study*, DOI `10.1007/s11432-025-4632-8` (*Science China Information Sciences*, vol. 69, article 112107, 2026). Either cite this final journal version consistently or explicitly identify a different preprint version. Do not retain an unsupported 2025 journal year. Existing BibTeX keys can be preserved for internal stability even if metadata year changes, though a clean key is preferable.
2. **Dolcetti:** The requested paper is in ***Discover Artificial Intelligence***, **not** *Software Quality Journal*. DOI `10.1007/s44163-026-01009-5`. It is particularly relevant by subject, not by appearing in SQJ.
3. **CodeTransBenchmark:** Published online **3 November 2026**, assigned to the ***2027*** volume of *Empirical Software Engineering*. If used, follow the publisher's citation guidance; do not invent a 2026 issue number.
4. **Andriushchenko:** Published in ***Findings of ACL 2026***; distinguish conference venue from journal papers. DOI `10.18653/v1/2026.findings-acl.2143`.
5. **CodeJudge:** Tong and Zhang, ***EMNLP 2024***, not a Springer journal publication.
6. **Zhan:** ***ESEM 2026***, LIPIcs 394, article 21; DOI `10.4230/LIPIcs.ESEM.2026.21`.
7. **Hsieh:** ***Findings of ACL 2023***, trained compact models on general NLP tasks, not a code failure benchmark.
8. **Jin and Chen:** Two authors, ***Automated Software Engineering*** 33, article 90 (2026), DOI `10.1007/s10515-026-00638-5`.

### 9.2 Verified reference index (source of metadata; cite via project's `.bib`)

The agent should import official BibTeX from the primary source or publisher, merge with the manuscript's existing `.bib`, deduplicate by DOI/title, and compile. **These are verified source URLs, not fabricated BibTeX entries.**

| BibTeX key suggestion | Paper / first author | Primary metadata link | DOI when verified |
|---|---|---|---|
| `liu2023evalplus` | EvalPlus, Liu et al. | https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract.html | Use conference record |
| `tian2025codehalu` | CodeHalu, Tian et al. | https://ojs.aaai.org/index.php/AAAI/article/view/34717 | `10.1609/AAAI.V39I24.34717` |
| `dou2026wrongcode` | What Is Wrong with Your Code, Dou et al. | https://link.springer.com/article/10.1007/s11432-025-4632-8 | `10.1007/s11432-025-4632-8` |
| `lee2025hallucination` | Hallucination by Code Generation LLMs, Lee et al. | https://arxiv.org/abs/2504.20799 | Preprint, use arXiv identifier |
| `liu2024evalperf` | EvalPerf, Liu et al. | https://evalplus.github.io/evalperf.html | Check COLM record |
| `kowalczuk2027codetrans` | CodeTransBenchmark, Kowalczuk et al. | https://link.springer.com/article/10.1007/s10664-026-10968-3 | `10.1007/s10664-026-10968-3` |
| `tong2024codejudge` | CodeJudge, Tong and Zhang | https://aclanthology.org/2024.emnlp-main.1118/ | Check ACL Anthology export |
| `jin2026reviewers` | Are LLMs Reliable Code Reviewers?, Jin and Chen | https://link.springer.com/article/10.1007/s10515-026-00638-5 | `10.1007/s10515-026-00638-5` |
| `zhan2026judge` | Patch Correctness Assessment, Zhan et al. | https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21 | `10.4230/LIPIcs.ESEM.2026.21` |
| `andriushchenko2026efficient` | Efficient Hallucination Detection, Andriushchenko et al. | https://aclanthology.org/2026.findings-acl.2143/ | `10.18653/v1/2026.findings-acl.2143` |
| `hsieh2023distilling` | Distilling Step-by-Step!, Hsieh et al. | https://aclanthology.org/2023.findings-acl.507/ | `10.18653/v1/2023.findings-acl.507` |
| `dolcetti2026feedback` | Helping LLMs Improve Code Generation, Dolcetti et al. | https://link.springer.com/article/10.1007/s44163-026-01009-5 | `10.1007/s44163-026-01009-5` |
| `chen2024selfdebug` | Teaching LLMs to Self-Debug, Chen et al. | https://proceedings.iclr.cc/paper_files/paper/2024/hash/2460396f2d0d421885997dd1612ac56b-Abstract-Conference.html | Check ICLR paper record |
| `patcas2026codequality` | An Evaluation Study..., Patcas and Motogna | https://link.springer.com/article/10.1007/s10664-026-10858-8 | `10.1007/s10664-026-10858-8` |

### 9.3 Academic citation quality rules

- Use author-year citations consistent with `02-sqj-writing-guide.md` and SQJ's current official author instructions.
- Cite each **specific claim** at the first occurrence. A table alone does not replace citations in prose.
- Distinguish paper **contributions**, **empirical observations**, and **our interpretation**. A published study should not be credited with conclusions it never tested.
- Never transplant success rates across different target classes, evaluation datasets, metrics, or denominators.
- A paper should appear at most once as a full discussion. Reuse its citation in another subsection only when explaining a distinct point.
- Do not cite the same work simply because it mentions LLMs or Python; articulate the evidence-to-claim relationship.
- Use precise language: *examines*, *reports*, *finds under its evaluation*, *motivates the design*, *is not directly comparable*, etc.
- Do not describe our own methodology as fully automated if manual auditing and categorization remain necessary. Do not claim no human intervention without evidence.
- Use no em dashes in manuscript prose, in accordance with the project writing rule (not a Springer mandate).
- Cross-check the spelling of authors, title case, conference/year, article number, and DOI in the final bibliography.

---

## 10. Reusable source-reading worksheet (complete for each core paper)

The agent must retain one short evidence record per core paper outside the final manuscript:

```markdown
### [Citation key] — [full paper title]
- Official source URL / DOI:
- Publication version and date:
- Research problem:
- Study unit, language, and benchmark:
- Models and whether evaluation is zero-shot, trained, or uses hidden states:
- Inputs available to the evaluator (tests? tool reports? only code/specification?):
- Reference oracle and how ground truth is established:
- Evaluation metrics, denominators, and any reported false-positive behavior:
- Key evidenced finding(s), with section/table/figure references:
- What the paper **does not** establish:
- Role in HalluCodeDetection: [DIRECT / METHOD / CONTEXT]
- Our exact commonality:
- Our actual difference:
- Sentence-worthy claim and its citation:
- Risks of a misleading comparison:
```

**For Dolcetti et al., always complete every field**, paying special attention to self-evaluation Tables 5–6, feedback/repair Sections 5–6, false-positive handling in the Infer analysis, and the paper's scope of C security issues.

---

## 11. Cross-sectional scientific and methodology safeguards

### 11.1 Taxonomy consistency

Use the project-approved operational failure labels: `Delivery Mismatch`, `Syntax Error`, `Runtime Error`, `Functional Error`, `Performance Failure`. `Correct under available tests` is a derived state. Delivery mismatch is an independent raw-response property, even if code is subsequently recoverable. Runtime/functional/performance outcomes may coexist across different tests; unassessable outcomes must not be silently coded as absent.

**Do not imply existing work validates this exact five-label system.** Literature provides background and precedent for specific distinctions. The new taxonomy is an operational design that the manuscript must fully define and audit.

### 11.2 Prediction compatibility

Older detector prompts and fine-tuning targets used a different category set. Any evaluation under the revised taxonomy needs a valid mapping or new prediction outputs; if no predictions exist for `Delivery Mismatch` or `Performance Failure`, do not describe the SLM as having independently detected them. Distinguish prevalence analysis from predictive detection ability.

### 11.3 Statics and reference oracles

`Pyright` is a type checker, not an exhaustive runtime-failure detector. A low match rate with EvalPlus execution errors measures sensitivity of **our specified diagnostic mapping**, not overall tool quality. Independent tools and model judgments should be evaluated on the same candidate IDs and using exactly defined positive rules. When comparing to tests, distinguish static warnings from test failures.

### 11.4 Experimental protocol caveats

- The corrected generation corpus is temperature 0.0; replace all previous temperature 1.0 statements.
- GPT-OSS generation coverage and any other incomplete model runs must be validated from current records.
- Avoid using old manuscript percentages where reexecution and extraction changes alter denominators.
- Fine-tuning with rationales is justified as an architectural/methodological choice, **not** a demonstrated superior strategy to label-only tuning.
- Tool-assisted iteration is an observed **combined revision and diagnostic-feedback treatment**, not a causal isolation of feedback.
- Evaluate errors after delivery normalization using the new rules before writing type-specific claims.

### 11.5 SQJ fit

Use the concepts **software quality**, **automated code validation**, **verification signals**, **failure detection**, **false alarms**, and **tool-assisted checking** only as appropriate to observed experiments. The paper's contribution concerns reliability of a prospective validation component. Do not claim autonomous test agents, test generation, deployment, or industrial field trials.

---

## 12. Acceptance checks before writing and before finalizing

### Literature coverage

- [ ] All four subsections exist, with a **specific utility summary in each** connecting the papers to HalluCodeDetection.
- [ ] Dolcetti et al. is discussed substantively, not named in a generic sentence.
- [ ] CodeJudge, Jin/Chen, Zhan, Andriushchenko and Hsieh are each distinguished by evaluation unit and available evidence.
- [ ] CodeHalu, EvalPlus, Dou and performance/extraction discussions use correct oracle and failure definitions.
- [ ] Every included reference has a reason to be there; optional papers without real relevance are omitted.

### Accuracy and originality

- [ ] No false "first to combine tools, tests, and LLMs" claim remains.
- [ ] No paper is described as performing our exact experiment without source evidence.
- [ ] The central gap is stated as a **complementary, focused evaluation question** rather than an unverified absolute absence in literature.
- [ ] Related Work does not claim that a reference paper's positive result proves that our dataset/method has the same result.
- [ ] The main text never claims rationale-only benefit or isolated feedback causality.
- [ ] DOI/year/authors agree with official sources and the final `.bib`; **Dou's 2026 final publication is reconciled**.

### Writing quality

- [ ] Each paragraph has a distinct job: define, compare, motivate, or synthesize.
- [ ] Each subsection ends with a concrete sentence explaining **how the literature motivates our study**.
- [ ] Citations occur alongside the claims they support, not only in the final sentence.
- [ ] The writing compares **methods and evidence**, not only publication titles and broad themes.
- [ ] No unsupported superlatives, formulaic generic endings, or em dashes appear in article prose.
- [ ] Related Work is consistent with the three RQs in `01-research-strategy.md` and journal rules in `02-sqj-writing-guide.md`.

### Agent deliverables

1. Updated `Related Work` section in LaTeX with **four subsections** and complete citations.
2. A table of **papers actually cited**, mapped to subsection, claim and RQ.
3. Reconciled BibTeX entries using official metadata; deduplicate all DOI-equivalent entries.
4. A concise evidence log for **Dolcetti et al.** and the closest reviewers/detectors.
5. A `RELATED_WORK_QA.md` report of unverified assertions, missing PDFs/full texts, comparison limitations, and unresolved citation problems.

---

## 13. Direct instruction for the writing agent

> Read `01-research-strategy.md` and `02-sqj-writing-guide.md` in full before modifying the manuscript. Use this file to construct Related Work around four research axes: observable failure characterization and execution-based references; reliability of model-based judges; specialized/rationale-supervised detectors; and combined LLM/static-analysis feedback. For each cited study, identify what it actually evaluated, how its evidence relates to one of our three RQs, and where our study is different or complementary. Give special priority to Dolcetti et al. (2026), which already studies generation, self-evaluation, tests, static safety analysis and iterative repair in one workflow. Never claim that combining these steps is original to HalluCodeDetection. Do not overstate the effect of teacher-generated rationales, interpret Pyright as a runtime-correctness oracle, or attribute iterative gains solely to tool feedback. Use the updated taxonomy and latest validated corpus when referring to our own results. Verify all reference metadata from primary venues and re-read the SQJ guidelines before submission. Produce a Related Work section with clear paragraphs, accurate citations, subsection-end utility summaries, and a separate evidence and QA report. Do not use em dashes in manuscript prose.

**End of file.**
