# HalluCodeDetection: Research Strategy and Scientific Positioning

**Document:** `01-research-strategy.md`  
**Version:** 1.0, 23 November 2026  
**Target venue:** *Software Quality Journal* (SQJ), Springer Nature  
**Target special issue:** *Artificial Intelligence and Agentic-Based Automation for Software Testing*  
**Special issue page:** https://link.springer.com/collections/fhbcieibih  
**Working manuscript:** `main.pdf`, 16-page *HalluCodeDetection: Detecting Hallucinations in Code Generation* (pre-revision)  
**Immediate objective:** Deliver a substantively reorganized manuscript for advisor review by **25 November 2026**. This is **not** the external submission deadline.  
**External call deadline (previously announced):** 15 January 2027; reconfirm on the publisher's page before submission.

> **Status of this document:** This is a research strategy and a set of instructions for a writing/research agent, not a report of newly obtained experimental results. It distinguishes approved project decisions, evidence already present in the old manuscript, corrections under way, and statements requiring verification. **Never silently reuse a numerical result from the old manuscript after the experimental corpus or taxonomy has changed.**

---

## 1. Binding decisions

These decisions supersede alternative directions discussed earlier (including an ASE submission and an immediate Delulu-based study).

1. **Venue:** Prepare this paper for the **SQJ special issue**, not for a generic venue on code models.
2. **Exact title:** **Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback**.
3. **Primary contribution:** Investigate the **complementarity of SLM-based failure detection and conventional static analysis as components of automated code validation**. The focus is evidence about *when the combination helps and when it can mislead*, not the construction of a new full-scale software testing framework.
4. **Overall objective:** Determine under which circumstances an SLM can contribute to automated validation of AI-generated code, taking into account its ability to detect failures and its risk of producing incorrect diagnoses.
5. **RQs:** Use **three**, not seven. Generation-only and model-size comparisons become supporting analyses. Iterative revision and tool feedback belong to **RQ3**.
6. **Failure taxonomy:** Distinguish **Delivery Mismatch**, **Syntax Error**, **Runtime Error**, **Functional Error**, and **Performance Failure**. Delivery mismatch is **independent** of source-code failure labels when source can be recovered. Performance Failure is currently limited to **verified timeouts**, not a broad complexity-ranking study.
7. **Current data:** The working dataset has been reprocessed using temperature **0.0** throughout; the previously incomplete **GPT-OSS** records were corrected. Other execution-coverage and output-extraction corrections are in progress. Results must be reloaded from the **newest validated corpus**, not copied from the old PDF.
8. **Specialization:** Keep the training approach using **execution-derived labels and teacher-generated rationales**, with explicit reference to its methodological precedent. **Do not claim the rationales themselves caused the gain** without a label-only control.
9. **Deadline constraint:** No new inference campaigns, new fine-tuning, or new ablation experiments are required for the advisor draft due 25 November. Permitted: verification, reclassification, aggregation, visualization, and statistical analysis of **already available records**.
10. **Transparency:** A new result or a revised label must have traceable provenance. Unsupported conclusions must be weakened or removed, not replaced with made-up values.

---

## 2. The scientific problem and why this venue can be appropriate

### 2.1 Problem

AI code generators can produce code that satisfies syntax constraints but fails at runtime, returns incorrect outputs, or exceeds the validation time budget. A second model can inspect candidate code before its execution, but its error judgment can itself be wrong. Conventional static tools provide deterministic diagnostics within their scope, yet they cannot establish general functional correctness. Combining both sources of evidence may detect additional observed failures, or it may produce false alarms and cause a model to trust an irrelevant static warning.

This study therefore concerns the **reliability of automated pre-execution code validation**. The EvalPlus tests are used to create and evaluate an *independent reference outcome*. **Those tests are not shown to the detector during inference**, except where the original training protocol exposed execution evidence to rationale-generating teachers for the *training data*; that distinction must be reported clearly.

### 2.2 Key research gap to substantiate with related work

Existing work on code generation, hallucination categories, execution-based evaluation, and static checking does not automatically answer this specific empirical question: **How accurate, selective, and complementary are SLM judgments as additional signals in an automated validation workflow, especially after specialized training and when static-tool feedback is supplied?**

This gap is a **working claim requiring comparison against the literature**. Do not call it a first-of-its-kind contribution or state that no prior study examined it without a verified literature review.

### 2.3 Venue alignment and honest boundary

The SQJ special issue focuses on AI and agentic-based automation for software testing. Our defensible connection is to the **automated validation and failure-triage stage adjacent to testing**, where static-tool and SLM judgments provide signals about candidate code **before running the reference tests**. The paper evaluates detector reliability and tool-assisted revision under a controlled test oracle.

