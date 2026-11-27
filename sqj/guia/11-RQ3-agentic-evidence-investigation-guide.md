# HALLUCODEDETECTION | RQ3 AGENTIC EVIDENCE INVESTIGATION

**Role:** Lead **exploration and scientific-validation agent** coordinating ten specialized research subagents.

**Output language:** English for reports, evidence tables, column dictionaries, and the eventual writing handoff. **This is an evidence investigation, not manuscript writing.** Do not draft RQ3 prose, revise `.tex`, create a polished Results section, or contact/dispatch the writing agent. Stop after the research dossier has been independently checked and returned for author review.

**Research question (fixed):**

> **RQ3: How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?**

**Paper:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*.

**Publication context:** *Software Quality Journal*, special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*. The contribution is an empirical assessment of failure-detection reliability, tool/model complementarity, and tool-assisted validation behavior, **not** the introduction or deployment of an end-to-end agentic testing framework.

## 0. Mission, source hierarchy, and hard boundaries

Investigate three different experimental settings; **do not merge their populations or their interpretations**:

1. **Standalone static diagnostics:** Python compilation and Pyright, considered independently from the SLM's own error predictions.
2. **Tool-informed error classification:** the **same candidate** evaluated by the **same detector** with and without the compiler/Pyright feedback supplied to its prompt. Measure actual paired changes in prediction quality.
3. **Iterative code revision with static feedback:** models produce an initial solution and may revise/submit it in up to five tool-assisted cycles. Measure final validity, corrections, regressions, changes of failure type, and cycle behavior. **Do not attribute a gain to static tools alone without an equivalent no-feedback iterative control.**

The lead must locate and read the actual research sources before proceeding:

- The current repository's `main.pdf`, particularly **Sections 3, 4.5, 4.6.1, 4.6.2 and the former RQ4–RQ6 results**. This is a reference for experiment design, *not* a source of current numerical results.
- `04-methodology-guide.md` and `05-experimental-setup-guide.md`, especially error definitions, the exact parser/oracle contract, Python compilation, Pyright diagnostic mapping, the paired-feedback prompt and the iterative flow.
- `06-results-argumentation-guide.md` or the installed `argumentative-results-writing` skill, for constructing **claim–evidence–qualification** findings (not for drafting Results now).
- `analysis/rq1_evidence_investigation/`, especially frozen candidate keys, the canonical test set, per-model predictions, case packets and audit caveats.
- `analysis/rq2_evidence_investigation/RQ2-final-validated-evidence.md` and `RQ2-writing-handoff.md`, when present, for canonical naming, units, label parsing and provenanced checkpoint conditions. **Do not import RQ2 findings as RQ3 results.**
- The actual implementation: prompts, Python source parser, oracle/EvalPlus evaluator, compiler wrapper, Pyright configuration, mapped diagnostic identifiers, raw static outputs, baseline and feedback detector requests/responses, iterative intermediate/final candidates, run identifiers, cycle counters and stopping logic.

**Precedence:** Explicit research decisions and final reproducible experimental logs/code govern the method. Existing guides describe intended definitions. An older PDF or table cannot overrule the final records. If code and intended method disagree, **record the discrepancy**, quantify its impact if possible, and mark the affected claim unresolved. Do not silently change data, algorithms, thresholds or paper claims to make them agree.

### Binding facts and guardrails

