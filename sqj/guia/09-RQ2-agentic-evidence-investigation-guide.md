---
name: rq2-specialization-evidence-investigation
description: Multi-agent, read-only investigation that recovers and independently validates the evidence needed to write RQ2 about specialized SLM code-failure detectors. Produces reproducible quantitative analyses, case studies, uncertainty estimates, training-provenance audit, and an evidence-led narrative plan. Does not write manuscript prose or run new training/inference.
version: 1.0
language: English
---

# RQ2: Specialized Failure Detectors — Multi-Agent Evidence Investigation Guide

## 0. START HERE: COPY-READY ORCHESTRATOR INSTRUCTION

**Mission:** Investigate RQ2 of the HalluCodeDetection research paper: **“To what extent does specialized fine-tuning improve the reliability of code-failure detection?”** The paper targets *Software Quality Journal*, special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*. The contribution is **reliability of SLM-assisted automated code validation**, not merely a fine-tuning leaderboard.

Act as a scientific investigation coordinator. **Spawn six specialist subagents in parallel, then a seventh independent auditor and an eighth synthesis agent.** Use the detailed workstream specifications below. The entire team must work from **persisted experimental records, source code, and recoverable provenance**, not remembered tables or earlier manuscript numbers.

**Produce the evidence needed to write RQ2; do not write or edit the RQ2 LaTeX section yet.** Do not execute fresh model inference, regenerate rationales, tune hyperparameters, retrain checkpoints, or perform tool-assisted evaluation. Keep original datasets, scripts, checkpoints, model outputs, and manuscript files unchanged. Put all newly created artifacts under `analysis/rq2_evidence_investigation/`. If the environment does not support parallel subagents, execute the same eight roles sequentially, explicitly noting that the fallback was used.

**Mandatory finish line:** A consolidated `rq2-final-investigation-report.md`, exact machine-readable tables, reproducible derivation scripts, an evidence and claim ledger, case-study packets with actual code/test evidence, a figure/table plan, an independent recomputation audit, and an explicit account of recoverable versus unavailable training artifacts. Do not declare success until each of the six scientific questions below has either a verified answer or a clearly delimited evidence gap.

**Six scientific investigations:**

1. Which specific decisions does specialized fine-tuning correct, and which previously correct decisions does it damage?
2. How do the four training/selection objectives differ in diagnostic trade-offs, notably false alarms versus missed failures?
3. Which label-specific and subtype-specific detection difficulties remain after specialization?
4. What mechanisms, demonstrated by actual code and test evidence, explain representative improvements, regressions, and persistent errors?
5. How robust are the measured changes across benchmarks, generators, tasks, and statistical uncertainty?
6. What training and model-selection provenance can be recovered, and precisely which details remain unavailable?

**No prewritten conclusion is permissible.** An improvement, deterioration, null effect, or contradictory outcome is a valid research finding. Every important statement must be traceable to a file, script, cohort, calculation, and, where relevant, an inspected code example.

---

## 1. Scientific boundaries and immutable decisions

### 1.1 The actual question

RQ2 is about **the changes in the behavior of an automated code-failure judge when a base SLM is specialized**. It is not asking whether rationales alone cause improvement, nor whether a new end-to-end testing system was built.

The chief comparison is between the general-purpose **`google/gemma-4-E4B-it`** and four persisted specialized detector conditions identified in the finalized detection records:

- `trained/gemma-4-e4b-best`
- `trained/gemma-4-e4b-weighted-macro-f1-best`
- `trained/gemma-4-e4b-balanced-accuracy-retrained`
- `trained/gemma-4-e4b-balanced-macro-f1-best`

**Confirm exact identities from current raw data and model manifest.** Treat filenames such as `best`, `balanced`, `weighted`, or `retrained` as identifiers, **not proof** of the metric or pipeline that selected them. Record precise names and conditions from surviving configs, training logs, or source, and explicitly label any interpretation of the identifier as unverified.

Other general-purpose SLMs from RQ1 may appear in **separate, clearly marked context** only if that comparison advances an RQ2 claim. They are not substitutes for the paired base-vs-specialized comparison. The two large hosted comparators (including `mimo-v2.6-flash`) are not an RQ2 fine-tuning control. **Pyright, compiler feedback, assisted detection, and iterative repair belong to RQ3 and are excluded from RQ2 analyses.**

### 1.2 Dataset and evaluation contract

The working, previously audited data inventory identifies:

- **563** EvalPlus tasks in the complete training/detection source corpus.
- **6,193** generated candidate programs, with **18,579** rationale-augmented records, produced using **three rationale teachers** on the same source program and reference evidence.
- Task-level split of **366 training**, **84 validation**, **113 test** tasks, with seed **42** and task grouping.
- Held-out detection comparison: **113 tasks**, **1,243 candidate programs**, and **3,729 recorded detector judgments per detector** corresponding to three records for each candidate.
- The reference is based on the execution/testing protocol. `Correct` means passing the available tests, **not formally proven correct**.

All numbers above are **starting checkpoints**, not a substitute for rechecking the current repository. Reconfirm counts, identities, mapping and missingness before calculating results. Report **1,243 candidates** as the principal *descriptive* comparison denominator when the same 1,243 candidates are indeed present for all five conditions. Repeated judgments for one candidate are not independent samples; multiple candidates share programming tasks. Statistical uncertainty must account for task clustering.

The four classifier outputs are **Syntax Error, Runtime Error, Functional Error, and Correct** (three error classes plus Correct). Detection is multi-label: Runtime and Functional can coexist. The operational hierarchy is:

- Syntax includes real Python grammar errors and **Contract Mismatch**, including output with no usable code. A format-contract violation can receive Syntax even if recoverable Python exists; characterize, do not relabel it without authorization.
- Runtime includes execution exceptions and timeout-based **Performance Failure**. The timeout is **30 seconds per execution process launched by the harness**; do not conflate that with a per-unit-test limit.
- Functional means wrong outputs on completed tests.
- Correct is an explicit prediction class, exclusive in the reference; contradictions such as `correct` together with error predictions must be audited according to the actual parser/scorer.

**Subtypes are for interpretation only.** Specialized detectors were **not** retrained to predict new output keys and must not be scored as subtype classifiers. A subtype analysis means conditioning the existing parent-class detection outcome on observed subtype metadata.

An invalid detector JSON is mapped to an empty prediction under the established protocol. Treat *missing response* and *returned but unparsable response* distinctly; do not create valid labels from either. Verify actual rates and handling in current records.

