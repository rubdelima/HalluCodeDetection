# HalluCodeDetection: Experimental Setup Writing and Reproducibility Guide

**Document:** `05-experimental-setup-guide.md`  
**Writing language:** English  
**Target journal:** *Software Quality Journal* (Springer Nature), special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*  
**Approved article title:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Purpose:** Instructions to the local research/writing agent for preparing **Section 4, Experimental Setup**, accurately and reproducibly, from the study that was actually conducted.  
**Evidence basis:** Sections 3.5 and 4.1–4.6 of the supplied 16-page `main.pdf`; the researcher's explicit confirmations on 23 November 2026; and `04-methodology-guide.md`.  
**Priority:** Preserve the experimental procedures, preserve subsections 4.1–4.6, and improve their clarity, consistency, reporting, and relationship to the three research questions. **Do not introduce new experiments.**

> **Critical binding decisions.** Every model-inference experiment is described using **temperature 0.0**. The detector retains **Syntax Error, Runtime Error, Functional Error, and Correct** as its four possible labels (three error labels and the Correct outcome). **Contract Mismatch is a subtype of Syntax Error even when syntactically valid Python can be extracted. Timeout-based Performance Failure is a subtype of Runtime Error.** The evaluation timeout is **30 seconds per execution process launched by the harness**, not automatically per test case or per solution. Source-code reconstruction that fixes the model's grammar is prohibited. Model and variant totals must be obtained from the final inference records.

---

## 1. Scope, authority, and scientific positioning

### 1.1 What this section is for

Describe the **concrete implementation** of the empirical protocols whose scientific constructs and evaluation logic are defined in Methodology. The paper assesses whether small language models can provide useful, sufficiently reliable judgments for **automated validation of AI-generated code**, especially when combined with static analysis. The study is not a newly built end-to-end testing system, nor does it evaluate automatic test-suite generation.

Experimental Setup must enable readers to answer:

1. Which models and variants were evaluated, in which roles, and under what inference settings?
2. How were code candidates obtained and processed for execution-based reference labeling?
3. What information did the detectors receive, and how were their responses interpreted?
4. How were specialized detectors trained and selected?
5. Which compiler and static analyzer were used, and how were diagnostics mapped into the outcome labels?
6. What exactly occurred when static analysis was given to a detector or used within iterative revision?

**Do not turn this section into a chronological project report.** Describe a single unified experimental design. Do not mention superseded temperatures, prior corpora, past incomplete runs, intermediate corrections, the number of times the author reran a model, or the history of study development. Describe the final protocol and audited records only. This does not authorize concealing study limitations or making unverified claims about completeness.

### 1.2 Source priority and conflict resolution

1. **Researcher's latest explicit decisions in this conversation:** binding protocol facts and scope.
2. **Final raw logs, scripts, prompts, configuration files, and model manifests:** authority for exact implementation details and counts.
3. **`main.pdf`, Section 4:** supported account of the experimental design, subject to the explicit decisions above and verification against implementation records.
4. **`04-methodology-guide.md`:** approved definitions, RQs, grouping, units, and reporting rules.
5. **`02-sqj-writing-guide.md`:** journal formatting and writing rules, not authority for experimental facts.
6. **`01-research-strategy.md`:** narrative objective and RQ mapping; if it still describes five independent top-level classes, follow the **hierarchical four-output taxonomy** in this guide and `04-methodology-guide.md`.

**Never silently resolve a genuine conflict between final logs and an explicit study assertion.** Raise a concise verification question and mark the unsupported manuscript sentence as pending. The agent should check files proactively rather than asking the researcher to repeat information that the files already contain.

### 1.3 Nonnegotiable study parameters

| Topic | Approved fact | Required presentation |
|---|---|---|
| Benchmark | All 563 EvalPlus programming tasks from HumanEval+ and MBPP+ | Controlled source of function-level Python tasks and execution-based reference evidence |
| Generated candidate solutions | 6,193, as confirmed by the researcher | Distinguish candidates from task count and training records; validate final counts against logs |
| Rationale-expanded records | 18,579, generated with three teacher models | Training records, **not** 18,579 independent candidate programs |
| Data split | 366 tasks for training, 84 for validation, 113 for testing | Split by programming task, not randomly by individual rationale record |
| Inference temperature | **0.0 throughout** | State directly; omit any history of settings |
| Detector input | Task specification plus normalized generated code | **No reference labels, tests' actual/expected outputs, or runtime traces** during ordinary detection |
| Invalid detector output | Unparseable JSON becomes an empty predicted-label set | Retain the instance in the denominator; document parse failures separately when records allow |
| Detector classes | Syntax, Runtime, Functional, Correct | Multilabel where applicable; do not create two extra prediction classes |
| Syntax subtype | Contract Mismatch | Parent Syntax label assigned **even if valid code is recoverable** when the output violates the specified delivery contract |
| Runtime subtype | Timeout-based Performance Failure | Within Runtime, not an independent model output |
| Harness timeout | **30 seconds per execution process started by the harness** | Do not say per test case without confirming process boundaries |
| Static checks | Python compilation and Pyright | Compilation verifies grammar, not delivery-contract compliance or semantic correctness |
| Tool-assisted code revision | Up to five cycles | Preserve stopping rules and short-circuit compiler-before-Pyright order |
| Training and tool protocols | The protocols documented in the study remain in force | Do not add training ablations or unmatched no-feedback revision runs |

---

## 2. Preserve the six subsections of Section 4

Keep these headings unless the manuscript's section numbering is changed globally:

```latex
\section{Experimental Setup}
\label{sec:experimental-setup}

\subsection{Models and Inference Configuration}
\label{sec:models-inference}

\subsection{Code Generation Experiment}
\label{sec:code-generation-experiment}

\subsection{Error Detection and Self-Evaluation Experiment}
\label{sec:error-detection-experiment}

\subsection{Specialized Detector Training}
\label{sec:specialized-detector-training}

\subsection{Static Analysis Configuration}
\label{sec:static-analysis-configuration}

\subsection{Tool-Assisted Experiments}
\label{sec:tool-assisted-experiments}
```