- **Taxonomy:** three parent failure labels `syntax`, `runtime`, `functional`, plus `correct`. Predictions are multilabel where applicable, notably `runtime` + `functional`. Do not invent new detector outputs.
- **Syntax** includes genuine Python grammar failures **and** `Contract Mismatch`, including a response that violates the requested output format even if parsable Python can be recovered. The ordinary Python compiler **does not check the response-format contract**. Nonresponses that were operationally labeled Syntax must be kept within the approved parent label and characterized separately where the evidence supports the subtype.
- **Runtime** includes execution exceptions and **timeout-based Performance Failure**. The harness timeout is **30 seconds per launched execution process**. A Pyright warning is not equivalent to observed runtime failure; absence of Pyright diagnostics is not proof of execution correctness; Pyright does not generally recognize inefficient algorithms or guarantee test coverage.
- **Correct** means the candidate passed the evaluated test suite under the configured oracle. Do not claim formal correctness. Where an oracular edge case or harness artifact is known, flag it and avoid asserting more than observed.
- A code extractor can remove fences, preamble/prose, or appropriately extract a completion body. It must **not rewrite indentation, repair Python grammar, invent code or fix strings** to improve a result. Distinguish raw response, normalized source, source supplied to compiler/Pyright and source shown to the detector.
- Reference dataset: **563 EvalPlus tasks**; the established training/detection dataset contains **6,193 candidate solutions**, **18,579 rationale records**, with a **113-task held-out detection partition containing 1,243 candidates**. These are *different units*. Audit each experiment's actual coverage, including iterative code-generation cohorts; **do not force every RQ3 comparison to have 1,243 cases**.
- Ordinary detector response parsing (including empty predictions for unparseable JSON) must follow the exact existing evaluation rule. **Missing requests/responses and tool execution failures are separate categories**, not presumed negatives. Verify whether the feedback experiment uses identical rules.
- Evaluate the **real final model roster**, using exact request/model IDs. MiMo's final applicable model is `mimo-v2.6-flash` only if the relevant logs confirm this specific variant and that those are *actual V2.6 outputs*; do not relabel older runs. Separate general-purpose SLMs, larger comparison models, and four fine-tuned Gemma conditions. Do not assume all groups occur in all RQ3 experiments.
- There is an established code revision protocol with **at most five cycles**, compiler first, **Pyright only after passing compilation**. EvalPlus tests are used for final reference evaluation, not revealed to the model during the revision loop. Confirm whether intermediate states are stored, how a cycle is counted, the early-stop rules and what happens at the fifth cycle.
- **No new model inference, training, new model selection, new experimental treatments, external API calls, or new revision runs.** Read-only analyses, reproducing metrics from existing logs, and *safe isolated validation of existing evidence* are allowed. Never execute untrusted generated code outside the existing sandboxed harness or without equivalent security/resource constraints; do not alter an established oracle label without an explicit, audited reason.
- The earlier study contains separate *static-tool*, *feedback classifier* and *iterative revision* result tables. **Do not copy prior numerical findings or model lists**. Recompute from current raw records. No chronological narrative about earlier versions, corrected runs, old temperatures, or replaced model names in publication-oriented prose.
- Do not edit primary datasets, source scripts, tracked repository files, `.tex`, figures already used in the paper, or earlier RQ1/RQ2 dossiers. Write new artifacts **only** under `analysis/rq3_evidence_investigation/`.

## 1. Define the scientific questions before calculating

Your job is to discover what the data actually support, including negative and contradictory findings. These are investigative hypotheses, **not conclusions to be inserted without evidence**:

**Q1. Standalone accuracy:** When are Python compilation and Pyright right or wrong under the execution-based reference? What are the per-class TP/FP/TN/FN, precision, recall, FPR and support? Does compiler coverage of grammar differ from coverage of all `syntax` labels because of contract violations?

**Q2. Complementarity:** For matched candidate–detector pairs, does Pyright recognize any failures missed by SLMs? Do SLMs recognize confirmed failures missed by Pyright? What is the intersection, union and neither-detected set? Are results dominated by rare subtypes or a few tasks?

**Q3. Decision-level rules:** What happens with explicitly defined `OR` and `AND` alert combinations, compared against SLM-only and tool-only signals on the exact same candidates? Which new true positives and false alarms does each rule introduce? Are class-specific combinations more defensible than an unqualified binary union?

**Q4. Feedback transition:** What precisely changes when the **same model** receives static diagnostics for the **same code**? How many decisions improve, regress, add alerts, clear alerts, or only retype an already detected failure? Does any gain in Syntax occur alongside degraded Runtime, Functional, or Correct detection?

**Q5. Conditioning on tool evidence:** Are transitions different depending on whether the static warning itself agrees with the reference? When Pyright emits no relevant warning but the SLM previously correctly detects a Runtime failure, how often is that signal lost? Conversely, when the tool finds a defect ignored by the SLM, does the feedback-informed SLM adopt it correctly? These are **observed transition associations**, not internal 'trust' mechanisms.

**Q6. Diagnostic specificity:** Do name/binding, call/argument, type, attribute/index/operator and optional-value diagnostic groups differ in precision or added coverage? What constitutes a diagnostic *mapping* to Runtime, and how many warnings could be nonfatal or outside the provided tests?

**Q7. Iterative outcomes:** From initial to final solution, how many candidates are incorrect→correct, correct→incorrect, incorrect→incorrect, correct→correct? Which error sets appear/disappear? Do revisions help with one category while introducing another?

**Q8. Iterative process and overhead:** How often does a revision stop at each cycle? Do additional cycles correlate with improvement, regression or persistent failures? Are transitions tied to actual compiler/Pyright diagnostics? Are tokens/latency available, and if not, can we restrict 'efficiency' to the number of cycles/tool calls rather than invent cost?

**Q9. Qualitative mechanisms:** Which concrete programs demonstrate unique static-tool detection, unique SLM detection, useful feedback, harmful feedback, successful correction and introduced functional regressions? What exact line of code/input/output supports each? Are there counterexamples to the apparent dominant pattern?

**Q10. Robustness:** Do the candidate conclusions survive coherent denominators, missing-data checks, raw/normalized asymmetry, contract-mismatch and timeout stratification, generator/task concentration, task-clustered uncertainty, and independent arithmetic review?

