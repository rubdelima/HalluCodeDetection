# HalluCodeDetection — Execute RQ1 writing with seven coordinated subagents

**Execution prompt for a local coding/writing agent.** Run the work. Do not respond with a hypothetical plan, and do not begin by asking the researcher questions already answered in the artifacts. Use seven subagents if your harness supports them; if it does not, execute the same seven roles as isolated work units with the same review and merge boundaries, and disclose the limitation. Write all manuscript prose in **English**. Use Markdown for independent drafts and LaTeX for the final manuscript integration.

**Target article:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*.

**Target venue:** *Software Quality Journal*, special issue *Artificial Intelligence and Agentic-Based Automation for Software Testing*.

**RQ1:** *How reliably can small language models detect different types of failures in AI-generated code?*

**Primary goal:** Produce a scientifically rigorous, argumentative RQ1 section, supported by independently verified quantitative evidence and observed code-level cases. It must answer the research question rather than narrate tables. After independent Markdown drafts, ONE designated integration agent must insert the finished section into the appropriate `.tex` source, produce and reference only the visuals that earn a place, and attempt to compile the manuscript. Do not rewrite Methodology, Experimental Setup, RQ2, RQ3, or the entire paper.

---

## 0. Decisions already made by the researcher. Do not reopen them.

1. The paper describes **one coherent study**, not a chronology of changes, repairs, reruns or former manuscripts. No discussion of obsolete scores, former model variants, past data versions, or who changed what. Never insert such historical narration into RQ1.
2. The code used for the specialization training was generated at temperature **1.0**. This is accepted; it is not itself a methodological defect and does not call for retraining. RQ1 does **not** need a paragraph about temperatures. If you find an inaccurate global setup claim elsewhere, document the inconsistency for the author without rewriting other sections or falsely asserting that all generations used 0.0. Detector inference temperature should be verified from the actual setup if relevant.
3. The test corpus and training design remain: **563 EvalPlus tasks**, **6,193 generated candidate solutions**, **18,579 rationale records**. The task-disjoint train/validation/test split is **366/84/113 tasks**. RQ1's detection test population is **1,243 candidate solutions across 113 held-out tasks**. Confirm the actual files before printing any figure or number.
4. There are **three error labels**, `syntax`, `runtime` and `functional`, plus `correct`. This is a **multilabel** classification task: Runtime and Functional can co-occur across tests for the same candidate. `correct` means passing the available EvalPlus tests, not proof of correctness.
5. **Operational Syntax** includes Python grammar failures and output-contract violations. An original model response with no usable code, or a response that violates the required output contract, may be labeled Syntax, even if Python code can be recovered. Treat a **generator**'s empty/noncompliant answer as Syntax/Contract Mismatch under the labeling protocol, not as an absent **detector** judgment. Do not automatically equate Contract Mismatch with invalid Python grammar. Do not silently reassign reference labels.
6. **Operational Runtime** includes observed exceptions and timeout-based performance failures. The **30-second** timeout applies per execution **process launched by the harness**. A timeout alone is not proof of a particular algorithmic-complexity cause.
7. Code extraction may remove fences, preamble/prose and reconstruct the required body from a completion, but must not invent a missing function, fix indentation, close strings, or repair a generator's Python grammar. See actual records and parser code before characterizing a case.
8. The intended detector input is the task specification plus candidate code, without execution-derived reference labels, expected outputs or exceptions. **Important audit finding:** the persisted detector prompt appears to use the *raw* candidate code while the oracle uses *normalized/extracted* code. Verify actual data flow in `src/evaluations/run.py` and extraction code. Do not simply repeat an older guide's claim that detector inputs were normalized if the implementation contradicts it. Do not claim the detector saw ground-truth execution traces.
9. The exact hosted model is **`mimo-v2.6-flash`**. Do not introduce a retired identifier, use historical MiMo results or infer parameter counts from the name. Likewise, use model IDs in the frozen current manifest.
10. General-purpose models are the focus of RQ1. **Four fine-tuned detectors belong to RQ2**; Pyright, static-analysis feedback and iterative repair belong to RQ3. No additional model inference, teacher generation, fine-tuning, code repair or new experiment is authorized. Recalculation, analytical plots and non-destructive case verification from existing data are allowed.
11. Do not use **em dashes** or **en dashes as prose punctuation** in the English manuscript. Avoid repeated generic formulae, padding, claims of novelty not demonstrated, and decorative concluding sentences.

