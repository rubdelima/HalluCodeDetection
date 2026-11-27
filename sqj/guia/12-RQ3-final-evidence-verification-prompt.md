# HalluCodeDetection — RQ3 FINAL Evidence Verification and Writing Handoff

**Send to:** EXPLORATION AGENT ONLY  
**Phase:** Final, bounded scientific verification before author review and manuscript writing  
**Language of all artifacts:** English  
**Outputs:** Evidence, reconciled tables, verified cases, and writing handoff. **No manuscript prose.**

## The task

Read this prompt completely and execute **one final verification pass** over the existing RQ3 evidence dossier. This is **not** a new RQ3 investigation, another ten-workstream run, or a request to write the Results section. There has already been a substantial exploration and independent audit. Your mission is to resolve the small set of identified discrepancies, quantify any consequences, publish a single authoritative evidence package for the writing agent, and **stop**.

**RQ3:** *How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?*

The three experimental settings remain distinct:

1. **Standalone tool diagnostics:** Python compilation, Pyright and any ancillary tools for which records exist.
2. **Paired tool-informed detection:** the same detector on the same candidate, without and with the compiler/Pyright feedback block.
3. **Iterative revision:** initial versus final generated code under the existing tool-assisted protocol, with a maximum of five cycles, but **no equivalent iteration-only no-feedback control**.

No changes to research questions, experimental design, inference settings, labeling taxonomy, or archived primary records are authorized.

## 0. Source hierarchy and allowed work

Locate and read, from the repository:

- `analysis/rq3_evidence_investigation/rq3-final-investigation-report.md`
- `analysis/rq3_evidence_investigation/rq3-writing-handoff.md`
- `analysis/rq3_evidence_investigation/rq3-unresolved-questions.md`
- `analysis/rq3_evidence_investigation/README.md` and `DATA_DICTIONARY.md`
- `analysis/rq3_evidence_investigation/validation/RQ3-discrepancies.md`, `RQ3-independent-audit.md` and current corrected statistical tables
- `analysis/rq3_evidence_investigation/tables/` and `synthesis/RQ3-claim-ledger.csv`
- `analysis/rq3_evidence_investigation/feedback/`, `static/`, `complementarity/`, `revision/` and `cases/`
- the original pipeline implementation and stored raw results, **only to resolve a specific discrepancy**
- the finalized RQ1/RQ2 evidence where needed for **consistent key definitions and the Syntax/Contract Mismatch boundary**, not as replacement RQ3 findings.

**Authority:** reproducible primary records + executed code + independently checked counts; then validated tables; then reports/handoffs; lastly the older manuscript for protocol context. Where these sources disagree, report and reconcile the conflict explicitly. Do not silently overwrite prior findings.

**Permitted:** read source files, run small, deterministic scripts on stored records, independent cross-checks, targeted inspection of stored code/diagnostics, and targeted safe reproduction via the established sandboxed harness **only if essential**. Keep a log of any such reproduction.  
**Forbidden:** new LLM inference, fine-tuning, new generation/revision runs, mass re-execution of benchmarks, changing ground-truth definitions to improve metrics, modifying tracked source data or unrelated files, touching `.tex`, producing manuscript paragraphs, contacting the writing agent, or initiating another general exploration.

Write any *new* work **only** in `analysis/rq3_evidence_investigation/final_verification/`, with stable references to the existing dossier. Keep existing published evidence files intact unless a corrected derivative with a new name is necessary. Do not hide unsuccessful checks.

## 1. Execution: six narrow workstreams in parallel, then one reconciliation

The lead should attempt **six independent subagents in parallel** if the runtime supports this. Each is constrained to its named issue. Distinct scripts/reports and no shared-file writes. Do not allocate new general-purpose discovery agents.

If subagent fan-out fails, record the failure **once**, run the same six bounded checks in the lead process (sequentially or via local independent scripts), and continue. A second fan-out attempt is unnecessary. Do not claim independent *agent* execution if only one process completed the work; call independent implementations independent calculations, not independent human or agent audits.

### V01 — Paired-feedback denominator and invalid-response reconciliation