**Do not claim:** a new test-case generation method; automated integration/system testing; an autonomous multiagent testing platform; a deployed industrial validator; repository-scale verification; proof of program correctness; or measured reduction in test-suite cost unless corresponding evidence is actually added.

**Do claim, when supported:** a controlled empirical investigation into whether SLMs can provide useful complementary evidence within a code-validation pipeline, at what false-positive cost, and what happens when tool output is provided to the model.

The title's **Automated Validation** describes the investigated use case and protocol, not a production-ready product. Distinguish **evaluation of a prospective validation component** from **demonstration of a complete validation system**.

---

## 3. General and specific objectives

### General objective

> **To investigate under which conditions small language models can support automated validation of AI-generated code by detecting execution-observed failures, and to quantify both their complementary value relative to static analysis and the risk of incorrect judgments.**

### Specific objectives

**O1.** Characterize detector reliability for five operational failure categories, including true positives, false positives, false negatives, class imbalance, output validity, and failures on self-generated code where available.

**O2.** Assess whether specialized detectors trained on execution-derived labels and generated rationales improve failure detection relative to their matched base models, and identify which categories improve or regress.

**O3.** Measure overlap and incremental coverage between SLM predictions and conventional static-tool diagnostics; distinguish useful additional detection from added false alerts.

**O4.** Examine how exposing static-tool feedback changes SLM judgments, including regressions, and describe the existing tool-assisted iterative revision results without unsupported causal attribution.

**O5.** Document a reproducible experimental protocol, dataset corrections, taxonomic definitions, and the limited generalizability of conclusions from isolated Python tasks.

---

## 4. Research questions and precise scope

### RQ1. Detection reliability

**English RQ:** *How reliably can small language models detect different types of failures in AI-generated code?*

**Purpose:** Establish the reliability profile of general-purpose SLMs as code validators. The question is about **judgment of a given candidate**, not a ranking of code-generation performance.

**Includes:**
- Per-category detection, including the five revised categories **only when prediction/reference mappings are valid**.
- Correct/invalid predictions, precision, recall, F1, specificity and false-positive rate, with absolute counts.
- Differences between classes, including class prevalence and error patterns.
- Self-detection as a secondary analysis if source-model matching and denominators are available.
- Generation success and large-model comparisons as **dataset characterization / contextual baselines**, not separate RQs.

**Must not do:** Claim that a high per-class recall means a trustworthy detector without false-positive accounting. Do not compare models on incomparable sample coverage.

**Primary supporting old sections:** former RQ2 (Section 5.2), self-detection Table 7, descriptive material from former RQ1 (Section 5.1), selected context from former RQ7 (Section 5.7).

### RQ2. Specialized detectors

**English RQ:** *To what extent does specialized fine-tuning improve the reliability of code-failure detection?*

**Purpose:** Determine whether adapting an SLM to execution-derived failure labels improves its prediction quality, and characterize category-specific trade-offs.

**Includes:**
- Matched base-model versus specialized-checkpoint comparisons on the same held-out records.
- Changes in exact-set accuracy, macro-F1, class-specific precision/recall, and false positives.
- Effects of selection objectives and class balancing as supported by the original runs.
- Explicit description of the **label plus generated-rationale supervision** and its literature-based justification.

**Hard limitation:** With no *label-only* training control, report the gain as an effect of the **overall supervised fine-tuning procedure**, **not** as an isolated effect of rationales. If justified, present label-only ablation as future work or a post-advisor-review requirement.

**Primary supporting old sections:** former RQ3 (Section 5.3); training protocol Sections 3.5 and 4.4; revised versions of Tables 6 and 8.

### RQ3. Static analysis and feedback

**English RQ:** *How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?*

**Purpose:** Evaluate the tools independently, the complementarity of their judgments with SLMs, and the effect of providing tool diagnostics to models.

**Includes three clearly separated analyses:**

**RQ3-A: Standalone baselines and complementarity.** Compiler / `py_compile`, Pyright and SLM predictions on identical candidate records. Report overlap, incremental true positives, extra false positives, and applicable class scope. Where the existing data support it, compute rule-based union and intersection of binary decisions *without new model inference*.

**RQ3-B: Tool-conditioned detector judgments.** Compare the same SLM on the same code/specification with versus without static diagnostics in its input. Distinguish tool detection from the model's reaction to that detection. Analyze lost correct judgments and false confidence induced by non-oracular diagnostics.