## 2. Parallel execution architecture: 10 subagents, audit gates, and failure fallback

**Maximize concurrency without making subagents depend on invented or premature results.** Prefer two waves with a short lead inventory gate, and have every agent write its own deliverables rather than making the lead fabricate missing agent outputs.

### Lead gate G0: source inventory and experiment manifests

The lead immediately inventories existing data and establishes a minimal shared key contract. This is a fast prerequisite to prevent ten agents from computing incompatible populations. Provide (or point to) a read-only manifest with:

- physical paths, dataset fingerprints/checksums and run timestamps (when available), roles and source priority;
- candidate key `(task_id, generator_model_id, candidate_id)` or actual collision-free schema, including duplicate-key audit;
- detector key `(detector_model_id, condition, candidate_id, replicate_id)` where applicable;
- iterative key `(task_id, model_id, attempt_id, cycle_index)` plus source hash;
- benchmark/split field, oracle label set, raw/normalized text locations, tool status, compiler/Pyright diagnostic provenance;
- exact model roster for standalone, paired feedback and revision cohorts;
- an explicit `NOT_FOUND`/`UNVERIFIED` record for sources not available.

**Do not delay all subagents until every file is found.** Dispatch agents that can search their own evidence paths in parallel. Where a common key or denominator remains uncertain, they must label outputs PROVISIONAL and reconcile after G0.

### Launch plan (parallel first; dependencies only when real)

**Wave A, start as many as possible immediately:** E01, E02, E04, E07, E08 and E09 (data inventory, static analysis, feedback matching, iterative outcomes, cycle traces and qualitative candidate discovery). E10 begins building the independent validation plan in parallel.

**Wave B, after minimal manifest/joins exist:** E03, E05 and E06 compute matched complementarity, conditional feedback and per-class/subtype crosswalks. E10 performs independent verification as their outputs arrive. The lead then synthesizes audited claims.

If parallel subagent fan-out fails, **do not report fictitious parallel execution**. Record the attempt/error, run the workstreams sequentially with separate reproducible scripts, and retain an independent reimplementation of core metrics. An agent failure is not permission to skip a required audit. Do not endlessly retry orchestration infrastructure.

### E01 — Provenance, completeness, and pairing

**Mandate:** Search repository data, determine which experiment ran on which candidates/models, build canonical record keys, explain exclusions and missingness, establish validated denominators.

Required checks:

- Locate standalone tool records, tool-feedback/no-feedback requests, detector outputs, iterative trajectory/final-result files, prompts, code, metadata and the actual code that produced each.
- Reconcile exact IDs and variants. Report the counts for all cohorts *separately* and their intersections (general SLMs, fine-tunes, larger comparators).
- Verify test-vs-global scopes, task overlaps, duplicate candidates and repeated judgments. Track genuinely missing or incomplete requests separately from parse failures.
- Confirm matched-pair equivalence of code source, detector identity, prompt schema, normalization and decoding parameters; explicitly identify differences that undermine a paired comparison.
- Produce a machine-readable coverage table and immutable (copy-on-write) manifest for others.

**Deliver:** `provenance/RQ3-manifest.md`, `provenance/experiment-cohorts.csv`, `provenance/model-roster.csv`, `provenance/matching-audit.csv`, `provenance/file-fingerprints.csv`.

### E02 — Static-tool oracle alignment and standalone validity

**Mandate:** Inspect how Python compilation and Pyright were actually run and mapped; compute diagnostic quality **without** SLM assistance.

Required checks:

- Verify exact compiler invocation, Python version, parser wrapper (whole function vs body completion), Pyright version/config, exit codes, diagnostic severity and warning-code mapping. Do not assume the older PDF version is definitive.
- Trace tool execution failures, absent diagnostics, compile short-circuit and candidate normalization.
- Compare compiler judgments with genuine grammar errors versus the full `syntax` parent label (including non-code, contract mismatch, recovered fences). Do not claim 100% total Syntax detection based only on grammar checks.
- Compare Pyright mapped Runtime alerts with actual `runtime` references, distinguishing exception / timeout if available. List nonfatal static warnings in passing programs and genuine runtime exceptions without Pyright warnings.
- Calculate TP, FP, TN, FN, precision, recall, F1, FPR, NPV, support and abstention/availability where meaningful. Undefined metrics must remain undefined, not zero by default.
- Separate candidate-level error presence from count of individual warnings; multiple warnings on one candidate are not independent candidates.

**Deliver:** `static/RQ3-static-tool-audit.md`, `static/RQ3-tool-metrics.csv`, `static/RQ3-diagnostic-mapping.csv`, `static/RQ3-diagnostic-exceptions.csv`.

### E03 — Independent SLM–tool complementarity and rule combinations