**Temperature:** This inquiry analyzes preserved training/detection records, not a historical change log. Record actual phase-specific generation/training/inference settings in internal provenance if they are recoverable. Do not write a narrative about corrections or superseded runs. **Never assert that a single temperature governed a phase without verifying that phase's actual setting.** Configuration details belong to Methodology/Experimental Setup when necessary for reproducibility, not an unsolicited paragraph in the RQ2 Results.

### 1.3 Reasoning boundaries

The specialization procedure uses execution-derived labels and teacher-generated rationales, with QLoRA/NF4 and hyperparameter selection as described in the manuscript. **No label-only training ablation exists in the agreed study**. It is acceptable to say that specialized models trained with this supervision differ from the base model. It is not acceptable to say **rationales caused** the difference, **balanced sampling caused** a specific deficit, or a model **learned internal reasoning** unless the design directly supports that attribution.

Do not promote five training conditions into five independent model families. Do not compare retrained systems against a different task set. Never select the winning variant by test-set performance and then describe that choice as validation-based.

### 1.4 Scientific reporting style

Read `argumentative-results-writing/SKILL.md` (or `argumentative-results-writing-skill.md`), `06-results-argumentation-guide.md` and the paper's available writing guides. Investigations must output **candidate claims**, exact supporting evidence, competing interpretations, counterexamples, and relevance to RQ2. Do not produce inflated rankings or generic concluding remarks. Use precise technical language. Avoid em dashes in any manuscript-ready examples. Prefer differences in **percentage points**, with numerator, denominator and uncertainty where meaningful. Do not fabricate missing evidence.

---

## 2. Source inventory and provenance precedence

### 2.1 Start with these known assets, if present

**A. Current experimental records in the local repository (highest authority):**

- `data/results/evalplus/dataset_base.json`
- `data/results/evalplus/judge/dataset_judge.jsonl`
- `data/results/evalplus/evaluation_results.jsonl`
- `sqj/revisao/a4_split_dump.json`
- `src/dataset/judge_dataset.py`, `src/dataset/taxonomy.py`, related parser/oracle implementation
- `src/evaluations/metrics.py`, `src/evaluations/run.py`, `src/models/base.py`
- Fine-tuning commands/scripts, model/adapter directories, Optuna storage, trial summaries, training configurations, evaluation logs, and selection logic **found through repository inspection**

Do not assume that a mentioned path exists. If absent, state `NOT FOUND` in the provenance table. Search for replacements by content and checksums, not by guessed filenames. **Do not overwrite these inputs.**

**B. Read-only results from the completed RQ1 investigation:**

- `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv`
- `analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv`
- `analysis/rq1_evidence_investigation/provenance/DETECTOR-MANIFEST.csv`
- `analysis/rq1_evidence_investigation/provenance/LEAD-RECON.md`
- `analysis/rq1_evidence_investigation/rq1-methods-and-denominators.md`
- `analysis/rq1_evidence_investigation/reliability/A04-detector-overall.csv`
- `analysis/rq1_evidence_investigation/reliability/A04-detector-per-class.csv`
- `analysis/rq1_evidence_investigation/reliability/A04-confusion-counts.csv`
- `analysis/rq1_evidence_investigation/verification/A09-confidence-intervals.csv`
- `analysis/rq1_evidence_investigation/verification/A09-independent-metric-audit.md`
- `analysis/rq1_evidence_investigation/taxonomy/A02-oracle-audit.md`
- `analysis/rq1_evidence_investigation/cases/` for tested case-selection methodology

These files are **leads and reproducibility aids**, not automatically authoritative if they conflict with raw persisted records. The RQ1 artifact bundle may be mounted as `rq1_evidence_investigation.zip`; if so, extract to a private scratch directory and check the expected contents before reuse. Do not assume all raw datasets are inside the ZIP.

**C. Methodological context only:**

- `main.pdf` or the current `.tex` manuscript: the original Experimental Setup and specialized detector results, including QLoRA/NF4, class balancing, task split, Optuna/TPE search, and previous table organization.
- `04-methodology-guide.md`, `05-experimental-setup-guide.md`, `01-research-strategy.md`, `02-sqj-writing-guide.md`.

The published-manuscript draft is a **secondary account of experiments** and a source for **what needs verification**, not the source of final RQ2 numerical results. Its hyperparameter search ranges are **not necessarily the chosen values of any saved model**.

### 2.2 Mandatory file manifest

Before workers begin, the coordinator produces `00-source-manifest.csv` with:

`source_id, path, source_role, exists, bytes, sha256, rows_or_records, timestamp_if_available, model_ids, trust_level, limitations, verified_by`.

Record the exact five detector IDs and the matched candidate set in `00-cohort-contract.md`. If the reference and detector input cannot be reconstructed, the coordinator must stop quantitative claims and request missing sources, not perform a speculative join.

**Precedence:** raw output and the actual scoring implementation > checked derived rows and independent recalculation > contemporaneous logs/configs > methodology manuscript > remembered narrative. If two genuine primary sources conflict, preserve both and flag the conflict for investigator review; never silently choose whichever produces the more attractive result.

### 2.3 Do not lose the distinctions between observations

Define and use stable identifiers:

- `task_key`: normalized benchmark and task ID.
- `candidate_key`: task + generating model + exact candidate program identity/hash. **Do not deduplicate identical code from different generators unless explicitly performing a sensitivity analysis.**
- `replica_index`: one of the three logged, usually identical-input detector requests associated with a candidate.
- `detector_id`: exact base or fine-tuned condition.
- `reference_label_set` and `predicted_label_set`: sets, not strings or ordered lists.
- `model_selection_condition`: provenance verified from training records, not parsed from a display name.

At the primary candidate level, aggregate **each label independently by majority of three repeated judgments** (at least two appearances). Then derive binary any-failure alerts from the aggregated label set. This reproduces the main RQ1 reduction as a starting protocol; independently check the original scorer and report any discrepancy. Do **not** vote on a binary alert first and then infer label-level metrics. Count unstable replicas and contradictory label sets rather than concealing them.

---

## 3. Orchestration: coordinator + eight specialist subagents

### Wave 0 — coordinator preflight (must finish before parallel work)