**RQ3-C: Iterative revision (embedded secondary analysis).** Reinterpret existing code-revision results as performance of a **compound protocol** consisting of additional review opportunities **plus** static feedback. Compare its final EvalPlus outcomes with the original generation, and account for regressions. **Do not attribute changes specifically to static tools**, because the missing condition is iterative self-revision without tool feedback.

**Primary supporting old sections:** former RQ4 (Section 5.4), RQ5 (Section 5.5), and RQ6 (Section 5.6); figures and Tables 9–11 where valid after corpus correction.

**Scope restriction:** Pyright is a static type checker, **not** an oracle for all runtime or functional failures. Its low recall against execution-derived runtime labels is a property of the **chosen diagnostic mapping and test distribution**, not proof that Pyright performs poorly at its intended function.

---

## 5. Revised taxonomy: operational definitions and algorithm

### 5.1 Use precise terminology

Use **observable failure types / outcome categories** as the methodological umbrella. The paper can discuss *hallucinations in generated code*, but must explain that some observed failures are violations of the requested response contract or of runtime constraints rather than evidence of a specific cognitive or semantic mechanism of hallucination.

In method and results, use the following names consistently:

| Canonical label | Operational definition | Evidence / oracle | Notes |
|---|---|---|---|
| `delivery_mismatch` | Raw model output violates the agreed code-delivery contract, e.g. missing requested function, wrong response structure, irrecoverable non-code output, or conflicting/ambiguous candidate extraction | Raw response plus versioned delivery-contract validator | **Independent attribute** where candidate source can nevertheless be recovered; do not silently classify normal Markdown as mismatch unless the actual prompt forbids it |
| `syntax_error` | A recovered Python program cannot be parsed/compiled under the specified interpreter | Python parser / `compile` / `py_compile`, with exact version | Must be genuine Python syntax/parse failure, **not merely** output-format noncompliance |
| `runtime_error` | A test invokes recovered, syntactically valid code and an exception or execution failure occurs other than a timeout or harness failure | Execution logs, exception type, failing test ID | Failure from the candidate must be distinguished from harness/infrastructure errors |
| `functional_error` | Candidate returns normally for a test but produces a result inconsistent with that test's expected behavior | EvalPlus test assertions, expected/observed output | May coexist with Runtime Error or Performance Failure across **different test cases** |
| `performance_failure` | Recovered code reaches the verified execution timeout under the defined EvalPlus time budget, and evidence supports candidate-caused excessive computation | Timeout event, harness settings, task/test ID, audit of candidate implementation | This version is **timeout-based**, not a generalized performance-quality score |

**`Correct` is not a sixth failure type.** It is a derived status meaning that the candidate passed every *available applicable* execution test and had no recorded code-failure category. Whether a recoverable program that violates the delivery contract is treated as `correct_under_tests` and simultaneously `delivery_mismatch`, or excluded from *contract-conforming success*, must be reflected by **two separate status variables**; do not overload a single `Correct` label. A program passing EvalPlus is not proven correct for all inputs.

### 5.2 Delivery Mismatch is independent, not a replacement for Syntax Error

Store at least:

- `raw_delivery_conforms`: true/false;
- `candidate_extracted`: true/false;
- `extraction_strategy` and `extraction_version`;
- `source_compiles`: true/false/not_applicable;
- code outcome labels when assessable.

**Examples:**

- Response contains natural-language text plus valid Python, but the prompt expressly requested code only: `delivery_mismatch=true`; if unambiguous code can be extracted through a **predeclared** rule, continue syntax and tests, retaining the mismatch flag.
- Response is a complete requested function inside an allowed fenced Python block: **not** necessarily mismatch; respect the actual response contract.
- Response contains no recoverable code: `delivery_mismatch=true`, `candidate_extracted=false`; other source-code labels become **not assessable**, not false.
- Extracted source has a missing colon: `syntax_error=true`; delivery mismatch depends separately on the raw output contract.

**Guard against hindsight extraction:** Do not manually choose the best code fragment or use the test outcomes to decide how to extract source. Any newly improved extraction rule needs a documented version, uniformly applied to all records.

### 5.3 Performance Failure is timeout-based and requires provenance

The user's current audit reports **67 timeout outcomes across 23 tasks in the temperature-0.0 corpus**. Repeated patterns include very large input bounds, brute-force enumeration, trial division, and combinatorial explosion; canonical solutions finish in the same environment for several examined cases.