## 1. Authoritative materials and conflict-resolution order

Locate and read these materials **before** drafting. If a path differs, search the repository instead of pretending it was read.

**Current evidence, highest priority for RQ1 numbers and cases:**

- `analysis/rq1_evidence_investigation/rq1-final-investigation-report.md`
- `analysis/rq1_evidence_investigation/rq1-methods-and-denominators.md`
- `analysis/rq1_evidence_investigation/rq1-unresolved-questions.md`
- `analysis/rq1_evidence_investigation/provenance/DETECTOR-MANIFEST.csv`
- `analysis/rq1_evidence_investigation/provenance/canonical_rq1_candidates.csv`
- `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv`
- `analysis/rq1_evidence_investigation/reliability/A04-detector-overall.csv`
- `analysis/rq1_evidence_investigation/reliability/A04-detector-per-class.csv`
- `analysis/rq1_evidence_investigation/reliability/A04-confusion-counts.csv`
- `analysis/rq1_evidence_investigation/risk/A05-alert-risk.csv`
- `analysis/rq1_evidence_investigation/risk/A05-false-alarm-by-type.csv`
- `analysis/rq1_evidence_investigation/consensus/A06-consensus-distribution.csv`
- `analysis/rq1_evidence_investigation/consensus/A06-shared-blindspots.csv`
- `analysis/rq1_evidence_investigation/cases/A07-case-analysis.md`
- `analysis/rq1_evidence_investigation/cases/A07-selection-audit.md`
- `analysis/rq1_evidence_investigation/cases/evidence/C01__*` through `C07__*`
- `analysis/rq1_evidence_investigation/self_detection/A08-self-detection.csv`
- `analysis/rq1_evidence_investigation/self_detection/A08-matched-self-vs-other.csv`
- `analysis/rq1_evidence_investigation/verification/A09-independent-metric-audit.md`
- `analysis/rq1_evidence_investigation/verification/A09-confidence-intervals.csv`
- `analysis/rq1_evidence_investigation/verification/A09-validity-risks.md`
- `analysis/rq1_evidence_investigation/synthesis/A10-finding-ledger.csv`
- `analysis/rq1_evidence_investigation/synthesis/A10-argument-map.md`
- `analysis/rq1_evidence_investigation/synthesis/A10-section-outline.md`
- `analysis/rq1_evidence_investigation/synthesis/A10-visual-plan.md`

**Method/protocol truth:** actual source code, persisted records and verified configuration in the repository; resolve disagreements between prose and implementation by checking the evidence and recording a caveat. Do not silently change reference classifications.

**Writing/reference guidance, if present in the workspace:** `01-research-strategy.md`, `02-sqj-writing-guide.md`, `04-methodology-guide.md`, `05-experimental-setup-guide.md`, `06-results-argumentation-guide.md`, the journal's LaTeX source and bibliography. The manuscript's existing `.tex` supplies the integration location, prose context, citation conventions, labels and figure paths. The prior manuscript PDF is **structural context only**, not numerical ground truth.

**Conflict rule:** canonical current data + independent A09 recomputation overrule older narrative numbers; the official corpus and current source code overrule a speculative case explanation; the researcher's decisions above overrule unapproved draft restructuring. If evidence remains ambiguous, qualify or omit the claim and add it to `RQ1_OPEN_POINTS.md`.

**Known traps to check explicitly:**