**Mandate:** Quantify the incremental information in static tools versus unassisted SLMs using matched candidates. This is a **post hoc decision-combination analysis on preserved predictions**, not a new inference experiment.

Required checks:

- Define the set for each target class and binary 'any failure' task. Report precise TP/FP sets, not only recall percentages.
- For each eligible model/cohort and relevant class, compute **SLM-only TP, tool-only TP, both TP, neither TP** among reference positives, plus equivalent FP overlaps among reference negatives.
- Compute **OR** and **AND** alert combinations with named operands; for class-aware combination be explicit about what compilation/Pyright actually predicts. Neither may silently be treated as a predictor of Functional.
- Report delta precision, recall, false-alarm count and missed-failure count relative to SLM alone, with same denominators. No combination rule is allowed to use the reference label during prediction.
- Study marginal added coverage per tool diagnostic group and distinguish standalone-vs-assisted classification (feedback in prompt is NOT the same as OR of predictions).
- Investigate whether task concentration, subtype rarity or raw-versus-normalized contract mismatches drive union benefits.

**Deliver:** `complementarity/RQ3-coverage-intersections.csv`, `complementarity/RQ3-combinations.csv`, `complementarity/RQ3-incremental-value.md`, `complementarity/RQ3-uncovered-cases.csv`.

### E04 — Paired with/without-feedback prediction changes

**Mandate:** Analyze changes in the **same model's decisions on identical candidates** when compiler/Pyright results are added.

Required checks:

- Build the join from frozen manifest, confirm identical prompts except feedback and instructions about tool reliability. Do not assume pairing from task_id alone.
- Use a multilabel **exact-set** measure and a separate binary **any-failure alert**. Provide transitions as separate and reconciled matrices.
- Exact-set: wrong→right, right→wrong, both wrong with retyping, both right; by model, class and generator/task.
- Alert: newly flagged failing code, lost alerts on failing code, false alarms introduced on passing code, false alarms withdrawn on passing code. Do not confuse category retyping with new detection.
- Compute Accuracy, Macro-F1, per-class precision/recall/FPR, alert precision/recall and support for each condition. Capture invalid/missing output differences.
- Identify any systematic shifts in `functional`, `correct` and other classes **not directly checked by Pyright**.
- Preserve raw model answers and diagnostic text for selected transitions; do not infer a model's internal reasoning from output labels.

**Deliver:** `feedback/RQ3-paired-changes.md`, `feedback/RQ3-condition-metrics.csv`, `feedback/RQ3-exact-transitions.csv`, `feedback/RQ3-alert-transitions.csv`, `feedback/RQ3-per-class-deltas.csv`.

### E05 — Conditional analysis: usefulness and harm of feedback

**Mandate:** Explain under which **observable diagnostic conditions** feedback improves, degrades or leaves judgments unchanged.

Cross-tabulate the initial SLM correctness, static tool's diagnostic correctness for the target label, and feedback-informed SLM correctness. Avoid sample selection that uses *post-feedback outcomes* to construct misleading comparison groups.

Priority questions:

- Tool TP + initial SLM FN: how many become correct positive after feedback? How many still miss the failure?
- Tool FN + initial SLM TP: how many remain correct and how many lose detection?
- Tool FP + initially correct SLM: how many become false alarms? How many resist the erroneous static flag?
- Tool TN + initially wrong SLM: how many independently correct, if any?
- If a model's warning disappears after a 'clean Pyright' result, show the exact transcript and note that lack of warning is not an explicit correctness proof.
- Repeat separately for compiler diagnostics, Pyright Runtime groups, and **cases where compilation fails and Pyright is skipped**.
- Check class-specific sample sizes; report denominators in every cell and mark sparse cells unstable.

**Deliver:** `feedback/RQ3-conditional-reliability.csv`, `feedback/RQ3-positive-negative-tool-evidence.md`, `feedback/RQ3-adoption-counterexamples.csv`.

### E06 — Error-class and subtype sensitivities; taxonomy crosswalk

**Mandate:** Separate empirically distinguishable Syntax/Runtime subtypes and multilabel interactions. Avoid using subtype labels as if the detector predicted them.

- Syntax: genuine parser/compile grammar error; contract-only mismatch; missing/empty/non-code output; overlapping subtype when verified.
- Runtime: observed exception versus timeout; check how process boundaries, skipped tests and labels were recorded. Timeout is an observed execution outcome, not necessarily evidence of asymptotic inefficiency.
- Functional: passing tool checks but failing tests; Runtime+Functional overlap; changes where wrong predicted category is treated as 'any error detected' but not exact-set correct.
- For each stratum, compute tool diagnostic detection, SLM detection and with-feedback transitions where matched records exist. Refrain from strong conclusions for tiny supports.
- Identify artifact-driven contradictions: a valid normalized fragment may be labeled contract Syntax; the compiler may succeed even though the parent label is Syntax; a code path may fail a functional test and another may throw an exception.
- Produce at least one case that demonstrates a limitation of static analysis for functional behavior when supported by source and actual oracle output.