1. Verify read access and freeze a manifest/hash of all inputs.
2. Identify the exact common held-out candidate cohort for the baseline and four fine-tuned detectors.
3. Validate the task-level train/validation/test membership from actual source or provided audit; check no candidate/task leakage across splits.
4. Verify the definition of labels and model-output parsing. Note the difference between candidate-level metrics and repeated-row metrics.
5. Make directories and hand each agent the *same* `00-cohort-contract.md`, `00-source-manifest.csv`, and exact five model IDs.
6. Do not write outputs outside `analysis/rq2_evidence_investigation/`.

**Wave 1: launch W01–W06 in parallel.** They own disjoint output folders; they can read each other's shared frozen inputs but must not edit each other's work. No workstream may use an aggregate produced by another agent without verifying its relevant fields or derivation.

**Wave 2: launch W07 only after W01–W06 finish.** This reviewer recomputes primary quantities independently, tests data identities, and adjudicates evidence conflicts with a discrepancy ledger.

**Wave 3: launch W08 only after W07.** Synthesize supported findings, prioritize visuals, and prepare a manuscript-ready *plan*, not Results prose.

If tasks are too large, split one worker's analysis internally without increasing the eight-agent external contract. If your orchestrator cannot run parallel agents, run the roles sequentially and record the limitation in `status.md`.

---

## 4. W01 — Decision-level changes after specialization (scientific line I)

**Main question:** Which mistakes are fixed, and which correct judgments become incorrect when moving from the base to a specialized detector on the **same candidate**?

**Inputs:** canonical candidate predictions; raw per-detector outputs; split manifest; reference labels; baseline ID; four exact fine-tuned IDs.

**Required analyses:**

1. Calculate exact-set correctness for every candidate for all five conditions, using the fixed label-set evaluation contract.
2. For each specialized condition, compute **paired transitions**: both correct, base wrong/specialized correct, base correct/specialized wrong, both wrong. The two middle cells are *gains* and *regressions*. Report counts, denominators and net change in percentage points.
3. Report whether changes are concentrated on reference-Correct versus reference-failing candidates. Compute transitions independently for the **binary alert decision** and the **exact diagnostic label set**, because fixing an alert does not necessarily fix the failure type.
4. Build per-label transition summaries (true positive gained, lost; false positive gained, removed; false negative created, corrected). Avoid double-counting co-occurring reference labels when creating overall candidate-level totals.
5. Compare **all four** specialized configurations to the same base model. Do not anchor the story only on the best variant. Check that the actual base model uses the same inference prompt, input representation and candidate cohort before interpreting as paired specialization effects.
6. Identify high-impact changes: false alarms removed, failures newly missed, runtime misclassified as functional, Syntax missed, and Correct suppressed in favor of a spurious error. Select case IDs for W04.
7. Analyze overlap: are improvements unique to one specialized model or shared across several? Which candidates change in opposite directions across optimization strategies?
8. Verify that 3 replicas are not counted as independent candidate transitions. If all three agree for fine-tuned models but not base, report this asymmetry.

**Primary artifacts:**

- `W01_changes/rq2-paired-transitions.csv`: one row per `specialized_id`, with all four transition counts, rates and denominators.
- `W01_changes/rq2-candidate-changes.csv`: one row per `(candidate_key, specialized_id)`, with base/fine-tuned reference and predicted label sets, exact and alert correctness, change direction.
- `W01_changes/rq2-label-transitions.csv`: per label and per specialized detector, TP/FP/FN/TN changes and net effect.
- `W01_changes/rq2-top-transition-cases.csv`: ranked eligible cases with exact evidence locators and reasons for nomination.
- `W01_changes/W01-findings.md`: 3–6 defensible claims, counterexamples, and limitations, **not a prose draft**.

**Interpretation constraint:** A change in the number of exact-set matches shows improved or worsened **performance under this evaluation protocol**. Without controls, it does not by itself establish the contribution of rationales versus labels or architecture.

---

## 5. W02 — Training objectives and diagnostic trade-offs (scientific line II)

**Main question:** Do the four specialized configurations favor different validation outcomes, such as rejecting more test-passing programs versus overlooking more failures?

**Required analyses:**

1. Independently calculate for the base and each specialist: **Exact-set Accuracy, four-label Macro-F1, per-label F1, any-failure alert Precision, Recall, F1, FPR, FNR, specificity, and class prediction rates**. Include raw `TP, FP, TN, FN` and support for each measure.
2. Distinguish correctly identifying **a failure exists** from correctly naming **which failure types** occurred. A Runtime case predicted Functional is a type error, not a correctly diagnosed Runtime case, even if the binary alert is positive.
3. Analyze changes in predictions of `Correct`: over-approval and over-alerting. On the **900 previously observed reference-Correct candidates**, confirm actual cohort and count accused candidates per model. On **343 reference-failing candidates**, confirm the number predicted as only `Correct` or otherwise not alerting according to explicit rules.
4. Identify the **Pareto comparisons** in alert Precision/Recall/FPR or false alarms vs missed failures. Do not call a configuration dominant if it wins only one metric. Do not invent costs, prevalence shifts or deployment constraints; optional operational scenarios may be transparent illustrations using observed counts per 100 evaluated candidates.
5. Compare balanced/unbalanced and weighted/unweighted *as observed configuration labels*. Before describing why they differ, establish from W06 what was actually varied, how samples/weights changed, and whether other hyperparameters also differed. Because the runs are not factorial matched ablations, avoid single-factor causal claims.
6. Compare with the trivial always-`Correct` decision **only as a contextual reference** and compute its correct four-class Macro-F1 from confusion counts, rather than copying a previously erroneous 0.25. The baseline for RQ2 remains the actual Gemma 4 E4B untrained detector.
7. If available, inspect validation-based selection results and selection criteria; do not select/test-rank all four variants retrospectively as proof of superior hyperparameter search.
8. Make performance interpretations conditional on the held-out distribution, not an unspecified production setting.

**Primary artifacts:**

- `W02_tradeoffs/rq2-overall-metrics.csv`
- `W02_tradeoffs/rq2-alert-risk.csv`
- `W02_tradeoffs/rq2-objective-contrast.csv`
- `W02_tradeoffs/rq2-metric-formulas.md`
- `W02_tradeoffs/W02-findings.md`
- `W02_tradeoffs/rq2-figure-data-precision-recall.csv`

**Recommended visualization:** five-point **Precision vs Recall scatter plot** for binary failure alerts, with labeled points and explicit cohort size. Use an accompanying compact table for Accuracy/Macro-F1 so that the plot serves a distinct argument.