- The frozen manifest contains **20 detector conditions**: **14 general-purpose SLMs**, **2 larger hosted comparison models**, **4 fine-tuned detectors**. Earlier aggregate reports often call the first 16 conditions the "general-purpose roster". The RQ1 **primary** comparative table must clearly distinguish the **14 SLMs** from the **2 hosted comparator** rows; never report the 16 as 16 SLMs. Keep 4 fine-tuned rows out of RQ1 results.
- **Three rationale replicas are not three independent candidate programs.** Candidate identity is `(task, generated code, generator)`; candidate-level per-label majority over three repeated detection judgments is the primary point estimate. The correct analysis unit for descriptive comparisons is **1,243 candidates**, and bootstrap intervals must cluster by the **113 tasks**. Use the same aggregation rule for all labels and binary-alert metrics. Present replica instability only if it materially adds to RQ1.
- The always-`{correct}` rule has **900/1,243 = 72.41% exact-set accuracy**, but its **four-label macro-F1 is ~0.2100**, **not 0.25**. The 0.25 value was an arithmetic error in a prose report; recompute rather than quote it. A majority-class reference is a warning about imbalance, not a competent detector.
- **11/14** general-purpose SLMs, not "12/16 SLMs", are below the trivial exact-set accuracy. The **12/16** number includes the two hosted comparison models. Verify both from the manifest and A04 before using.
- Claims about the highest-ranked models must be scoped to the chosen roster. Muse vs DeepSeek refers to the **16-condition** comparison; if comparing the **14 SLMs** only, the runner-up and the paired confidence interval change. **Never transfer the Muse-vs-DeepSeek +3.46 pp confidence interval to Muse-vs-GPT-OSS** without recomputation.
- A04 and A05 use subtly different orderings of the three-replica reduction for binary alerts. **Use A04's per-label majority first, then binary-any-failure derived from that set**. Either recalculate A05 quantities under that rule or label them as a different estimand and keep them out of shared prose.
- Avoid the unverified Syntax subtype split `14 grammar/3 recoverable` as a definitive statement. Case **C01** includes an actually reproduced `SyntaxError: 'return' outside function`, despite a conflicting earlier subtype sheet. Keep **Syntax total = 17** for the test set; make the grammar/contract split only after evidence-supported reconciliation, or omit the split.
- **Timeout = 17 among 79 Runtime-positive test candidates**; some cases have simultaneous Functional + Runtime labels. Removing timeout changes the estimand and denominator to 62, it does not merely remove noise. Make this distinction explicit if giving a sensitivity result.
- The oracle can differ from official EvalPlus semantics in some MBPP set-equivalence cases. Avoid unqualified universal statements about oracle fidelity. If the impact is not established, report it as a bounded unresolved validity issue, not as an invented error count.
- Case studies are outcome-selected: use them to illustrate observed mechanisms, not to infer population prevalence. Detector explanations may be wrong or post hoc; judge mechanisms from source, input, output and test records.

## 2. Mandatory parallel orchestration: 7 agents, 3 waves

**Coordinator:** You coordinate roles but are **not** an eighth subagent. Launch **agents W01 through W06 concurrently**, each with access to the shared frozen evidence. Every writer owns only its own Markdown files in `analysis/rq1_writing/`. No agent W01–W06 edits LaTeX, figures used by the manuscript, BibTeX or other agents' files. All writers must deliver a draft with evidence pointers and reviewable quantitative statements, not loose notes.

**Cross-review:** As soon as all six Markdown drafts exist, run a short **mutual review**: W01 checks W03, W02 checks W04, W03 checks W05, W04 checks W06, W05 checks W01, W06 checks W02. Append comments to each agent's separate `review-Wxx.md`, do not overwrite another writer's draft. If your harness cannot retain the agents, the coordinator executes those checks in a reproducible pass. Resolve disagreements using the sources and A09, without adding a new empirical experiment.

**Final integration:** Only after W01–W06 finish and reviews are reconciled, **launch W07** as the single owner of manuscript TeX editing and the final scientific narrative. Do not start W07 prematurely. W07 may merge or shorten draft subsections and must avoid six repetitive subheadings if four thematic movements communicate the evidence better.

### W01: Cohort, failure landscape, and the misleading accuracy floor

Write `analysis/rq1_writing/W01-cohort-and-baseline.md` (roughly 250–350 draft words) plus `W01-evidence-ledger.csv`.

- Confirm 113 held-out tasks, 1,243 generated candidates, 11 source generators, 900 reference-correct, 343 reference-failing; class supports and co-occurrences. Keep full-corpus 563/6,193 as setup context only. Preserve the distinction between candidates and three replicas.
- Compute or verify the trivial always-correct exact-set accuracy (72.41%) and correct macro-F1 (~0.2100). Compare **14 SLM** outcomes against the floor, separately mark 2 hosted comparators.
- Explain why a high exact-set score can result from predicting Correct on an imbalanced dataset and why detection sensitivity must be assessed separately. Do not imply exact-set accuracy is meaningless; explain what it measures.
- Discuss the Syntax/Contract Mismatch and Runtime/Timeout operational categories only enough to frame the evaluation. Generated nonresponses that were labeled Syntax remain in Syntax. Count them by test/full corpus **only if the records support the denominator**.
- Proposed textual function: **establish the standard a genuinely useful detector must exceed**, not rank the code generators.
- Source: `A03-*`, `canonical_rq1_candidates.csv`, `A04-detector-overall.csv`, `A09`.