**Deliver:** `taxonomy/RQ3-subtype-analysis.md`, `taxonomy/RQ3-subtype-metrics.csv`, `taxonomy/RQ3-multilabel-crosswalk.csv`.

### E07 — Iterative code revision: final outcomes, corrections and regressions

**Mandate:** Reconstruct what was actually measured in the tool-assisted revision protocol, emphasizing **paired initial-versus-final program outcomes**, not average accuracy alone.

- Determine the initial candidate source and whether it is the same run/model/task as any independent code-generation baseline. If not matched, do not calculate 'paired improvement' by joining on task alone.
- For each valid matched initial/final pair calculate correct→correct, correct→incorrect, incorrect→correct, incorrect→incorrect, plus Syntax/Runtime/Functional transitions (preserve multilabel sets).
- Record absolute counts, strata, rates and denominators per model. Show at least one example of regression even if overall correctness rises, when available.
- Check whether a revised program newly introduces Functional errors, removes Syntax but remains Runtime, or passes static checks yet fails EvalPlus.
- Determine the final-state rule after five cycles and measure cases that hit the cap. No arbitrary assumptions about early-stop or failed generation.
- If intermediate outputs were **not** oracularly tested, do not report intermediate pass/fail rates as if measured; static diagnostic states can be analyzed as such, not as EvalPlus outcomes.
- Test against the actual approved class definitions, including raw output contract and test-suite pass criterion.

**Deliver:** `revision/RQ3-initial-final-transitions.csv`, `revision/RQ3-per-model-outcomes.csv`, `revision/RQ3-revision-effects.md`, `revision/RQ3-regressions.csv`.

### E08 — Revision trajectories, stopping decisions, tool-call overhead

**Mandate:** Audit the *process* of iterative revision without inventing timing/cost information.

- Reconstruct cycle count (and its exact definition) by model/task; report histogram 1–5, early stops, max-cap, tool failures, compile-only cycles, Pyright-run cycles, edits and unmodified submissions.
- If code snapshots are stored, compare their hashes/diffs; assess whether the model revised despite no warnings or submitted despite warnings, **without making internal-cognition claims**.
- Track diagnostic counts/groups over cycles, including cases where a warning disappears but final program remains functionally wrong.
- Associate cycle usage with initial-final outcome groups descriptively; beware confounding by initial difficulty and selection bias.
- If token counts, latency, prices or hardware timing exist, inspect them but do not turn proxy numbers into cost claims. Otherwise report cycle/tool-call proxies only.
- Illustrate representative trajectories with source excerpts and exact diagnostic text. Do not invent missing intermediate execution results.

**Deliver:** `revision/RQ3-cycle-histogram.csv`, `revision/RQ3-stop-decisions.csv`, `revision/RQ3-tool-call-counts.csv`, `revision/RQ3-trajectory-analysis.md`.

### E09 — Qualitative code and diagnostic investigation

**Mandate:** Investigate programs and tool/model outputs, not merely select memorable anecdotes. Produce **10–15 audited candidates** across the three experimental settings and recommend **four to six** for the paper.

Selection targets (subject to actual availability):

1. A Python-grammar failure correctly caught by compilation but missed by an SLM.
2. A runtime exception caught by the SLM but missed by Pyright.
3. A runtime defect uniquely flagged by Pyright, if any; otherwise explicitly report none.
4. An incorrect static diagnostic accompanying a previously correct SLM decision, followed by an incorrect feedback-informed response.
5. A correct static diagnostic accompanying an initially missed failure, followed by a corrected feedback-informed response.
6. A regression from correct SLM prediction to incorrect after tool feedback; include a matching improvement case.
7. Successful iterative correction, with initial/final code and observed test results.
8. Iterative revision that fixes a static diagnostic but introduces or preserves a functional defect.
9. A program that appears 'clean' to both compiler and Pyright while failing available functional tests.
10. A counterexample to a dominant tendency (e.g. feedback preserves a correct independent runtime diagnosis despite no Pyright warning).

For each candidate retain: stable candidate ID, task, generator and detector IDs, experiment/condition, raw response, normalized candidate, specification, oracle reference set, actual failing test input/expected/observed/exception where logged, exact static diagnostics with code/line/severity, before/after classifier answers, and/or revision trajectory. Cite relative file path and line offset, or export a verified evidence excerpt. Clearly label a hypothesized *mechanism* as a hypothesis unless verified by source and runtime evidence. Check whether code passes only the provided tests, not unseen specifications. Use counterexamples. Do not conflate one program with frequency across the corpus.

