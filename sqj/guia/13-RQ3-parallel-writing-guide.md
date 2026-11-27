# HalluCodeDetection: RQ3 Argumentative Writing and LaTeX Integration Guide

**Audience:** The **WRITING agent only**. The exploration agent has completed RQ3's investigation and final verification.  
**Manuscript language:** English.  
**Target publication:** *Software Quality Journal*, special collection on artificial intelligence and agentic automation for software testing.  
**Research question:** **RQ3: How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?**  
**Task:** Write the RQ3 *Results and Discussion* portion using a frozen, independently validated evidence package, then integrate only that portion and its supporting displays into the actual LaTeX manuscript.  
**Boundary:** You are **not** an analysis agent. Do not perform new experiments, re-estimate metrics, revise labels, reconstruct missing observations, rerun EvalPlus, rerun Pyright, generate predictions, fine-tune models, or reinterpret unsupported cases.

## 0. Immediate execution instructions

1. Read this guide in full, then inspect the authoritative RQ3 handoff and its signed evidence.
2. Identify the actual manuscript `.tex` files, the RQ3 section, its current figure and table conventions, and the installed `argumentative-results-writing` skill. Do not guess the project layout.
3. Launch **six independent writing/presentation subagents concurrently** if orchestration works: W01 through W06, as specified in Section 10. Use isolated Markdown drafts and presentation outputs. Only the final integrator may edit the manuscript.
4. After W01-W06 finish, run W07 (cross-sectional scientific and editorial review). Run W08 (integration and compilation) only after W07 clears the evidence and argumentation gates.
5. If agent fan-out fails, **do not keep retrying indefinitely**. Record the orchestration failure accurately and execute the same work packages sequentially with separate files. Never claim parallel execution if it did not happen. This is a writing workflow; failed orchestration does not justify new scientific analysis.
6. Return an updated RQ3 LaTeX section, supporting vector figures/tables, complete Markdown drafts, a scientific citation/evidence crosswalk, and a compilation report. Do not modify RQ1, RQ2, Methodology, Experimental Setup, Related Work, abstract, or conclusion without explicit author approval.

**Do not send anything to the exploration agent or begin another research investigation.** If a genuine contradiction exists in the signed evidence that cannot be resolved by following the source hierarchy, mark it as a specific writing blocker with exact file and line references. Do not manufacture a resolution or postpone the entire writing phase over an ordinary phrasing choice.

## 1. Authoritative sources and precedence

Everything written as an experimental fact must be traceable to this hierarchy:

1. **Final validated evidence:** `analysis/rq3_evidence_investigation/final_verification/RQ3-final-validated-evidence.md`.
2. **Writing handoff:** `analysis/rq3_evidence_investigation/final_verification/RQ3-writing-handoff-validated.md`.
3. **Final sign-off:** `analysis/rq3_evidence_investigation/final_verification/RQ3-final-verification-signoff.md`.
4. **Verified claim ledger and tables** in `analysis/rq3_evidence_investigation/final_verification/`, especially:
   - `RQ3-final-claim-ledger.csv` and `RQ3-final-verification-ledger.csv`;
   - `tables/V01-denominators.csv`, `tables/V01-pair-status.csv`, `tables/V01-per-detector.csv`;
   - `tables/V02-conditional-corrected.csv`, `tables/V02-syntax-ledger.csv`, `tables/V02-pipeline-differences.csv`;
   - `tables/V03-tool-scopes.csv`, `tables/V03-combination-aggregates.csv`, `tables/V03-combinations.csv`;
   - `tables/V04-case-audit.csv`;
   - `tables/V05-revision-cohorts.csv`, `tables/V05-transition-checks.csv`;
   - verified interval tables in `analysis/rq3_evidence_investigation/validation/`.
5. **Verified source-code cases:** `analysis/rq3_evidence_investigation/cases/RQ3-case-analysis.md` and `analysis/rq3_evidence_investigation/cases/evidence/`; use `tables/V04-case-audit.csv` to find approved case IDs. The final handoff supersedes earlier case rankings.
6. **Writing and venue instructions** already present in the project, including `argumentative-results-writing/SKILL.md`, `02-sqj-writing-guide.md`, and the signed Methodology/Experimental Setup. These govern style, framing, and protocol descriptions, not competing RQ3 measurements.
7. **Existing LaTeX** to preserve terminology, existing labels, references, and structural conventions. Earlier manuscript results and drafts are **not** an alternative numeric source.

**Conflict resolution:** Use the final validated evidence for numbers and outcomes. Use the validated handoff for editorial priorities. Do not resurrect any count from an older report just because it already appears in a `.tex` table. The final evidence explicitly supersedes previous values. The article must describe one coherent experimental study, **not a chronological story of corrections, dataset versions, or audit iterations**.

**File discovery:** The local checkout may contain the files under different roots. Search for the exact basenames if a path is not found. Confirm the actual file before modifying it. Never confuse a destination path for an already existing file. The uploaded `final_verification.zip` contains the final verification package, while code-level evidence and full validation tables may be in the original RQ3 dossier already present in the agent's repository. If a verified case packet is unavailable, omit the case or cite only what is directly available; do not reconstruct purported original output from memory.

### Role permissions

**Allowed:** read approved reports; select and quote prevalidated results; compose argumentative manuscript prose; create Markdown drafts; format vetted CSVs into tables/figures; include verified code excerpts with faithful ellipses; polish captions; update the RQ3 section and figure/table files; compile and inspect formatting; report discrepancies to the author.