Within Section 4.4, retain the existing logic of **Knowledge Distillation**, **Dataset Partition and Class Distribution**, and **Fine-Tuning and Hyperparameter Search**. Within Section 4.6, distinguish **Error Detection with Static Feedback** and **Iterative Code Generation with Static Feedback**. Do not rename them as new independent contributions. These headings can be used as `\subsubsection` if required by the journal's three-level maximum heading depth.

### Avoid duplication with Methodology

| Methodology (Section 3) establishes | Experimental Setup (Section 4) implements |
|---|---|
| Why the benchmark and outcome categories answer the RQs | How the tasks are prompted, responses normalized, and candidates executed |
| Taxonomy and labeling semantics | How the parser, compiler, harness, and subtype recording implement these semantics |
| Units of observation and analysis | Model IDs, task IDs, candidate IDs, record keys, and actual data files |
| Multilabel evaluation and metrics | Concrete detector schema, decoding settings, and parse-failure handling |
| Specialized training as a study factor | Teachers, training examples, split counts, QLoRA/Optuna settings and checkpoint selection |
| Purpose and limitations of static analysis | Pyright diagnostic groups, execution commands, parser-to-label mapping and exact tool versions |
| What constitutes paired tool-assisted evaluation | Matched prompts, what feedback is added, cycle logic and stopping rules |

Do not repeat all RQ definitions and formulas in Section 4. Use precise cross-references to Sections 3 and 5.

---

## 3. Section 4.1: Models and Inference Configuration

### 3.1 Narrative objective

Explain the model sample and the conditions needed to interpret detection, code generation, rationale generation, and specialization. Do not assert that small size alone explains model performance. Avoid generic arguments about privacy, cloud expenditure, and deployment unless supported by actual measurements.

### 3.2 Inventory model roles separately

There are **four roles**, which may overlap:

1. **Code generators:** produce candidate solutions for EvalPlus tasks.
2. **Error detectors:** judge a specified candidate against the task without seeing the execution oracle.
3. **Teacher models:** generate supervised textual rationales using the same verified label and execution evidence for each candidate.
4. **Specialized students:** Gemma-family checkpoints adapted for error detection.

The source paper names, among the evaluated models, Devstral Small 2, GLM 4.7 Flash, Gemma 3 4B, Gemma 4 variants, GPT-OSS 20B, Muse Glimmer 30B, Ornith 1.5 35B, Qwen 2.5 Coder variants, Qwen 3 Coder 30B, Qwen 3.8 27B, plus larger comparison models DeepSeek V4.1 Flash and MiMo V2.5. It also identifies **Muse Glimmer 30B, Qwen 3.8 27B, and Ornith 1.5 35B** as rationale teachers and **Gemma 3 4B, Gemma 4 E2B, and Gemma 4 E4B** as models considered for specialization.

**Do not copy the model count in the prose of `main.pdf` blindly.** Its Table 2 groups model families and multiple size variants, while its results tables include additional instruction-tuned and specialized configurations. The definitive list of **unique model IDs, variants, and evaluated roles** must come from the final inference registry. Count distinct model families separately from checkpoint/configuration instances. In particular, distinguish base and instruction-tuned variants, parameter sizes, and trained variants.

### 3.3 Required table for the agent to build from records

| Field | Evidence source | Rule |
|---|---|---|
| Model/checkpoint identifier | Manifest, inference logs | Use exact repository/checkpoint name |
| Display name | Verified model metadata | Make table labels consistent with Results |
| Size/parameter count | Model card or recorded metadata | Verify; do not infer from model nickname |
| Role(s) | Experiment run records | Generator, detector, teacher, trained student, large-model comparison |
| Base / instruct variant | Checkpoint metadata | Explicit, not assumed |
| Quantization and precision | Actual loader config | The source reports 4-bit quantization for local SLMs; confirm per run |
| Inference backend, version | Environment manifests, scripts | Record only if supported |
| Decoding parameters | Recorded configuration | Temperature = 0.0; identify other settings only where documented |
| Internal reasoning configuration | Model runtime flags | The source says internal chain-of-thought mechanisms were disabled; confirm actual flags before expanding this into a reproducibility claim |

Retain the separation between small models and substantially larger reference models, but make clear that the larger models are **contextual comparisons**, not a separate RQ.

### 3.4 Configuration fields to recover, not fabricate

Check for `model_id`, `revision`, `quantization_method`, `quantization_bits`, `dtype`, `backend`, `seed`, `temperature`, `top_p`, `max_new_tokens`, `context_window`, `batch_size`, `gpu_type`, `gpu_count`, `RAM/VRAM`, `OS`, CUDA/runtime version, and requests/retry policy. **These are investigation targets, not claims that every field was controlled or logged.** Omit fields whose values cannot be verified and record them as limitations where material.

Do not imply deterministic output solely because temperature is 0.0. Some inference backends remain nondeterministic.

### 3.5 Suggested prose skeleton (adapt only after verifying the roster)

> We evaluated open-weight language models in code-generation and failure-detection tasks, with additional larger models included as reference configurations. Model checkpoints and inference settings are listed in Table X. All inference conditions used a temperature of 0.0. Specialized detectors were trained from selected Gemma checkpoints, while three separate teacher models generated training rationales.

Do not use this paragraph to substitute for the actual model table.

---

## 4. Section 4.2: Code Generation Experiment

### 4.1 Narrative objective

Explain **how the candidate corpus used by the validation experiments is constructed**. This is a supporting experimental phase, not an independent headline contribution or a fourth research question. A concise description is sufficient if it gives full reproducibility.

### 4.2 Generation protocol supported by the source

- Use the full **563-task** set from EvalPlus, consisting of HumanEval+ and MBPP+.
- For **HumanEval+**, the prompt supplies the target function signature and requests completion of the **function body**.
- For **MBPP+**, the prompt requests a **complete function implementation**.
- A system instruction requests Python code without supplementary explanations, test snippets, or usage examples.
- Apply **temperature 0.0** in code generation.
- Retain the exact generation prompt templates and settings in the supplementary reproducibility materials where available.
- Use the same declared labeling and response-processing contract across the compared conditions.