**Deliver:** `cases/RQ3-case-registry.csv`, `cases/RQ3-case-analysis.md`, `cases/RQ3-qualitative-codebook.md`, `cases/evidence/*`.

### E10 — Independent statistical and adversarial validation

**Mandate:** Independently reproduce the most important computations using different code from E02/E03/E04/E07, audit design validity, and challenge attractive conclusions.

- Recompute unique IDs, cohort sizes, base rates and matched totals; exact-set and binary-alert metrics; TP/FP/FN/TN; union/intersection gains; tool conditional tables; initial-final revision transitions.
- Use **paired, task-clustered bootstrap** where the same task contributes multiple candidates (113 clusters for the held-out detection split, if verified; choose actual task clusters for each experiment). Record seed, number of draws (recommend ≥10,000 where feasible), CI type and sensitivity to a few influential tasks.
- For model-specific iterative code-generation comparisons where exactly one task per model is sampled, evaluate the actual pairing structure and choose suitable uncertainty/test procedures. Multiple models tested on the same tasks are correlated; models are not statistically independent replications of a treatment.
- If using McNemar for binary pairs, check independence assumptions. Candidate-level McNemar is not cluster-valid when many candidate programs share a task; use as descriptive only unless a defensible clustered method is used.
- If evaluating many models/classes, mark exploratory contrasts and potential multiplicity; do not treat unadjusted small p-values as proof of a mechanism.
- Stress test sensitivity to contract mismatch, timeouts, partial/fenced responses, missing model outputs, Pyright execution failures and response parsing.
- Verify every example's source and absence of test-answer leakage, including the revision loop.
- Produce a discrepancy register and request correction from the owning subagent when their figures do not reconcile.

**Deliver:** `validation/RQ3-independent-audit.md`, `validation/RQ3-metric-crosschecks.csv`, `validation/RQ3-statistical-results.csv`, `validation/RQ3-discrepancies.md`, independent scripts.

## 3. Required shared measurement rules

### 3.1 Exact observation/denominator discipline

Create a small `DATA_DICTIONARY.md` early. For each number, name the *unit*: task, generated candidate, detector–candidate judgment, replicate request, static diagnostic message, iterative model–task run, or tool call. Do **not** treat these as interchangeable.

Replicate responses on the same candidate are repeated model judgments, not independent programs. Preserve per-replicate disagreement information and use a documented aggregation rule consistent with the existing protocol. For a paired comparison, aggregate both arms the same way **after matching the same candidate**, and report the rate of invalid/missing outcomes separately.

Define reference positives per error label, reference negatives, and the binary failure flag (`any {syntax, runtime, functional}`). For `correct`, verify whether it is mutually exclusive with failure labels under the oracle. Compute:

- exact-set agreement and macro-F1 under the established multilabel semantics;
- per-label TP, FP, TN, FN, precision, recall, F1 and FPR;
- binary alert precision/recall/FPR, false alarms `FP / reference-correct N` and missed failures `FN / reference-failing N`;
- paired corrected/regressed exact-set decisions; separate newly signalled/cleared alerts; error retyping among already flagged candidates;
- joint coverage among reference positives and joint false alarms among reference negatives;
- revision initial/final correctness and category transitions, with denominator per model/condition.

**Never compare percentages whose denominators or populations differ without stating the difference.** For overlap cases, avoid adding non-mutually-exclusive class counts to a 'total'. For empty predictions, invalid JSON, failed tool calls and missing rows, state the exact evaluation convention and quantify separately. If any ratio has zero denominator, report `undefined`.

### 3.2 Diagnostic-status semantics

Document tool result categories explicitly: `compilation_failed`, `compilation_passed`, `Pyright_diagnostics_present`, `Pyright_no_mapped_diagnostics`, `Pyright_not_run_due_to_compile`, `tool_error`, `missing_tool_output`. **No mapped Pyright diagnostic** is not the same as **'Pyright proves runtime-safe'**. Map warnings only using the study's recorded codes/severity rules.

Preserve the distinction between a static warning that indicates *potential* failure and an execution-based observed exception. Some legitimate dynamic Python programs may trigger static warnings and still pass available tests. This supports a false-positive analysis, not blanket dismissal of all warnings as tool mistakes.

### 3.3 Separate THREE notions of complementarity

1. **Independent evidence complementarity:** tool-only vs model-only TP/FP overlap and binary/class-specific OR/AND combinations on fixed predictions.
2. **Feedback integration:** the actual SLM output *after receiving tool text* versus its paired unassisted output. This cannot be replaced with a mathematical union.
3. **Tool-assisted revision:** changed generated code after one or more tool-feedback cycles. This is an adaptive generation workflow, not a pure detection trial.

Any table or figure must say which notion it measures. Do not add numerical effects across the three settings.