**Why:** the raw design contains 20 × 1,243 = **24,860** detector–candidate pairs. The current transition summary appears to use **24,841 evaluable pairs**, while other tables and text refer to 24,860. There are also **six Phase 7 error rows and six empty predictions**; determine precisely how these relate to each other and to excluded/ambiguous pairs.

Tasks:

1. Starting from canonical Phase 4 and Phase 7 records, construct one row per paired `(detector_id, candidate_id)`, with reference set, initial majority prediction, feedback prediction, parser/status flags and inclusion status.
2. Account exactly for all **24,860** potential pairs by mutually exclusive reason codes (valid, Phase 4 tied or ambiguous, Phase 7 request/error, empty response, invalid output, missing, other). If a row has multiple properties, preserve separate flags but choose and document a deterministic primary exclusion reason. **Do not assume that 24,860 - 24,841 equals the number of invalid responses.**
3. Distinguish an empty *valid* label set, a JSON parsing failure mapped to an empty prediction, a missing response, and an execution/API error. Follow the established parser convention; do not silently treat missing requests as a negative prediction.
4. Recalculate counts for `both_correct`, `both_wrong`, `corrected`, `regressed`, as well as binary alert transitions, over explicitly stated comparable cohorts. Verify sums and the mean detector-level exact delta and alert-recall delta.
5. Perform a concise sensitivity calculation **only where unresolved row policy could change a conclusion**. Show old/new denominators, actual numeric difference and whether direction changes.
6. Confirm how three Phase 4 repetitions become one candidate-level judgment and whether actual tie handling is represented in the current scripts.

Deliver `V01-pairing-and-denominators.md` plus a compact row-status CSV, reproducibility script and one authoritative row-flow table.

### V02 — Contract versus grammar, raw versus normalized compilation

**Why:** one audit describes held-out Syntax as **16 grammar / 1 contract**, while another describes **14 / 3**. In addition, the compiler used by Phase 5 analyzed **raw text**, whereas Phase 7's `compile_ok` was calculated on **normalized source**, and they disagree for **Mbpp/638 and Mbpp/249**.

Tasks:

1. Inspect all **17 Syntax-positive test candidates**, their raw responses, recovered code, task-specific output contract, source extraction operations, compile results under each pipeline and original oracle labels.
2. Apply the approved **parent** label definition unchanged: Syntax includes invalid Python and a violation of the output contract, **even when executable code can be recovered**, including a nonresponse where operationally labeled Syntax. Never repair Python indentation, close strings, or invent code.
3. Distinguish clearly: `raw_grammar_failure`, `normalized_grammar_failure`, `contract_mismatch`, `no_usable_code`, and `not_identifiable`. These flags may overlap; do **not** force an unjustified mutually exclusive split. If the 16/1 and 14/3 totals use different criteria, state those criteria and choose a single defensible primary presentation, or mark the subclass count **not reportable** and retain the parent counts with a precise caveat.
4. Investigate **Mbpp/638** and **Mbpp/249** specifically: identify exactly which tool output the feedback detector received, confirm the mapping to Phase 5, and trace their effect on the **40 conditional detector–candidate cells** identified in the dossier.
5. Recalculate the **17/17 compilation** claim under its actual operational pipeline. Do **not** imply the Python grammar compiler checks the response contract or that recovered code necessarily fails compilation. If 17/17 remains numerically correct for the raw-response signal, describe it as *the recorded raw-input compile signal against the composite Syntax label*, not a universal guarantee.
6. Verify that the `runtime` label still includes timeout and ordinary exceptions, without changing labels. When discussing Pyright, preserve its separate **7/62 exception** and **0/17 timeout** detection counts if confirmed.

Deliver `V02-syntax-and-pipeline-boundary.md`, a 17-candidate classification ledger and quantified pipeline-difference sensitivity. **Do not modify labels** in the canonical dataset.

### V03 — Standalone static tools, cohorts, complementarity and conditional denominators

**Why:** `RQ3-tool-metrics-validated.csv` contains a row named `corpus` with **4,950** candidates, not 6,193. The full set has **6,193**, comprised of **1,243 test + 4,950 complementary candidates**. The standalone metrics and conditional feedback claims must not silently mix these scopes.