This is **provisional audit evidence**, not a separately confirmed result from the old manuscript. Before publication, verify the corpus version, candidate IDs, test IDs, timeout threshold, elapsed time, tool/harness logs, and cause attribution. The strongest defensible observation is **observed timeout under a specified test budget**. Qualify causal claims such as *asymptotic complexity is responsible for all 67 events* unless all cases have individual audit evidence.

Record both:
- `timeout_observed` at test-case level;
- `performance_failure` at candidate level, with audit status and exclusion of infrastructure-caused timeouts.

Keep task/candidate/test denominators distinct: **67 timeout events** need not mean 67 unique code candidates or 67 tasks.

**Time-budget caveat:** Timeout thresholds can depend on hardware and harness behavior; canonical-solution success is a useful check but not a mathematical proof of a cause. Document comparability of environment and reasonable sensitivity where possible.

### 5.4 Classification flow and precedence

1. Freeze raw model output and the exact task specification and expected delivery contract.
2. Evaluate `delivery_mismatch` independently.
3. Apply the versioned extraction rule. If no code can be recovered, mark code outcomes *not assessable* and end code-stage evaluation for that candidate.
4. Check Python syntax. If compilation fails, record `syntax_error`; runtime/functional/performance outcomes are *not assessable*, not negative.
5. For compilable code, execute the prescribed EvalPlus test suite in an isolated environment and record per-test outcomes: normal pass, wrong result, candidate exception, timeout, infrastructure/evaluator failure.
6. Aggregate per-test outcomes to a candidate-level **multi-label** set. Runtime, Functional and Performance categories may coexist when triggered by different tests.
7. Keep infrastructure failure, missing evaluation, and missing detector response as **separate data-quality/evaluation-coverage statuses**; never translate them automatically into a code failure or a correct code judgment.
8. Derive **test-suite passing status** only when execution is complete and all required tests pass; separately derive **delivery-contract compliance**.

**Evaluation masks:** Each label's metrics require a well-defined applicable population. Do not score a class as a true negative when it could not be assessed owing to extraction, syntax, missing execution or harness failure. Report masks and coverage by model/condition.

### 5.5 Five-class prediction compatibility: critical design constraint

The previous detector protocol used four output categories including `Correct`. A new **five-failure-category reference** is not automatically compatible with those predictions.

Before producing new RQ1/RQ2/RQ3 metrics, explicitly choose and document one of these valid representations:

**A. Original-class comparable analysis:** Preserve the original four-class prediction space and its comparable reference version, with Syntax, Runtime, Functional, Correct, for the old detectors; separately report Delivery Mismatch and timeout/performance as **new corpus analyses**. Label this clearly as a historical/comparable decision space and account for corrected source labels.

**B. New-taxonomy analysis with actual compatible predictions:** Use models that have truly been asked to emit the revised failure categories, or validated raw predictions that explicitly contain enough information for a justified deterministic mapping. This requires separate evidence and may require new inference; **do not invent five-class scores by renaming four-class outputs**.

**C. Carefully limited binary sensitivity analysis:** Derive *any failure vs test-suite pass* only if each raw prediction's meaning and reference status can be mapped without guessing. For example, a predicted legacy Runtime class can remain a broad *execution-related failure* signal, but must not be retrospectively credited for detecting *Performance Failure* as its own category.

**Recommended for the 25 November draft:** Use **A plus selectively C**, unless the user already has fully valid predictions for B. Clearly declare which results reflect the updated corpus, which reflect the original detector decision space, and which are provisional.

---

## 6. Experimental inventory and mapping from seven old RQs to three new RQs

| Original section | What it measured | Destination now | Required transformation |
|---|---|---|---|
| Old RQ1 / §5.1 | Code generation success and failure distribution | **Corpus characterization** before RQ1; short auxiliary analysis | Replace T=1.0 and incomplete-GPT-OSS numbers with validated T=0.0 results. Split response mismatch from Python syntax and timeout from runtime. |
| Old RQ2 / §5.2 | Code-failure detection | **RQ1 core** | Compute complete precision/recall/F1 and FP support, clarify multilabel/correctness semantics, coverage masks; use corrected dataset. |
| Old self-detection / Table 7 | Model judgment of its own failures | **RQ1 secondary** | Distinguish source-model denominators and task overlap; avoid misleading across-model ranking. |
| Old RQ3 / §5.3 | Fine-tuned error detectors | **RQ2 core** | Compare matched base/specialized models and class trade-offs; defend rationale methodology but do not claim rationale-specific causal effect. |
| Old RQ4 / §5.4 | Compiler and Pyright alone | **RQ3-A** | Correct interpretation of tool capability; include false positives and applicable-class scope. |
| Old RQ5 / §5.5 | SLM conditioned on static feedback | **RQ3-B** | Paired outputs, changes in TP/FP/FN/TN, regressions and diagnostic overreliance. |
| Old RQ6 / §5.6 | Iterative code revision with static feedback | **RQ3-C (secondary)** | Describe compound intervention and score changes; no tool-feedback causal claim without a no-tool iterative control. |
| Old RQ7 / §5.7 | SLM vs much larger models | **Context / discussion** | Compress to selective reference comparisons; no independent RQ or generalized size/efficiency claims. |

