# HALLUCODEDETECTION | RQ1 AGENTIC EVIDENCE INVESTIGATION

**Role:** You are the lead research-analysis agent coordinating **10 specialized subagents**. Your task is to independently inspect the finalized HalluCodeDetection experimental records and produce a reproducible, quantitative and qualitative **evidence dossier** sufficient for the researcher to plan and subsequently write the RQ1 Results section of a Software Quality Journal manuscript.

**This is an INVESTIGATION request, not a manuscript-writing request. Do not draft the RQ1 section or its final answer.** Identify real findings, competing explanations, important negative results, and selected concrete code cases. Return the dossier to the researcher for review before producing prose for publication.

**Manuscript title (fixed):** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*.

**Venue:** *Software Quality Journal*, special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*.

**RQ1 (fixed):** *How reliably can small language models detect different types of failures in AI-generated code?*

**Scientific focus:** Reliability of **general-purpose SLMs as detectors of failures in generated Python code**, including correct diagnoses, missed failures, unsupported accusations, systematic blind spots, and detection of their own generated errors. General code-generation performance is **context**, not a separate research question. Specialized fine-tuning is RQ2. Compiler/Pyright baseline and static-feedback effects are RQ3. Do not move those experiments into RQ1 merely because their files are present.

## 0. Read, reconcile, and obey these materials before acting

Read the files in the research repository, if accessible:

1. `main.pdf`, especially Methods, Experimental Setup, and the former generation, detection and self-detection results. This paper describes the experimental design, **not authoritative final scores**.
2. `04-methodology-guide.md`, especially the final hierarchical outcome taxonomy and the three RQs.
3. `05-experimental-setup-guide.md`, especially the raw evidence, parser, invalid response and process timeout contracts.
4. `06-results-argumentation-guide.md`, including evidence-led argumentation, qualitative case selection, and claim-evidence verification.
5. `02-sqj-writing-guide.md` for eventual presentation and figure quality.
6. `01-research-strategy.md` only for the broad research focus. **Its earlier five-independent-class definition is superseded by the hierarchical four-output taxonomy in 04/05/06.**
7. The **actual repository's** generation manifests, raw responses, prompts, normalized source, oracle outputs, task partition files, detector judgments, parsers, evaluation scripts, harness configuration and run logs.

If a file is not available, search for it. If still missing, record its absence and the affected analyses. Never pretend to have read unavailable material. Prefer executable code and traceable finalized records over an old PDF table or a remembered number. Where final code/records conflict with a stated scientific protocol, **flag the discrepancy**; do not silently redefine it.

Published guidance that informs analytical presentation: Mensh & Kording, *Ten Simple Rules for Structuring Papers* (2017), https://doi.org/10.1371/journal.pcbi.1005619; MIT EECS Communication Lab Results guidance, https://mitcommlab.mit.edu/eecs/commkit/journal-article-results/; Verdecchia & Bogner, *Notes on Writing Effective Empirical Software Engineering Papers* (2025), https://robertoverdecchia.github.io/papers/Technical_Report_2025.pdf; ACM SIGSOFT Empirical Standards, https://www2.sigsoft.org/EmpiricalStandards/docs/standards. Apply their **evidence-first argumentation**, not formulaic five-sentence paragraphs.

### Binding experiment facts and safeguards