### 4.3 Response normalization: allowed operations

The researcher has confirmed that the parser attempts to extract and normalize code while respecting the different output contracts. Depending on the task and response, this includes:

- Extracting code from Python-marked Markdown fences and/or discarding non-code surrounding text, subject to the actual parser rules.
- Recognizing a returned **complete function** where a function body was requested.
- Recovering the **function body** for insertion under the supplied HumanEval+ function signature when the parser can identify it without inventing program logic.
- Handling an output that already supplies only the requested body or full implementation.

**Use the exact extraction rules from the implementation.** The source describes several patterns but is not an exhaustive formal parser specification. In particular, inspect the actual handling of unmarked fences, multiple code blocks, imports, decorators, additional `def` blocks, nested indentation, leading prose, and empty content. Do not claim any of these are successfully handled unless the code demonstrates it.

### 4.4 Prohibited normalization

Never describe the parser as repairing defective generated code. Specifically:

- Do **not** fix invalid indentation by inventing whitespace levels.
- Do **not** close unterminated strings or parentheses.
- Do **not** synthesize missing statements or function bodies.
- Do **not** rewrite an algorithm to make it run faster or pass tests.
- Do **not** reinterpret a genuine grammar error as a harmless extraction mistake.

An invalid body or misindented function definition remains evidence of model-generated code failure when the permitted parser cannot recover valid grammar without changing what the model wrote.

### 4.5 Contract mismatch: a strict experimental label, not a Python grammar claim

**Approved rule:** if a candidate violates the required delivery contract, it receives the **Syntax Error** *parent label* with the **Contract Mismatch** subtype, **even if the parser can recover valid Python**.

The writer must make the distinction legible:

- **Grammar subtype:** extracted source fails Python compilation for a genuine syntax reason.
- **Contract Mismatch subtype:** the generated response fails the requested code-delivery form, according to the actual contract checks. This is classified under Syntax for compatibility with the detector's training and prediction labels; it does **not** imply that the recoverable Python itself has invalid grammar.

**Critical implementation check:** determine from the parser and labeler whether (a) a recoverable mismatch is excluded from reference execution or (b) it is still executed for auxiliary diagnostics while retaining Syntax as the reported parent label. The researcher has fixed the **label assignment**, but not explicitly established that downstream execution occurs or does not occur. Describe the verified implementation, never invent a precedence rule. Also verify whether Contract Mismatch and Grammar Error may be recorded concurrently as subtype flags and, if so, how that is counted.

An incidental full-function response is **not automatically** a contract mismatch unless the actual rule defines it as such. The parser's ability to retrieve the body and the labeling contract are distinct decisions. Inspect the code to determine exact triggers and write them down.

### 4.6 Reference evaluation and runtime behavior

- Candidate code is evaluated using EvalPlus execution checks to obtain **reference outcomes**.
- A compilation check distinguishes grammatical invalidity from executable code.
- Execution exceptions map to the Runtime parent label with the appropriate recorded subtype.
- A test that completes but returns an incorrect result contributes a Functional Error.
- A timeout contributes Runtime with subtype **Performance Failure (Timeout)**, per the documented process limit.
- **The timeout is 30 seconds for each execution process launched by the harness.** If one process executes multiple cases, this limit is not necessarily 30 seconds **for each test case**. Recover the actual process and timeout semantics from the harness code.
- Runtime and Functional may coexist at the **candidate level** if different executed tests support both.
- Correct denotes passing all **available reference tests**, not a formal proof of correctness for every possible input.

Keep the general labeling definitions and a single canonical labeling algorithm in Methodology. Experimental Setup should clarify how the implementation realizes them.

### 4.7 Performance subtype: what can and cannot be said

The researcher has reported an audit of **67 observed timeouts across 23 tasks** under the specified harness and described several inefficient candidate implementations, while canonical solutions completed those same tests within the limit. This motivates separate reporting of performance-related failures within Runtime.

For the Experimental Setup, state **the process-level timeout rule and subtype assignment**. The 67/23 inventory, named task examples, canonical runtimes, and explanatory loops belong in Results/Discussion **only when matched to final traceable records**. A timeout is an observable operational failure; claims of asymptotic complexity or algorithmic inefficiency require case-specific evidence. Do not generalize from selected examples to every observed timeout.

### 4.8 Coverage and denominator integrity

The researcher has confirmed that incomplete model requests are being completed. The paper should report **the definitive available candidate corpus** and model-specific denominators as they exist in the final results. Do not narrate the completion process. In the analysis scripts, retain explicit provenance for each task × model configuration × candidate and report any remaining missing observations if any exist. Never silently count a missing model response as a Syntax Error or as Correct.

---

## 5. Section 4.3: Error Detection and Self-Evaluation Experiment

### 5.1 Narrative objective

Describe a **pre-execution judgment task**: given a natural-language specification and a generated code candidate, a model predicts whether the code should pass the reference validation procedure and, if not, what failure class should be expected. For ordinary detection, the model is **not shown** the outcomes of the actual reference tests.

This separation is central to the argument that the SLM can be evaluated as a component of automated validation: it issues an independent judgment that is later compared against the execution-derived oracle.

### 5.2 Detector input and prompt

The detector receives:

1. The original programming-task description or specification.
2. The code after the same permitted extraction/normalization process used for reference evaluation.
3. A system prompt defining **Syntax Error, Runtime Error, Functional Error, and Correct** and specifying a structured response.

The detector **does not receive**:

- Reference labels assigned by the harness.
- Observed test outputs or expected outputs.
- Exception traces or other execution failures used to establish ground truth.
- Test-feedback content, **except** in the separately described tool-assisted condition of Section 4.6; that condition supplies static diagnostics, not EvalPlus execution oracle results.

Keep the distinction between **teacher supervision during training** and **detector input during evaluation** unambiguous.

### 5.3 Output schema and handling malformed responses

The source describes a structured **JSON dictionary** using the four outcome classes as keys and **natural-language justifications** as values. Confirm the exact schema and accepted forms in the detection parser; do not invent an `is_correct` boolean, confidence score, probability distribution, or per-line error localization if the parser does not output it.