### 6.1 Experimental units

- **Task** (`task_id`) is the independent grouping unit for uncertainty estimation.
- **Candidate solution** (`task_id`, `generator_model_id`, `generation_config`, `candidate_id`) is the unit for error-state and detection classification.
- **Test case** (`test_id`) is the unit for per-test execution evidence.
- **Detector judgment** (`candidate_id`, `detector_model_id`, `detector_condition`, `checkpoint_id`) is the unit for predictions.
- **Rationale expansion** is a training artifact, **not an independent code candidate**.

Every plot/table must state its denominator and unit. Avoid counting three rationales for one solution as three independent test cases.

### 6.2 Coverage correction and incomplete model runs

The user reports that some model executions previously failed to reach >98% output coverage and that GPT-OSS coverage has now been corrected. Establish a reproducible **coverage audit** before any ranking:

- expected and observed tasks per model;
- missing outputs, non-responses and truncated generations;
- extraction failures;
- completed test evaluations;
- errors due to infrastructure;
- inclusion/exclusion policy and common paired evaluation subset.

Report two separate concepts: **delivery rate** (how often the model returned an eligible response) and **quality conditional on evaluability**, avoiding inflated success from silently dropping failures. If a run cannot be fairly compared, label it rather than silently mixing denominators.

---

## 7. RQ evidence requirements and admissible claims

### RQ1 minimum output

**Tables:** model × category support, TP/FP/FN/TN, Precision, Recall, F1, FPR; exact-set accuracy and macro-F1 on the compatible decision space; per-model evaluation coverage.

**Figures:** one failure-distribution plot for the corrected corpus; one concise per-class detection-performance matrix or precision-versus-recall comparison; optional self-detection chart if denominators support comparison.

**Analysis:** identify failure categories with low recall or costly false positives, model dependence, and effects of imbalance. Report the *reference categories* and *predicted categories* separately when the newly introduced labels have no direct classifier output.

**Prohibited leap:** “SLMs are reliable validators” based only on average accuracy or recall.

### RQ2 minimum output

**Tables:** matched base versus specialized checkpoints; class-level and aggregate metrics, including support and precision; paired differences and uncertainty, where feasible from existing predictions.

**Figures:** confusion matrices or per-class change plots, emphasizing regressions and imbalanced outcomes.

**Analysis:** optimization choice versus observed class bias, rare-class behavior and transfer limits. Explain teacher rationales as *one component* of the training recipe.

**Prohibited leap:** “Generated rationales improve performance by X” without a label-only arm. The defensible claim is “The specialization strategy **using labels plus rationales** improved X relative to the selected base model under the evaluated conditions,” if revalidated.

### RQ3 minimum output

**Tables:** tool-only and model-only diagnostics with TP/FP/FN/TN on the same candidates; pairwise overlap and unique findings; changes after feedback; existing iterative transitions.

**Figures:** overlap/UpSet or grouped-bar view for *correct vs incorrect* alert outcomes; one tool-feedback regression plot. Avoid a Venn figure that confuses total prediction occurrences with unique defects or whose circles imply unsupported area proportions.

**Analysis:** practical complementarity, the distinction between OR/AND decision combination and conditioning model inference on tool output, cases in which feedback corrected or worsened prediction. Report the iterative protocol in a subanalysis as **non-causal** with respect to tools.

**Prohibited leaps:** “SLMs are better than Pyright” in general, “no warning means code correct,” “feedback caused the revision gains,” or “this study proves a complete testing system is effective.”

### 7.1 Pre-commit the claims to appropriate evidence

| Claim template | Evidence required | Status before new audit |
|---|---|---|
| Certain SLMs capture execution-observed errors not mapped to Pyright diagnostics | Same records, validated mapping, exclusive TP counts **and** FP counts | **To recompute** |
| Feedback improves syntax-related flagging | Compatible source/prediction labels and paired results | **Old PDF only; revalidate** |
| Static feedback can reduce runtime detection quality | Paired SLM judgments, per-category differences, denominator and uncertainty | **Old PDF indicates; revalidate** |
| Fine-tuning improves overall detection | Paired base/specialized predictions on held-out tasks | **Old PDF indicates; revalidate** |
| Teacher rationales improve over label-only | Same-model label-only ablation | **Not demonstrated; do not claim** |
| Static tools themselves cause gains in iterative revision | Iteration without tool feedback control | **Not demonstrated; do not claim** |
| Timeout events represent performance failures | Verified candidate-level event logs and exclusion of harness failures | **User audit reports 67 events; validate traceability** |