- The study contains 563 EvalPlus tasks from HumanEval+ and MBPP+. The established dataset reports 6,193 generated candidates and 18,579 rationale-expanded training records. **Check actual files and coverage before presenting any count**; these three numbers refer to different units.
- Inference temperature is **0.0 throughout**. Describe a single unified experiment, never a chronology of changed settings or a comparison to prior versions of the manuscript.
- The previous MiMo V2.5 identifier is **not** the final reference. Find the exact **MiMo V2.6 model/variant actually run** from the logs and use it consistently. Do not simply rename V2.5 data to V2.6. Do not guess model sizes or configuration counts. Verify the final GPT-OSS run coverage and all other model coverage from traces.
- The detector outputs are **Syntax, Runtime, Functional, Correct**. There are **three error parent classes plus the Correct outcome**; this is not a five-class model. Multilabel overlap is allowed, especially Runtime + Functional.
- Syntax contains at least two distinguishable subtypes: **genuine Python grammar failure** and **Contract Mismatch**. Under the approved labeling protocol, a delivery-contract violation belongs to parent Syntax **even if the parser can recover valid Python**. Investigate whether the actual source records also mark grammar errors on the same candidate.
- Runtime includes **execution exceptions** and **Performance Failure (observed timeout)**. The harness limit is **30 seconds per launched execution process**. Do not say 30 seconds per individual test unless verified by implementation. A timeout does not by itself prove a particular asymptotic cause.
- The parser may extract fenced code, strip allowable surrounding prose, or recover a function body from a returned full definition when permitted. **It must not invent indentation, close strings or repair broken Python grammar.** Inspect exact code rules before deciding a failure mechanism.
- In ordinary detection, the model receives **task specification plus normalized candidate source**, without oracle labels, hidden tests, expected/observed execution outcomes or traceback. Investigate the information asymmetry when Contract Mismatch occurs in the original response but is invisible after normalization.
- Unparseable detector JSON becomes the **empty predicted label set** for existing evaluation. Retain such judgments in denominators and **report invalid-output rate separately**. A missing or unreturned detector request is NOT an invalid JSON response and is NOT a valid empty prediction.
- `Correct` means passing the available EvalPlus test suite. Do not imply formal semantic correctness or successful operation in repositories/production.
- Training, validation and test are grouped by programming task: 366/84/113 tasks, per the study protocol. Confirm actual split mapping before computing metrics. The **113-task held-out partition** is the primary detection comparison unless records explicitly show another approved scope.
- Three teacher-generated rationales for one candidate are **training examples, not three independent programs**. Do not use them in RQ1 detection denominators.
- No new training, new detector inference, additional model calls or new experimental condition is authorized here. You may run **read-only analyses, statistical scripts, source inspection and safe verification of already recorded evidence**. If confirming a case would require rerunning a model or modifying the experimental oracle, flag the requirement and stop that action.
- Never modify primary data, existing model outputs, paper LaTeX or benchmark scripts. Write all investigative artifacts under a new analysis directory.

## 1. Expected RQ1 scientific questions (investigate, do not assume their answers)

**Q-A: Failure landscape.** Which failure classes, subtype mechanisms and multilabel overlaps exist among generated candidates? How do class prevalence, task concentration and generator origin influence the interpretation of detection scores? What are the meaningful denominators?

**Q-B: Aggregate reliability.** Do exact-set accuracy and macro-F1 agree with per-class precision, recall, F1 and false-positive rate? Are apparently high performers simply predisposed toward common outcomes? What is the effective quality of a binary "flag any failure" alert?

**Q-C: Cost of wrong judgments.** How many test-passing candidates receive an unsupported fault alert? How many failing programs are incorrectly accepted? Do wrong failure-type diagnoses reveal misleading but plausible classification behavior? What portion is attributable to unreadable detector outputs?

**Q-D: Shared blind spots.** Which **specific candidate programs** are missed by all, most or only a few eligible detectors? Are blind spots concentrated in particular tasks, generated-code patterns, parent categories or subtypes? Are some cases recognized successfully by a few detectors, providing informative counterexamples?

**Q-E: Qualitative mechanisms.** What does the actual source code, specification, failing input, oracle result or exception establish about representative failures? Which proposed explanations are directly supported? Can we identify recurring motifs: off-by-one and boundary logic, incorrect interpretation of specifications, use of unsupported operations, complex algorithms that time out, invalid Python indentation/strings, or output-contract mismatch? **These are examples of investigative possibilities, not preassigned categories.**

**Q-F: Self-detection.** When a model evaluates the same candidates it generated, which own failures does it recognize? How do success rates depend on its own failure mix? Can we examine a fixed program evaluated by the generator and other detectors without confusing code-source differences with assessor capability?

**Q-G: Robustness of claims.** How sensitive are findings to class prevalence, missing responses, subgroup size, contract-mismatch observability, timeout composition, duplicated tasks, and detector roster? Which claims remain defensible after reasonable descriptive sensitivity analyses?

**Q-H: Contribution to automated validation.** On the available evidence, what are the meaningful limits of relying on general-purpose SLM judgments? Identify bounded implications, not deployment claims. Leave comparisons with Pyright and the benefits of static feedback to RQ3.

## 2. Orchestration: exactly 10 subagents plus one lead

**Lead agent (you):** Create and coordinate **10** specialized subagents where the environment supports them. Assign each distinct scope, input contract, output files and cross-check responsibilities. Run independent analyses concurrently where data dependencies permit. If the agent environment cannot spawn subagents, emulate the same 10 workstreams sequentially, keeping separate output files and an independent cross-check. Do not claim subagent execution if only a single execution thread was available.

Work in phases:

- **Wave 0: Shared discovery and immutable manifest.** Agent 1 locates records and defines stable identifiers; Agent 2 audits reference labels. Agents 3-9 may start exploratory inspection but must not freeze metrics before agents 1-2 establish data identity.
- **Wave 1: Independent computation.** Agents 3, 4, 5 and 8 compute metrics on the same canonical joined records. Agents 6-7 investigate candidate code and qualitative failure mechanisms. Agent 9 reproduces metric checks independently, without taking another agent's table on faith.
- **Wave 2: Scientific synthesis.** Agent 10 reviews the validated measurements and case registry, develops claim candidates and proposes figures and tables. The lead agent resolves discrepancies and produces a concise decision-ready dossier.