---

## 6. W03 — Residual failure patterns and category/subtype sensitivity (scientific line III)

**Main question:** Which types of failures remain difficult to diagnose after specialization, and is an apparently good overall result achieved by overlooking rare but consequential categories?

**Required analyses:**

1. Four-label one-vs-rest confusion counts for **each of five models**: `TP, FP, TN, FN`, support, Precision, Recall, F1, FPR, predicted support.
2. Relative and absolute changes in class recall, especially Syntax and Runtime, **with denominators**. The RQ1 audit suggests small Syntax support and Runtime prevalence of around 79 positives, but W03 must verify the actual matched cohort.
3. Split failure detection into: **no alert**, **alert but wrong error type**, **correct parent error label**, and **exact label set**. Multi-label runtime+functional cases require explicitly non-exclusive logic rather than forced single-class confusion.
4. Characterize different behaviors within Runtime: observed execution exceptions versus timeouts, when subtype evidence can be linked to the **same** candidate IDs. Report existing **parent Runtime recall conditional on subtype**. Do not claim a model explicitly predicted `timeout`.
5. Characterize different behaviors within Syntax: grammar errors, output contract violations and empty/nonresponse code cases (if present in the held-out data). **Any Syntax subtyping must be verified from raw source and actual parser behavior**; an earlier RQ1 audit included a recoverable-versus-grammar inconsistency for C01. Do not copy the unverified `14/3` split as certain.
6. Address **observability**: if a detector prompt lacks information necessary to identify a contract violation or the timing of execution, distinguish limits of the available input from model incapacity. Inspect actual prompts and code supplied in records; do not rely on a guide's inconsistent summary of raw vs normalized inputs.
7. Identify predictors of persistent errors that are actually measurable: benchmark, generator, candidate characteristics, label co-occurrence, test failure details, and code features; do not conduct post-hoc causal mechanism analysis without appropriate controls.
8. Report sensitivity to excluding/restricting Syntax contract mismatch and Runtime timeouts **as changed estimands**, not an improvement to the main score by removing difficult observations.
9. Identify cases where the base detects a rare type and the specialist misses it, plus matched opposite-direction cases, for W04.

**Primary artifacts:**

- `W03_residual/rq2-class-metrics.csv`
- `W03_residual/rq2-error-type-transitions.csv`
- `W03_residual/rq2-subtype-sensitivity.csv`
- `W03_residual/rq2-syntax-subtype-audit.md`
- `W03_residual/rq2-runtime-subtype-audit.md`
- `W03_residual/W03-findings.md`

**Recommended visualization:** **per-class recall/precision heatmaps** for five detectors (same order in both) if the table is too dense. Place class support in cells or the caption, especially for low-support Syntax. The heatmap must not suggest that the subtypes were separate training labels.

---

## 7. W04 — Qualitative code-level investigation (scientific line IV)

**Main question:** *What actually happens in the code when fine-tuning corrects a judgment, creates a regression, or fails to solve a detectable defect?*

**Case selection must be systematic, not decorative.** First define a case universe using W01–W03 outputs (or independently compute provisional candidate sets). Store selection filters and counts before selecting examples. Cases must be *selected from the held-out cohort*, not invented or copied from a benchmark blog.

### 7.1 Mandatory case categories

Nominate at least **two candidate cases per category** for review and fully document **one or more validated case in each category that actually exists**:

A. **Clear improvement**: base wrong, at least one specialist correct; prefer a failure class rather than only Correct if enough qualifying cases exist.

B. **Clear regression**: base correct, at least one specialist wrong; ideally a **new false clearance** of a genuinely failing program or a false alert on a passing program.

C. **Failure-type confusion**: reference Runtime but model says Functional (or the reverse where meaningful); compare base and trained behavior on the same code.

D. **Persistent blind spot**: all five judges wrong about the same candidate (prefer reference-positive), with meaningful evidence for why the code fails.

E. **Counterexample / retained competence**: base and specialists correctly detect a nontrivial failure, or one specialized model succeeds where other specialists fail.

F. **False-alarm divergence**: a test-passing implementation falsely rejected by one model but not another, ideally with a concrete specification-vs-implementation explanation.

If a category has zero qualifying cases, **document that as a result** and select a different category, rather than constructing a fictional example. Produce **6–10 audited candidate packets** and recommend **4–6** for a concise article, conditional on actual evidence quality.

### 7.2 Each case packet must contain

- Stable case ID, task/benchmark, generator, candidate key/hash, source file path and line/row index, split designation.
- Exact **task specification** as supplied to the detector; if too long for a report, store the full text in a referenced evidence file.
- Exact **candidate code**, raw and normalized where relevant, with a diff only when the stored pipeline actually transformed the output.
- Reference label set, subtype evidence if verified, failing input(s), expected output, observed output or exception, test status, and runtime/timeout evidence when applicable.
- **Five judges' actual stored predictions**, their exact label sets and (if present) explanations, distinguishing persisted response from evaluator-normalized labels.
- A factual code-path explanation citing observable statements or input-output behavior; any hypothesized reason for a model's judgment must be labeled as a hypothesis.
- Why the case is **representative or intentionally exceptional**; total number of candidates satisfying its selection filter.
- A **matched counterexample** where possible: same kind of failure, a different program on which the detector succeeds, or the same program judged differently by another configuration.
- The limited claim this case can support. **Do not infer prevalence from a handpicked code example.**

### 7.3 Verification safety

Prefer already stored EvalPlus traces and execution results. If a stored failure requires reproduction, first inspect the candidate code for safety; do not run untrusted arbitrary generated programs with network or filesystem privileges. Any permitted local reproduction must use the experiment's controlled sandbox/harness and identical timeout/reference semantics; **do not launch a large EvalPlus campaign or model inference**. If safe reproduction is impossible, preserve the original oracle evidence and label the case as not independently reexecuted.

**Primary artifacts:**

- `W04_cases/rq2-case-candidate-universe.csv`
- `W04_cases/rq2-case-selection-audit.md`
- `W04_cases/rq2-case-registry.csv`
- `W04_cases/evidence/CASE-XX/` (code, reference trace, five prediction records, analysis, provenance)
- `W04_cases/rq2-qualitative-comparison.md`
- `W04_cases/W04-findings.md`

**Recommended article element:** a **compact qualitative evidence table** (case, reference, base judgment, specialized judgment, mechanism, why it matters). Prefer 2–3 short code excerpts in prose only if they clarify the mechanism better than the table.