---

## 8. Statistical analysis and evidence quality

Use only analysis justified by the available matched records. Methods are recommendations, not predetermined positive results.

1. **Descriptive first:** present absolute counts, supports, class prevalence, completeness, and execution coverage before percentages.
2. **Paired evaluation:** compare models and conditions on identical candidates where possible; disclose complete-case restrictions.
3. **Clustered uncertainty:** use task-level paired bootstrap for differences between detectors/conditions, retaining all candidates and evaluations from a selected task within the same resampled cluster. Report confidence intervals and number of independent tasks.
4. **Binary paired contrasts:** use McNemar where the unit and matching assumptions are satisfied; do not apply it to pseudo-independent rationale-expanded rows.
5. **Multiple comparisons:** preidentify the contrasts used for statistical inference, and adjust for multiplicity if appropriate. Treat exploratory plots as descriptive.
6. **Class sparsity:** if a category has few positives, highlight wide uncertainty and use counts. A percentage without denominator is unacceptable.
7. **Metric definition:** explain whether accuracy is subset/exact-match, ordinary binary correctness, or test-suite pass rate; these are not interchangeable.
8. **Comparison with static tools:** evaluate false positives against observable test-suite outcomes while acknowledging that some static warnings can be **legitimate potential risks** on inputs not included in EvalPlus. Label these as **false positives relative to the selected test oracle**, not necessarily false static diagnostics in an absolute sense.
9. **No retroactive subgroup selection:** avoid cherry-picking only cases where a detector looks best. If a per-class or post-hoc subset is shown, report the original full-population metric too.
10. **Missingness as outcome:** differentiate missing generation, invalid response, failed code extraction, missing detector judgment, and harness failure.

---

## 9. Literature-grounded specialization without expanding the urgent experiments

The old manuscript explicitly describes execution-based deterministic labeling plus teacher-generated textual rationales, motivated by earlier work on step-by-step distillation (Hsieh et al., 2023). It also states that the rationale quality was **not manually validated**. This is the basis for the chosen training recipe, but **not evidence that rationales are superior in this particular task**.

The narrative should say:

- The study applies an **existing, literature-informed supervision strategy** to specialize SLM code-failure detectors.
- The outcomes of interest are the resulting detector's reliability and class-level trade-offs, not a causal comparison of all possible distillation methods.
- Existing source-model and specialized-model comparisons can establish the total gain of the training pipeline, conditional on matching and reproducibility.
- The individual effect of rationale text versus label-only supervision remains unresolved without an ablation. Do not misrepresent an acknowledged methodological limitation as a completed comparison.

Avoid suggesting that “the cited method already proves the rationales helped here.” Prior work motivates a choice; it does not substitute for an experiment on our data.

---

## 10. Narrative blueprint for the full manuscript

### Introduction (to be written after results are stable)

1. Concrete problem: code generation outputs may be syntactically valid but fail verification; humans or automated pipelines need a trustworthy pre-execution signal.
2. Existing means and limits: syntax checking and type analysis provide useful diagnostics, but are neither general functional oracles nor a complete substitute for testing.
3. SLM opportunity and risk: models can inspect code and natural-language requirements, but can themselves misclassify good and bad candidates; false positives matter.
4. Gap and study: determine reliability, specialization effects, and complementarity/feedback under controlled execution-derived reference outcomes.
5. Contributions, scope and limitations: give three specific contributions; EvalPlus isolated Python functions, not repository-level systems or a production tester.

### Related Work

Organize by questions and gaps, not a list of publications: (a) observed errors / hallucination taxonomies and execution references; (b) code correctness judgment and detection; (c) specialized SLM training and rationale supervision; (d) model-plus-static-tool validation / feedback. For each, explain **what the cited work actually tested**, what its benchmark/reference was, and how this manuscript differs. Do not invent “first” claims.

### Methodology / Study Design

Define RQs, units, code generation source, revised taxonomy, reference evaluator and applicability masks. State why execution is **evaluation/reference**, whereas the detector is evaluated on **pre-execution information**.

### Experimental Setup