### W02: Recognition by failure type and diagnostic specificity

Write `analysis/rq1_writing/W02-per-class-detection.md` (roughly 280–400 words) plus evidence ledger.

- Verify per-class TP/FP/FN/TN, Precision/Recall/F1, supports, and 14-SLM-specific range/median for Syntax, Runtime, Functional and Correct. Hosted models appear only as explicitly separated comparison evidence.
- Evaluate Runtime's likely difficulty in **naming the correct class** and distinguish: (a) no failure alert, (b) failure detected but attributed to Functional or another type, and (c) correct Runtime label. Some runtime class positives coexist with Functional.
- Audit **32/79 Runtime cases named Runtime by none of the original 16** and check whether the same count holds for 14 SLMs; do not call them "all accepted as Correct". Check the counts for Functional contrast and Syntax sparsity rather than repeating A10 uncritically.
- Interpret 17 timeouts within Runtime as a measurement property, not uniformly slow algorithms. When helpful, report a clearly qualified exception-only sensitivity (79 to 62).
- Explain how a rare Syntax support (17 candidates) makes precision/recall unstable. Do not turn the unresolved grammar/contract subtype split into a definitive result.
- Proposed argumentative function: **show that recognizing the existence of a defect differs from identifying the failure mechanism**.
- Source: `A04-detector-per-class.csv`, `A06-*`, `A09-sensitivity-analyses.csv`.

### W03: False alarms, incorrect clearance and practical diagnostic trade-offs

Write `analysis/rq1_writing/W03-risk-and-tradeoffs.md` (roughly 280–400 words) plus evidence ledger.

- Compute the **14-SLM** primary any-failure Precision, Recall, FPR, FNR and TP/FP/TN/FN, plus a clearly labeled secondary 16-condition comparison if informative.
- Separate the **two failure modes**: reference-approved candidate gets an unsupported alarm versus reference-failing candidate gets only `{correct}`. Keep denominator detector–candidate judgments distinct from candidate counts. For matched candidates, explain why repeated votes across detectors do not create independent programs.
- Check rates for errors given the **wrong type** versus errors released without an alert; do not claim Functional prediction on a Runtime case means no detection at all.
- Identify meaningful trade-off examples and nontrivial contrast: high recall can result from signaling almost everything; high precision can coexist with missed defects. Choose pairs that share the same cohort, unit and metric definitions.
- Use the output of **A04**, not A05's incompatible binary-replica reduction. Correct any pooled estimates for the 14-SLM selection before writing.
- Proposed argumentative function: **explain the diagnostic risk in using these signals for automated validation**, without inventing developer-hours, deployment harm or causal impact.
- Sources: `A04`, `A05` (with cross-check), `A09`.

### W04: Shared blind spots and agreement patterns

Write `analysis/rq1_writing/W04-consensus-and-blindspots.md` (roughly 280–380 words) plus evidence ledger.

- Compute for each observed reference error type the per-candidate number `k` of 14 SLMs that assigned the correct class. Where relevant, show comparison against the 16-general-detector consensus **without mixing denominators**.
- Distinguish class-specific consensus (e.g., none names Runtime) from no-alert consensus (everyone releases the program). **A class miss is not necessarily a failure to recognize any defect.**
- Look for task concentration of shared blind spots, but avoid claims of causation from task frequency. Use the task-clustered structure in all uncertainty statements.
- Select the strongest 1–2 representative candidate IDs for W05 to examine, preferably C02 (Runtime misdiagnosed) and C03 (a compound failure that all clear), with all source pointers and roster counts.
- Propose a single meaningful visualization: a k/N or none/some/all coverage figure for Runtime versus Functional (and Syntax if useful). Generate data+plot spec in Markdown or a local draft plot script only; do not modify final figure paths.
- Proposed argumentative function: **demonstrate patterns that a per-model leaderboard cannot reveal**.
- Sources: `A06-*`, `canonical_rq1_rows.csv`, `A09`, `A07`.

### W05: Qualitative investigation of code-level mechanisms