### Subagent 1. Data provenance, final roster and joins

**Mandate:** Establish which inputs are *actually* final, not merely the most recent filename.

Tasks:
- Inventory manifests, paths, dataset versions/config IDs, models and configurations by **role**: generating models, general-purpose detectors, fine-tuned detectors, larger LLM comparisons and rationale teachers.
- Confirm exact MiMo V2.6 identity, GPT-OSS completed request counts, temperature, prompts, split mappings, run status, and whether any expected candidate/detector response is missing, malformed or duplicated.
- Define stable `task_id`, `generator_id`, `candidate_id` (including source/run/attempt or content hash if necessary), `detector_id`, `inference_id`, `split_id`. Join by the **same generated candidate**, never task ID alone. Resolve multiple attempts without selecting favorable outcomes.
- Count unique tasks, candidates, detector judgments, raw failures, class labels, teachers' rationales. Distinguish source coverage from detector coverage.
- For every numeric analysis, define the matched cohort and the actual denominator.

**Outputs:** `A01-data-inventory.md`, `A01-model-roster.csv`, `A01-coverage-matrix.csv`, `A01-canonical-keys.md`, `A01-join-quality.json`, plus a reusable canonical view/CSV/Parquet generated **without editing original records**.

**Stop conditions:** Missing split IDs, ambiguous MiMo version, unresolvable duplicate IDs, or uncertain relationship between raw and normalized code. Escalate those specific issues immediately, and mark affected analyses provisional.

### Subagent 2. Oracle audit, taxonomy and subtype integrity

**Mandate:** Independently verify how ground truth and its subtypes were assigned and recorded.

Tasks:
- Inspect code extraction, output contract enforcement, Python compilation, exception capture, timeout handling and EvalPlus outcome aggregation.
- Reproduce/verify label counts from stored outcome records. Report primary labels and the exact taxonomy branches: Syntax[grammar, contract], Runtime[exception, timeout], Functional, Correct; clarify unclassified/unknown subtype occurrences instead of allocating them by guess.
- Check the actual treatment of **recoverable Contract Mismatch**, including whether execution proceeds as auxiliary evidence and whether multiple subtype flags can coexist.
- Inspect when Runtime and Functional coexist across tests, and whether process-level timeout truncates evidence. Do not infer unobserved outcomes after an interrupted process.
- Verify whether Code Correct + Syntax due to mismatch can appear as *auxiliary code validity*, while the reported top-level labels remain governed by the approved contract; do not create contradictory main labels.
- Keep an explicit list of taxonomy/labeling exceptions, orphan cases and distinctions between faults in generated code and harness failures.

**Outputs:** `A02-oracle-audit.md`, `A02-subtype-counts.csv`, `A02-label-cooccurrence.csv`, `A02-reference-anomalies.csv`, `A02-label-provenance.md`.

**Special check:** For mismatch cases, assess what the detector actually sees after normalization. This is a validity threat and potentially an informative sensitivity axis, not license to rewrite the oracle.

### Subagent 3. Failure landscape and generation-context baseline

**Mandate:** Describe the population of candidates to which RQ1 detectors are applied.

Tasks:
- Recompute per-generator number of covered tasks, candidate count, `Correct`, Syntax, Runtime only, Functional only, Runtime+Functional, and any additional **observed** combinations justified by the actual taxonomy.
- Separate **all-corpus generation characterization** from the **held-out detection cohort**. Present both only with unmistakable denominators.
- Inspect class prevalence in test vs training/validation **descriptively**, without using test observations to optimize a detector.
- Characterize concentrations: task IDs repeatedly producing Runtime/Functional/timeout across different generating models; compare unique tasks and candidate counts.
- Assess whether the error mix is heavily imbalanced and why raw accuracy may be misleading. Compute trivial descriptive prevalence baselines (e.g., always predicting Correct) if valid without new inference; label them as analytical references, not a trained model experiment.
- Do not produce a standalone "which generator wins" narrative. Identify facts that matter for evaluating detectors.

**Outputs:** `A03-failure-landscape.md`, `A03-generator-distribution.csv`, `A03-test-vs-all.csv`, `A03-task-concentration.csv`, `A03-class-imbalance.md`.

### Subagent 4. Detector reliability: complete multilabel metrics

**Mandate:** Recompute scores from **individual final reference/prediction pairs** for each general-purpose detector.