Reproducible model identifiers and versions; temperature 0.0; quantization; prompts; output contract; extraction rules; EvalPlus commit/version and harness; timeout threshold; `compile`/Python/Pyright versions and diagnostics mapping; datasets and splits; detector output schemas; fine-tuning recipe and validation selection; tool-feedback branches; missing-data handling.

### Results

In exact RQ1, RQ2, RQ3 order. Within each subsection: observation with figure/table and denominator → contrast → evidence/statistics → limits → concise answer to RQ. No unrelated generation-performance detour.

### Discussion

Interpret the measured **incremental usefulness** and its cost in false alarms. Include a decision-relevant comparison for using a SLM alongside deterministic tools. Discuss the risk of model overreliance on tool output. Do not state that combined systems should replace test execution.

### Threats to Validity

Construct: five categories and incompatibility with old predictions; delivery versus code semantics; timeouts; finite test suite. Internal: changed temperature, corrected coverage, extraction/harness changes, teacher-rationale noise, quantization, single-run generation. Conclusion: class sparsity, clustering, multiple comparisons. External: isolated Python functions, no repos/teams/deployed tools.

### Conclusion

Answer the three RQs using validated final evidence and limits; emphasize where complementary detection helps, what false positives cost, how specialization changes the reliability profile, and what cannot be attributed to static feedback.

### Abstract

Write **last**, with exact corrected counts, task population, number of model conditions, strongest balanced results, substantive limitation, and why this matters to validation. Avoid large lists of generic benefits.

---

## 11. Rules for the writing and analysis agent

### Mandatory scientific conduct

- **Never fabricate, infer or recycle results** for the new dataset from the old manuscript.
- All reported numbers must come from a checked results artifact with `dataset_version`, `run_id`, `metric_definition`, denominator, and ideally script path/commit.
- Mark old-PDF values as **historical** until reproduced under the corrected dataset.
- Keep **test oracle**, **static analysis**, **SLM judgment**, and **training-rationale teacher** as four separate actors.
- Never leak EvalPlus expected outputs, failing test outputs or correctness labels into detector inference conditions meant to be pre-execution; rationale teachers during training are a separately disclosed procedure.
- Separate **underlying code failure** from **failure to deliver acceptable code**, **harness failure**, and **detector failure to emit valid JSON**.
- Never relabel legacy model predictions into categories the model did not predict without documented, defensible mapping.
- Interpret findings according to *what the actual metric measures*, not according to desired narrative alignment.
- Correct methodological inconsistencies even if the updated results are less favorable.
- Report negative findings, regressions, and limits; a trustworthy validator can be shown to be unreliable in certain conditions.
- Do not present the proposed application to automated testing workflows as a deployed system or as an experimentally evaluated new test-generation method.

### Academic writing conventions

- Manuscript prose in **English**; explicit terminology definitions in its first use.
- Prefer precise verbs and concrete claims over generic phrases about cost, privacy, scalability or “unlocking potential.”
- **Avoid em dashes and en dashes in narrative prose**; use commas, semicolons or complete sentences.
- Avoid conclusions that merely recapitulate the paper structure; conclude from numerical evidence and practical meaning.
- Do not use “significant” for large-looking effects unless a valid statistical test or uncertainty estimate supports the inferential meaning.
- Use “under the evaluated protocol”, “on the held-out candidates”, “relative to EvalPlus outcomes”, and other qualifiers as needed.
- Titles, figures, tables and statistical notation should be consistent with the separate **SQJ writing/style guide** to be produced in Stage 2. **This strategy document does not itself certify publisher formatting rules.**

### Stop / escalation conditions

Ask the user before deciding if:
- the updated reference cannot be mapped consistently to old detector predictions;
- raw outputs cannot support separation of delivery mismatch and true syntax errors;
- some tasks or models have severely incomplete coverage;
- the 67 timeout events mix harness and candidate failures;
- metrics differ materially from manuscript tables;
- an apparent complementarity gain disappears after false positives are counted;
- a requested statement depends on an experiment the user explicitly excluded before Wednesday.

---

## 12. Requirements for the immediate 25 November advisor draft

This is an **advisor-review deliverable**, not a claim that the experimental study is final.

### Must be completed without new model runs