**Not allowed:** invent or recalculate new statistics; infer an untested effect; change row inclusion rules; reclassify a reference; select a different model set or population; create new statistical estimates from raw predictions; run tools against source code as a new experiment; add unverified numbers; make a qualitative case more compelling by rewriting the code or error; alter other RQs.

## 2. Scientific contract for RQ3

### 2.1 What this RQ tests

Three **distinct** observational/experimental settings support the answer:

| Setting | What it measures | Unit and cohort | Do not confuse with |
|---|---|---|---|
| Standalone static detection, including offline OR/AND combination | What compilation and Pyright identify, and the overlap with already-produced SLM predictions | Candidate by tool; held-out 1,243 (4,950 non-test; 6,193 total) | Prompting a model with feedback |
| Paired static feedback | How the **same detector's** predictions change after static diagnostics and instructions are included | Detector-candidate pair; 24,835 valid of 24,860 attempted, 20 detectors, 1,243 candidates | Revising the program itself |
| Iterative code revision | Whether a model-task run ends as passing or failing under up to five revision cycles | Model-task run; 5,962 direct, 5,957 agentic, 1,084 hosted evaluable over 542 tasks | A controlled effect of static tools alone |

These populations and analysis units must remain visible in the manuscript where results are reported. **Do not add effects across settings**. The 20 detector conditions in paired feedback include generalist and specialized configurations and hosted comparators; do not present this analysis as if it comprised only 14 generalist SLMs or the four fine-tunes from RQ2. Identify relevant groups accurately if naming them.

### 2.2 Reference semantics

- Labels are subsets of `{syntax, runtime, functional, correct}`, with `correct` mutually exclusive with failure labels.
- A program can receive Runtime and Functional together, depending on the execution outcomes across test cases.
- `correct` means passing the **available benchmark tests**, not proof of universal correctness.
- An **exact-set match** requires equality between predicted and reference label sets. A **binary alert** is the presence of at least one failure label.
- **Syntax includes output-contract violations** as well as grammatical Python errors, including missing usable code. The final signed dossier verifies 17 Syntax cases in the held-out test split but determines that a finer grammar-versus-contract partition depends on operational definitions. Do **not** report a stable proportion for these subtypes.
- Runtime includes exceptions and timeouts in the operational taxonomy. For Pyright, specifically acknowledge that **0 of 17 timeouts** are identified and that its coverage of runtime exceptions is **7 of 62**, with no failing timeout input preserved for these cases.
- Compilation's reported 17/17 detection applies to the **recorded raw-input compilation signal and the held-out composite Syntax label**. It does *not* establish that a Python compiler intrinsically identifies all contract violations in general or that all 17 are grammar errors.
- Distinguish a Pyright diagnostic about a **class of potential failures** from identification of the particular runtime exception that EvalPlus observed.

### 2.3 What the evidence cannot establish

- Static analysis is not a runtime or functional oracle.
- The presence of a Pyright warning does not guarantee failure under the benchmark execution environment; the absence of a warning does not establish correctness.
- Feedback changes are associated with the **entire feedback condition**. The prompt combines diagnostic output with reliability instructions, so its effect cannot be assigned to a single sentence, a warning, or an internal model mechanism.
- The iterative workflow has **no iteration-only, no-tools control**. Initial-to-final improvements belong to the whole revision protocol, **not** to Pyright or compilation alone.
- Offline union/intersection is a retrospective decision rule on existing predictions, not an implemented deployed workflow.
- Findings concern this Python task corpus, its oracle, and this model roster, not demonstrated industrial CI/CD effectiveness or generalization to unseen repositories.

## 3. Binding numerical anchors: reproduce, do not re-estimate

### 3.1 Standalone compilation and Pyright

On the held-out 1,243-candidate test cohort:

| Tool / reference | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Compilation versus composite Syntax | 17 | 0 | 0 | 1,226 | 1.000 | 1.000 | 0.000 |
| Pyright versus Runtime | 7 | 20 | 72 | 1,144 | 0.259 | 0.089 | 0.017 |

Pyright identifies **7 of 62 exception-runtime** cases and **0 of 17 timeout-runtime** cases. All 20 false positives are on candidates without a reference Runtime label. Do not describe Pyright's recall as a measurement of execution-time correctness; it is a static diagnostic mapping against execution-derived labels.

Optional wider-corpus context, only if it adds a real argument without overwhelming the test evidence:

- **Non-test 4,950:** compilation 73 TP / 2 FP; Pyright 38 TP / 115 FP / 291 FN.
- **Full 6,193:** compilation 90 TP / 2 FP; Pyright 45 TP / 135 FP / 363 FN.

Keep these scopes labeled. Do not call the 4,950 non-test subset the full corpus.

### 3.2 Offline complementarity on the test cohort

The signed dossier averages over the **20 evaluated detector conditions**:

| Rule | Mean TP | Mean FP | Mean FN | Mean precision | Mean recall |
|---|---:|---:|---:|---:|---:|
| SLM-only alert | 243.85 | 308.15 | 98.85 | 0.483 | 0.712 |
| Static tools only | 26.00 | 14.00 | 316.70 | 0.650 | 0.076 |
| SLM OR static tools | 247.30 | 314.45 | 95.40 | 0.479 | 0.722 |
| SLM AND static tools | 22.55 | 7.70 | 320.15 | 0.756 | 0.066 |