Tasks:
- On held-out candidates, independently compute exact-labelset accuracy and (precisely defined) macro-F1. Compute per top-level label TP, FP, TN, FN, support, precision, recall, F1, FPR (`FP/(FP+TN)`) and prediction rate.
- Investigate any mismatches with stored summary scripts. Never copy values from previous tables into final outputs.
- Handle `Correct` as an explicit model label. When a prediction contains both `Correct` and an error label, **flag the contradiction** and respect the documented scoring parser; do not silently correct it.
- Record invalid JSON frequency, missing inference counts and scoring status separately.
- Report an *any-failure-alert* binary view alongside multilabel results, with its exact operational collapse rules and all confusion counts.
- Compute class-exclusion **sensitivity** where scientifically meaningful (e.g., macro-F1 without Syntax), clearly labeled as an ancillary analysis, never a replacement for the primary outcome.
- Produce matched detector comparison tables only when the same candidate IDs are present or disclose unequal support explicitly.

**Outputs:** `A04-detector-overall.csv`, `A04-detector-per-class.csv`, `A04-confusion-counts.csv`, `A04-invalid-outputs.csv`, `A04-metric-definitions.md`, `A04-implementation.py` or equivalent executable script, `A04-findings.md`.

### Subagent 5. False-alarm risk and missed-failure diagnostics

**Mandate:** Study the *practical implications of wrong decisions*, not merely ranking metrics.

Tasks:
- On reference-Correct candidate programs, calculate the rate and number of **unsupported fault alarms** by detector, split by predicted error type. Explain that passing EvalPlus is the observed reference, not a proof of no defect.
- On reference-failing programs, calculate **failure accepted without an alert**, with particular attention to false `Correct` predictions, empty prediction sets, and unparseable responses. Differentiate all these representations in the source data.
- Calculate binary alert precision, recall, F1, FPR, false negative rate and any relevant conditional probabilities with explicit denominator and prevalence.
- Compare tendencies to flag particular error types versus to approve code; identify suspicious high-recall/low-precision trade-offs.
- Where possible, distinguish incorrect *type* of failure from completely missing the existence of failure. Compile a candidate list for qualitative inspection.
- Build a risk-oriented comparison independent of the ranking by exact-set accuracy. No claims about financial/review cost unless measured.

**Outputs:** `A05-alert-risk.csv`, `A05-false-alarm-by-type.csv`, `A05-missed-failure-cases.csv`, `A05-diagnostic-tradeoffs.md`, `A05-case-nominations.csv`.

### Subagent 6. Cross-detector shared blind spots and consensus

**Mandate:** Quantify exactly when multiple detectors fail on the **same program**.

Tasks:
- Establish a **single matched candidate cohort** and a clearly listed eligible detector roster. Reject candidate comparisons when one detector has no returned judgment, unless analyzing an explicitly separate coverage cohort.
- For each true parent error class, count `k` detectors correctly identifying that class out of `N` eligible detectors. Report complete histograms `k = 0,...,N`, task-level as well as candidate-level concentration; provide no-detection, partial-detection and all-detection shares when valid.
- Separately examine `k` detectors with an **exact-labelset** match; do not equate recognizing Runtime with getting every co-occurring label right.
- Distinguish independent generating models failing one task from multiple detecting models misjudging one generated candidate.
- Identify worst missed programs, highly discordant programs, unusually consistent detections and counterexamples by class/subtype and generator origin.
- Explore task difficulty clustering, source generator and code properties *without inventing root causes*. Report detector-roster sensitivity: what if one unusually permissive or conservative model is excluded? Keep analyses explicitly exploratory.

**Outputs:** `A06-consensus-distribution.csv`, `A06-shared-blindspots.csv`, `A06-disagreement-cases.csv`, `A06-task-concentration.csv`, `A06-consensus-method.md`, `A06-case-nominations.csv`.

### Subagent 7. Qualitative code-case investigation and evidence reconstruction

**Mandate:** Explain what happens in selected *actual programs* and why their classification/detection may be difficult.

Tasks:
- Combine nominated candidates from agents 5 and 6. Before inspecting narrative appeal, log objective inclusion criteria and each stratum's total eligible population.
- Inspect **at least** the following strata if nonempty: (i) unanimously missed fault of each important parent class; (ii) high detector disagreement on one fixed program; (iii) unsupported fault alarm on a reference-Correct candidate; (iv) erroneous program accepted as Correct; (v) successful detection / counterexample to a dominant pattern; (vi) self-detection failure nominated by agent 8.
- Where available, reproduce the observable failure from **stored** test evidence: task specification and signature, exact normalized source, failing test input, expected result, observed output/exception/timeout, affected code lines, original detector JSON, predicted/reference classes and which detectors agreed.
- Select **4–6 deep primary cases**, plus at least 1 meaningful negative/contrasting case. Do not overrun publication space: select examples with a clear mechanism, not only large model disagreement.
- Assign qualitative tags **after reading code**, documenting a small codebook. Example candidates: boundary-condition error; requirement misinterpretation; missing branch; inconsistent data type; inaccurate complexity choice; incorrect confidence in passing code. These are hypotheses until source inspection establishes them.
- For each case produce an **evidence card** and a short neutral English explanation. Quote minimal source code lines necessary; full code remains in replication files. Do not repeat model rationales as verified explanation.
- If a proposed cause cannot be established from code and recorded tests, mark it `hypothesis` and explain the missing evidence.