**Binding parsing rule:** if a detector output cannot be parsed into the expected structure, treat its prediction as the **empty predicted-label set** and **retain the observation in the evaluation denominator**. Do not selectively remove parse failures, and do not silently count an empty prediction as a correct prediction of Correct. If available, report the proportion of unparseable responses separately to prevent the reader from conflating format compliance with actual judgment quality.

Explain how multilabel predictions are extracted from the JSON structure, based on the actual parser. Runtime and Functional labels may coexist. Correct is the mutually exclusive all-tests-passed outcome in the reference taxonomy. Verify whether contradictory outputs can occur in predictions and how the code handles them.

### 5.4 Self-detection protocol

Self-detection is a **subset** of the same detection task. Match the detector identity to the generator identity for the candidate; assess whether that model flags failures in code it produced. Do not create a new dataset or claim a distinct inference protocol unless the logs demonstrate one.

The difficulty and number of errors generated by each model differ. Report self-detection statistics with their **raw numerators and denominators** and avoid directly ranking models by recall over unequal error supports without a qualification.

### 5.5 Pairing and evaluation

Use the held-out tasks and identical candidate records when comparing general-purpose, specialized, and tool-assisted detectors. The source reports **113 test tasks**. If compared model variants do not have identical candidate coverage, show actual counts and explain the pairing rule rather than claiming complete pairing.

Present metrics and statistical inference in Methodology; Section 4.3 should describe how the examples and predictions are constructed and aligned.

---

## 6. Section 4.4: Specialized Detector Training

Keep the three existing parts and make their **input/output boundaries** explicit. The study's scientific question is whether specialized training improves detector reliability. It is **not** an experiment isolating the causal value of teacher rationales.

### 6.1 Section 4.4.1: Knowledge Distillation

**Confirmed approach:** supervised training uses **labels derived from verification** plus **natural-language rationales** produced by three different teacher models. The researcher confirmed that the three teachers received **the same content and evidence for a given candidate**, including the verified outcomes and relevant execution information. Their purpose is to provide diversity in the **wording and reasoning presentation**, not three different ground truths.

The teachers named in `main.pdf` are:

- **Muse Glimmer 30B**
- **Qwen 3.8 27B**
- **Ornith 1.5 35B**

The original manuscript says that evidence for faulty code can include compiler information, exceptions and test cases with observed versus expected results. The teacher is instructed to generate an explanation that agrees with the **verified reference label**. Confirm the exact input fields and prompting instructions against the recorded prompts; use those, not an invented generic chain-of-thought procedure. The manuscript states that these rationales were **not independently verified for factual accuracy**.

**Information flow (must appear in prose, table, or figure):**

```text
Task specification + generated candidate
                 |
    Reference verification (compiler / EvalPlus)
                 |
           Verified label(s)
                 |
  Identical labeled evidence for each teacher
        /            |            \
   Teacher A      Teacher B      Teacher C
        \            |            /
    Three alternative supervised rationale records
                 |
       Specialized student fine-tuning
                 |
Test-time prediction from task + candidate code alone
```

Keep the distinction visible: access to reference test outcomes is appropriate for **constructing supervised training targets**, but must not leak into **test-time detector inputs**.

**How to justify the method:** reference Hsieh et al. on step-by-step distillation in Related Work and/or Methods as a methodological precedent. The present study does **not** include a matched label-only training ablation; do not claim that teacher rationales caused a measured improvement over label-only supervision. The valid comparison is between the observed specialized checkpoints and their measured baselines, within the experimental controls actually present.

**Record counts from the manuscript:** 6,193 generated candidates yield 18,579 rationale-expanded records (three per candidate). Do not portray the expanded records as independently generated programs or independent tasks.

### 6.2 Section 4.4.2: Dataset Partition and Class Distribution

Document the grouping by **programming task**, to keep candidates and their teachers' alternative rationales for a task in the same split.

| Split | Independent task IDs | Rationale records |
|---|---:|---:|
| Training | 366 | 12,078 |
| Validation | 84 | 2,772 |
| Test | 113 | 3,729 |
| **Total** | **563** | **18,579** |

The paper describes approximate split proportions **65% / 15% / 20%**, a **fixed seed of 42**, and a **grouped greedy allocation** intended to preserve the label distribution across splits. This is a **source-supported account**, but the agent must inspect the splitting code before describing it as fully stratified by every multilabel combination or claiming a specific implementation of stratification.

Some training configurations used **class balancing/undersampling**, with ratios exemplified as **3:3:1** and **1:1:1**, and some excluded the rare Syntax class. Validation and test splits were left unchanged. The source describes these as explored configurations, **not** necessarily treatments applied to every selected model. Recover the precise configurations from the training logs and describe the applicable conditions only.

If reporting class proportions (the original PDF gives roughly 72.4% Correct and 1.5% Syntax in the rationale-expanded records), first verify these against the final split and the operational labels. Do not carry a percentage into the new manuscript merely because it appears in the old results table.

**Independence principle:** three rationale records from one candidate are valid supervised examples for training, but do not create three independent evaluations of code. If performing inferential analysis, preserve task-level clustering/pairing as specified in Methodology.

### 6.3 Section 4.4.3: Fine-Tuning and Hyperparameter Search

The manuscript describes **QLoRA** with **4-bit NF4 quantization** and low-rank adapters. It identifies **Gemma 3 4B, Gemma 4 E2B, and Gemma 4 E4B** among the models adapted for detector training. Verify the exact base/instruction checkpoint names in training artifacts before constructing the final table.

The hyperparameter search ranges shown in the source are:

| Parameter | Values described in `main.pdf` |
|---|---|
| LoRA rank `r` | 8, 16, 32 |
| LoRA alpha | 8, 16, 32 |
| LoRA dropout | 0.05, 0.1 |
| Learning rate | `5e-5`, `1e-4` |
| Adapter bias setting | `none`, `all`, `lora_only` |
| Epochs | 3, 4 |