Tasks:

1. Confirm cohort keys and sizes for **test (1,243)**, **non-test (4,950)** and **all (6,193)**, including duplicate checks. Relabel `corpus` precisely if it actually means non-test; generate whole-corpus aggregates only if available directly from existing records and worth reporting.
2. Independently verify the tool confusion counts for **compile vs Syntax** and **Pyright vs Runtime**, including FP, FN, TN, support, precision, recall and FPR; distinguish tool execution failures from no diagnostic. Keep extra tools (Ruff, Pylint, Semgrep, CrossHair) secondary unless they are necessary for a validated claim.
3. Recalculate existing offline SLM + tool **OR/AND** values on identical candidate sets, and label these **retrospective decision rules**, not deployed ensembles or tool-assisted prompting.
4. Verify the reported **7/79 Pyright Runtime TPs**, **20 FPs among 1,164 negatives**, **0/17 timeouts**, and **26/343 failures covered by tools alone** where applicable; do not use any of these outside their actual cohort.
5. Independently check denominator definitions for conditional tool-feedback results, including **138/4**, **49/8**, **1/136**, and **9/83** corrected/regressed pairs. Check overlap and whether a 'correct Pyright diagnostic' means a class-label match rather than identifying the particular runtime exception.
6. Verify that the reported small incremental union improvement (e.g. 0.683 → 0.691) follows from the same roster and a defined candidate-level aggregation, with absolute counts and changes in FP/FN alongside rounded rates.

Deliver `V03-cohort-tool-and-complementarity.md`, corrected scope-aware tables and reconciliation scripts.

### V04 — Qualitative case integrity and selection for publication

**Why:** the qualitative examples must illustrate **observed diagnostic behavior**, not a guessed internal mechanism. Especially, S3 contains a Pyright **float-versus-int** warning while the EvalPlus execution fails with an **IndexError**; they are *not the same defect*.

Audit the existing stored packets **S1, S2, S3, S4, S5, S6, S10, R1, R2, R3** and the raw evidence they cite. Do not invent or run new cases.

For each, record:
- Task ID, generator and evaluator, original candidate key, reference labels and actual oracle evidence.
- Exact raw vs normalized code status; any fences or contract issue.
- Diagnostic text, including what it **actually states**.
- Without-feedback and with-feedback responses, or initial/final revision states, as relevant.
- Outcome according to **exact-set correctness** and separately according to **binary alert correctness**.
- A concise description of what the case demonstrates and what it **does not** demonstrate.
- Reliable paths, line/record references and short code snippets suitable for a journal table/panel.

**Mandatory S3 ruling:** treat S3 as a **class-level Runtime signal gained after feedback**, **not** evidence that Pyright found the `IndexError`. Its original reference is multilabel (`functional` + `runtime`), so a change from `functional` to `runtime` need not improve exact-set correctness. If this makes it unsuitable, replace it **only with an already audited existing case**; explain the choice.

**Mandatory S4 ruling:** a Pyright warning about `List` must be placed in its analysis environment, which can differ from the EvalPlus execution namespace. Explain why the alert is a false positive **relative to the oracle**, without claiming Pyright's static diagnostic was intrinsically baseless.

**Mandatory R3 ruling:** if compile and Pyright become clean but functional tests still fail, show both observations; do not call the code correct or the tool treatment ineffective in all respects.

Recommend exactly **five core cases** for the Results section, plus at most **two reserve cases**. Cover successful feedback, harmful feedback, missing runtime signal, successful revision and a revision regression or residual functional failure. At least one counterexample to the dominant trend. Prefer cases that are clear under the final response contract, and avoid redundancy with RQ1/RQ2 cases.

Deliver `V04-case-validation.md`, a corrected case registry and ready-to-quote evidence pointers, **not prose drafted for the paper**.

### V05 — Iterative revision, coverage, and inference audit

**Why:** revise the final presentation to distinguish **all attempted runs** from **evaluable paired initial/final outcomes**, and to avoid claiming Pyright caused the observed improvement.

Tasks:

