# HalluCodeDetection: Evidence-Led Results and Qualitative Case Analysis

**Status:** Working guideline for discussion. This document does not contain verified results from the current experiment. Do not draft RQ answers as if the candidate findings below were observed.

**Target venue:** Software Quality Journal, special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*.

**Manuscript title:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*.

**RQ1:** *How reliably can small language models detect different types of failures in AI-generated code?*

## 1. Evidence-based principles drawn from published guidance

1. **Build a logical argument, not a tour of tables.** Mensh and Kording (2017), Rule 7, argue that results should be a sequence of logically connected claims whose evidence is visible in figures. Decide the claims only after examining data. Source: https://doi.org/10.1371/journal.pcbi.1005619
2. **Make one meaningful claim per result unit and anchor it in the necessary evidence.** MIT EECS Communication Lab recommends a concise narrative, readable figures, a rationale for comparisons, and clear take-home findings without speculation. Source: https://mitcommlab.mit.edu/eecs/commkit/journal-article-results/
3. **Report concrete examples, not just aggregate statistics.** Verdecchia and Bogner (2025), Sections 3.8–3.9, recommend systematic presentation by RQ, concrete numerical results, illustrative snippets, and a distinction between observed results and broader interpretation. They also allow Results and Discussion to be integrated, with the evidence preceding interpretation. Source: https://robertoverdecchia.github.io/papers/Technical_Report_2025.pdf
4. **Make the inquiry auditable.** ACM SIGSOFT Empirical Standards require results that directly address the RQ, transparent analyses, honest limitations, and visualizations that advance the argument rather than distort it. Source: https://www2.sigsoft.org/EmpiricalStandards/docs/standards
5. **Do not impose a paragraph-writing formula.** The academic-writing-skills reference describes the functions finding, evidence, meaning, and substantive answer. These are rhetorical functions, not four stock sentences. Source: https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/academic-writing-skills/references/results-and-explanation.md

**Operational rule:** For each paragraph, record the proposed claim, a precise comparison, evidence IDs, support/denominator, possible counterexamples, warranted interpretation, and relevance to RQ1. If evidence does not support the claim, revise or remove it. Report surprising, adverse, and null findings rather than suppressing them.

## 2. Immutable scientific scope and naming

- The unit of task is an EvalPlus function-level programming task, not a repository or an industrial test suite.
- Do not treat pre-existing manuscript tables as authoritative: recalculate from the finalized raw records, including rerun/filled responses.
- Do not refer to old/new dataset versions, past temperature settings, data-fixing chronology, or discontinued experimental configurations in the final manuscript.
- Record temperature **0.0** wherever the final protocol requires it.
- Use the actual **MiMo V2.6** variant / model identifier present in the records. It supersedes the discontinued V2.5. Do not guess its exact variant, parameter count, or outputs.
- Distinguish the three top-level *error labels* Syntax, Runtime, Functional, plus the Correct outcome. Syntax can comprise Python grammar errors and Contract Mismatch; Runtime can comprise exceptions and observed performance timeouts. Never present the subtypes as new detector output classes.
- A response can be labeled Syntax for Contract Mismatch despite containing recoverable valid Python, according to the approved operational labeling rule. Discuss this as an output-contract violation, not a Python grammar violation.
- A timeout is an observed outcome subject to the harness limit (30 seconds per launched execution process), not a proof of asymptotic complexity by itself. A detailed code-level audit can establish inefficient strategies for selected cases.
- Runtime and Functional can co-occur at the solution level when different tests exhibit different outcomes.
- Detectors receive the natural-language task plus normalized code, not execution/test outcomes. This creates a possible **observability asymmetry** for Contract Mismatch cases where the original output-format violation disappears during normalization. Report and audit this rather than blaming the detector for absent evidence.
- An invalid detector JSON is an empty prediction under the established protocol. Report this rate separately so the effect of response validity on precision/recall can be understood.
- Distinguish general-purpose SLMs from larger-model baselines and fine-tuned detectors. RQ1 principally concerns general-purpose SLMs; fine-tuning belongs to RQ2; Pyright and tool feedback belong to RQ3.