The study reports using **Optuna** for hyperparameter selection, with Tree-structured Parzen Estimator (TPE) sampling and multivariate settings; the source also refers to additional configuration details that should be checked against the Optuna code. **Do not reproduce an unverifiable claim about the optimizer's “kernel,” tuning budget, or search procedure merely to mimic the source wording.** Confirm sampler instantiation, trial counts, objective evaluation, and seed from experiment artifacts.

Record the actual optimization/selection targets from code and logs. The PDF discusses **Accuracy-oriented** and **Macro-F1-oriented** configurations, class-token weighting, and different balancing treatments. Distinguish:

1. **Training loss** (what was actually optimized by gradient descent).
2. **Model-selection criterion** (what Optuna/checkpoint selection used on validation data).
3. **Reported evaluation metric** (the measurements presented on held-out test tasks).

These are not automatically identical. Avoid stating that Macro-F1 was directly backpropagated unless the implementation shows this. The source states that the model was selected using **validation data** and that the **test split was reserved for final evaluation**. Confirm this in the run log, then describe it succinctly.

#### Required audit fields for reproducibility

For each final trained checkpoint, retrieve if available: base model identifier/revision, training dataset and split IDs, teacher mix, sample count, exact target JSON template, QLoRA/adapter configuration, training epochs, optimizer and schedule, batch size, gradient accumulation, precision, context length, loss masking, class-weight policy, random seeds, Optuna study setup, number of trials, model-selection criterion, evaluation checkpoint, and inference settings. **Do not guess missing values** and do not imply all are known.

### 6.4 What not to do in Section 4.4

- Do not promise or report a label-only ablation that was not executed.
- Do not say the three teachers “vote” on a label; the **reference verification** determines the label.
- Do not claim rationale factual correctness merely because a teacher knew the label.
- Do not call the three rationale records independent validation cases.
- Do not claim specialized training proves generalizable code-review performance in repositories.
- Do not make generated explanations the central contribution unless the paper actually evaluates explanation quality.

---

## 7. Section 4.5: Static Analysis Configuration

### 7.1 Purpose of the conventional tools

The study uses the **Python compiler** to assess source grammar and **Pyright** to flag selected statically identifiable conditions potentially associated with execution problems. The tools are **independent comparison methods** and also **providers of diagnostics** in tool-assisted conditions. Their limitations are part of the research question, not an afterthought.

The source paper specifies **Python 3.13.15** and **Pyright 1.1.414**. Verify both against the actual executed environment. If exact versions differ in the final reproducible run manifests, surface that discrepancy to the researcher before publishing a version string. Record actual commands and flags used; do not invent strict mode, default type-checking settings, or compiler options.

### 7.2 Compiler: distinguish two meanings of Syntax

**This is a crucial validity requirement.** Because the reference **Syntax Error** parent label now includes **Contract Mismatch even when Python code can be recovered**, compilation is **not** a complete oracle for that parent label.

- `compile`/`py_compile` provides deterministic information about **Python grammar** of the checked source under its specified environment.
- It does **not** check whether the model complied with the requested response format.
- The writer **must not** say “the compiler detects 100% of all Syntax Error cases” merely because it catches grammar errors.
- When comparing compiler versus detector, report **grammar-subtype results** separately or explicitly show the compiler's false negatives against the **union** of grammar and contract-mismatch cases.
- Preserve consistent units and candidate code representations for comparisons.

The historical source's statement about full Syntax recall is only applicable to the **grammar-defined portion** under the actual compiler/checker. The new manuscript must express the operational distinction in one coherent present-tense methodology, without referring to earlier interpretations.

### 7.3 Pyright: mapping of diagnostics to potential Runtime Error

Preserve the documented diagnostic-group mapping. The source's Table 5 groups alerts as follows:

| Diagnostic group | Examples reported in source | Claim permitted |
|---|---|---|
| Name and binding errors | Undefined, unbound, or potentially unbound variables | Flags certain static hazards, not all execution failures |
| Call and argument errors | Incompatible arguments/calls or invalid signatures | Potential problems under static assumptions |
| Type consistency errors | Assignment/return/type incompatibilities | Potential execution-related mismatch, not runtime oracle |
| Attribute, indexing, operator errors | Invalid member access, unsupported indexing, invalid operands | Partial evidence for execution hazards |
| Optional-value misuse | Operations on values that may be `None` | Potential dereference/operation hazard |

The **exact** Pyright diagnostic identifiers, severity levels, inclusion/exclusion logic, and transformations to binary Runtime predictions must be retrieved from the project's rules or scripts. The table above documents conceptual groups only; **do not fabricate specific `report...` rule names**.

Important boundaries:

- Pyright is a static type checker, **not** a detector of all runtime exceptions.
- Pyright is not designed to certify functional behavior for every task.
- An absence of diagnostics does **not** establish correctness.
- A static alert for a candidate that passes EvalPlus may be a false positive **with respect to the study's execution-derived target**, even if the diagnostic is valid as a type-checker warning. Phrase this distinction clearly.
- The 30-second Performance subtype is not a direct target of the listed Pyright checks. Do not treat failure to flag algorithmic inefficiency as a defect relative to Pyright's advertised purpose.

### 7.4 Static-tool and SLM complementarity

The study's primary SQJ-oriented contribution concerns **when model judgments and conventional diagnostics provide complementary signals**. Describe how the agent matches each tool output and each detector judgment to the same candidate. Separate:

1. **Compiler/Pyright predictions made independently of SLM decisions.**
2. **SLM predictions made independently of tool feedback.**
3. **SLM predictions generated after receiving tool diagnostics** (Section 4.6.1).

If a reported table combines predictions using union, intersection, or another rule, the agent must show the **actual applied rule**, the candidate-level record alignment, and whether the combination is a post hoc analysis of stored predictions. Do not describe an unexecuted fusion model or imply an observed improvement if only one side's recall has been measured. Quantify precision and false positives where the records permit.

### 7.5 Key comparison that the agent must not obscure