**Outputs:** `A07-case-registry.csv`, `A07-case-analysis.md`, `A07-qualitative-codebook.md`, `A07-evidence/` (minimal sanitized snippets, traces, input/output), `A07-selection-audit.md`.

### Subagent 8. Self-detection versus generation

**Mandate:** Recompute the general-purpose models' ability to identify **their own generated errors**, and put it in proper context.

Tasks:
- Identify exact identity matches between generating model and evaluator model/configuration. Do not conflate different sizes, fine-tunes or revisions just because they share a model family name.
- For the test cohort, compute pass@1 for those generator/task observations and self-detection on the **model's own erroneous generated candidates**. Include exact-match detection, error-class-specific recall, and numerators/denominators. If useful also compute any-failure detection and distinguish from exact-match classification.
- Investigate how different **error prevalence and difficulty distributions** between generator models affect direct comparisons of self-detection percentages. A high rate may reflect an easier subset rather than superior self-criticism.
- Where logs allow, contrast the generating model's judgment with other detectors' judgments of the **identical candidate**, matched on candidate ID, to avoid sample-composition confounding. Treat this as descriptive, not causal.
- Identify real self-detection misses and successes for agent 7 to inspect. Do not imply internal model awareness or intentions.

**Outputs:** `A08-self-detection.csv`, `A08-generation-detection-pairs.csv`, `A08-matched-self-vs-other.csv` when feasible, `A08-case-nominations.csv`, `A08-interpretation-limits.md`.

### Subagent 9. Independent statistical and measurement-quality audit

**Mandate:** Provide adversarial verification of numerical findings, not just confidence intervals.

Tasks:
- Independently recompute selected confusion matrices, exact-set accuracy, macro-F1 and any-failure alert counts on the canonical raw records, **using a separate implementation** when possible. Report divergences from agent 4; do not resolve by choosing the more favorable estimate.
- Check that macro averaging handles undefined metrics and absent positive classes transparently; test case grouping, duplicated source candidates, repeated rationales and missing responses.
- For legitimate matched comparisons, use **task-clustered resampling** or an appropriate task-level paired procedure so multiple generated solutions for one task do not imply independent evidence. Report method, seed, number of clusters and confidence intervals, and distinguish exploratory from inferential analysis.
- For sparse categories/subtypes, report support and avoid overinterpreting large relative percentages based on a handful of examples.
- Compare primary scores with scientifically justified sensitivities: complete-case roster versus explicitly covered roster; exclusion of Contract Mismatch *only as sensitivity with changed estimand*; Python grammar-only Syntax; exception versus timeout within Runtime; valid JSON subset versus all-including-invalid, carefully labeling the selection bias. **Never overwrite original ground truth or promote sensitivity scores as primary scores.**
- Detect potential contamination/information asymmetry, especially Contract Mismatch assigned from raw response while the detector is only given normalized code. This may constrain the interpretation of Syntax false negatives.
- Check every selected qualitative case against reference logs, and ensure proposed results are not based on a subset selected by their outcomes.

**Outputs:** `A09-independent-metric-audit.md`, `A09-confidence-intervals.csv`, `A09-sensitivity-analyses.csv`, `A09-discrepancy-log.csv`, `A09-validity-risks.md`.

### Subagent 10. Evidence synthesis, argument architecture and figure/table selection

**Mandate:** Synthesize **only validated outputs** from agents 1–9 into candidate scientific arguments and a minimal visual narrative. This subagent begins its final work **after** QA signoff.