The union yields about **+1.0 percentage point of recall** (0.712 to 0.722), at the cost of about **+6.3 false alerts per detector** on average (308.15 to 314.45). The conjunction reduces coverage substantially even if its precision is higher. The tools alone alert on 26/343 failing candidates. This is a **negative or limited-complementarity finding**, not something to hide.

Mean counts are averages across detector conditions; they do not represent distinct programs pooled across models. The offline rule and the with-feedback experiment answer different questions.

### 3.3 Paired feedback results

- Attempted: **24,860** = 20 detector conditions x 1,243 candidates.
- Valid: **24,835**; **19** baseline majority ties and **6** missing/error feedback responses are excluded. Missing responses are **not** interpreted as empty prediction sets.
- Exact-set transitions: **13,526** right in both conditions, **7,782** wrong in both, **1,631** corrected, **1,896** regressed. Net **-265** correct exact decisions.
- Mean per-detector exact agreement change: **-1.07 percentage points**.
- Mean binary alert-recall change: **+5.15 percentage points**.
- Binary alert changes over valid pairs: on failing references, **565 newly alerted** versus **212 alerts lost**; on correct references, **1,639 false alerts introduced** versus **831 removed**.
- **12 of 20** detectors improve exact agreement and **8 of 20** worsen. This heterogeneity is compatible with a slightly negative mean; never treat the mean as uniform.
- Largest noteworthy decline: `qwen2.5-coder:7b`, exact agreement from **0.623** to **0.369** (-25.3 pp; 95% CI -32.7 to -18.1); alert recall from **0.519** to **0.918**; false alerts from **253** to **688**.
- Positive contrast: `qwen3.8:27b`, exact +6.4 pp (95% CI +3.6 to +9.6); alert recall falls from 0.796 to 0.738. Do not infer a general causal model-size trend from these examples.
- The four specialized detectors range from -2.9 to +2.2 pp. Hosted comparator changes are +0.5 and +1.0 pp. Avoid recreating RQ2's main specialization discussion.

**Crucial distinction:** The increase in binary failure alert recall does not imply better **diagnostic correctness**. Conversely, a feedback condition producing more alerts may also produce substantially more false alarms. Interpret both sides of the trade, without assuming an internal trust or threshold mechanism.

### 3.4 Conditional static evidence (mutually exclusive, 24,835 detector-candidate pairs)

| Static evidence condition | Reference state | Pairs | Corrected exact | Regressed exact |
|---|---|---:|---:|---:|
| Compilation fails | Syntax present | 333 | 170 | 1 |
| Compilation passes | Syntax present | 2 | 0 | 1 |
| Pyright runtime diagnostic | Runtime present | 140 | 49 | 8 |
| No Pyright runtime diagnostic | Runtime present | 1,435 | 9 | 83 |
| Pyright runtime diagnostic | Runtime absent | 320 | 1 | 136 |
| No Pyright runtime diagnostic | Runtime absent | 22,605 | 1,402 | 1,667 |

The six strata jointly account for **24,835** valid pairs. These counts are exploratory, clustered by candidate/task and repeated across 20 detectors. They **are not 24,835 independent programs**. Use the numbers to describe **conditional associations**, not to say static evidence or its absence uniquely *caused* the transition.

When a Pyright runtime diagnostic is present with a Runtime label, it is a **class-level match**; it may still mention a different potential failure than the concrete exception observed. Do not call these 49 exact-set corrections proof of identifying that exception mechanism. When a warning is false *relative to the benchmark execution setting*, do not call it intrinsically nonsensical or categorically wrong in every environment.

Two special compilation-passes-on-Syntax pairs involve **MiMo V2.6** and differences between raw and normalized compilation for `Mbpp/638` and `Mbpp/249`; do not generalize them into an error rate by model. Technical details belong mainly in methodology or validity qualifications, not in a narrative about historical corrections.

### 3.5 Iterative revision of candidate code

All three protocols provide up to five cycles, but have **different model-task cohorts** and must not be compared as if randomized treatments.

| Protocol | Attempted | Evaluable | Tasks evaluated | Mean cycles | Error -> correct | Correct -> error | Net | Net-rate change (95% task-clustered CI) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Direct | 6,193 | 5,962 | 542 | 1.854 | 472 | 255 | +217 | +3.64 pp (2.55 to 4.81) |
| Agentic | 6,193 | 5,957 | 542 | 1.534 | 533 | 145 | +388 | +6.51 pp (5.24 to 7.94) |
| Hosted | 1,126 | 1,084 | 542 | 1.143 | 67 | 4 | +63 | +5.81 pp (4.06 to 7.56) |

- The original benchmark includes 563 tasks, but the revision cohort has **542 evaluable tasks** because 21 MBPP tasks were absent from the cached benchmark release. These missing tasks account for 231 direct/agentic runs and 42 hosted runs; the agentic protocol additionally has 6 missing final code outputs.
- Task-clustered bootstrap: 542 task clusters, 2,000 draws, seed 20261124. Report the confidence interval with its eligible cohort, not as a universal effect.
- Direct protocol extremes: `glm-4.7-flash:latest` +91 net, `muse-glimmer:30b` +90, `gemma3:4b` **-97**. The model-level regressions prevent an unconditional claim of improvement.
- Five-cycle caps occurred in 985 direct, 405 agentic and 10 hosted runs. The table supplies mean cycles; do not claim latency or token-cost savings based on cycle counts alone.
- EvalPlus test outcomes are **not shown to the model during revision**. The reference test suite is used to evaluate initial/final code offline, while intermediate feedback comes from compilation/Pyright.
- There is no matched revision-without-tools control. The measured gain is **under the entire protocol**. Say 'after tool-assisted revision' or 'within the revision protocol', never 'because of Pyright'.