An SLM with higher Runtime recall than the selected Pyright diagnostic mapping is **not automatically a better or safer software validation tool**. Both recall and incorrect warnings matter; the tool and SLM have different scopes. Include per-class TP/FP/FN/TN or calculated performance summaries where actually available and direct quantitative claims to Results.

---

## 8. Section 4.6: Tool-Assisted Experiments

The source contains two distinct protocols. Keep both and explain their different outcomes.

### 8.1 Section 4.6.1: Error Detection with Static Feedback

**Purpose:** measure the change in **failure-classification judgments** when an otherwise matching detector condition is supplied with compiler and Pyright evidence.

Document these steps in the order executed:

1. Select matched task/candidate pairs from the **113 held-out evaluation tasks**, according to actual coverage.
2. Run Python compilation and Pyright (or retrieve the corresponding saved diagnostics), with exact preprocessing and mapping specified in Section 4.5.
3. Construct the detector's original task-and-code input with the **same classification instruction, response schema, and temperature**.
4. Add the tool feedback text as a distinct input component.
5. Include the documented warning that tool diagnostics may be **incomplete or incorrect**, without implying the warning ensures proper calibration.
6. Parse the model's structured response, applying the same invalid-response-as-empty-set rule.
7. Compare predicted labels to the same execution-based reference labels.

**What may be concluded:** changes in detector judgments **associated with the presence of static feedback** under matched tasks and instructions. Do not call static feedback “ground truth”; do not assume changes are improvements. Discuss both gains and regressions and differentiate grammatical Syntax from Contract Mismatch when relevant.

### 8.2 Section 4.6.2: Iterative Code Generation with Static Feedback

**Purpose:** describe the observed behavior of the **complete revision protocol**, which combines repeated model decisions and static diagnostics.

The source reports:

1. A model produces an initial candidate solution for a programming task.
2. The candidate receives feedback from **compilation first** and **Pyright only if compilation succeeds** (short-circuit order).
3. The model sees the feedback and chooses whether to revise the candidate or submit it.
4. Up to **five cycles** are permitted. If the model has not submitted by the fifth cycle, the last candidate is selected for final evaluation without an additional model decision.
5. The **EvalPlus tests are not run or exposed during the revision loop**. They are used only to evaluate the selected final candidate afterward.

Create a figure similar in logic to the source's Figure 2 only if it accurately reflects the implementation, including the short-circuit branch, submission condition and fifth-cycle default. Do not depict dynamic test feedback entering the loop; the feedback is from **static tools**.

**Causal limit:** unless a matched no-tool iterative condition exists, do **not** say that feedback alone **caused** improvements compared with one-shot generation. The observed contrast also changes the opportunity for repeated revision. Describe results as outcomes of the **tool-assisted iterative protocol**, including the possibility of regressions.

**Do not add a new ablation to this guide**. The researcher explicitly requested documentation and writing using the experiments already carried out.

### 8.3 What data to recover for accurate reporting

For each model and task, retrieve, when available: initial candidate ID and labels, ordered cycle index, compilation status, Pyright diagnostics, model revision/submit decision, submitted candidate, terminal reason (early submit or cycle cap), final reference labels, number of cycles, and whether a previously passing solution became failing. If the logs do not preserve intermediate artifacts, do not invent per-cycle curves or detailed causal analyses.

---

## 9. Cross-section alignment with the three RQs

| Section 4 subsection | RQ1: Detection reliability | RQ2: Specialization | RQ3: Static analysis and feedback |
|---|---|---|---|
| 4.1 Models and Inference | General model roster and decoding | Student/teacher roles | Shared roster for tool conditions |
| 4.2 Code Generation | Candidate pool and reference outcomes | Training-data source | Baseline candidates, if matched |
| 4.3 Error Detection | **Main procedure**; self-detection | Baseline used to compare students | No-feedback detector condition |
| 4.4 Specialized Training | Context only | **Main procedure** | Specialized models' tool responses where evaluated |
| 4.5 Static Analysis | Error-class limitations | Context only | **Independent tool comparator** |
| 4.6 Tool-Assisted Experiments | Additional judgment condition | Optional trained detector comparison | **Main tool-feedback and revision protocols** |

Never create a fourth primary RQ from code generation or a fifth from larger-model comparison. These remain contextual analyses, as agreed with the research strategy.

---

## 10. Tables, diagrams, and visual reporting

### 10.1 Preserve and update existing tables

**Table of models (original Table 2):** rebuild the definitive roster from logs. Group **generation/detection models**, **specialized variants**, and **larger reference models** in a way that avoids double-counting overlapping roles. Include parameter counts and optionally quantization/backend when supported. Keep it compact and reference it in the text.

**Task-level split table (original Table 3):** retain the 366/84/113 task counts and rationale-record counts; confirm against files and distinguish tasks, solutions, and teacher-expanded examples. This table makes the rationale-distillation protocol auditable.

**Hyperparameter search table (original Table 4):** keep only search dimensions actually varied; clarify fixed versus tuned values if the implementation permits. Do not pad with speculative training parameters.

**Pyright groups table (original Table 5):** retain conceptual diagnostic groups and add exact rule names only if verified from mapping configuration. Make the relation to target Runtime outcomes clear without describing type checking as dynamic testing.

### 10.2 Figures

- **Figure A, if useful:** a single code generation → response processing → reference verification → test-time detector judgment overview. Show **where execution results are available to teachers but excluded from detector inputs**. Avoid falsely depicting Contract Mismatch as a compiler failure.
- **Figure B:** compiler/Pyright outputs supplied as feedback to an otherwise matching detector input (source Figure 1).
- **Figure C:** model revision loop with **maximum five cycles**, short-circuit static-check order, and offline EvalPlus evaluation of the final candidate (source Figure 2).

Do not proliferate new illustrations or redraw the same pipeline three times. Methodology may already provide a top-level procedure; avoid redundant diagrams.

For all SQJ figures, apply `02-sqj-writing-guide.md` and the live official instructions at https://link.springer.com/journal/11219/submission-guidelines. Preserve legible vector exports where practical, embedded fonts, grayscale-accessible differentiation, independent captions, and exact matches between diagram text and actual implementation. Use `\label`/`\ref` and verify figure references after compiling LaTeX.