---

## 8. W05 — Generality, uncertainty, and alternative explanations (scientific line V)

**Main question:** Are reported differences stable when comparing the same programs and accounting for task dependence, different benchmarks, and source generators?

**Required analyses:**

1. Independently confirm that all five models were tested on **the same candidate set and reference oracle**. Emit explicit set intersections/differences and missing-record diagnostics.
2. Produce **paired effect sizes** (trained minus base, percentage points) for exact-set accuracy, Macro-F1 and failure-alert Precision/Recall/FPR, with denominators.
3. For primary pairwise comparisons, use a **paired task-clustered bootstrap**: resample the **113 held-out task IDs** with replacement; include their associated generators/candidates as a block. Use a documented seed and sufficient repetitions (e.g. 10,000, aligned with the previous RQ1 audit when practical). Report 95% percentile intervals and the reproducible implementation. If an already agreed statistical method exists in the paper, preserve that method; do not substitute an unannounced test.
4. If running an exact or McNemar-based paired check, explicitly state its **candidate dependence assumption**, and prioritize the task-clustered analysis in conclusions when multiple candidates share tasks. Avoid unqualified significance language if repeated observations invalidate a simple test assumption.
5. Stratify by **HumanEval+ vs MBPP+**, generating model, and task-level characteristics available in the logs. Present counts, point estimates and uncertainty; avoid full-precision per-generator rankings with tiny support.
6. Analyze whether gains are driven mainly by the prevalence of `Correct`: repeat on reference-failing candidates, and evaluate alert trade-offs separately. Treat changed subsets as changed estimands.
7. Include **program-duplicate sensitivity** where identical candidate code appears across distinct generators: the primary unit remains `(task, generator, code)`, while collapse-to-unique-program is secondary and explicitly alters weighting.
8. Check metric sensitivity to **replica reduction** (candidate majority vs row, any/all-3), contradictory label sets, invalid JSON, and relevant parsing anomalies. No silent cleaning or retrospective alteration of the official score.
9. Quantify the effect of **choosing the best specialist on test results** as a possible post-hoc selection bias. Distinguish variants selected on validation from retrospective interpretation on test.
10. If comparing multiple variants across many metrics/strata, label results **exploratory** unless a pre-specified inferential plan is documented; discuss multiplicity rather than cherry-picking a nominal CI.
11. Audit oracle validity issues inherited from the source data (e.g. possible EvalPlus set-equivalence differences) and determine whether any compared results would change under a justified sensitivity analysis. If not resolvable, record the uncertainty with affected-task counts and prohibit strong conclusions about those cases.

**Primary artifacts:**

- `W05_robustness/rq2-paired-effects.csv`
- `W05_robustness/rq2-bootstrap-ci.csv`
- `W05_robustness/rq2-benchmark-strata.csv`
- `W05_robustness/rq2-generator-strata.csv`
- `W05_robustness/rq2-sensitivity.csv`
- `W05_robustness/rq2-statistical-methods.md`
- `W05_robustness/W05-findings.md`

**Disallowed conclusions:** “Fine-tuning generalizes to real-world enterprise code” from two EvalPlus benchmarks, “caused by rationales” without ablation, or “significantly better across every condition” based only on post-hoc point estimates.

---

## 9. W06 — Training provenance, lost data, and selection validity (scientific line VI)

**Main question:** What evidence exists for the model-training procedure and selection of the four specialized checkpoints, and which claims cannot be independently reconstructed?

This workstream is especially important because the researcher reported that **some training records were lost**. Do not assume all checkpoints, Optuna studies, or training histories survive. Their absence **does not invalidate automatically the preserved held-out detector outputs**, but constrains reproducibility and explanations about training decisions.

### 9.1 Recovery order (read-only)

Search the local repository, its tracked history and permitted locally accessible artifacts in this order:

1. Final model/adapter identifiers and `adapter_config.json`, tokenizer/config, local checkpoints, weights references, README/model cards, artifact manifests.
2. Training, evaluation and search scripts; actual CLI arguments/config files, seeds, environments, library versions and resolved defaults.
3. Optuna databases (`*.db`, `*.sqlite`, `*.sqlite3`), study names, trials, objective values, `best_trial`, parameter JSON, resumed runs, logged sampler configuration.
4. Trainer logs (`trainer_state.json`, TensorBoard event files, CSV/JSONL logs, MLflow/W&B exports if already connected and explicitly available), per-epoch metrics, checkpoint selection metadata.
5. Source code of the rationale builder, teacher IDs, labels/evidence supplied to teachers, templates, output schema and data preprocessing.
6. Dataset split, sampling and balancing scripts, exact class counts and ratios for each specialized training condition; verify that validation and test were not rebalanced.
7. Repository history, branches and notes containing original commands or configs. Use non-destructive inspection (`git log`, `git show`, safe local reads); **do not reset, checkout over working files, delete caches or fetch external artifacts without authorization**.
8. Only as last-resort context, the existing manuscript's documented procedure (not as proof of selected hyperparameters or exact stored checkpoint values).

### 9.2 Training facts that must be extracted when recoverable

- What exact **base model** was loaded for each condition, with revision/checkpoint identifier where possible?
- Did all four use the same train/validation/test task split and target ontology?
- What was the **training input** (system instruction, task + code) and the **supervised target** (labels + rationale), and what evidence was given only to teachers during rationale generation?
- Which **three teacher models** generated rationales? Were the source candidate/reference inputs identical for all three?
- How were the **18,579** records used? Were any excluded, duplicated, stratified, downsampled or upweighted per condition?
- What was the precise QLoRA/NF4 setup: adapter rank, alpha, dropout, target modules, optimizer, batch size, gradient accumulation, learning rate, epochs, scheduler and hardware, **when supported by surviving records**?
- What parameters were **searched** vs what values were actually **selected**? Search space does not establish an observed winning parameter.
- What objective did the tuner optimize? How were token weights or class weights computed? Was the balanced variant an altered sampling distribution, loss weighting, or both?
- Was the same validation metric used for selection and for the label shown in the model ID? Were variants selected without observing test results?
- Were reruns or replacement checkpoints made? If evidence exists, describe the **final condition**, not a project chronology in the article.
- Were rationales validated for factual correctness? If not, state that teacher explanations are supervision, not an independently audited explanation-quality metric.