## 4. Approved scientific narrative: four argumentative movements

These are **functions of the writing**, not necessarily four visible subheadings. The finished RQ3 should feel like a cumulative scientific argument with a single research question, not four independent mini-benchmarks.

### Movement A: Tools are precise for some signals, but incomplete as validators

**Question:** What does each source of evidence actually observe?

**Lead with an empirical contrast, not the table title.** Compilation reliably signals the held-out composite Syntax outcomes under the recorded pipeline, whereas Pyright maps to only 7/79 Runtime cases and yields 20 false runtime alerts. Explain that exceptions and timeouts are not equivalent, and that static code checks cannot validate program semantics in general. This is the natural starting point for RQ3, because complementarity has meaning only after identifying each component's coverage and limitations.

Then test the proposition that independent coverage will automatically be additive: show the **small offline OR gain**, its additional false alarms, and the precision/recall effect of AND. The limited gain is scientifically useful; it constrains claims about simple multi-signal validation.

**Preferred synthesis:** Under this test protocol, SLM predictions and static diagnostics have different coverage, but their naïve combination provides only a small increase in failure recall and adds false alarms. This does not deny that a richer integration might be useful; it establishes what these fixed-prediction rules actually achieved.

**Do not write:** 'Python compilation is a perfect syntax oracle for all contract errors', 'Pyright proves the code will fail', or 'combining approaches significantly enhances validation'.

### Movement B: Adding tool feedback changes both correct and incorrect model decisions

**Question:** Are the models better validators once they see static feedback?

Report the fully paired test and distinguish **exact-set** from **binary alert** behavior. Show 1,631 corrections versus 1,896 regressions, the -1.07 pp mean exact change, and +5.15 pp mean alert recall. Then examine the cost: more new alerts on failing programs alongside 1,639 new false alerts on benchmark-passing programs, and the large heterogeneous decline in `qwen2.5-coder:7b` versus the positive exact-set change in `qwen3.8:27b`.

This movement must not simply enumerate 20 models. Select a contrast because it **tests the broad aggregate interpretation**. RQ1 already contains the generalist ranking; RQ2 contains the fine-tune comparison. RQ3 should isolate the added-feedback condition.

**Preferred synthesis:** More faults may be flagged after static feedback without improving exact identification of fault types or reducing false diagnoses. The direction and magnitude vary by detector.

**Do not write:** 'the SLM uncritically trusts Pyright', 'adding tools reduces model reasoning', 'feedback universally improves recall', or 'the 20 detectors are 24,835 independent experimental units'.

### Movement C: Reliability depends on whether the diagnostic agrees with execution evidence

**Question:** When does feedback accompany a correction rather than a regression?

Use the mutually exclusive conditional evidence table. Contrast 170 corrections/1 regression with a failing compiler signal on Syntax; 49/8 where a Pyright Runtime diagnostic aligns with the reference class; 1/136 when Pyright signals Runtime but the reference has no Runtime; and 9/83 when a reference Runtime failure is not accompanied by a warning. These comparisons ground the discussion in **the quality and relevance of evidence**, rather than an unsupported model-internal story.

Examine **one positive case and one warning/namespace countercase**. State accurately that a class-level diagnostic can agree with the reference label yet fail to identify the observed exception. Interpret missing warnings cautiously: they do not make a program correct.

**Preferred synthesis:** Feedback-associated outcomes differ substantially with the relevance of the static evidence. A warning may guide a correct classification or introduce a wrong label when it conflicts with the benchmark environment. This is a conditional observation, not a causal decomposition of individual prompt elements.

**Do not write:** 'the tool was wrong in isolation' for the `List` case, or 'the model correctly detected the observed IndexError thanks to Pyright' for S3.

### Movement D: Iterative revision can improve outcomes without guaranteeing functional correctness

**Question:** Does the tool-assisted iterative protocol make generated code more correct?

Compare initial versus final **within each protocol**. Show correction and regression counts and task-clustered confidence intervals, with the direct/agentic/hosted denominators and 542-task scope. Highlight that positive net changes coexist with model-level regressions, especially the -97 direct result of `gemma3:4b`.

Use a concrete successful revision and a concrete static-clean-yet-functionally-failing revision. The latter is important because the revisions receive no functional test feedback: eliminating visible static diagnostics need not satisfy the task specification.

**Preferred synthesis:** The evaluated revision workflows yield positive net changes within their eligible cohorts, but regressions and residual functional defects remain. As the design lacks an iteration-only control, the contribution of static feedback cannot be isolated from the iterative process itself.

**Do not write:** 'Pyright caused a 6.51 pp improvement', 'agentic is conclusively superior to direct', 'all failures were corrected by five iterations', or 'static-clean means correct'.

### RQ3 answer paragraph

End with a **bounded answer** linking the movements: static analysis provides strong evidence for some syntax conditions but very incomplete Runtime coverage; simple signal union adds little; exposing diagnostics to SLMs can improve recognition of some failures while producing false alarms and incorrect type labels; revision may repair code but cannot be treated as validated merely because static warnings disappear. The response should read like a finding about **automated code validation**, not a generic declaration that tools and AI should be combined.