### 10.3 Layout and style

- Write in polished scientific English using past tense for actions performed and present tense for general methodological definitions where natural.
- Avoid em dashes in article prose.
- Avoid vague assertions such as “the tools increase robustness” without measurement or a specific mechanism.
- Prefer concise operational explanations over long descriptions of general SLM advantages.
- Use `\texttt{...}` for exact code identifiers, LaTeX labels for figure/table references, and consistent names for all four outcome labels.
- Expand abbreviations at their first use in the manuscript.
- No result discussion disguised as setup: Section 4 describes **what was run**, while Section 5 explains **what happened**.
- Use `sn-jnl` and all requirements of `02-sqj-writing-guide.md` for the actual submission source.

---

## 11. Reproducibility and evidence inventory for the local agent

The researcher confirmed that reproducibility details are **partially organized**. The agent must **search the local project first**, recover what exists, and list what remains unavailable. A missing configuration is a reporting gap, not permission to make a plausible guess.

### 11.1 Required inspection targets

| Artifact | Questions to answer | Evidence or output to retain |
|---|---|---|
| Inference manifests/logs | What exact models, variants, prompts, decoding settings and candidate counts? | `MODEL_ROSTER.csv`, config-file paths |
| Response-extraction implementation | Which patterns are accepted, what is recoverable, and which responses trigger mismatch? | Parser rules, representative auditable examples |
| EvalPlus harness | What does a “process” encompass? Where is `30 s` enforced? How do exception/timeout/functional flags aggregate? | Harness file/function names, process semantics |
| Label/classification rules | Does mismatch force Syntax even when code is valid? Can both Syntax subtypes coexist? Is recoverable code executed for diagnostics? | Decision logic from source, precedence summary |
| Ground-truth records | Are tasks, candidates, subtype flags, and class labels traceable? | Schema and key dictionary |
| Detector prompt/parser | Is the test input limited to task and code? How is JSON parsed, how are contradictions handled? | Prompt templates and parsing function |
| Teacher-generation records | What exact evidence did each of the three teachers receive? | Common teacher input schema, teacher IDs |
| Split and training script | Are the 366/84/113 tasks disjoint? Are rationales for one task in one split? | Split manifest, seed, grouping routine |
| QLoRA/Optuna logs | Which checkpoints, actual hyperparameters, trial budgets, selection metric? | Checkpoint tables, configuration snapshots |
| Static-tool implementation | Exact Python/Pyright version, diagnostic IDs and severities, preprocessing | Tool command lines and rule mapping |
| Tool-feedback records | Are paired detector inputs and outputs saved? Was only the static-feedback block changed? | Record pairing keys, feedback templates |
| Iterative revision logs | Number of cycles, stop decisions, feedback order, final EvalPlus outcomes | Trace schema and audit sample |

### 11.2 Minimum deliverables from the inspection

- **An updated Section 4 LaTeX draft**, preserving the six subsections and using verified facts only.
- **Model roster** with checkpoint/configuration counts determined from final records.
- **Reproducibility evidence table** identifying the script/log path for each reported setting.
- **`EXPERIMENTAL_SETUP_OPEN_ITEMS.md`**, listing any unresolved detail that materially affects interpretation or replication. Clearly distinguish blockers from optional metadata.
- **A concise consistency check** against `04-methodology-guide.md`, noting any unintentional discrepancy across Sections 3–5.

Do not produce pseudo-precise scripts or commands as if they were executed. Use exact file paths in the researcher's environment only after verifying them. Do not insert placeholder values in the submission-ready LaTeX without an explicit unresolved marker for the author.

---

## 12. Scientific validity checks that matter especially for SQJ

### 12.1 Output contract versus language syntax

**Required:** distinguish the two subtypes of Syntax in the operational account. Since a valid recovered program can still fail the **delivery contract**, do not interpret every parent Syntax label as failed Python compilation. This distinction changes the fair comparison with the compiler, so trace it into both Methods and Results.

### 12.2 Execution timeout versus runtime exception

**Required:** separately identify exceptions and timeouts within Runtime, while keeping the parent's four-output detector scheme. State the timeout as **per harness process**. A timeout is not automatically proof of an asymptotically bad algorithm, even if the qualitative examples strongly suggest inefficient strategies.

### 12.3 Teacher access versus detector independence

**Required:** teachers receive reference evidence when producing training rationales; held-out detectors do not. If the project shares code for these phases, verify data boundaries before writing the “no oracle leakage” claim.

### 12.4 Quantization and model labels

**Required:** distinguish base model, instruct variant, quantized configuration, and fine-tuned checkpoint. Do not say that all evaluated SLMs are identical in precision or evaluation setup unless the actual manifest shows this. Avoid casual generalization across architecture or size.

### 12.5 Fair comparison and missingness

**Required:** model-specific sample counts and pairing keys must support fair comparisons. A missing response from the API/inference backend is not the same as an invalid candidate response or an invalid detector JSON. Preserve these statuses in the analysis records even if the final corpus achieves full coverage. **Do not add a historical account of record completion to the article.**

### 12.6 Static diagnostics and misclassification risk

**Required:** do not equate Pyright alert absence to a runtime-safe implementation. When analyzing false positives, distinguish the benchmark's observed test outcome from Pyright's own diagnostic objective. This is essential for claims about complementarity.

### 12.7 Limits of feedback effects

**Required:** label the iterative comparison as a full **tool-assisted revision protocol** rather than causal evidence that static feedback alone improved code. The separate static-feedback **detection** condition can support a narrower matched comparison of changed model judgments if all other inputs were actually held constant.

### 12.8 Data independence and class prevalence

**Required:** alternative rationales for the same candidate diversify supervision. They do not constitute independently observed program failures. Preserve task-grouped splits and appropriately paired/clustering-aware statistical analyses where those were actually performed.

---

## 13. Practical editorial audit: what to retain, clarify, remove, or relocate