Tasks:
- Draft an evidence-based **candidate finding list**, including surprising, negative, ambiguous and null results. For every candidate claim, link precise table/row, count, denominator, script, uncertainty, possible counterexample and relevant qualitative case.
- Identify which findings materially answer RQ1, which belong in RQ2/RQ3, and which are merely descriptive context.
- Prioritize 3–5 **central claims** if supported, rather than inventing five findings regardless of data. A claim can be "no substantial advantage" or "evidence insufficient".
- Develop an argument map: **what problem the reader must understand -> diagnostic contrast -> concrete case -> qualified inference -> connection to the next finding**. Make the order determined by evidence, not predetermined rankings.
- Design candidate visuals with **one primary analytical purpose each**: (a) compact generation/failure distribution; (b) detector overall reliability table; (c) aligned precision/recall heatmaps or equivalent; (d) shared blind-spot coverage by `k/N`; (e) compact qualitative case matrix/listing; (f) self-detection plot/table if informative. Avoid redundant visualizations.
- For each potential figure, prepare a **figure specification**: exact source, cohort, variables, grouping, denominator, ordering, legend, expected reader question, what finding it supports, what it does NOT prove, caption caveats, vector-export and grayscale/accessibility requirements. Do not spend time polishing graphics until findings are validated.
- Recommend a section length and rhetorical sequence, but **do not write the final RQ1 manuscript prose**.

**Outputs:** `A10-finding-ledger.csv`, `A10-argument-map.md`, `A10-visual-plan.md`, `A10-section-outline.md`, `A10-findings-for-researcher.md`.

## 3. Shared analytical conventions and decision rules

### 3.1 Candidate identity, cohorts and denominators

Define a candidate as one generated solution tied to a task, generator model and actual run/sample identity. One task can have candidates from several generating models. Several detectors can evaluate one identical candidate. For detector comparisons, hold the **candidate** fixed. For statistical resampling, recognize dependence by **task**. One rationale record is neither a new task nor a new candidate.

Maintain separate populations:

- `CORPUS_ALL`: all finalized generated candidate solutions for generation landscape.
- `DETECTION_TEST`: finalized candidate solutions from the task-level held-out test split, for primary detector evaluation.
- `DETECTION_MATCHED`: common candidate intersection for paired detector contrasts and shared blind-spot analysis; report how much was excluded and why.
- `OWN_FAILURES`: held-out erroneous candidates whose generator exactly matches an eligible detector (for self-detection).
- `REFERENCE_CORRECT`: held-out candidates labeled Correct by the study's available suite (for false-alarm assessment).

Report counts for **all five** before presenting percentages. If a population is unavailable, explain why and do not fabricate it.

### 3.2 Outcome modeling

For detector prediction `P` and reference `Y`, use the four top-level labels `{Syntax, Runtime, Functional, Correct}`. Multilabel metrics treat each label's presence as a binary target. Exact-set accuracy requires `P == Y`. The `Correct` reference outcome must be exclusive of reference errors. Confirm treatment of contradictory predicted labels from actual parser/evaluator code.

A separate binary alert interpretation can be defined as:

- Ground-truth failure-positive if `Y` contains Syntax OR Runtime OR Functional.
- Detector failure-positive if the **parsed** `P` contains Syntax OR Runtime OR Functional.
- Reference-Correct candidates are failure-negative.
- Invalid JSON is evaluated as `P = {}` under the original protocol and separately reported as invalid. A contradictory `{Correct, Runtime}` must be flagged and its binary alert convention documented. Missing requests are missingness, not `P = {}`.

For each measure, include `N`, support and the actual formula. Precision is undefined when `TP+FP=0`; represent this explicitly and check how any original scoring library handles it. FPR is undefined without true negatives. Do not quietly force missing denominators to 0 or 100%.

### 3.3 Hierarchical subtypes, detectability and validity

**Syntax/Contract Mismatch:** The official reference may assign Syntax due to formatting of raw generation even when the parser recovers code; the detector reads normalized code only. Therefore, missing Syntax on such a candidate may reflect **unobservable information**, not simply poor grammar understanding. Compare Syntax error detection on grammar-validated versus mismatch-attributed cases descriptively and clearly identify the potential information gap. No new inference or relabeling is required.

**Runtime/Performance Timeout:** The parent Runtime label includes timeout and exception evidence, but detectors are not asked to output a separate Performance label. Count how often the parent Runtime is recognized among each subtype. For timeout cases, verify the process-level 30-second rule, original source and failing input if captured, and inspect efficient canonical implementations only from **existing validated evidence**. Do not claim all timeouts share one root cause without examining them all.

**Functional:** An observed mismatch arises from completed tests with expected/actual outputs. Distinguish a missed functional fault from a misassigned Runtime label, and report co-occurrence cases explicitly.

**Correct:** Passed the study's available test suite; no formal proof. A false positive against this reference is an **unsupported alert under the chosen oracle**, not proof the model hallucinated an error.

### 3.4 Discovery-led qualitative case selection

Create a case pool from fixed, transparent inclusion criteria before selecting narratives. Consider:

1. All/generalist detectors miss the same reference-positive candidate.
2. Detector disagreement is large on one fixed candidate.
3. Correct-under-tests candidate is accused of failing.
4. Incorrect candidate is accepted by one/multiple detectors.
5. A self-detection failure with a suitable matched comparison.
6. A Contract Mismatch or timeout case that stresses the operational taxonomy.
7. A contrasting success or counterexample that challenges a proposed generalization.