**Important nuance:** The manuscript lists search ranges such as LoRA rank `{8,16,32}`, alpha `{8,16,32}`, dropout `{0.05,0.1}`, LR `{5e-5,1e-4}`, bias `{none,all,lora_only}`, epochs `{3,4}`. **Do not transform those sets into one model's chosen settings** without logs or saved configs. Also do not claim an unrun label-only ablation or a three-teacher comparison.

### 9.3 Provenance status matrix (mandatory)

Mark every requested fact:

- `VERIFIED_DIRECT`: saved model/config/log/source + exact locator.
- `RECONSTRUCTED_VERIFIABLY`: deterministic derivation with reproducible script and independent check.
- `MANUSCRIPT_ONLY`: documented in draft text but not backed by recovered artifacts.
- `UNKNOWN`: unavailable despite documented search.
- `CONFLICT`: evidence sources disagree, requiring human decision.

A missing log must **never** be filled with a plausible epoch count or optimum. If test predictions exist but model weights do not, RQ2 can still report empirical observed outcomes with the appropriate reproducibility limitation.

**Primary artifacts:**

- `W06_training/rq2-training-artifact-inventory.csv`
- `W06_training/rq2-config-by-model.csv`
- `W06_training/rq2-search-trials.csv` (create even if empty, with status `NOT_RECOVERED` documented)
- `W06_training/rq2-train-val-test-integrity.md`
- `W06_training/rq2-rationale-provenance.md`
- `W06_training/rq2-missing-evidence.md`
- `W06_training/W06-findings.md`

**Expected conclusion type:** “The held-out outcomes are auditable from surviving predictions, while [specific training details] are [verified / reconstructable / unavailable].” Do not call the study wholly unreproducible or fully reproducible without a documented basis.

---

## 10. W07 — Independent adversarial audit (no manuscript writing)

W07 must **not** rely on W01–W06's helper scripts for its core recomputation. Create an independent implementation using the raw sample-level outputs (or the verified canonical input) with a different aggregation and metrics code path. Report exact parity and discrepancies. At minimum:

1. Rebuild matched candidate IDs for the five conditions; verify cohort size and no task leakage.
2. Recalculate **Exact-set Accuracy, Macro-F1, all 4×5 confusion matrices, any-failure alert TP/FP/TN/FN**.
3. Recompute baseline vs each specialist's four paired-transition cells; ensure their total equals the matched cohort.
4. Recompute the *reported* 95% CI for the primary selected contrasts with independently seeded task-clustered resampling. Intervals need not be identical draw-for-draw if independent RNGs are used; they must be materially consistent and methodologically equivalent.
5. Check candidate vs row denominators, majority-of-label vs majority-of-alert, multi-label overlap and contradictory `correct` predictions.
6. Check RQ1/RQ2 consistency: the same base model on the same cohort should match the RQ1 base entry, barring a clearly explained estimand difference.
7. Validate case study claims by opening code, reference evidence and predictions. **At least three** case packets must be independently inspected.
8. Confirm output tables never claim that fine-tuned models are subtype classifiers or that teacher rationales have an isolated causal effect.
9. Verify W06 training-provenance classifications for a sample of the strongest claims and every `CONFLICT` entry.
10. Maintain a **discrepancy log**: severity, file, expected vs observed, root cause, chosen handling, remaining status. **Do not silently patch other agents' outputs.** Ask workers to regenerate when necessary.

**Primary artifacts:**

- `W07_audit/rq2-independent-metrics.csv`
- `W07_audit/rq2-independent-transitions.csv`
- `W07_audit/rq2-independent-case-checks.md`
- `W07_audit/rq2-discrepancy-log.csv`
- `W07_audit/W07-final-audit.md`

**Audit gate:** Any discrepancy in primary counts or label definitions blocks the final report until reconciled or clearly marked unresolved and excluded from assertions.

---

## 11. W08 — Scientific synthesis, claims, and writing readiness

W08's job is to transform the six analyses into a **candidate argument map**, without forcing the conclusion or writing finished RQ2 paragraphs. Read all six findings documents, the W07 audit and the underlying data for major claims.

### 11.1 Required synthesis questions

- **What changed after specialization?** Give absolute corrections, regressions and paired net effects.
- **What does “more reliable” mean here?** Distinguish aggregate exact-set correctness, ability to flag defective code, correctness of failure type, and false-alarm burden.
- **What differs among optimization/selection conditions?** Identify genuine empirical trade-offs; qualify non-factorial comparisons.
- **What remains hard?** Provide per-class support and one inspected code case for a genuine persistent problem.
- **How does the evidence vary?** Quote clustered uncertainty and relevant benchmark/generator contrasts, including null and contrary evidence.
- **What can be said about the training itself?** State verified procedure and unavailable records. Do not substitute speculation for lost artifacts.
- **What is the relevance to SQJ?** SLM reliability as a component of automated testing/validation; no unsupported production deployment or agentic automation claim.

### 11.2 Claim ledger

Each row of `rq2-claim-evidence-ledger.csv` must contain:

`claim_id, theme, proposed_claim, evidence_status, data_files, script_ids, exact_rows_or_case_ids, numerator, denominator, effect_pp, interval_if_any, counterevidence, alternative_explanation, scope_limit, relevance_to_rq2, safe_wording, priority`.

`evidence_status` must be one of `OBSERVED`, `DERIVED_VERIFIED`, `INTERPRETATION_SUPPORTED`, `HYPOTHESIS`, `UNVERIFIED`, `REFUTED`. **Only the first three types are candidates for manuscript statements**, and interpretation requires tightly bounded evidence. Preserve refuted propositions separately to prevent later reuse.

### 11.3 Proposed manuscript argument flow (may change after results)

**Movement A: Fine-tuning changes decisions, not just a leaderboard score.** Base/specialist matched transitions, corrections vs regressions, paired effects. Acknowledge genuine null/deteriorated submetrics.

**Movement B: Reliability depends on diagnostic operating profile.** Different objectives/selection conditions alter false alarms and missed defects; binary alert and type-specific accuracy must both be shown.

**Movement C: Residual and newly introduced failure mechanisms.** Class/subtype supports plus cases and counterexamples, with observable input/trace and bounded interpretation.

**Movement D: Stability, evidential limits, answer to RQ2.** Statistical uncertainty and task/benchmark heterogeneity; state what training history is actually known; conclude proportionately.

These are **candidate rhetorical movements**, not predetermined empirical findings. If the computed results contradict an outline claim, rewrite the outline. Avoid a Results subsection that marches through tables without explaining the comparisons.