### 3.4 No unsupported causal or operational conclusions

- The paired feedback-detection condition may support an **observed effect of adding the specified feedback to that prompt under controlled conditions** if the implementation truly holds other aspects constant. It does **not** reveal why the model internally changed its answer or demonstrate generalized trust/overtrust.
- The revision experiment lacks an equivalent iteration-only/no-tool control. It supports **before/after outcomes under the combined protocol**, not causal attribution to Pyright or compilation alone.
- An `OR` or `AND` rule is an **offline hypothetical combination** of preserved signals; do not call it a deployed agent, trained ensemble, or executed policy.
- Static analysis is neither a general Runtime oracle nor a Functional oracle. Compiler is a grammar checker, not a Contract Mismatch detector.
- No evidence of performance in unseen repositories, full software systems, real-world CI/CD or practical utility costs unless those settings were actually evaluated.

## 4. Evidence-first figures and tables to investigate (not predetermined quotas)

Every proposed visual must establish a scientific contrast, have a source script and state its population/units. The exploratory team should generate reproducible **data tables and optional preview figures** for author review, not insert figures into LaTeX.

**High-priority candidates:**

| Candidate | Core assertion it could support | Required source data |
|---|---|---|
| **Table A: Static diagnostics** | Compilation and Pyright have distinct coverage/false-alarm profiles | Tool TP/FP/TN/FN, subtype supports, actual mappings |
| **Table B: Complementarity** | Tool/model diagnoses overlap or cover unique programs | Model-only/tool-only/both/neither, FP overlap, same cohort |
| **Table C: Feedback conditions** | Adding tool text improves some decisions and worsens others | Paired class and alert metrics, exact-set transitions |
| **Figure A: Feedback transition balance** | Corrected vs regressed judgments, new vs lost failure alerts | Matched candidate transitions, both outcomes kept separate |
| **Figure B: Complementarity / incremental coverage** | OR/AND may increase recall at an alert-cost, or fail to add signal | Same-cohort overlap and combination measures |
| **Figure C: Revision outcomes and cycles** | Code revisions fix some defects, introduce others and consume cycles | Initial/final paired outcomes, 1–5 cycle distribution |
| **Table D: Case studies** | Code-level examples explain contrasting patterns and limits | Verified code, exact diagnostics, oracle/test evidence, before/after predictions |

Potential optional views if data warrant: stratified Runtime exceptions vs timeouts, Syntax grammar vs contract mismatch; diagnostic families; cross-task influential clusters; Sankey-style initial→final failure state transitions; cycle count by outcome; feedback false alarms on reference-correct candidates.

**Avoid** enormous unreadable Venn diagrams, seventeen model mini-charts, duplicate leaderboard plots, tables without support counts, and figures that show statistical data that do not actually exist. Prefer compact, legible, color-accessible, vector-ready figure designs. The argument should determine what is included; do not force an arbitrary number of visuals.

## 5. Evidence files, report structure, and output contract

Create exactly one new top-level research folder:

```text
analysis/rq3_evidence_investigation/
    README.md
    DATA_DICTIONARY.md
    provenance/
    static/
    complementarity/
    feedback/
    taxonomy/
    revision/
    cases/
        evidence/
    validation/
    scripts/
    tables/
    synthesis/
    rq3-final-investigation-report.md
    rq3-unresolved-questions.md
    rq3-writing-handoff.md
```

Each subagent owns its directory. Any intermediate outputs must be written there. Do not edit the actual project source, scripts or manuscript. Keep code in `scripts/`, never patch evaluated scripts in place. Include enough execution metadata for another person to regenerate calculations from unchanged source records.

### Mandatory final report contents

`rq3-final-investigation-report.md` must be a **research evidence dossier**, with the following structure:

1. **Executive evidence statement:** three to six strongest validated findings, each with a numeric numerator/denominator, a file pointer and an explicit qualification. If data do not support a positive finding, say so.
2. **Provenance and scope:** exact files/models/splits/pairing, missing coverage and original vs normalized code, with hashes/paths. Distinct counts for static standalone, paired feedback and iterative revision.
3. **Standalone tool validity:** compiler grammar coverage, whole-Syntax caveat, Pyright mapped Runtime coverage and false alarms; per-group metrics.
4. **SLM–tool complementarity:** unique/shared correct detections and false positives; OR/AND analysis with precisely defined operands, and conditions under which the analysis is or is not meaningful.
5. **Paired detection with/without feedback:** full transition accounting, per-class changes, and correct/incorrect tool-evidence strata; include the unexpected or negative results.
6. **Iterative revision outcomes:** correct/incorrect initial→final matrices, error transitions, cycle/stopping evidence, qualified before/after comparisons.
7. **Qualitative program analysis:** ten to fifteen audited cases, a recommended four to six, with raw/normalized source, actual tool text, oracle evidence, transitions and counterexamples.
8. **Statistical and robustness assessment:** task-clustered effect estimates and CIs, audit exceptions, small supports, multiplicity caveats and what cannot be inferred causally.
9. **Scientific candidate arguments:** no fewer than five evidence-backed possible claims, each with supporting and contradicting evidence, practical significance, limitations and where it belongs in a future RQ3 narrative.
10. **Visual proposal:** rank necessary tables/figures by distinct scientific function and source table/script; flag redundant ones.
11. **Unresolved/blocked:** missing records, comparisons not computable, unverifiable tool versions, mismatched samples and owner questions. Separate blocking from non-blocking issues.
12. **Independent audit verdict:** E10's reconciliation, discrepancy status, reproducibility commands and the precise extent to which findings are ready for writing.