Write `analysis/rq1_writing/W05-qualitative-cases.md` (roughly 350–500 words) plus `W05-case-evidence.md`.

- Read the full seven cases `C01`–`C07`, their original task, source/normalized code, oracle evidence and persisted detector response excerpts. Do not use a case from memory or a summary alone.
- Choose **four to six complementary cases** that jointly explain false clearance, wrong failure type, false alarm, shared misses, self-detection when relevant, and a successful counterexample. The final TeX may use fewer cases if space is limited.
- Strong candidates: **C02** (`Mbpp/780`, 3-tuples unpacked as 2-tuples, `ValueError`, Runtime not identified by 16); **C04** (`HumanEval/103`, reference passes 951/951 available tests but all 20 flag an error); **C07** (`HumanEval/108`, consistent detection counterexample); **C01** (`HumanEval/112`, extra top-level `return`, genuine SyntaxError); **C03** (`Mbpp/427`, reference Functional **and** Runtime, output zero-padding and invalid-date exceptions); **C05** (timeout and unobserved failing input; include only with caveat); **C06** (`Mbpp/608`, `factorial(-1)` and failed self-judgment).
- Each selected case must have: `task_id`, generator, candidate key, reference label set, input that reveals the issue if stored, expected and observed results or exception/timeout, diagnostic vote counts for **14 SLMs** and comparators separately, exact file path/line or content hash, concise observed mechanism, and inferential limitation. Include 1–2 exact short Python snippets only if they help explain a mechanism. Preserve exact snippets; no fabricated simplified code misattributed as generated output.
- Important: the original C01 contract-vs-grammar categorization conflicts across A02/A07. Do not call C01 a "recoverable contract mismatch"; the stored code's stray return reproduces Python `SyntaxError`. C03 has **both** Functional and Runtime reference labels. C04's passing all test cases does **not** prove universal semantic correctness.
- Include at least one **counterexample** (C07 or other verified success) to avoid a one-sided case narrative. Describe candidate selection and why it does not estimate population frequencies.
- Proposed argumentative function: **show what the quantitative failure modes look like in executable programs**.
- Sources: `cases/A07-case-analysis.md`, `cases/evidence/Cxx__*`, `cases/A07-selection-audit.md`, raw records if available, `A09`.

### W06: Self-detection and bounded answer to RQ1

Write `analysis/rq1_writing/W06-self-detection-and-answer.md` (roughly 280–400 words) plus evidence ledger.

- Verify the **11 locally matched generator/detector pairs** and compare each generator's judgments of its own candidate programs against the **10 other local detectors on the exact same candidates**. The hosted comparison models do not have matched self-detection in these records.
- Verify 343 own failing candidates, 218/343 any-failure alerts (63.6%), 161/343 exact labels (46.9%), and the correct paired self-vs-peer difference and interval **from the independent A09 implementation**. Check pooled rate rounding and avoid reporting inconsistent values across A08 and A09.
- Distinguish alert propensity from self-assessment ability; a high rate of flagging own failures can coexist with frequent false alarms. Do not claim the model "knows" or "doesn't know" its error. If demonstrating the point qualitatively, use C06 with code and stored prediction details.
- Draft a **bounded RQ1 answer** summarizing verified patterns across all previous workstreams, explicitly conditioned on this benchmark, these detectors and this task distribution; it must be editable by W07 as new evidence is reconciled.
- Proposed argumentative function: **test whether checking one's own output offers a measurable advantage, and close RQ1 without over-generalization**.
- Sources: `A08-*`, `A09-*`, `A07/C06`, `A10-finding-ledger.csv`.

### W07: Scientific editor, figures, and the ONLY LaTeX integrator

Launch **after** W01–W06 and cross-review. W07 **must edit the real LaTeX source** of the RQ1 subsection, rather than only producing another outline or an unattached TeX snippet.

**Responsibilities:**