1. Verify counts by cohort, separately: **6,193 direct, 6,193 agentic, 1,126 hosted** attempted runs; identify missing/non-evaluable results, including **21 MBPP tasks** absent from the local cached reference set. Report all evaluable denominators per cohort, not one combined number.
2. Reconcile the direct condition's reported **472 initially failing → correct** and **255 correct → failing**, net **+217**, as well as the corresponding **+3.64 pp** against the actual evaluable denominator (previously 5,962).
3. Verify final outcomes, cycle counts, early stops, revisions after clean diagnostics and any identifiable model-level regressions (including the reported Gemma 3 4B net -97), using stored trajectories only.
4. Confirm cluster unit and confidence interval implementation for direct, agentic, hosted comparisons; **corrected** statistical outputs must supersede the earlier superseded files. Check the relevant test-task count (held-out feedback 113, revision coverage approximately 542), bootstrap resampling definition, uncertainty and multiplicity.
5. Clearly distinguish an observed **change under the whole iterative protocol** from the **causal effect of static feedback**. There is no no-tool iteration-only control. No claims about latency/tokens/cost unless those values are actually recorded.
6. Check that the rule for timeout under the EvalPlus harness remains **30 seconds per launched execution process**, not per test case or per full suite, and that missing canonical inputs for timeouts are not invented.

Deliver `V05-revision-and-uncertainty.md`, denominator audit and checked summary of revision transitions and intervals.

### V06 — Independent claim-level and arithmetic check

**Why:** the final writer must have one internally consistent source of truth.

Independently recompute, by a different implementation or a clearly separate route, the core arithmetic for:

- Standalone compilation and Pyright TP/FP/FN/TN, Precision, Recall, FPR.
- The OR/AND incremental coverage and corresponding change in false alarms.
- Paired feedback corrected/regressed counts, exact accuracy delta and binary-alert changes.
- Two conditional feedback strata: one with correct evidence and one with incorrect/absent evidence.
- Revision correction/regression totals and net rates.
- Clustered CI summaries and cohort-denominator integrity where scripts permit.

Check each claim in `synthesis/RQ3-claim-ledger.csv` against a source artifact. Use statuses **VERIFIED**, **VERIFIED_WITH_QUALIFIER**, **REVISED**, **NOT_SUPPORTED**, **NOT_EVALUABLE**. Recompute only what is needed to validate existing claims; don't launch exploratory metric searches.

Deliver `V06-independent-claim-audit.md`, a machine-readable annotated claim ledger and all discrepancy explanations. Do not label arithmetic re-use of the same script independent verification.

## 2. Lead reconciliation: the final handoff and sign-off

Once V01–V06 finish, the lead must reconcile **only the targeted issues above** and issue exactly one authoritative writing package. Do not request another analysis round because some limitations are inherent to the study.

### Required final files

Create under `analysis/rq3_evidence_investigation/final_verification/`:

1. **`RQ3-final-validated-evidence.md`**: definitions, scopes, authoritative quantities and denominators, grouped confidence intervals, remaining qualifications, and exact evidence paths. Clearly mark the three distinct settings.
2. **`RQ3-writing-handoff-validated.md`**: publication-ready **facts and narrative directions**, not finished paragraphs. Include 3–4 proposed argumentative blocks, explicitly chosen figures/tables, selected five cases with their limitations, and a claim/evidence/qualification ledger. Use only verified claims.
3. **`RQ3-final-verification-ledger.csv`**: issue, owner, source files, before/after number if any, test performed, decision, impact, status, path to proof.
4. **`RQ3-final-verification-signoff.md`**: one-page acceptance report containing: issue status, evidence coverage, outstanding limitations, freeze manifest and writing readiness verdict.
5. `tables/` corrected, **source-labelled CSVs** for tools, complementarity, paired feedback, conditional analysis, revision and cases, plus `scripts/` for newly needed reproducible checks.

Use relative paths that work from the repository. Preserve old audit files for provenance; mark superseded values rather than silently rewriting history in evidence documents. **Do not bring this correction history into manuscript-oriented prose**.

### Six acceptance gates (all must be reported)