## 3. RQ1: analysis-first approach, not predetermined findings

### Result unit A: What needs to be detected, and how does class balance affect evaluation?

**Testable question:** Is there meaningful outcome imbalance, and are observed errors dominated by particular categories or subtypes?

**Evidence to derive:** Total actual candidate count, coverage by generator and task, mutually exclusive overview categories (Correct, Syntax, Runtime only, Functional only, Runtime + Functional), class marginals, counts and rates for Contract Mismatch vs Python Syntax and exceptions vs timeouts, prevalence by source generator, overlap counts. Keep counts, denominators, and case definitions explicit.

**Possible figure:** a compact stacked distribution across source generators or a single table summarizing class support; do not recreate the entire original ranking if it contributes nothing to detector reliability. This figure motivates the evaluation without making generation quality a separate RQ.

**Do not conclude:** a class is intrinsically easier to detect because it is rarer or more common.

### Result unit B: Do aggregate accuracy and class-wise detection tell the same story?

**Testable question:** When models are ranked by exact-set accuracy, do precision/recall/F1 by class reveal substantial trade-offs?

**Evidence to derive:** Per-detector exact-set accuracy, macro-F1, per-class TP/FP/TN/FN, precision, recall, F1, support, false-positive rate; separate binary any-failure alert precision and recall when labels support it; confidence intervals or clearly stated descriptive uncertainty as appropriate. Report JSON parse/response coverage.

**Possible table:** detectors by exact-set accuracy, macro-F1, binary alert precision/recall, alert FPR, n, coverage. **Possible heatmap:** class-wise precision and recall in two aligned panels with absolute support available in the caption or supplementary table.

**Do not conclude:** the top-ranked model is a dependable autonomous validator from accuracy alone; large recall guarantees practical utility without precision.

### Result unit C: Are there shared blind spots across detectors?

**Testable question:** Which reference-positive solutions are missed by none, some, or all detectors, and do common missed cases share concrete characteristics?

**Evidence to derive:** For each common evaluation candidate and each top-level label, count how many eligible detectors correctly marked it; additionally derive exact-labelset correctness for the same candidate. Report both measures separately. Determine which tasks and solution origins repeat among high-disagreement/high-consensus errors. Use a **matched candidate set** or explicitly show eligibility and missingness per detector. Do not equate an unreturned detector judgment with an explicit error prediction.

**Possible figure:** cumulative/stacked share of reference-positive candidate solutions identified by k of N detectors for each class (including k=0, with n and N disclosed); optionally top difficult tasks by proportion of missed candidate judgments, but do not let repeated candidate solutions inflate independent task counts. **Important distinction:** multiple generators timing out on the same task does not establish that detectors fail to recognize timeouts. Verify detector predictions on those particular generated programs.

**Qualitative cases:** choose one high-consensus miss, one sharply divergent detector result on the *same generated code*, and a contrasting detected example of the same failure type. Extract exact task statement, code, failing test/input, expected/observed behavior, detector predictions, and a concise mechanism grounded in code inspection.

**Do not conclude:** the task is impossible or all models fail in general; observed consensus is conditional on the tested detector set and available prompts.

### Result unit D: When do false alarms invalidate apparent gains?

**Testable question:** How frequently do detectors accuse test-passing programs, and how do false positives differ from failures that escape detection?

**Evidence to derive:** Among reference-Correct candidates, any-failure FP rate and denominators; per-class FPR, FP, TN; cases in which correct code is labeled Functional or Runtime; potential output parsing effects. Inspect representative correct programs and proposed detector labels. Distinguish correct *under the available test suite* from formally proven correct.

**Possible figure:** compact matrix/table of false-alarm vs miss rates for main detectors, or a precision-recall plot with support, only if it adds information beyond the class-wise heatmaps.

**Qualitative cases:** include at least one demonstrably passing solution accused of a failure and one test-failing solution incorrectly accepted as Correct. Inspect the same inputs/outputs, not only the model's prose explanation.