1. Locate the manuscript entrypoint, included section files, current RQ1 text, any figure/table labels, bibliography style, and compilable engine. Read adjacent RQ2/RQ3 text to avoid duplicate results or incoherent transitions. Avoid modifying non-RQ1 scientific content.
2. Create `analysis/rq1_writing/RQ1-CLAIM-EVIDENCE-LEDGER.md`, extracting a small number of robust claims from the six drafts and corresponding audited numerators, denominators, source tables, case identifiers and limitations. Reject unsupported or contradictory statements. Document whether the main roster is 14 SLMs and exactly where 2 hosted comparators are used.
3. Compose the RQ1 section as a **coherent scientific argument**, not six stitched miniature reports. A sensible final flow is: (i) class imbalance and limitations of aggregate accuracy, (ii) per-class diagnosis and false-alarm/missed-failure trade-offs, (iii) shared blind spots with qualitative cases/counterexample, (iv) self-detection; finish with a specific answer to RQ1. Use at most **four thematic subsubsections** if headings aid navigation; fewer is fine. Preserve the existing `\label` of RQ1 whenever possible.
4. Select visuals by **argumentative necessity**, not by predeclared quota. Default budget: one compact **performance/alert-risk table**, up to **two substantive figures** (e.g., Precision–Recall or FPR–Recall trade-off; per-class consensus/blind spots), and one **compact qualitative case table** or one short `lstlisting`/`minted`-free code snippet. Self-detection can be summarized in prose/table or supplementary figure if it adds distinct evidence. Don't repeat the same comparison in three visuals.
5. Generate any actual figures from the canonical CSVs with reproducible scripts in `analysis/rq1_writing/plots/`. Place manuscript-ready vector PDF/SVG or equivalent where the project expects them. Captions must disclose unit, denominator, roster and the essential metric definition. Do not fake, approximate or aesthetically smooth any data. Make figures legible in grayscale, with readable text at final column width. Include the source script path in the build report.
6. Insert tables and figures into the real TeX using the paper's existing packages and conventions; do not add a new package unless needed and justified. Use `\label{...}` and `\ref{...}`; don't hardcode numbers. Keep the code examples short and escaped/compilable. No en/em dashes used as manuscript sentence punctuation.
7. Perform scientific style editing: claim → evidence → interpretation and limits; contrast cases; preserve real methodological distinctions; no generic closing paragraph; no hype and no causal mechanism inference from classification labels alone. Figures are cited when they help prove a claim, not introduced with a paragraph that merely lists all their cells.
8. **Check actual numbers a final time** using A04/A09 or a small verification script; check 14 vs 16, exact-set vs any-alert, correct macro-F1 baseline, label co-occurrence, 30-second process timeout and the distinction between data-collection and detector nonresponse. When a confidence interval is borrowed from the 16-condition roster, its comparator must match exactly; otherwise recompute it on 14 SLMs or omit.
9. Attempt compile with the existing project configuration and appropriate TeX engine. Verify cross-references, citations, layout, figure readability and compilation logs. If compilation cannot run because of external packages/fonts, leave complete source and log the blocker honestly. Do not state compilation succeeded unless a PDF was produced.
10. Produce `analysis/rq1_writing/RQ1-WRITING-REPORT.md` detailing modified files, new manuscript figures/tables, compilation status, verified numerical anchors, case traceability and remaining limitations. Produce `RQ1_OPEN_POINTS.md` only for genuinely unresolved scientific/content issues, each with its consequence for text.

**Acceptance criteria:** actual `.tex` edited; six independently authored Markdown blocks exist; evidence ledgers exist; cross-review occurred; 14 general SLMs are identifiable; two larger hosted comparators are separated; four fine-tuned detectors excluded from the RQ1 headline; four possible detector output labels and two operational subtypes respected; at least three verified code cases including a counterexample are connected to quantitative arguments; tables/figures correspond to recomputed values; final RQ answer is bounded; no fabricated measurement or source; compilation attempted and truthfully reported.

---

## 3. Evidence reporting and writing style: mandatory for every subagent

Each Markdown subsection should have exactly these **internal development sections** (they are working metadata, NOT headings to paste into the paper):

- `# Manuscript-ready prose` — fluent academic English, with only the necessary numbers, contrasts and references to specific figure/table concepts.
- `## Claim-to-evidence trace` — each claim mapped to file, column, filter, numerator, denominator, unit, roster, and case if relevant.
- `## Caveats and counterexamples` — qualifications that affect interpretation, not laundry lists of generic threats.
- `## Proposed visual (optional)` — precise visual specification and what claim it demonstrates; no fake data.
- `## Cross-review questions` — only unresolved points that might change a manuscript claim.