| Component in source Section 4 | Action | Rationale |
|---|---|---|
| 4.1 List and roles of evaluated models | **Retain, verify and correct count** | Families and variants must come from final logs |
| 4.1 Quantization and decoding | **Retain; make temperature 0.0 explicit** | Accurate unified protocol |
| 4.1 Generic justification for local computation | **Condense** | Not central to validation reliability unless measured |
| 4.2 HumanEval+/MBPP+ prompting | **Retain** | Needed for code-extraction contract and candidate construction |
| 4.2 Response normalization | **Clarify carefully** | Must separate permitted extraction, contract mismatch, and actual code repair |
| 4.3 Structured detection prompt | **Retain and verify JSON schema** | Determines what a predicted label means |
| 4.3 Invalid JSON handling | **Retain** | Avoid selective exclusion of difficult examples |
| 4.3 Self-detection | **Retain as subset** | Directly relevant to detector reliability |
| 4.4 Three teachers and rationale diversity | **Retain** | Defines original specialization method |
| 4.4 Task-based split | **Retain** | Guards against cross-task leakage and statistical pseudoreplication |
| 4.4 QLoRA/Optuna search table | **Retain; check exact details** | Reproducibility requirement |
| 4.4 Claims about rationale superiority | **Limit** | No label-only ablation performed |
| 4.5 Compiler and Pyright | **Retain; correct comparison scope** | Compiler does not detect Contract Mismatch |
| 4.5 Pyright groups table | **Retain; verify exact rules in script** | Conceptual groups are not executable filters by themselves |
| 4.6 Static-feedback detection protocol | **Retain; articulate matched inputs** | Main RQ3 evidence |
| 4.6 Five-cycle revision | **Retain; qualify interpretation** | Joint effect of repetition and tool evidence |
| Outdated labels, model rankings, result percentages within Setup | **Move to Results or delete** | Section 4 documents protocol, not findings |
| Descriptions of prior attempts/reruns/corrections | **Omit from manuscript** | A scientific paper presents the final study design |

---

## 14. Acceptance checklist for a submission-ready Experimental Setup

### Structure and focus

- [ ] Section 4 retains 4.1–4.6 and uses no more than the journal's allowed heading depth.
- [ ] All sentences describe the single final protocol, not its development history.
- [ ] The relevance of each procedure to RQ1, RQ2, or RQ3 is clear.
- [ ] Code generation and large-model comparisons remain supporting components, not independent RQs.
- [ ] No new training or revision ablation is invented.

### Model inventory and inference

- [ ] Final model roster and configuration count were obtained from inference records.
- [ ] Every displayed model name, parameter size, instruction/base variant and role is verified.
- [ ] Inference temperature is **0.0 in all phases**.
- [ ] Precision/quantization details are accurate per configuration.
- [ ] Unsupported sampler, backend, hardware or seed details are not invented.

### Candidate generation and reference labels

- [ ] All 563 tasks and the stated task-type prompting are documented.
- [ ] Parser recovery is distinguished from changing or repairing the model's code.
- [ ] Contract Mismatch remains under **Syntax**, even when valid Python is recoverable.
- [ ] Python Syntax and Contract Mismatch are distinguished in the evidence and wording.
- [ ] The algorithm's handling of recovered mismatches and execution precedence is verified from code.
- [ ] The **30-second process-level** timeout is correctly described.
- [ ] Timeout-based Performance Failure remains a **Runtime subtype**.
- [ ] Runtime and Functional may coexist, whereas Correct is mutually exclusive.

### Detection and specialization

- [ ] No reference test evidence is supplied to test-time detectors.
- [ ] Invalid detector JSON remains an **empty prediction set** in the denominator.
- [ ] Self-detection is clearly defined and indexed to the generating model.
- [ ] Three teachers, identical labeled evidence and alternative rationales are documented.
- [ ] 6,193 candidates and 18,579 rationale records are not conflated.
- [ ] Task-based split and training/test isolation are verified.
- [ ] QLoRA, search-space and selection descriptions match real training artifacts.
- [ ] No causal claim is made about rationales outperforming label-only supervision.

### Tools and revision

- [ ] Python/Pyright versions and commands are checked against real environment records.
- [ ] Pyright diagnostic-to-Runtime mapping is documented and reproducible.
- [ ] Compiler claims are limited to grammar, not the entire Syntax parent category.
- [ ] Tool-feedback detection and iterative revision are presented as distinct experiments.
- [ ] The revision protocol specifies compiler-first, conditional Pyright, up to five cycles, final EvalPlus evaluation only.
- [ ] No feedback-only causal conclusion is drawn from one-shot versus tool-assisted iteration.

### Writing and publication

- [ ] All tables/figures are grounded, readable and referenced in the prose.
- [ ] All citations to methodological precedents correspond to the verified bibliography.
- [ ] The final LaTeX uses the appropriate Springer Nature `sn-jnl` class and SQJ guidance.
- [ ] No em dashes appear in article prose.
- [ ] Every material missing reproducibility detail is flagged in `EXPERIMENTAL_SETUP_OPEN_ITEMS.md` rather than guessed.
- [ ] The agent checked the current official instructions at: https://link.springer.com/journal/11219/submission-guidelines.

---

## 15. Final instruction to the writing agent

> Write Section 4 as an accurate and compact account of the six protocols already executed. **Preserve the experimental design.** Use **temperature 0.0**, verify the model roster from final records, apply the existing four detector outputs with **Contract Mismatch nested under Syntax** and **Timeout/Performance Failure nested under Runtime**, and report the **30-second timeout per harness execution process**. Distinguish permissible code extraction from altering generated code. Explain that all three rationale teachers receive identical label/evidence inputs but produce alternative explanations. Keep detector test inputs free from the execution-based oracle. Describe Python compilation and Pyright within their actual scope, then distinguish matched static-feedback detection from the five-cycle iterative revision protocol. Do not invent hardware, versions, sampler settings, new experiments, or causal conclusions. Do not write a history of the research. Verify the LaTeX against `02-sqj-writing-guide.md` and the current official SQJ instructions.

**Expected output:** coherent, evidence-grounded, submission-oriented *Experimental Setup* prose that supports the three approved research questions without overstating the reach of an EvalPlus-based study.