### 11.4 Proposed figure/table plan (select based on nonredundancy)

| Artifact | Claim it should substantiate | Minimum fields | Priority |
|---|---|---|---|
| **Main performance table** | Extent and shape of specialization improvements | Five model IDs, n, Exact-set Acc, Macro-F1, any-failure Precision/Recall/FPR, CI or paired delta where available | Essential |
| **Decision-transition diagram or paired change table** | Corrections versus regressions on the same candidates | both right, base wrong→trained right, base right→trained wrong, both wrong | Essential |
| **Precision–Recall scatter** | Diagnostic trade-off among selection conditions | Five models, rates, class prevalence/denominator, axes and labels | High |
| **Per-label performance table/heatmap** | Which error types improve or deteriorate | Syntax/Runtime/Functional/Correct Precision and Recall plus support | High |
| **Qualitative case table** | Real mechanisms and counterexamples | Case ID, task, code behavior, reference, base prediction, specialized prediction, grounded takeaway | Essential |
| Stratified bootstrap summary | Robustness of primary effects | effect size, 95% interval, benchmark/test support | Conditional |

Aim for **two compact main tables and one or two figures** plus carefully selected code examples if the claims support them; put full confusion counts, all strata and sensitivity checks in supplementary materials when appropriate. No fixed visual quota overrides scientific necessity. Generate chart data and source scripts now, **not final TeX integration**. Plots must be readable in one/two-column article layouts, with informative captions and vector output if subsequently used in the manuscript. Do not repeat the same numeric ranking in both a table and a bar chart without adding an analytical point.

**Primary artifacts:**

- `synthesis/rq2-final-investigation-report.md`
- `synthesis/rq2-claim-evidence-ledger.csv`
- `synthesis/rq2-argument-map.md`
- `synthesis/rq2-figure-table-plan.md`
- `synthesis/rq2-open-decisions.md`
- `synthesis/rq2-evidence-index.md`

Also place a short link/copy of the final report at the required root path: `analysis/rq2_evidence_investigation/rq2-final-investigation-report.md`.

---

## 12. Unified metrics and data dictionary

**Use these definitions consistently across all agents.** If the project scorer implements a different convention, report both but designate the official manuscript measure only after comparing the source and persisted results.

Let candidate `i` have reference label set `Y_i` and aggregated detector prediction set `P_{m,i}`. Let `N` be the number of matched candidates.

- **Exact-set Accuracy:** `(1/N) * sum_i I(P_{m,i} == Y_i)`; compare specialists to the base **on the same candidate index**.
- **Per-label counts:** for each `c ∈ {syntax,runtime,functional,correct}`, TP when `c` is in both sets, FP in prediction only, FN in reference only, TN in neither. A candidate may contribute positives for both Runtime and Functional.
- **Precision(c):** `TP/(TP+FP)`; **Recall(c):** `TP/(TP+FN)`; **F1(c):** `2TP/(2TP+FP+FN)`; **FPR(c):** `FP/(FP+TN)`; **support:** `TP+FN`.
- **Macro-F1:** arithmetic mean over the **four** label F1 values according to the officially verified undefined-value convention. An undefined-aware alternative is a sensitivity analysis, not a silent replacement.
- **Any-failure reference:** positive when `Y_i` has Syntax, Runtime or Functional; **any-failure prediction:** positive when `P_{m,i}` has any error class. Derive from the final candidate-level label sets, not a separate majority of binary votes.
- **Alert false alarm (FP):** reference is only Correct and any-failure predicted; **missed failure (FN):** reference contains an error and no error label predicted. Distinguish this from predicting an **incorrect error type**.
- **Reference Correct vs predicted Correct:** explicit class decisions. An empty set is not equivalent to Correct. A contradictory set containing `Correct` and an error must be evaluated according to the established parser and separately flagged.
- **Paired gain count:** base exact-set wrong, trained exact-set correct; **paired regression count:** base correct, trained wrong; **net exact-set change:** `(gains - regressions)/N`.
- **Delta in pp:** `100 * (specialist_metric - baseline_metric)`; avoid using relative percent changes when percentage-point differences are intended.
- **Task-clustered bootstrap:** resample task IDs, carry all candidate judgments within sampled tasks, recompute BOTH comparison metrics on each bootstrap sample, then take the distribution of their differences. Report seed/repetitions, valid draws and handling of undefined class metrics in resamples.

### Suggested main row-level schema

`task_key, candidate_key, generator_id, detector_id, replica_id, benchmark, split, reference_label_set, prediction_raw, prediction_label_set, output_validity, parser_variant, ground_truth_provenance`.

### Suggested candidate-level comparison schema

`task_key, candidate_key, generator_id, benchmark, reference_labels, base_labels, specialist_id, specialist_labels, base_exact, specialist_exact, base_alert, specialist_alert, paired_change_type, class_error_flags, evidence_locator`.

CSV set-valued columns must have a consistent encoding such as sorted pipe-separated labels with a documented escape convention. Avoid commas inside unquoted values, silent missing data substitutions, or interpretation of an absent class as `Correct`.

---

## 13. Statistical validity and threats to inference

The final report must assess each issue, with empirical checks where possible:

1. **Common test cohort:** same candidates, tasks, and reference for every paired comparison; missingness must be reported.
2. **Selection bias:** four saved specialists are not independent samples from all possible fine-tunes; identify validation-based checkpoint selection and whether missing Optuna artifacts limit certainty.
3. **Class imbalance:** prevalence of Correct can inflate exact-set accuracy; always report failure detection and class-wise metrics.
4. **Correlated samples:** candidates share tasks and the three repeated detector requests are not independent programs. Uncertainty by task cluster, not rows.
5. **Limited minority support:** Syntax may be sparse; give counts and wide uncertainty rather than definitive ranking.
6. **Multi-label overlap:** Runtime and Functional can co-occur, so forced single-label confusion requires explicit, secondary reduction rules.
7. **Reference quality:** passing EvalPlus is test-based, not formal verification; unimplemented special oracle equivalence and uncertain subtype rules are validity risks.
8. **Input observability:** generated text seen by the detector may differ from extracted code compiled by the harness; verify actual payloads before explaining missed mismatch cases.
9. **Unparseable or contradictory responses:** invalid outputs, `Correct+error`, stale parsers and replica disagreements; primary scoring unchanged, sensitivity transparent.
10. **Generalization:** only supported Python function-level task families; no direct evidence for large repositories, production deployments or unseen languages.
11. **Unobserved training differences:** without full training logs, do not attribute measured outcomes solely to sampling ratios, rationale diversity, or one hyperparameter.
12. **Multiplicity:** comparisons across four variants, four classes, generators and benchmarks are exploratory unless a predeclared plan exists. Report estimated effects, not only thresholds.
13. **No retrospective reruns:** do not mix newly generated predictions with preserved test outputs under one unidentified evaluation protocol.