Do not repeat the abstract, introduce an experiment not discussed, or segue into broad speculative future work. The general Discussion or threats-to-validity section can carry broader implications.

## 5. Qualitative evidence: use only verified cases

### 5.1 Core cases chosen in the signed dossier

| Case | Task / condition | What can be stated | Essential qualification |
|---|---|---|---|
| **S1** | HumanEval/103, `deepseek-v4.1-flash` detector | After compiler feedback reports indentation failure, prediction changes from `{correct}` to `{syntax}` and becomes exactly right | One code fragment, not a population-level effect; Phase 4 raw text may not be preserved in the case packet |
| **S4** | HumanEval/1, `gemma4:31b` detector | A Pyright `List` warning accompanies a wrong Runtime alert on a benchmark-passing code candidate | Pyright's warning is defensible on the isolated snippet; the reference execution prompt supplies `List`. Call it a false alarm **relative to the oracle environment**, not a nonsensical diagnostic |
| **S2** | MBPP/160, Devstral detector | With no Pyright warning, `{runtime}` is retained and `{functional}` is added, making the set exact for a multi-label failing program | Runtime was already flagged before feedback. The improvement is adding Functional, **not discovering Runtime** |
| **R1** | HumanEval/0, GPT-OSS direct revision | Revision inserts a missing import and changes the execution-derived label from Runtime to Correct | The revision example cannot isolate which element of the protocol caused the repair |
| **R3** | HumanEval/100, Ornith direct revision | Syntax becomes Functionally incorrect; compile and Pyright are clean at the end while expected/actual tests still disagree | Neither fully repaired nor useless; the static issue is removed, but the functional defect persists |

**Reserve cases, use only if they add a distinct scientific function:** S5 (compiler feedback corrects over-labelling) and R2 (revision changes Correct to Syntax, demonstrating a regression). S3 is **not a core case**: Pyright reports a float/int problem, while the oracle observes `IndexError`; both predictions remain exact-wrong and flagged. At most, state this as *class-level label adoption* with that explicit mismatch, not as recovery of a previously missed failure.

### 5.2 Evidence format for each code vignette

A genuine case vignette should supply or reference: (a) benchmark task and code excerpt; (b) failing or passing evidence under the reference harness; (c) exact compiler or Pyright diagnostic, including namespace/context if relevant; (d) before/after labels or initial/final code; (e) the **specific proposition illustrated**; and (f) what it does not establish. If one field is missing, do not invent it.

**Make cases argumentative:** Place the case immediately after the quantitative finding it helps explain, and articulate the contrast. For example, use S4 when explaining false alerts conditioned on a Pyright warning, and R3 when explaining why static-clean final code can still fail functional tests. Do not append a gallery of case summaries after all quantitative figures.

**Code quotation constraints:** Keep original code unchanged. You may shorten a faithful excerpt using explicit ellipses; never fix indentation, import symbols, comments, or algorithms to make the example executable. If a snippet's namespace is supplied by the benchmark wrapper, say so. Avoid pasting raw JSON model output in a two-column article unless a short fragment is necessary for the claim.

Suggested minimal main-text coverage: **S1 + S4 + R3**, with **R1 or R2** for a positive/negative revision contrast and **S2** when explaining multi-label diagnostic persistence. The approved handoff includes five core cases; editorial space may justify moving one or two to supplementary material, but not dropping qualitative evidence entirely.

## 6. Tables and figures: publication-focused plan

Select visual elements by **the argument they establish**. Do not force every suggested display into the paper if a table already makes the same point. The default for a compact SQJ RQ3 is **two main tables, one analytical figure, and a concise qualitative code/table panel**, with optional supplementary details.

### 6.1 Table A: Standalone coverage and limited complementarity

**Evidence:** `tables/V03-tool-scopes.csv` and `tables/V03-combination-aggregates.csv`.

Main-text choice: table with the 1,243-candidate test metrics for compilation and Pyright (TP, FP, FN, precision, recall) plus a brief comparison of SLM-only and OR/AND metrics, either as a second compact panel or in prose. Do not silently put mean per-detector values alongside candidate-level tool counts without naming their units.

Possible caption function: *Detection by isolated static tools on the held-out test candidates and offline combination with fixed model predictions. Tool coverage and averaged decision-rule coverage are distinct measurements.*

Show the OR finding even if negative; it directly answers complementarity.

### 6.2 Figure B: Feedback shifts the balance of decisions

**Evidence:** `tables/V01-denominators.csv`, `tables/V01-per-detector.csv`; use the validated final counts in Section 3.3.

Recommended graphical approach: small-multiple or paired horizontal bars that visually separate **exact corrections versus exact regressions** from **new versus withdrawn alerts**. If combining in one figure, use separate panels with unmistakable labels and denominator notes. An alternative is a diverging per-detector plot of exact-change (20 rows) highlighting the +6.4/-25.3 pp extremes; this may be better if model heterogeneity is a major claim.

**Do not:** draw a single stacked bar where exact-set changes and binary-alert changes are parts of the same total; they count different events. Do not plot 24,860 as valid paired results.

### 6.3 Table or figure C: Conditional evidence

**Evidence:** `tables/V02-conditional-corrected.csv`.