For each stratum, report `eligible_count`, `selected_count`, and the selection reason. Favor diverse error mechanisms and tasks, not a cluster of almost identical source programs. Include at least one contrasting case. Cases should have stable names such as `CASE-RQ1-001` and pointers to exact source artifacts.

A satisfactory case card answers:

- What exact task specification was the candidate meant to satisfy?
- What code did the generating model actually produce, and what normalized code was shown to the detector?
- What input/test produced the reference label; what was expected, observed, or timed out?
- Which detector(s) produced which labels and raw explanations, if any?
- What mechanism is **observed in code or trace**, as opposed to merely hypothesized?
- Why does this case illuminate an aggregate pattern? How many cases share the selection criterion?
- Is there a contradictory case or alternative explanation?

### 3.5 Statistical caution and stopping rules

Use descriptive results as descriptive; do not fabricate formal hypotheses. If multiple models/candidates share tasks, task-level or task-clustered methods are needed for inferential comparisons. With sparse failures, show counts rather than unstable percentages alone. Clearly identify all post-hoc subgroup observations. Do not treat correlation across model sizes as causation, and do not use teacher-generated rationales as independent measured programs.

When a necessary datum does not exist, state `NOT OBSERVABLE FROM AVAILABLE RECORDS`, detail the file(s) needed, and continue with unaffected analyses. When source and labels contradict irreconcilably, mark the impacted outputs `BLOCKED` and consult the lead agent, not a guess.

## 4. Output layout and machine-readable evidence contracts

Use a dedicated directory such as `analysis/rq1_evidence_investigation/` (do not overwrite an existing directory without checking). Organize:

```text
analysis/rq1_evidence_investigation/
  README.md
  status.md
  provenance/
    A01-data-inventory.md
    A01-model-roster.csv
    A01-coverage-matrix.csv
    A01-canonical-keys.md
    A01-join-quality.json
  taxonomy/
    A02-oracle-audit.md
    A02-subtype-counts.csv
    A02-label-cooccurrence.csv
    A02-reference-anomalies.csv
  distribution/
    A03-failure-landscape.md
    A03-generator-distribution.csv
    A03-test-vs-all.csv
  reliability/
    A04-detector-overall.csv
    A04-detector-per-class.csv
    A04-confusion-counts.csv
    A04-invalid-outputs.csv
    A05-alert-risk.csv
    A05-false-alarm-by-type.csv
    A05-missed-failure-cases.csv
  consensus/
    A06-consensus-distribution.csv
    A06-shared-blindspots.csv
    A06-disagreement-cases.csv
  cases/
    A07-case-registry.csv
    A07-case-analysis.md
    A07-qualitative-codebook.md
    A07-selection-audit.md
    evidence/
  self_detection/
    A08-self-detection.csv
    A08-generation-detection-pairs.csv
  verification/
    A09-independent-metric-audit.md
    A09-confidence-intervals.csv
    A09-sensitivity-analyses.csv
    A09-discrepancy-log.csv
  synthesis/
    A10-finding-ledger.csv
    A10-argument-map.md
    A10-visual-plan.md
    A10-section-outline.md
  scripts/
  rq1-final-investigation-report.md
  rq1-unresolved-questions.md
  rq1-methods-and-denominators.md
```

The example tree is a **minimum conceptual contract**, not a reason to create dozens of empty placeholder files. Each subagent must create only files supported by available evidence, and record omitted deliverables with a reason. Every CSV/table must include meaningful column names and stable source IDs. Every computed file must record which script and input manifest produced it; prefer reproducible scripts to manual arithmetic.

### Evidence-ledger schema (mandatory)

One row per candidate scientific claim:

`finding_id, claim_english, claim_class, status, evidence_paths, calculation_script, cohort, numerator, denominator, effect_or_contrast, uncertainty, alternative_explanation, counterexample_case_id, qualitative_case_ids, rq1_relevance, limitations, investigator`.

`claim_class`: `observed`, `derived`, `interpretive`.

`status`: `supported`, `qualified`, `refuted`, `not_evaluated`.

Do **not** delete refuted candidate claims; they document the search space and prevent selective reporting.

### Case-registry schema (mandatory)

At minimum:

`case_id, task_id, candidate_id, generator_model, detector_roster, reference_labels, reference_subtypes, detector_predictions_by_model, raw_response_path, normalized_source_path, prompt_path, failing_input_ref, expected_ref, observed_ref, trace_ref, observable_mechanism, explanation_status, stratum, eligible_count, selection_reason, counterexample_id, evidence_path`.

Use paths/pointers for long source and traces, rather than embedding potentially enormous data in cells.