- [ ] Rewrite the problem statement, contribution paragraph and RQs according to Sections 2–4.
- [ ] State the new five-failure taxonomy and the separation between delivery and code outcomes.
- [ ] Document the corrected corpus (T=0.0, GPT-OSS coverage and other known fixes).
- [ ] Audit current figure/table compatibility; replace outdated results with validated values or mark them as pending.
- [ ] Present RQ1 detection results only for valid prediction/reference representations.
- [ ] Present RQ2 specialization results with the rationale-specific caveat.
- [ ] Present RQ3 static-analysis, model-feedback and iterative-revision findings with separate claims and causal limitations.
- [ ] Reframe Results, Discussion and Conclusion around **incremental evidence versus false alarms**, not model-generation leaderboards.
- [ ] Update Threats to Validity and a clear list of advisor questions/unresolved issues.
- [ ] Provide a change log stating what changed scientifically and what requires additional data.

### Defer explicitly rather than invent

- [ ] New *label-only* fine-tuning ablation.
- [ ] New iterative **without-tools** control.
- [ ] A new five-class detector inference campaign if legacy outputs cannot support the revised categories.
- [ ] Repository-level or industrial testing validation.

**Submission gate for a later external submission:** Editors/reviewers may consider the deferred controls important. The urgent draft must honestly expose that risk rather than imply that deadline pressure resolves it.

---

## 13. File structure and contract between later stages

The agent should treat this file as the **single source of truth for scope**, alongside validated experiment manifests, and create/update:

| Stage | Artifact | Dependency |
|---|---|---|
| 01 Strategy | `01-research-strategy.md` | This document, user-approved decisions |
| 02 SQJ requirements | `02-sqj-writing-guide.md` | Official journal/special issue author rules, verified independently |
| 03 Related work | `03-related-work-guide.md` | Updated literature and the three RQs |
| 04 Methodology | `04-methodology-guide.md` | Final data schema, applicability logic, reference/evaluation policy |
| 05 Experimental setup | `05-experimental-setup-guide.md` | Exact reproducibility manifests and run configurations |
| 06 RQ1 | `06-rq1-investigation.md`, then `06-rq1-writing-guide.md` | User validates analytical plan; agent investigates; user brings results; writing plan follows |
| 07 RQ2 | `07-rq2-investigation.md`, then `07-rq2-writing-guide.md` | Same interactive cycle |
| 08 RQ3 | `08-rq3-investigation.md`, then `08-rq3-writing-guide.md` | Same interactive cycle |
| 09 Conclusion | `09-conclusion-guide.md` | All RQ results stable |
| 10 Introduction | `10-introduction-guide.md` | All verified contributions stable |
| 11 Abstract | `11-abstract-guide.md` | Final manuscript and checked results |

**Interactive workflow for each RQ:** (1) suggest promising analyses and charts; (2) user approves/modifies; (3) issue a precise investigation prompt for the user's local agent; (4) user returns actual results; (5) produce a dense writing guide anchored to those results. **Never skip approval by manufacturing expected findings.**

---

## 14. Source provenance and verification register

### Source available for this document

- **User-uploaded old manuscript:** `main.pdf`, 16 pages, *HalluCodeDetection: Detecting Hallucinations in Code Generation*. Specific sections used: §§3.1–3.5 (task design, taxonomy, metrics, specialization); §§4.1–4.6 (experimental setup and feedback); §§5.1–5.7 (old RQ results); §6 (validity); §7 (conclusions). All figures and Tables 6–11 are **historical until revalidated**.
- **User-approved research decisions in this conversation:** new title and venue, three RQs, primary contribution B, independent delivery mismatch B, timeout-based performance A, iterative revision inside RQ3 A.
- **User-reported new audit:** 67 timeout events/23 tasks, candidate performance examples, corrected GPT-OSS run, T=0.0 corpus, ongoing reexamination of response-extraction failures. These are provided facts to investigate in the research artifacts, not independently reverified by this document.
- **Publisher call:** https://link.springer.com/collections/fhbcieibih. Full editorial compliance is deliberately delegated to Stage 2 because requirements can change.

### Versioned facts still to be supplied by the local agent

- Exact current code corpus version and number of candidates per model.
- Final failure taxonomy dataset counts, deduplicated and grouped by candidate/task.
- Full coverage/missingness audit for every generating and judging model.
- Exact definition of expected delivery format per generator prompt.
- Current Python / EvalPlus versions, timeout threshold, Pyright configuration, and source file versions.
- Compatibility report: old four-label judgments versus new five-failure reference taxonomy.
- Recomputed performance metrics, uncertainty, and record-level overlaps for the three RQs.

### Acceptance criteria for Stage 1

Stage 1 is complete once (a) objective and three RQs are agreed; (b) new operational categories and assessability are specified; (c) the existing seven RQs are explicitly remapped; (d) boundaries on the fine-tuning and iterative-review causal claims are fixed; (e) this document governs how all following sections are investigated and written. **The results themselves need not be finished to conclude Stage 1.**