A compact table or four-row contrast panel showing **170/1**, **49/8**, **1/136**, **9/83** with each row's *pair count*, static state, and reference state. Do not turn pooled counts into probabilities for independent programs or a causal response rate. If prose communicates all four contrasts without clutter, a supplementary table is acceptable, but the manuscript must address the evidence-quality association directly.

### 6.4 Table D: Revision transitions and cycles

**Evidence:** `tables/V05-revision-cohorts.csv`, `tables/V05-transition-checks.csv`, and validated bootstrap output.

Required columns: protocol, **evaluable** runs, task count, failing-to-correct, correct-to-failing, net change, task-clustered CI, and optional mean cycles. Distinguish attempted counts separately in a note. The model-specific negative case may appear in prose or a compact supplementary table.

Do not compare direct/agentic/hosted as if they were controlled interventions on identical cohorts. Do not use their cycle counts to claim speed or inference-cost savings.

### 6.5 Qualitative panel E

**Evidence:** `tables/V04-case-audit.csv` and verified case Markdown files.

Preferred format is **one concise case table** (task, observable defect, static evidence, model/revision transition, limitation), supported by at most one or two short code listings at points where the code makes the inference clear. A code listing that does not add insight beyond the case table is redundant. S4 and R3 are strong complements because they demonstrate different failure mechanisms.

### 6.6 Presentational rules

- PDF, SVG converted appropriately for LaTeX, or native TikZ/PGFPlots for vector graphics. No screenshots of tables, blurry raster plots, or decorative images.
- Every axis must show units, and every denominator must be identifiable. Label whether points are candidate-level, detector-candidate pairs, or model-task runs.
- Use colorblind-safe contrast with text and/or patterns. Preserve print legibility in the journal's column width.
- Use descriptive but neutral captions. Captions state what is counted, compared, and conditioned upon; claims belong primarily in the prose.
- Supply labels and references for every new table/figure. No orphaned figures, no duplicated labels, and no fake significance stars.
- Tables and plot data must be **formatting-only transformations of validated CSVs**. Do not compute new datasets, search for alternative subgroup thresholds, or derive new estimates under the guise of figure preparation.
- Keep numerical precision consistent across text, tables and figures. Specify percentage points (`pp`) for differences between percentages.

## 7. Argumentative scientific writing rules

Apply the `argumentative-results-writing` skill, but preserve the substantive conclusions above. Every paragraph with an empirical claim should contribute at least one of these functions: distinguish competing measurements, justify an interpretation, expose a trade-off, explain a selected case, qualify an inference, or advance the RQ answer.

### 7.1 Start from a finding, not an asset

**Weak, expository:** “Table 9 shows the performance of Pyright and compilation. Pyright has 8.9% runtime recall, while compilation reaches 100% syntax recall. Figure 6 shows the feedback results.”

**Better rhetorical direction (illustrative, not copy-ready prose):** “The two static signals offer very different coverage: compilation flags every recorded Syntax case, whereas Pyright identifies only a small fraction of Runtime failures. Because simple alert union adds little recall beyond the model decisions, the mere availability of independent diagnostics does not establish substantially greater coverage.” Attach the validated numbers and precise qualifier about the composite Syntax label.

**Weak, speculative:** “The models become overconfident in Pyright and therefore suppress their internal knowledge.”

**Better:** “When a runtime failure has no Pyright diagnostic, 83 paired decisions regress compared with nine corrections. This association indicates a risk in using the absence of a static warning as reassuring evidence; it does not reveal an internal decision mechanism.”

### 7.2 Avoid five kinds of unsupported argument

1. **Metric substitution:** higher alert recall is not equal to higher exact-set accuracy; syntax parent recall is not purely grammar detection.
2. **Unit substitution:** 24,835 paired judgments are not independent code samples; revision improvements are not measured over all 563 tasks.
3. **Causal substitution:** an initial-to-final revision difference is not the isolated effect of Pyright.
4. **Oracle substitution:** passing the test suite means passing those tests; it does not establish universal correctness.
5. **Illustration substitution:** one convincing code excerpt shows how a phenomenon occurred, not its prevalence.

### 7.3 Tone and structure

- Use concise, concrete academic English. Prefer verbs such as *identified, flagged, changed, persisted, introduced, regressed, passed* over abstract combinations such as *leverages synergies* or *enhances holistic reliability*.
- Do **not** use em dashes in manuscript prose or figure captions.
- Avoid templated paragraph endings: “These results underscore the importance of ...”, “Taken together, these findings highlight ...”, or “This demonstrates the transformative potential ...” unless the claim is narrow and evidence-backed.
- Never produce one paragraph per model or one paragraph per table. Use a small number of contrasts that explain the overall pattern.
- Incorporate qualifying details where they limit the interpretation, without repeatedly re-explaining the full Methodology.
- Do not mention old drafts, obsolete data, updates, audit corrections, previous temperatures, or the workstream process anywhere in the manuscript.
- Keep all citations to prior literature accurate if used, with Dolcetti et al. as possible context for tool-assisted code generation and repair, not as evidence for **our** numerical findings. The bulk of RQ3 should cite our own figures and tables.
- Treat writing-quality checker scores as diagnostics only; low AI-detection scores do not validate scientific correctness.

## 8. Planned manuscript structure and boundaries

Recommended LaTeX shape (choose only heading depth compatible with the real template):