### Writing handoff is NOT manuscript prose

Only **after** E10 has signed off, prepare `rq3-writing-handoff.md` with:

- fixed definitions of the three experiment populations;
- verified findings prioritized by relevance to the RQ;
- source-of-truth CSV paths, denominators, confidence intervals and absolute counts;
- case IDs approved for potential narrative use, with warnings about ambiguous ones;
- recommended argument order (**independent evidence → feedback-informed judgment → iterative revision**), subject to actual data;
- suggested tables/figures and their audited source data;
- prohibited/unsupported interpretations;
- unresolved items requiring researcher approval.

**Do not write paragraphs of the Results section in the handoff, and do not touch `.tex`.**

### Standard evidence ledger

Create `synthesis/RQ3-claim-ledger.csv`, one row per material candidate claim, with columns:

```text
claim_id,experimental_setting,claim_text,claim_status,
measurement_unit,cohort,numerator,denominator,metric,
comparison,point_estimate,uncertainty_method,ci_low,ci_high,
source_paths,script_path,case_ids,counterevidence,
limitations,independent_audit_status,publication_eligible
```

Use `OBSERVED`, `DERIVED`, `INFERENTIAL`, `EXPLORATORY`, `REFUTED`, `UNVERIFIED` or `BLOCKED` as claim statuses and define them in the dictionary. **A highly plausible scientific story is not enough to mark it publication eligible.**

### Independent scripts and reproducibility

For each derived metric report: command line, input relative paths, dataset fingerprint, grouping rule, filters, seed, version of analytical environment, expected output checksums and how missing/incomplete records were handled. Results should regenerate without rewriting data. Validate accounting identities, e.g. `TP+FN=support`, `FP+TN=reference negatives`, `corrected+regressed+unchanged=n matched`, and the appropriate transition crosswalk in every cohort.

## 6. Required quality gates and stopping rules

**Gate G1 — Provenance:** all major numbers trace to existing raw rows or verified derived artifacts; model variants and cohorts are unambiguous. No stale paper numbers substituted.

**Gate G2 — Semantics:** Syntax grammar vs contract, Runtime exception vs timeout, tool warning vs observed failure, and `Correct` under the suite are distinguished. Short-circuited Pyright is not treated as a negative diagnosis.

**Gate G3 — Arithmetic:** every confusion-table row reconciles; replicate handling and reference denominators are explicit; matched comparisons actually match.

**Gate G4 — Scientific inference:** paired and clustered uncertainty where appropriate; multiple model comparisons clearly exploratory; revision results not attributed solely to tools without controls.

**Gate G5 — Qualitative verification:** no code example without original code, exact tool/model outputs and a test/oracle trace or explicit evidence limitation; counterexamples present.

**Gate G6 — Independence:** E10 independently recomputes key results and records discrepancies; a repeat of the same helper function is not independent verification.

**Gate G7 — Writing boundary:** no new results or figures inserted into the paper; no manuscript editing and no writing subagent invoked. The lead waits for author review after the dossier.

If a gate fails, report the exact missing evidence and **why it prevents a claim**. Finish all other valid lines of investigation instead of blocking the whole project unnecessarily. A report that says "cannot be evaluated from available logs" is a valid scientific result.

## 7. Final response to the researcher

When finished, give a concise status report in the researcher's language and include:

- whether ten subagent workstreams completed, and any orchestration fallback;
- count and identity of inspected source experiments, matched candidates, model rosters and missing records;
- the strongest findings **with audited numbers and denominators**, including negative findings;
- the most valuable **verified code examples** and their evidence-file locations;
- the outstanding scientific decisions, divided into blocking/non-blocking;
- paths to `rq3-final-investigation-report.md`, `rq3-writing-handoff.md`, case registry, canonical tables and independent audit;
- explicit confirmation that the manuscript and `.tex` were untouched, and that **no new model inference or training** was executed.

**STOP HERE. Wait for the author to inspect the evidence. The writing agent will be invoked separately and only after approval.**