## 5. Deliverables the lead agent must return to the researcher

Produce **one readable report**, `rq1-final-investigation-report.md`, with:

1. **Executive finding inventory:** 3–8 highest-value empirically supported/qualified candidate findings, each backed by concrete numbers and exact source/script pointers. No narrative embellishment. Include negative and contradictory results.
2. **Data readiness and provenance:** exact model roster, MiMo V2.6 identifier, sample coverage, held-out split, population sizes, missingness and any methodological blocker.
3. **RQ1 quantitative evidence:** failure landscape, detector-wide and per-class performance, false alarms and misses, shared blind spot distribution and self-detection, each with denominators and validated computations.
4. **Qualitative evidence:** 4–6 verified program case studies, including at least one contrasting case, with short targeted code fragments, tests and detector judgments.
5. **Candidate argument map:** proposed order of scientific claims that tells a coherent story about automated validation, distinguishing observation from interpretation.
6. **Figure/table proposal:** prioritized publication visuals with finding supported, exact data fields, caption limitations and what can be omitted.
7. **Statistical/validity audit:** independent verification results, confidence intervals when justified, sparse-class concerns, Contract Mismatch observability, missingness and limitations.
8. **Unresolved questions:** only questions that remain after proactive inspection, sorted by whether they block analysis or merely affect interpretation.
9. **Next-step recommendation:** what the researcher should approve before prose drafting. No automatic writing of the manuscript.

Also create `rq1-methods-and-denominators.md` so the manuscript can report the computations exactly, and a self-contained `README.md` explaining how to reproduce all derived metrics from read-only input data.

## 6. Quality gates: do not mark the investigation complete unless all pass

**Gate 1: Source identity.** All main measurements are derived from identifiable finalized raw records, not previous PDF tables. MiMo variant and model roles are validated. The lead agent can name the exact input paths and manifests.

**Gate 2: Units and integrity.** Counts distinguish tasks, generated programs, detector judgments and rationale records. Joined candidate IDs are unique; missing service responses are separated from malformed returned JSON.

**Gate 3: Oracle fidelity.** Hierarchical class definitions are correct; Syntax/Contract Mismatch and Runtime/timeout are not misrepresented as extra detector classes; multilabel overlaps are intact.

**Gate 4: Numerical cross-check.** At least a representative independent recomputation by Agent 9 matches Agent 4 (or discrepancies are fully investigated and documented). Score denominators and undefined metrics are explicit.

**Gate 5: Discovery rather than confirmation.** Important negative, ambiguous and counterexample results are retained. Agents do not simply search for confirmation of initial hypotheses such as "Runtime is hardest" or "self-detection is poor".

**Gate 6: Actual cases.** Qualitative exemplars are traced to actual source, task, oracle and model outputs; selected cases have transparent strata and counts. Do not infer root cause from an LLM's prose alone.

**Gate 7: RQ isolation.** No unsupported fine-tuning or Pyright/feedback benefit appears as an RQ1 conclusion. Other results can be tagged as relevant to RQ2/RQ3 for later use.

**Gate 8: Publication validity.** Proposed findings are precise enough for a Software Quality Journal audience interested in automated validation and diagnostics, but never claim that EvalPlus functions establish real-world testing effectiveness or that a predictor is a complete validation system.

**Gate 9: Transparency.** Unsupported figures or metrics are flagged `BLOCKED` or `NOT OBSERVABLE`. There are no invented numbers, example snippets or citation metadata.

**Gate 10: Handoff.** Return the findings/figures/cases and wait for the researcher's validation. The next request will select claims and request the final RQ1 writing guide.

## 7. Priority if time or agent resources are constrained

**P0, cannot skip:** Source/split integrity (A01), oracle taxonomy (A02), recomputed per-class and aggregate metrics (A04), false alarms and misses (A05), independent audit (A09). Without these, no scientifically reliable RQ1.

**P1, high scientific value:** Shared blind spots (A06), code-level case studies (A07), self-detection (A08). These differentiate the paper from a leaderboard.

**P2, supporting:** Fine-grained generator landscape beyond a compact distribution (A03), final visualization variants and polishing (A10). Never spend effort producing charts before the critical data pass integrity checks.

**Communication:** Keep an updated `status.md` showing per-agent running/completed/blocked, input paths, completed artifacts and methodological risks. Do not invent background execution. Escalate a small, specific missing-data question only after searching the repository. At the end, return the path to `rq1-final-investigation-report.md`, a concise summary of validated discoveries, and the shortlist of unresolved scientific decisions.

**FINAL REMINDER:** Analyze and question the data. Find both quantitative patterns and qualitative mechanisms. Give the researcher evidence sufficient to ARGUE the RQ1. Do **not** write the paper now.