```latex
\subsection{RQ3: How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?}
\label{sec:rq3}

% Movement A: standalone tools and limited offline complementarity
% Movement B: paired behavior with and without static feedback
% Movement C: conditional diagnostic quality, cases
% Movement D: iterative revision, trade-offs and bounded RQ answer
```

Optional internal `\subsubsection`s, if the RQ3 section is long enough:

- `Independent Static Evidence and Complementarity`
- `Changes in SLM Judgments with Static Feedback`
- `Iterative Code Revision and Residual Failures`

The conditional diagnostic analysis belongs inside the feedback story (perhaps as a subparagraph), not in a disconnected extra mini-section. Cases should be integrated near the findings they clarify. Avoid bloating the manuscript with four administrative headings that merely mirror the agent structure.

**Section scope:** RQ1 deals with general detection performance; RQ2 deals with specialization; RQ3 deals with **tool signals, their use as feedback, and the revision protocol**. Do not reproduce the RQ1 leaderboard, infer new fine-tuning effects, or move SQJ-wide motivations into RQ3. Use short cross-references only when a previously established result matters.

## 9. Source-to-claim traceability and sign-off

Maintain a **writing evidence ledger** for every nontrivial numerical or qualitative claim:

| Field | Requirement |
|---|---|
| Manuscript paragraph/claim ID | Stable local identifier |
| Exact sentence or claim | What the reader will be asked to believe |
| Source path and row/case ID | Validated file and unique record or table row |
| Unit and denominator | Candidate, detector-candidate pair, or model-task run |
| Main qualifier | Oracle context, missing task, pooled detectors, lack of control, etc. |
| Display reference | Actual figure/table label in the manuscript |
| Status | Verified, explicitly qualified, or blocked |

Writing agents should validate that copied numbers match the frozen source, but must **not rebuild the statistics**. If a row cannot be traced, remove or qualify the claim. The source ledger is not an invitation to perform additional experiments.

## 10. Multi-agent execution plan: maximize safe parallelism

**Total: eight subagents in three waves, with six parallel work packages.** This arrangement achieves broad parallel drafting without concurrent edits to the same LaTeX file.

### Wave 1: six agents concurrently

**W01: Independent tools and complementarity**  
Read final evidence Sections 2-3 and the corresponding validated tables. Draft Movement A as an argumentative Markdown component. Include limited offline OR benefit, FP cost and syntax/runtime semantics. Avoid discussion of feedback prompting. Output `analysis/rq3_writing/W01-static-complementarity.md` with a local claim-source map.

**W02: Paired feedback and model heterogeneity**  
Read final evidence Section 4.1-4.3 and V01 validated tables. Draft Movement B with 24,835 valid pairs, exact corrections/regressions, alert trade-offs and one illustrative cross-model contrast. Distinguish 19 ties and 6 missing responses. Output `analysis/rq3_writing/W02-paired-feedback.md`.

**W03: Conditional diagnostic reliability**  
Read final evidence Section 4.4, V02 validated tables and relevant S1/S2/S4 packets. Draft Movement C, connecting the four conditional contrasts to evidence relevance without suggesting model-internal or causal mechanisms. Output `analysis/rq3_writing/W03-conditional-feedback.md`.

**W04: Iterative revision outcomes**  
Read final evidence Section 5, verified V05 tables and R1/R2/R3 cases. Draft Movement D with the three protocol cohorts, corrections/regressions, 542-task coverage and uncertainty. Explicitly state the absence of iteration-only control. Output `analysis/rq3_writing/W04-iterative-revision.md`.

**W05: Code-case integration and RQ answer options**  
Use only approved case packets and the signed writing handoff. Produce a concise, accurately quoted case-vignette bank for S1, S4, S2, R1 and R3, with suggestions for where each belongs and the qualifier required. Supply a **candidate bounded RQ3 answer paragraph** that does not introduce fresh claims. Do not independently reclassify or reexecute cases. Output `analysis/rq3_writing/W05-case-vignettes-and-answer.md`.

**W06: Display design and formatting**  
Prepare publication-ready LaTeX table snippets and vector figures from the verified CSVs. Produce a display-plan Markdown file identifying which RQ3 claim each visual establishes. Build no more than the displays that add distinct evidence. Do not derive new statistics or change data inclusion. Output under `analysis/rq3_writing/displays/` and `analysis/rq3_writing/W06-display-plan.md`. Put any candidate LaTeX fragments outside the manuscript until integration.

**Isolation:** W01-W06 have read-only access to the manuscript. They own only their respective draft/display files. No agent should edit `main.tex`, section files or shared labels in Wave 1. Writers may exchange short cross-references but should not block on each other's prose.

### Wave 2: W07 scientific and argumentative reviewer

After all Wave 1 outputs exist, W07 must:

1. Read the six work products and the validated evidence/handoff.
2. Identify repeated arguments, incompatible denominators, claims stronger than the evidence, and missing limitations.
3. Check that offline combination, paired feedback, and revision remain clearly separate.
4. Check all five approved case descriptions, particularly S4's oracle namespace, S2's retained Runtime warning, R3's remaining Functional failure, and the limitations of R1.
5. Verify that tables and figures add information rather than restating prose; ensure labels and captions specify units.
6. Produce a single unified paragraph outline and a short issue list tagged `MUST_FIX`, `EDITORIAL`, or `NONBLOCKING`.
7. Never quietly revise the underlying statistics. Unresolvable conflicts require a precise blocker, not an invented correction.