**Do not conclude:** every detected false positive is absolutely incorrect for all possible inputs; the execution-based oracle is limited to EvalPlus tests.

### Result unit E: Is self-detection distinct from code generation quality?

**Testable question:** Do models that generate more test-passing code also recognize their own failing solutions?

**Evidence to derive:** For each model as generator, count own erroneous candidates in matched tasks; exact-set successful self-detections among erroneous candidates; class-wise self-detection numerator/denominator, pass@1 under the same task subset, optional comparison with others judging the same candidate solutions. Consider error-type composition and unequal denominators; report cases with zero support as N/A rather than 0%.

**Possible figure:** pass@1 vs own-error detection with points labeled by model and denominators; choose this only if it reveals a meaningful pattern. A concise self-detection table with counts may suffice.

**Qualitative case:** a model generated a failing program and subsequently classified it as Correct; compare with another model reviewing the same code or with its success on a parallel case, if logged. Do not attribute cause to overconfidence without evidence.

**Do not conclude:** correlations across 10–15 model configurations prove that model size or generation accuracy causes self-detection performance.

### RQ1 synthesis (only after computed evidence)

Write a bounded answer: which kinds of failures were detectably recognized, at what cost in false alarms, how concentrated blind spots were, and what self-detection adds. Avoid unqualified deployment recommendations. Do not prewrite a positive or negative verdict.

## 4. Qualitative case-selection protocol

**Purpose:** Provide auditable mechanisms that help explain aggregate patterns; do not use anecdotes to establish prevalence.

1. **Create a candidate case registry** with task ID, generator model, detector model/configuration, candidate identifier/hash, task specification, exact source, normalized source, ground-truth labels/subtypes, test case input/output or exception, timeout environment, model-predicted label set, response-validity state, and evidence paths.
2. **Choose reproducible selection rules before examining colorful examples.** Candidate strata: (i) universally missed reference-positive candidates on matched detector set; (ii) high detector disagreement on the same candidate; (iii) false alarm on test-passing code; (iv) wrong acceptance of faulty code; (v) format mismatch and runtime timeout as taxonomic stress tests; (vi) success case as counterexample. If a stratum is empty, report that it is empty.
3. **Keep both depth and balance.** Initially choose 4–6 primary cases, one or two per important mechanism; record how many candidate cases were eligible in each stratum. If a case strongly illustrates a finding, inspect at least one contradictory or near-neighbor case to avoid cherry-picking.
4. **Independently verify each explanation.** A code inspection can establish an incorrect loop, unhandled edge case, invalid grammar, unreachable branch, or complexity issue when visible. A model's explanation alone is not a validated root cause. Use the actual failing input, reference output, and trace when available. For timeout claims, distinguish observed timeout from inferred inefficiency and compare the canonical implementation only with matched harness settings.
5. **Distinguish analyses of generators from analyses of detectors.** Several generators may independently produce inefficient solutions for one task; that is a *generation pattern*. Several detectors missing a known failure in one fixed candidate is a *detection blind spot*. Do not conflate them.
6. **Report cases concisely and materially.** A compact code listing or a small evidence table should expose the causal line or task requirement, ground truth, detector prediction, and why the contrast matters. Move full code or long logs to replication materials.
7. **Consider a small coding scheme** for qualitative patterns after inspecting examples: e.g. unhandled boundary input, algorithmic inefficiency, misunderstood semantics, unbound variable, mismatched output contract, plausible-but-incorrect alarm. Labels must emerge from inspected cases and be recorded with inclusion criteria, not imposed by conjecture.

**Case table template:** case ID | failure class/subtype | task and input condition | true behavior | detector judgment(s) | observed mechanism | quantitative stratum size | interpretation limit.

## 5. Data contracts for an independent RQ1 recomputation

Do not recompute numerical results from a PDF, PDF graph, illustrative snippet, or remembered number. Obtain the actual final machine-readable records.

**Minimum files:**