---

## 14. Mandatory quality gates before declaring RQ2 ready for writing

The coordinator must mark each gate `PASS`, `FAIL`, or `BLOCKED_WITH_REASON` in `rq2-quality-gates.md`:

- **G1 Cohort:** five exact detector IDs, held-out candidate intersection and task-grouped split verified.
- **G2 Denominators:** 1,243 candidate unit vs 3,729 repeated rows distinguished; no inflated n.
- **G3 Primary metrics:** independent reproduction of Accuracy, Macro-F1 and alert TP/FP/TN/FN, with transparent undefined-value convention.
- **G4 Paired changes:** all transitions total cohort, gains/regressions explained; no unpaired subtraction presented as causal evidence.
- **G5 Label sensitivity:** four outputs and co-occurrence preserved, subclass constraints and sparse supports acknowledged.
- **G6 Case packets:** code/reference/prediction evidence present for improvements, regressions and at least one counterexample; selection universe documented.
- **G7 Robustness:** task-clustered intervals and benchmark strata or an explicit auditable reason they are unavailable.
- **G8 Training provenance:** verified/derived/manuscript-only/unknown/conflict statuses assigned, with search logs; no invented winning hyperparameters.
- **G9 Research integrity:** no new inference, tuning, retraining, relabeling, or modification of original data/manuscript.
- **G10 Synthesis:** at least three strong, nonredundant evidence-backed candidate arguments, including at least one counterintuitive or adverse result if the data show one.
- **G11 Independent audit:** primary numerical disagreements reconciled or statements blocked.
- **G12 Figures/tables:** each selected visual has a distinct evidential function and script-backed data.

A blocked training-provenance gate does not require abandoning valid held-out comparisons. It requires **limiting what can be claimed about how the trained models were obtained**. A blocked **cohort, ground-truth, or metric** gate does block quantitative RQ2 conclusions.

---

## 15. Final deliverable structure and report template

```
analysis/rq2_evidence_investigation/
  status.md
  00-source-manifest.csv
  00-cohort-contract.md
  rq2-quality-gates.md
  rq2-final-investigation-report.md
  W01_changes/
  W02_tradeoffs/
  W03_residual/
  W04_cases/evidence/CASE-XX/
  W05_robustness/
  W06_training/
  W07_audit/
  synthesis/
    rq2-final-investigation-report.md
    rq2-claim-evidence-ledger.csv
    rq2-argument-map.md
    rq2-figure-table-plan.md
    rq2-open-decisions.md
    rq2-evidence-index.md
  scripts/
    ... reproducible read-only analysis scripts ...
```

### Required contents of `rq2-final-investigation-report.md`

1. **Abstract-like executive evidence summary:** 150–250 words, no unsupported ranking, report strongest verified effects and their denominators.
2. **Data provenance and cohort:** exactly which sources, checksum references, split, models, repeated measurements and final matched N.
3. **Investigation I: paired gains and regressions:** corrections/worsenings with a transition table, effect sizes and concrete case pointers.
4. **Investigation II: optimization profiles:** metrics, alert trade-offs, any validation-selection evidence, and conditions that remain confounded.
5. **Investigation III: class-specific weaknesses:** label supports, conditional subtype findings, sparse cells and code-level candidates.
6. **Investigation IV: qualitative evidence:** at least 4–6 robust case summaries with direct links to the full case packets; include counterexamples.
7. **Investigation V: robustness:** task-clustered CIs, benchmark/generator stratification, sensitivity and limitations.
8. **Investigation VI: training evidence recovery:** inventory of preserved/lost items, verified settings, unknown optimums, risk to repeatability.
9. **Proposed RQ2 argumentative narrative:** supported claims, logical ordering and which figure/table substantiates each, with alternatives refuted or qualified.
10. **Open questions for researcher:** only material blockers or editorial choices, ranked by consequence. Do not ask the researcher for information already present in a file.
11. **Appendix evidence map:** exact scripts/paths/row selectors and checksums for every displayed numerical result and case.

### Writing readiness status

End the report with exactly one of:

- `READY_FOR_RQ2_WRITING`: numerical analyses, qualitative evidence and caveats sufficient to draft a defensible Results subsection.
- `READY_WITH_SCOPED_LIMITATIONS`: main observed results can be written, but specified training-provenance or sensitivity claims must be omitted or qualified.
- `BLOCKED`: dataset join/labels/core scoring invalid, with exact blocker and minimum evidence needed.

Do not equate an incomplete recovered training log with a failed empirical comparison; and do not suppress serious validity conflicts merely to achieve `READY`.

---

## 16. Agent response to the researcher after completion

Provide a brief completion summary in Portuguese that contains:

- Which of the six investigations were completed and which were blocked.
- The strongest **three to five verified RQ2 findings**, with exact effect sizes/denominators, not a table dump.
- How many qualitative cases were audited and what kinds of changes they demonstrate.
- Which training records were recovered and exactly what remains unavailable.
- Where the final investigation report, case packets, scripts, figures/data tables and evidence ledger are stored.
- The writing-readiness status and no more than three indispensable questions for the researcher.

**Never report that the manuscript was revised.** No LaTeX, figures in the main paper, or external files should be modified during this investigation.

---

## 17. Prompt for the final writing phase (NOT TO EXECUTE NOW)

Once the researcher approves the verified RQ2 dossier, a separate writing agent may be instructed:

> Use `analysis/rq2_evidence_investigation/rq2-final-investigation-report.md`, its evidence ledger, validated figures/tables and case packets to draft RQ2. Build an argument that explains how specialized training changes automated failure-validation behavior, including newly corrected decisions, regressions, differential alert risks, persistent category weaknesses, uncertainty and code-level evidence. Do not duplicate RQ1, do not insert Pyright results from RQ3, and do not attribute a gain uniquely to teacher rationales without an ablation. Draft only after the evidence has been independently validated.

**This future-stage note is not permission to write the section now.**