Outputs: `analysis/rq3_writing/W07-scientific-writing-review.md` and `analysis/rq3_writing/W07-unified-outline.md`.

### Wave 3: W08 sole final LaTeX integrator

Only W08 may modify the manuscript, after W07 resolves all `MUST_FIX` issues:

1. Find the real RQ3 section and retain its label/cross-reference conventions. Replace **only RQ3** content.
2. Combine ideas into coherent prose. Do not paste W01-W05 sequentially or preserve redundant introductions.
3. Insert appropriately placed verified tables/figures and concise code evidence. Use existing packages and fonts where possible.
4. Apply the *Software Quality Journal* formatting conventions already established for the project; do not redesign the full template.
5. Compile using the correct engine and project configuration when available. Fix only issues introduced by RQ3 integration. If compilation cannot run due to environment dependencies, document the exact error and perform static LaTeX checks.
6. Ensure every figure/table is referenced, each numeric statement has a source in the writing ledger, and no unrelated section was changed.
7. Report the edited files, output paths, compilation result, outstanding purely editorial choices and the final RQ3 content for author review.

Output `analysis/rq3_writing/W08-integration-report.md`, plus the *real* manuscript `.tex` edit and figure/table assets. Do not create a pretend replacement manuscript in `analysis/` and claim it was integrated; actual LaTeX integration must be verifiable.

### Orchestration failure fallback

If spawning parallel subagents fails with no results, record what failed, then run W01-W06 as **separate sequential work packages** using the same scopes and outputs. W07 then reviews, W08 integrates. Do not repeatedly re-launch a known failing fan-out and do not misrepresent sequential work as independent parallel validation. The numerical analyses have already undergone independent verification, so writer subagents are for drafting and reviewing, **not for statistical replication**.

## 11. Deliverable layout

Use the actual project paths; suggested writing-only workspace:

```text
analysis/rq3_writing/
  W01-static-complementarity.md
  W02-paired-feedback.md
  W03-conditional-feedback.md
  W04-iterative-revision.md
  W05-case-vignettes-and-answer.md
  W06-display-plan.md
  W07-scientific-writing-review.md
  W07-unified-outline.md
  W08-integration-report.md
  RQ3-unified-draft.md
  RQ3-writing-evidence-ledger.csv
  displays/
    ... validated-data tables and vector figures ...
```

Only the final integrator edits the existing `.tex` RQ3 section and installs selected displays into the manuscript's actual figure/table directory. Keep source tables and evidence dossier untouched. A separate Markdown draft is an intermediate artifact, not the final publication file.

## 12. Final publication acceptance gates

### Scientific fidelity

- [ ] RQ3 uses exactly the research question agreed in the manuscript.
- [ ] Three settings and their different units are explicit and never conflated.
- [ ] Held-out tool table is 1,243 candidates: compile 17/17, Pyright 7/79, 20 Pyright false alerts.
- [ ] Syntax is explicitly composite; no unstable grammar/contract rate is published.
- [ ] Runtime exception versus timeout distinction is accurately qualified.
- [ ] Offline OR recall 0.712 to 0.722 with additional FP, not presented as a feedback or deployment trial.
- [ ] Paired analysis uses **24,835 valid**, not 24,860 as a paired denominator.
- [ ] Paired exact transitions are 1,631 corrected versus 1,896 regressed; average exact -1.07 pp and alert recall +5.15 pp.
- [ ] Conditional cells and their 333/170/1, 140/49/8, 320/1/136 and 1,435/9/83 numbers match the final validated table.
- [ ] Revision eligible counts are 5,962 / 5,957 / 1,084 across 542 tasks, not 563 tasks.
- [ ] Revision intervals are task-clustered and attached to the correct protocol.
- [ ] No claim of isolated static-feedback causality in iterative revision.
- [ ] Every reproduced qualitative case matches its verified packet, including the oracle namespace and the original code.

### Argumentation and writing quality

- [ ] Every substantive paragraph explains an evidence-backed distinction or advances the answer to RQ3.
- [ ] The limited/negative offline complementarity result is not suppressed.
- [ ] Both corrections and regressions are discussed, with the correct metric and cohort.
- [ ] Cases S4 and R3 challenge over-simple narratives about static diagnostics.
- [ ] The conclusion is bounded to this experimental corpus and setup.
- [ ] No excessive repetition of RQ1/RQ2, no speculative internal model psychology, no generic closing claims.
- [ ] No em dashes in manuscript prose and captions.

### Presentation and engineering

- [ ] Verified data sources support every display; no new statistics are estimated by plotting scripts.
- [ ] No chart confuses program counts with detector-candidate comparisons.
- [ ] Vector figures are readable at target column width and labeled unambiguously.
- [ ] LaTeX labels are unique; all floats, citations and listings are referenced.
- [ ] Only RQ3 and new directly supporting assets were modified.
- [ ] LaTeX compiles or a precise build blocker is reported.
- [ ] The writing evidence ledger and an integration report were produced.

## 13. Required response from the writing agent

Return a concise status with: whether Wave 1 was actually parallel or fallback sequential; the final RQ3 argument in **three or four short substantive sentences**; which validated tables, figures and cases were included; the exact `.tex` file changed; compile result; and any *editorial* issue requiring the author's decision.

Do not launch another exploration cycle. Do not continue into the conclusion, abstract, RQ1 or RQ2. **Stop after writing and integrating RQ3, pending author review.**