- **Candidate solutions**: stable candidate ID, task ID, source generator ID, prompt/template ID if available, raw response, normalized code, extraction/mismatch diagnostics, target labels with subtype information, generation status.
- **Test oracle**: task ID, candidate ID, test outcomes and exact relevant failing input/output/exception/timeout, process time budget and harness version, identifiers for canonical comparisons if cited.
- **Detector judgments**: candidate ID, detector model ID/version, configuration, split, raw detector response, parsed labels or invalid JSON, and validity flag.
- **Evaluation metadata**: task split IDs, model variants, temperature, run identity, output contracts, recorded absences/retries. Include only the latest valid completion under the finalized protocol, with provenance; avoid accidental duplicates.

**Recomputation rules:**

- Count distinct candidate programs, distinct task IDs, distinct detector judgments, and rationale records separately; do not treat multiple rationales for one program as independent candidate solutions.
- Recompute all top-level labels and subclasses from the finalized stored reference. Clarify whether Contract Mismatch persists as Syntax even when source recovers successfully; never silently relabel according to Python compiler results.
- For multi-label error presence, compute four binary confusion matrices per detector; Exact-set accuracy is a separate metric. For any-failure alert, collapse Syntax or Runtime or Functional to positive, and Correct alone to negative; invalid detector output remains empty as established.
- If no valid predictions were returned, preserve protocol-defined empty output for scoring while separately reporting the invalid response fraction. Do not call missing service executions a correctly returned empty output without provenance.
- Avoid pooled confidence intervals that treat all generated solutions for the same task or multiple rationales for the same code as independent. Use task-level clustering / hierarchical resampling when appropriate.
- Before calculating 'all models missed,' define the shared candidate denominator and detector roster, distinguish absent vs empty predictions, and report k/N per case.
- Make all figures with exportable vector graphics or venue-compliant resolution, readable typography, accessible colors, explicit support, and captions clarifying the estimand.

## 6. Claim–evidence verification worksheet

For each proposed finding, create one row in a shared ledger:

`Finding_ID | Claim (testable English sentence) | Evidence_file | Calculation_script | Numerator | Denominator | Effect_size | Uncertainty | Counterexample | Qualitative_case_ID | RQ1_relevance | Claim_strength (observed/derived/interpretive) | Status`

Allowed statuses: `supported`, `qualified`, `refuted`, or `not yet evaluated`.

Before writing, the agent should return a **finding inventory** with all four statuses, not only supporting statements, and a proposed figure/table-to-finding map. The user approves that plan before prose drafting.

## 7. Narrative and style guardrails

- Use compact academic English suitable for SQJ. No em dashes in manuscript prose.
- Introduce a substantive claim before discussing the figure's cells. Name the critical contrasts, not every row.
- A paragraph's analytical point must be traceable to computed records or inspected source cases.
- Include counterevidence, ambiguous outcomes, narrow denominators, and negative results where material.
- Avoid 'This table shows that', generic benefits, broad claims about privacy/local deployment, or formulaic 'these results highlight the importance of'.
- Do not automatically move all reasoning into a disconnected Discussion: explain direct implications of observed contrasts in Results, reserve broader explanations, generalization, and related-work comparisons for Discussion unless the article combines both.
- Do not claim causal effects from unbalanced comparisons or observational differences between models. Do not claim reviewers/SLMs found a bug not detectable by Pyright unless testing that specific comparison in RQ3.
- Do not overclaim 'hallucination' as an underlying psychological mechanism; report observable violations and explicitly define the taxonomy.
- Never insert a legacy table, stale MiMo model, or sample-specific result without checking current records.

## 8. Deliverable sequence before RQ1 writing

**Stage A:** finalized input inventory and data integrity checks.

**Stage B:** reproducible metrics and task/candidate-level missed/detected/error matrices.

**Stage C:** stratified qualitative case registry, close code inspection, and counterexamples.

**Stage D:** discovery-oriented claim ledger, candidate figures/tables, and limitations.

**Stage E:** user review of candidate claims, followed by actual RQ1 Results prose and figure generation.

This working guide must be reconciled with the finalized methodology and Experimental Setup. The raw dataset always governs numerical claims.