- **G1 Data scope:** explicit, mutually reconciled counts for 6,193 / 1,243 / 4,950 static populations and attempted/evaluable revision runs.
- **G2 Pairing:** all 24,860 possible feedback pairs accounted for; any excluded or invalid rows identified, with an explicit rule and sensitivity if consequential.
- **G3 Taxonomy/pipeline:** parent Syntax label remains fixed; raw/normalized and grammar/contract distinctions are documented without fabricating a reclassification. Mbpp/638 and Mbpp/249 are traced and their quantitative impact established.
- **G4 Metrics/inference:** every central number and interval links to input, script, group unit and denominator; no model-candidate pseudo-independence presented as inferential independence.
- **G5 Qualitative evidence:** five cases have checked code, actual tool text, ground-truth evidence, verdict-change interpretation and at least one counterexample. S3 is not treated as exact exception detection.
- **G6 Publication handoff:** the writer can produce a three-block RQ3 narrative with validated table/figure inputs and without new calculations.

### Permitted sign-off results

Choose **exactly one**:

- `READY_FOR_WRITING`: all six gates pass with numerical reconciliation.
- `READY_FOR_WRITING_WITH_EXPLICIT_QUALIFICATIONS`: essential numerical claims are reliable but genuine limitations remain (such as the missing iteration-only control, missing timeout inputs, or a definition-sensitive subtype split). **This is an acceptable successful final outcome.** Clearly list the exact claims the writer may use and the forbidden claims.
- `EVIDENCE_BLOCKED`: only if a **specific, central empirical claim** cannot be supported even with appropriately qualified wording. Name the claim, show the failed gate, and provide the safest evidence-bounded substitute. Do not turn this into an open-ended plan or initiate another round.

**Do not mark the handoff `EVIDENCE_BLOCKED` merely because** rationales, causal mechanisms, tool trust, exact timeout inputs, full auxiliary tool outputs, or an iteration-only ablation cannot be reconstructed from these experiments. Those are **limitations**, not fixable verification tasks.

### Decision rules for writing-oriented materials

- Lead with **standalone tool validity and complementarity**, then **paired feedback effects**, then **iterative revision and residual failures**, unless verified evidence compels another ordering.
- Keep a concise **negative result** for the modest offline union gain; do not inflate or omit merely because the change is small.
- Prefer main-body visualizations that argue different points: a compact tool-validity/complementarity table; a paired-feedback transition or per-model-delta figure; an initial-to-final revision figure; a short five-case qualitative table or code panel. Put exhaustive per-model and secondary-tool details in supplements.
- No user-facing images or figures are required **during this verification pass**; provide approved data tables and figure specifications for the writing agent.
- Keep exact-set classification separate from presence/absence of any alert; keep normalized source separate from raw model output; keep Syntax grammar separate from contract violations in interpretations.
- An absent Pyright warning is not validation of Runtime behavior; a clean static report is not a functional correctness certificate.
- Report the observed association between feedback and changed judgments, **not an internal model state** (e.g. trusting or over-trusting tools).
- Report improvements under the **iterative protocol**, not as the identified causal effect of Pyright or compilation.
- Do not mention historical experiment repairs or replaced model versions in the article. Use the final model IDs found in actual logs, including `mimo-v2.6-flash` where present.
- Do not assume a null finding is a failure. Negative and heterogeneous results are scientifically relevant.

## 3. Final response format to the researcher

Return a concise completion report, with:

1. **Gate status G1–G6** and one of the three readiness verdicts.
2. A table listing each targeted discrepancy (pair denominator; six error/empty responses; Syntax boundary; two raw/normalized cases; `corpus` scope; S3 and S4; tool conditional strata; revision denominators), what was confirmed/changed and the impact on the conclusions.
3. Final numbers for **no more than six central claims**, each with explicit numerators, denominators and data path.
4. The five chosen cases and the claim each supports.
5. Exact paths for the final five deliverables.
6. A short list of irreducible limitations and prohibited statements for the writer.

**STOP.** Do not draft RQ3; do not edit `.tex`; do not activate or brief the writing agent. This is the **last scientific verification pass before the author's writing go/no-go decision**. The researcher will review the handoff and decide when to start manuscript writing. Do not propose another general audit or new experiment.