**Model of argumentation, not a rigid prose template:** observe a meaningful contrast → cite exact evidence → explain what the contrast does and does not show about code validation → use a verified example/contrast if valuable → advance the RQ answer. Sentence count and order should vary. Do **not** start every paragraph with "Table X shows" or close every paragraph with "These results highlight the importance of...".

**Evidence grammar:** for every reported percentage, provide numerator/denominator or show it in the adjacent referenced table; establish whether the denominator is candidates, detector–candidate pairs, row judgments or tasks. If the manuscript uses compact percentages, the ledger retains full numerators, denominators and paths. Never claim there are 74,580 independent program samples.

**Validity grammar:** state observations at the level justified by EvalPlus and the actual input visibility. `correct` = passed tested behavior. Unobserved faults are not proved absent. A misnamed Runtime error differs from a false clearance. A shared classification may reflect similar heuristics, not independent verification. A bootstrap CI on tasks is not a causal result. An illustrative case is not a population estimate.

**Comparative grammar:** SLM headliners use 14 general-purpose SLMs. The two larger hosted models appear as explicitly marked comparators, not as SLMs. A separate 16-condition computation may be used for sensitivity or additional context. Fine-tuned models (4) belong to RQ2 and must not contaminate RQ1 aggregate denominators or rankings.

**Use original model identifiers:** e.g., `mimo-v2.6-flash`, `muse-glimmer:30b`, `gpt-oss:20b`, `deepseek-v4.1-flash` only when present in current manifest, respecting hosted/SLM distinction. No unverified model parameter sizes.

**Do not add**: speculation about what a model "thought"; claims that all errors are syntax grammar errors; claims of cause without controls; imagined costs; agentic software-testing deployments; statistical significance from a post-hoc interval touching zero; results about static-analysis feedback; training improvements; rewritten numbers from an older PDF; or a chronology of corrections.

---

## 4. Required outputs and handoff

Write under `analysis/rq1_writing/`:

```text
W01-cohort-and-baseline.md
W02-per-class-detection.md
W03-risk-and-tradeoffs.md
W04-consensus-and-blindspots.md
W05-qualitative-cases.md
W05-case-evidence.md
W06-self-detection-and-answer.md
W01-evidence-ledger.csv ... W06-evidence-ledger.csv
review-W01.md ... review-W06.md
RQ1-CLAIM-EVIDENCE-LEDGER.md
RQ1-WRITING-REPORT.md
RQ1_OPEN_POINTS.md                       # only if substantive issues remain
plots/                                    # plotting source, data and optional plots
```

**Plus the edited original manuscript `.tex` file** with RQ1's finished section, all referenced plots/tables at valid paths, and compilation output/PDF if available. The coordinator's final response must report the **actual changed `.tex` path**, the number of created plots/tables, verified manuscript word count, compile status, and a short list of unresolved content blockers (if any). Do not claim success based only on Markdown draft generation.

## 5. Efficiency, sequencing, and protection of the project

- **First 5 minutes:** inspect the frozen manifest, candidate data columns, final report, A09 audit and current TeX structure. Share a one-page `analysis/rq1_writing/RQ1-SOURCE-CONTRACT.md` with all six writers: roster definitions, canonical aggregation, class supports, caveats and naming. This avoids six conflicting baselines.
- **Wave 1:** W01–W06 concurrently, writing to isolated files. Ask each to verify only its domain rather than rerunning A01–A10. Reuse existing audited CSVs and case proofs. No unnecessary network calls or model inference.
- **Wave 2:** short cross-review, resolve contradictions and consolidate the claim ledger; material conflicts first, cosmetic edits later.
- **Wave 3:** W07 edits TeX, creates the minimum relevant figures, and compiles. The coordinator checks output paths and git diff.
- Never delete or overwrite the original evidence, raw experiments, prior Manuscript source, or any other RQ. Keep edits narrowly scoped. No automatic git commit or push. If a subagent cannot access an input, state it and proceed only where evidence suffices.
- If a figure/table cannot be verified, **omit it rather than substitute invented values**. If one subtype count is unresolved, write the verified parent-class result and record the subtype limitation. Do not stall manuscript writing over a minor ancillary uncertainty.

**Start now:** locate the evidence and TeX source, create the shared source contract, dispatch W01–W06 in parallel, execute the cross-review, then dispatch W07 to integrate and compile RQ1. Return the actual file paths and scientific findings, not merely a proposal.
