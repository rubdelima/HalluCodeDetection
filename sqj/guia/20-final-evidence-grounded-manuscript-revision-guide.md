# Guide 20 — Final Evidence-Grounded Manuscript Revision for the Software Quality Journal

**Execution mode:** coordinated, parallel LaTeX editing followed by an independent whole-manuscript audit.  
**Language of the manuscript and all agent reports:** English.  
**Target manuscript:** `sqj/main.tex`, `sqj/sections/*.tex`, `sqj/refs.bib` and referenced figures.  
**Evidence package:** `pre_submission_exploration_v2_2026-11-25.zip` (verified SHA-256: `f28e8e43de5484292e8eea8aa79e3230bbb7cdbbc51fe5ba0c1e43f18ee50f92`).  
**Base version:** the post-concision, 18-page, two-column manuscript analyzed in `sqj/review_reports/MASTER_REVIEW.md`.  
**Editorial target:** at most **18 pages including references and all mandatory declarations**, if scientifically and editorially feasible. The journal does **not** impose that 18-page ceiling in its retrieved author instructions. Never sacrifice reporting integrity or mandatory disclosures to satisfy a voluntary page target.  
**Authority:** frozen scientific evidence > executed code/config and provenance > verified research dossiers > current manuscript > prior draft prose. Author decisions govern scope, but may not turn a result from one model, temperature, cohort, or analysis into another.

## 0. Read this before delegating any writing

This is a **writing and integration guide**, not another exploratory investigation. The evidence-only exploration is complete. Repair the manuscript's factual descriptions and administrative completeness with the smallest necessary set of edits. Preserve the concise, claim-driven prose produced under Guide 18. Do not recreate the old 25-page article.

**Non-negotiable prohibitions:**

- Do **not** run model inference, code generation, distillation, fine-tuning, EvalPlus evaluation, compiler/Pyright tests on the study corpus, or new statistical tests. Do not recalculate scientific point estimates or confidence intervals. Routine document QA (counting words, LaTeX compilation, cross-reference checking and checking files against already frozen evidence) is permitted.
- Do **not** modify raw data, saved predictions, experimental configs, analysis CSVs, validated research dossiers, or research source code to make the manuscript appear consistent.
- Do **not** convert an older model's measurements to a newer model by renaming it, merging its rows, or calling a mixed cohort a single model.
- Do **not** infer that a high exact-set agreement corresponds to strong failure interception, or that corrections of static diagnostics establish functional correctness.
- Do **not** claim causal benefit from rationales alone, from static tools alone in the iterative revision protocol, or from a feedback component not isolated by the study design.
- Do **not** create invented p-values, significance claims, dataset URLs, DOIs, repositories, affiliations, ORCIDs, financial disclosures, statements of no conflict, or author contributions.
- Do **not** add a separate Discussion section. The existing Results discussion, Threats to Validity, Conclusion and Future Work are intentional.
- Do **not** change the author-approved, structured abstract's substantive findings, add percentages to it, or transform it into a generic summary.
- Do **not** use em dashes in the revised academic prose. Do not use abstract, promotional, balanced-benefit sentences with no observed mechanism ("robust and scalable," "enhances reliability," "offers valuable insights," etc.).

**Three safeguards against the previous bloat:**

1. The tables are the numerical record. The prose should **select** the one or two contrasts necessary for interpretation, not repeat the tables row by row.
2. A limitation is explained at its methodological or validity location; avoid restating the full caveat in Introduction, Related Work, every RQ and Conclusion.
3. When a sentence is added to correct a factual issue, remove or replace the sentence it supersedes. An evidence correction is **not** permission to append another paragraph.

## 1. Required input files and research record

Read these files, in this order, before making a change. Paths are relative to the project root unless otherwise noted. If one is unavailable, record the absence; never invent its contents.

1. **Current manuscript and layout:** `sqj/main.tex`, every included `sqj/sections/*.tex`, `sqj/refs.bib`, `sqj/main.pdf` and `sqj/review_reports/MASTER_REVIEW.md`.
2. **Approved concision rules:** `sqj/guia/18-parallel-manuscript-concision-review-guide.md` (or its actual location), and `sqj/review_reports/FINAL_REDUNDANCY_AUDIT.md`, `EVIDENCE_PRESERVATION.md`, `CROSS_SECTION_REQUESTS.md` and `FACT_CHECK_BLOCKERS.md` when present.
3. **Entire evidence package:** `00-final-exploration-handoff.md`, `01-evidence-ledger.csv`, `02-source-provenance-manifest.md`, `03-unresolved-author-questions.md`, `04-cross-section-factual-conflicts.md`, `A-pipeline-syntax.md`, `A-syntax-record-ledger.csv`, `B-temperature-provenance.md`, `C-model-identity.md`, `C-obsolete-identifier-locations.csv`, `D-statistical-evidence.md`, `D-statistical-ledger.csv`, `E-sqj-compliance.md`, and `evidence/` files. Confirm `MANIFEST.sha256` before relying on copied excerpts.
4. **Previously validated scientific evidence:** RQ1/RQ2/RQ3 validated dossiers and writing handoffs, especially `analysis/rq3_evidence_investigation/final_verification/`, `RQ3-revision-bootstrap.csv` and frozen comparison tables. Use these to confirm existing wording, not to start a new analytical campaign.
5. **Actual project writing skills:** enumerate installed skills and read the full instructions for `scientific-argumentative-writing`, `latex-anti-slop`, `argumentative-results-writing`, and any other relevant scientific/academic writing or LaTeX skills. These are documented as used in `MASTER_REVIEW.md`; if the exact skill is missing, record this and use its available replacement. **Do not merely assert that skills were applied.**
6. **Official editorial sources:**
   - SQJ submissions: <https://link.springer.com/journal/11219/submission-guidelines>
   - Special collection: <https://link.springer.com/collections/fhbcieibih>
   - MiMo official V2.6 Flash model card: <https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL>

**Fresh external-source correction:** Unlike the archive's `E-sqj-compliance.md`, a current direct reading of the collection page **does display a deadline: 15 January 2027**. Treat this as an independently reverified editorial fact, not as a new experimental result. Recheck when preparing the final submission package, since collection notices may change.

### 1.1 Evidence categories

Every proposed substantive edit must receive one of these tags in its editing report:

- `FACT_FROM_EXECUTED_CODE`: a precise behavior established by current experiment code with documented path/line.
- `FACT_FROM_FROZEN_RECORD`: identity, count, artifact or cohort supported by saved data or validated evidence.
- `AUTHOR_SCOPE_DECISION`: what the author wants included or excluded, which never changes the provenance of archived results.
- `EDITORIAL_CLARIFICATION`: wording/structure adjustment that changes no scientific claim.
- `AUTHOR_INFORMATION_REQUIRED`: statements/metadata the agent must not invent.
- `UNRESOLVED_CONFLICT`: a discrepancy that cannot be fixed responsibly from the accessible evidence.

Do not treat a report's recommendation as if it were raw evidence. Where an individual report conflicts with the verified source, escalate to the lead; do not silently harmonize.

## 2. Author decisions and evidence-derived boundaries

### 2.1 Extraction and representation are deliberate, but the stages differ

The author intentionally uses extraction/normalization to improve compatibility with output formats. The parser can recover code in fences, remove recoverable framing, or adapt a returned function to the required signature; it does not repair missing indentation or rewrite program logic. **Do not describe normalization as an inherently flawed procedure.**

Nevertheless, the evidence distinguishes the **response the detector saw** from the **candidate executed by the oracle**:

| Component | Verified input / representation | Evidence |
|---|---|---|
| Main corpus storage | Raw response in `dataset_base.json:code` | `A-pipeline-syntax.md` §A.1; `src/models/base.py:99-105` |
| Phase 4 detector | Raw stored response, `sample.generated_code` | `src/evaluations/run.py:109` |
| Phase 7 detector | Raw stored response, `sample.base.code` | `src/phase7/run.py:93` |
| Execution reference/oracle | Candidate recovered by the documented extraction/normalization procedure | `src/evaluations/classify.py:66` |
| Phase 7 compilation and Pyright | Normalized candidate via `build_candidate_code` | `src/phase7/feedback.py:47` |
| Archived Phase 5 compilation comparison | Candidate representation produced by the **earlier extraction implementation** used in the archived run | `A-pipeline-syntax.md` §§A.1–A.4 |

**Mandatory correction:** `sections/02_methodology.tex` currently says the detector received *normalized* candidate code. It received the **raw generated response** in the evaluated Phase 4/7 detector protocols. The Threats sentence describing raw detection input versus normalized reference is substantially correct; synchronize the methods and validity descriptions. Keep the explanation minimal and distinguish what it means to *inspect a raw response* from what it means to *execute recovered Python*. Avoid implying that normalization repaired functional errors or that a raw fenced response is necessarily invalid Python.

**Preferred scope of the paper:** one concise explanation of the extraction contract in Methodology; one brief consequence in Threats, only because the representational difference affects construct validity. Do not introduce repeated caveats in the Abstract, Introduction or all three RQs.

### 2.2 The archived 17/17 compilation result is descriptive, not independent Syntax validation

The 17 held-out Syntax labels comprise **15 Python grammar failures, one unusable-code case (`Mbpp/249`) and one contract-recoverable case (`Mbpp/638`)**. The archived Phase 5 signal flags all 17, but that signal was produced using a **pre-fix normalization implementation** dated 2026-09-20. The **current** normalizer compiles the contract-recoverable case. The 17/17 agreement is also not independent of compilation-based labeling criteria. Two Phase 7 detector-candidate cells vary because they used a different extraction implementation, not because the MiMo detector itself changes compiler behavior.

**Do not** call the archived signal a *raw-input compile signal* or claim that the compiler detects *all* syntax-contract violations. Do not write that the current normalized compiler independently achieved 17/17 on all Syntax subtypes. Do not revise the 17/17 count; it is valid for the archived comparison **with the archived representation**.

The RQ3 writer and lead must decide whether to (a) keep the table row explicitly labeled as an **archived Phase 5 compilation signal, compared against the composite Syntax label**, with a tight clarification of version dependence and construct overlap, or (b) omit that row from a main-text claim if it cannot be presented without misleading readers. Option (a) is preferred if clarity can be maintained. The rest of the static-analysis findings, notably Pyright's sparse coverage of observed Runtime outcomes, remain supported.

**Avoid unnecessary detail:** do not add all 17 case IDs or reprint the original 15/1/1 breakdown in several sections. The current difference between archived and later extractor belongs in one local paragraph or short table note, not in a new subsection.

### 2.3 Temperature: truthfully distinguish candidate acquisition and comparison

The candidate corpus underlying the reported findings was sampled with **temperature 1.0**. The author wants to foreground that the detector judgments and subsequent evaluations used **temperature 0.0**. This is consistent when described **by stage**, not as a global statement.

| Stage | Frozen evidence | Manuscript rule |
|---|---|---|
| Original candidate acquisition (`dataset_base.json`) | Temperature **1.0** | Describe separately as a variation-oriented sampling configuration; do not claim this stage used 0.0 |
| Teacher-generated training rationales | 0.0 | A concise statement is sufficient |
| Phase 4 detector judgments, including specialized detectors | 0.0 | State accurately |
| Phase 7 detector judgments with feedback | 0.0 | State accurately or cross-reference previous sentence |
| Phase 6 generation/review cycles | 0.0 | State accurately if relevant to replication |
| Later T=0.0 re-execution corpus | Separate corpus; **not** used for the published RQ1/RQ2/RQ3 numbers | Do not introduce as if it supported the reported comparisons; omit from the main study unless there is a scientifically grounded need |

**Required surgery:** replace unqualified *“All inference used a temperature of 0.0”* and any equivalent header comment with a stage-specific statement. Do not call the T=0.0 re-execution the source of the published 900/1,243 or other reported results. The author requests a brief main-text reference to separately sampled candidates and to 0.0 comparison inference, rather than an unnecessary digression on 1.0; **however, the exact candidate acquisition setting must remain accurately documented in the paper's reproducibility information or in accessible, cited replication material**. Never conceal it, replace it with 0.0, or claim reproducibility from a metadata artifact that has not been supplied. If the author does not approve the exact-value placement, leave a clearly labeled author decision for the lead, not a misleading global sentence.

Model training hyperparameters are not a decoding temperature; do not assign 0.0 to the QLoRA optimizer.

### 2.4 MiMo: the version boundary is a strict publication constraint

**Author rule:** The only permissible MiMo version name in the final manuscript and its active bibliography is **MiMo V2.6 Flash**. This rule does not authorize attributing old measurements to V2.6.

- Phase 4 and Phase 7 **detection** records: `model_id=mimo-v2.6-flash`, 3,729 Phase 4 lines, 1,243 Phase 7 candidate records, and the retained RQ1 exact-match result **877/1,243**. Keep those legitimate detection comparisons.
- The historical **hosted revision** and Phase 1 hosted baselines include an older MiMo endpoint. Those results do **not** belong to V2.6 and cannot be presented as its generation or revision capability.
- The active model roster and bibliography still point to the obsolete card. Replace the active citation with a verified V2.6 Flash source, remove the obsolete bibliography entry **if it is no longer referenced**, and check both rendered and source text for stale identifiers.
- The official V2.6 Flash RL model card reports **309B total / 15B activated parameters**; the older `310B` figure is not supported for this checkpoint. Either present the verified `309B` (if the table benefits from sizes) or omit the size. Do not assign `15B` as though it were the total model size.
- The identity proof is a `model_id` in stored result records, **not** an independently captured HTTP request alias. Report the model as identified in the stored evaluations; do not upgrade this to verified endpoint routing.

**Default publication decision consistent with the author's instruction:** remove the **combined Hosted revision cohort** from the published RQ3 revision table, accompanying prose, abstract/intro/conclusion summaries, and any statement such as *“all three revision protocols.”* Keep the unchanged, separately supported **Direct** and **Agentic** revision cohorts. This is an **exclusion of out-of-scope results**, not alteration of their underlying records. Do not keep the mixed Hosted row unnamed or as a "legacy endpoint," which would obscure that it contains the disallowed version. Do not reassign its **1,084 evaluable runs, 67 repairs, 4 regressions or +5.81 pp** to V2.6. A DeepSeek-only hosted analysis may be retained **only** if already validated, separately archived measurements exist; do not derive new figures. If the author prefers another policy, stop and seek an explicit author decision before the lead integrates the hosted results.

Check whether Table 2's "Generation, detection" role is still accurate **for the retained study** after removing the hosted revision cohort; label hosted models *detection comparator* if that is their actual remaining role. Do not conflate the 11-local-generator candidate corpus with separate hosted baselines. Preserve all 14 general SLM detectors plus two hosted **detection** comparators and four specialized conditions where supported.

### 2.5 McNemar/Holm: prevent cohort laundering

The current Methodology claims that an exact two-sided McNemar test with Holm adjustment was applied to the reported iterative-revision comparison. The evidence shows:

- Reported revision outcomes compare the **initial and final candidate of the same run**, over **542 eligible tasks**, with task-clustered **percentile bootstrap confidence intervals** (Direct, Agentic and, historically, Hosted).
- The archived McNemar/Holm table instead compares **Phase 6 final** against **Phase 1 baseline**, across **563 tasks** and **two hosted models**, including the disallowed legacy MiMo endpoint. It does not test the current Direct/Agentic initial-to-final results.
- Other archived inferential CSVs for Phase 4/7 were built on **superseded input hashes** (`evaluation_results.jsonl` and hosted Phase 7 differ from the stored analysis metadata). Do not transplant their p-values to the current judgments.

**Required correction:** remove or replace the unsupported McNemar/Holm sentence for the published initial-to-final revision result. State only the actual, validated, **task-clustered bootstrap** uncertainty procedure and correct pair/unit/scope. Do not introduce an extra analysis just because a historical CSV exists. Preserve any currently supported confidence intervals in the retained Direct and Agentic rows. Report no p-value or adjusted inference unless it is supported by the **same** population, condition and comparison in the validated dossier.

Avoid mischaracterizing the initial-to-final change as a causal effect of static feedback; the protocol offers extra attempts and lacks a matched iteration-only control.

### 2.6 Define the SLM cohort operationally, not dogmatically

The 14 general locally evaluated models are separated from the two substantially larger hosted comparators. The labels `E2B`/`E4B` are checkpoint designations, not necessarily total-parameter counts. If a precise universal threshold is not justified, define *small* operationally as **the locally evaluated, lower-parameter model cohort (up to the reported 35B-class checkpoints)** and explicitly distinguish hosted comparators. Do not assert that 35B is a canonical SLM threshold across literature, or pretend MoE active and total parameters are interchangeable.

Use **one concise sentence** in the Experimental Setup or introduction to Table 2. Do not add a new Related Work subsection to debate SLM definitions unless genuinely required.

### 2.7 Preserve the actual scientific result structure

The existing, scientifically validated findings should survive the corrections:

- **RQ1:** Always-Correct baseline **900/1,243**; 11/14 SLMs below its exact-set reference; identifying a failure differs from correctly diagnosing Runtime; a high-alert model rejects many reference-correct candidates, while a low-alert model misses genuine failures; mistaken unanimous judgments and self-evaluation limitations persist.
- **RQ2:** Gemma 4 E4B base versus specialized checkpoints is a **matched**, held-out comparison. Best exact-set agreement **575→971**, false alarms **556→130**, and missed failing candidates **24→95**. Fine-tuning changes the operating point; it does not uniformly improve interception, and rationale contribution is not isolated without label-only ablation.
- **RQ3:** Pyright runtime evidence is sparse (**7/79**; false alerts **20**). Offline union gives a small gain in alert recall with additional false alarms. Matched feedback judgments include **24,835 valid pairs, 1,631 corrected and 1,896 regressed**; adding diagnostic evidence does not uniformly improve exact decisions. Direct and Agentic initial-to-final revision show net-positive cohorts but also regressions and unresolved Functional failures; gains belong to the complete protocol, not a single component.

These are **validation anchors**, not numbers to copy into every section. One placement per result is the default; reference tables rather than repeating their cells.

## 3. Parallel editing plan and ownership

The lead establishes the evidence contract **before** starting simultaneous writers. Every edited `.tex` file has **one writer at a time**. Readers may review other files but may not edit them. Use isolated branches/worktrees or equivalent exclusive file locks if supported by the agent environment; merge through the lead and resolve conflicts explicitly.

| Agent | Exclusive writable scope | Primary mandate | Must coordinate with |
|---|---|---|---|
| `W00-Introduction` | `sections/00_introduction.tex` | Remove misleading/global descriptions, preserve RQs and restrained contributions | W02, W03, W06 |
| `W01-RelatedWork` | `sections/01_background_related_work.tex` | Touch only demonstrable factual inconsistency; keep novelty framing precise | W02 |
| `W02-Methodology` | `sections/02_methodology.tex` | Raw detector input; extraction/label semantics; correct statistical procedure | W03, W06, W08 |
| `W03-Setup` | `sections/03_experimental_setup.tex` | Sampling temperatures by stage; canonical MiMo roster; supported parameter counts; retained experimental roles | W00, W06, lead bibliography owner |
| `W04-RQ1` | `sections/04_results_rq1.tex` | Protect verified detection results, names, and alert-vs-label distinction; minimal text changes | W03 |
| `W05-RQ2` | `sections/05_results_rq2.tex` | Protect frozen matched comparisons and retained checkpoints; minimal text changes | W02 |
| `W06-RQ3` | `sections/06_results_rq3.tex` | Archived Phase 5 compile provenance, corrected revision scope, removal of mixed Hosted revision cohort, statistical claims | W02, W03, W09 |
| `W08-Threats` | `sections/08_threats_to_validity.tex` | Keep raw/normalized and causal limitations correct, concise and non-duplicative | W02, W06 |
| `W09-Conclusion` | `sections/09_conclusion.tex` | Reflect retained result scope; omit obsolete hosted claims and repeated numbers | W06 |
| `LEAD-Author/Bib/Build` | `main.tex`, `refs.bib`, `sections/10_statements_declarations.tex`, figures (only if unavoidable), build and reports | Author-approved metadata/declarations, verified citation and roles, final cross-section audit | all |

`sections/07_discussion.tex` remains unreferenced and **must not be activated**. If some file names differ, the lead must inspect `\input`/`\include`, map real files and avoid creating speculative section files.

### 3.1 Lead preflight: freeze the edit contract

Before spawning any subagent, the lead must:

1. Save `git status`, current commit (if any), baseline `pdfinfo` page count, document word counts by section, and a list of existing tables/figures/citations. Preserve a baseline PDF and source snapshot or a reproducible git revision.
2. Verify that the evidence ZIP's SHA-256 and `MANIFEST.sha256` match; keep the package read-only.
3. Publish a short **fact sheet** with the authoritative stage-to-input matrix, temperature-by-stage matrix, accepted MiMo identity, archive-versus-current compilation distinction, and supported revision statistics.
4. Record **publication scope decision:** exclude the historical combined Hosted revision cohort (default dictated by the author's V2.6-only rule). Keep Phase 4/7 MiMo V2.6 detection. If this conflicts with any other author's instruction, stop the affected branch and request resolution.
5. Send each writer its own source path, the fact sheet, the relevant A–E evidence report, Guide 18, this Guide 20, and the available scientific writing skills. Tell every writer explicitly that its job is **surgical correction**, not prose expansion.

### 3.2 Writer protocol (mandatory for every subagent)

**Pass 1 — Inspect:** read the full owned source, its immediate neighboring sections, relevant scientific result tables and every relevant source entry from the evidence ledger. Inventory only confirmed issues. Read the installed academic writing skills and Guide 18.

**Pass 2 — Plan before touching text:** for each issue, note original claim, precise evidence, intended correction, expected text impact, and risks to neighboring statements. Reject any proposed addition not demanded by evidence or SQJ policy. If a location is already accurate, leave it unchanged.

**Pass 3 — Edit in place:** replace the minimum necessary sentence/table row/citation. Retain LaTeX labels, cross-references, valid counts, and intended distinctions. Do not introduce new sections, tables, bullet inventories or broad disclaimers unless a policy requirement makes them indispensable.

**Pass 4 — Self-review against both guides and skills:** **reopen Guide 20 and Guide 18 after editing** and reread the updated entire owned section. Ask: Did I introduce an unnecessary caveat? Narrate a table? Repeat a number from another section? Infer causality? Blur raw vs normalized? Confuse MiMo versions? Conceal the candidate generation configuration? Use generic, self-congratulatory AI prose? Add an em dash? Accidentally imply a new experiment? Verify each answer and revise again when needed.

**Pass 5 — Handoff:** write an independent short report under `sqj/final_revision_reports/Wxx-*.md` listing changed anchors, evidence IDs, exact reason, before/after words, author inputs needed, and confirmation that the second review was performed. Include proposed cross-file changes as requests for the lead; do not edit someone else's file.

**Acceptance rule:** a subagent may report **NO CHANGE REQUIRED** if no factual issue affects its section. Creating edits just to prove activity fails this task.

## 4. Section-specific writing instructions

### 4.1 Introduction (`00_introduction.tex`)

Preserve the motivating mechanism, three exact RQs, short methods overview, three central findings and contributions. Do not add a new paragraph narrating the forensic audit. If a short sentence about candidate sampling or comparator scope is needed, refer forward to Methods/Setup; avoid temperatures, archived extractor versions, and specific MiMo endpoint provenance here. Since the hosted revision cohort is excluded, check that the introductory study outline does not promise three published revision cohorts. Keep the major claim: **detection, diagnosis, false alarms and successful repair are distinct operating outcomes**. Do not reintroduce numerical inventories removed under Guide 18.

### 4.2 Related Work (`01_background_related_work.tex`)

Prior comparative positioning is already concise. Keep genuine overlaps (especially combined assessment/feedback/repair work) and the narrow contribution, not a claim of being first. The exact study input contract belongs in Methods, not in every prior-work comparison. Only change a passage if it now asserts an impossible pipeline claim or an unsupported causal interpretation. Preserve valid citations; do not pad to meet word targets.

### 4.3 Methodology (`02_methodology.tex`)

**Required:** Correct the detector input from normalized to **raw stored candidate response**; explain that the execution oracle evaluates a recovered/normalized candidate. Keep the extraction mechanism as a deliberate compatibility protocol, not a logic repair. Preserve the four top-level labels and the distinction between label-level overlap and mutually exclusive Correct. Resolve the methodological McNemar/Holm assertion so the stated revision uncertainty method matches the **already reported task-clustered percentile bootstrap** on matched initial/final runs. Do not move any historical statistics from the disallowed hosted cohort into the analysis. Do not expand sample-size, task-split or rationale explanations already documented in tables.

**Rationale caveat:** a single, scientifically precise sentence noting that the training procedure combines labels and teacher rationales and has no label-only ablation is sufficient here. Do not repeat this note in every Results paragraph.

### 4.4 Experimental Setup (`03_experimental_setup.tex`)

**Required:** Distinguish separately sampled code candidates from comparison inference at temperature 0.0. Do not falsify the acquisition setting. Verify teacher, base detector, feedback and revision stages against Track B. Update the MiMo comparator roster and reference to **V2.6 Flash**, using a verified model card and the supported parameter figure (or no size). Check whether "generation" remains a supported role for hosted comparator rows after out-of-scope hosted revision results are removed. Preserve the 11-local-generator, 14-general-SLM-detector, four-specialized-checkpoint and two-hosted-detection-comparator distinctions. The generated corpus and task split counts remain frozen. No new explanatory paragraphs about model marketing claims or technical architecture.

If the precise nonzero candidate-acquisition temperature cannot be stated in the main text under the author's style decision, retain an explicit, accurate disclosure in accessible reproducibility materials and flag author confirmation. Do **not** assert that all sampling was 0.0.

### 4.5 RQ1 (`04_results_rq1.tex`)

No result recomputation, re-ranking or change to the retained Table 5/Figure 1. Check that the hosted detector is named **MiMo V2.6 Flash** and that the analysis contrasts a failure alert with identifying the specific Runtime class. A Runtime case labeled Functional can still cause rejection; do not call every Runtime misclassification a failure to flag. Do not restore the removed consensus figure or six-case table. The conclusion of RQ1 should remain a short, bounded interpretation, not a second result table.

### 4.6 RQ2 (`05_results_rq2.tex`)

Protect the matched Gemma E4B base/specialized estimates, the changes in false alerts and missed failures, the exact-set versus binary-alert distinction, and Table 6/7. Do not use the historical stale inferential outputs to strengthen significance language. No new claims that teacher rationales caused improvement. Retain only a few mechanistic cases that support the reported trade-off. This section is likely **NO CHANGE REQUIRED** except for cross-section terminology checks.

### 4.7 RQ3 (`06_results_rq3.tex`)

This is the highest-risk writer assignment:

1. Replace **raw-input compile signal** with a precise reference to the **archived Phase 5 compilation signal on the historically extracted candidate representation**. Keep 17/17 only with an explicit warning against treating it as independent validation of all Syntax subtypes. Coordinate any table-note or row-label change with the lead. Keep it concise.
2. Distinguish the archived Phase 5 tool comparison from Phase 7 normalized diagnostic feedback. No pipeline-specific compiler observation should be attributed to a detector's reasoning.
3. Remove the **combined Hosted revision row** and its total, rate, interval and cohort-dependent prose. Do not replace it with a V2.6 result. Leave the Direct and Agentic rows exactly as validated, including their denominators, corrections, regressions and bootstrap intervals.
4. Update every *"three protocols"*, *"hosted revision"*, *"all three"* or *"two hosted revision models"* assertion affected by this exclusion. The global detector pool still includes two hosted **detection** comparators; do not remove their verified Phase 4/7 assessments.
5. Keep correct pairing units separate: standalone tool assessments = candidate; feedback changes = detector-candidate pair; revision = model-task run. Maintain 24,835 feedback pairs and 1,631/1,896 transitions. Do not treat these repeated judgments as independent samples.
6. Preserve the conditional evidence showing that unsupported static warnings can create wrong judgments, the independent reference oracle, and the example of a statically clean yet functionally wrong final program. These mechanisms matter more than enumerating every tool count.
7. Never claim the observed revision gains are the causal contribution of static-analysis diagnostics in isolation.

### 4.8 Threats to Validity (`08_threats_to_validity.tex`)

Confirm that the raw-detector/normalized-oracle statement is aligned with Methods. Describe only material threats: finite tests, contract versus grammar distinctions, task-clustered dependence, specialization without a label-only ablation, no matched iteration-only control, limited function-level Python external validity. Do not add the full archive/version-drift story here if RQ3 already defines what its archived tool row measures. Maintain three compact paragraphs unless evidence requires otherwise.

### 4.9 Conclusion and Future Work (`09_conclusion.tex`)

Preserve a six-paragraph conclusion that **interprets** the RQs rather than narrating tables, followed by three focused Future Work paragraphs. No new model version or counts should be introduced. Update claims that might imply the retained hosted revision protocol was evaluated as published. Keep the distinct effects on alerts, diagnosis and final correctness; distinguish autonomous revision from independent functional verification. Do not claim any deployment was evaluated. No citations in the Conclusion, per SQJ instructions.

### 4.10 Abstract, Keywords, References and Declarations (`LEAD` only)

**Abstract:** The current structured abstract is 199 words, within the SQJ requirement of 150–250. Preserve five labels and six keywords; do not add numbers, citations, version-forensics, or a detailed experimental inventory. Only fix substantive incoherence introduced by excluding hosted revision; the currently approved high-level wording may already remain correct. Leave it otherwise untouched.

**Bibliography:** replace active outdated MiMo entry with a verified **MiMo V2.6 Flash** card/report record, preserving legitimate citations. Do not modify unrelated references just for concision. Remove unreferenced obsolete entries if appropriate. Check all citations and labels after rebuild.

**Author metadata and `Statements and Declarations`:** `main.tex` contains placeholder affiliation and corresponding address; the `sections/10_statements_declarations.tex` input is commented and its scaffold is unfilled. These are journal-completeness blockers. Obtain author-confirmed full names and order, affiliations, corresponding e-mail, ORCID **if available**, competing interests, funding/grant IDs or verified absence, contributions, data availability, relevant ethics/consent statuses, and appropriate AI-use information. Do not invent a data repository or claim records are publicly available without a working link and permission. Re-enable the actual declarations input only once the required content has been author-confirmed. If missing facts remain, leave a clear blocking TODO in the internal handoff; **do not claim submission readiness**. Ensure the submitted PDF actually contains the required declarations.

## 5. Scientific writing quality and anti-redundancy contract

Writing skills are mandatory operational checks, not decorative references. Apply the actual installed instructions, and use these rules when the skills do not cover an issue:

- **Claim first, evidence selectively, interpretation precisely.** A Results paragraph starts with what was found, then uses the minimum supported evidence needed to establish it, then explains the consequence for the validation task. Never open with a paragraph-long enumeration of table cells.
- **No table narration.** If a table contains the complete checkpoint roster and values, the surrounding text selects the contrast that proves a distinct point. Do not restate the table's full range, medians and all row values.
- **No generic throat-clearing:** remove sentences such as *"These findings offer important insights"*, *"The results highlight the importance of..."*, or *"This study contributes to an improved understanding"* unless they contain a specific, testable implication that was actually evaluated.
- **No redundant study introductions** at the start of each RQ, no repeated corpus/split descriptions in Results, and no numerical recap of every RQ in Conclusion.
- **No boilerplate caveat stacking.** State a methodological limit where it changes interpretation; state its consequence once in Threats. A short cross-reference is preferable to repeating entire paragraphs.
- **No inflated causation:** *associated with*, *under this protocol*, *paired comparison*, and *within these cohorts* are useful when accurate, but avoid overusing these phrases as empty protective syntax. Prefer naming the specific measured change.
- **No fabricated scope or sample:** distinguish candidates (1,243), tasks (113), detector-candidate feedback pairs (24,835), and Direct/Agentic revision runs over 542 tasks. Preserve class overlap and its consequences.
- **No fake novelty:** existing papers already combine assessment, tool feedback and revision; our defensible contribution is the matched comparative evidence and its error profiles, not the first integration of components.
- **No claim of universal correctness:** passing the finite EvalPlus suite defines reference-correctness for the study; it does not prove correctness on all inputs.
- **No em dashes**, unsupported benefits, vague *robustness* or *trustworthiness* adjectives without a measured property, or meta-commentary about what the manuscript will do.
- **Transitions carry logic, not padding.** One clear sentence can connect subsections; there is no need to conclude every paragraph with a general implication.

**Replace, do not append:** if correcting a sentence needs 25 new words, first identify 25 unnecessary or superseded words nearby. This is a heuristic to prevent uncontrolled growth, not permission to delete essential evidence.

## 6. Length budget, visual displays and layout

**Starting point:** 18 total PDF pages in `iicol` mode, including roughly three pages of references but excluding mandatory declarations. The existing body prose is approximately 6,700 words after a 33.5% reduction. Preserve those gains.

**Budgeting hierarchy:**

1. Make each factual correction **text-neutral or text-negative** when feasible. No section may grow by more than a small number of sentences merely because it received a fact-check issue.
2. Excluding the out-of-scope Hosted revision row should free some text and table space. Use that saving toward mandatory declarations, not toward new examples.
3. Keep the crucial displays: current Table 1 taxonomy; Table 2 roster; task split and training table when needed; RQ1, RQ2 and RQ3 result tables; the false-alert frontier and matched feedback transitions figure. Do not recreate displays removed under Guide 18.
4. If pages exceed 18 **after** declarations, first remove duplicated table explanation, redundant section closings, optional parameter-range narration and nonessential case detail. Consider moving the hyperparameter grid to **actual** supplementary material only if a supplementary file is created, referenced and included in the submission package. Do not refer to a nonexistent supplement.
5. Do not shrink fonts, override the official Springer margins, use negative vertical skips, alter citation style to save pages, or arbitrarily delete required declarations. Keep the existing `sn-jnl` class options unless an official instruction or author decision requires change.
6. Recompute page counts only through document compilation. The 25-page earlier PDF used another layout; report current baseline versus final with the **same** `iicol` geometry. A word reduction is not a page reduction, and a 19-page scientifically complete paper is preferable to a misleading 18-page one.

**Page gate:** preferred 15–18 pages with all declarations. If 19+ pages remain after safe editing, document the cause and propose a specific, evidence-preserving next cut; do not declare failure simply because the journal does not impose a page ceiling.

## 7. Lead integration and independent whole-paper audit

The lead must not accept subagent self-certification as final proof. Execute these stages in order:

**A. Merge & scientific provenance.** Confirm exclusive file ownership, examine diff, search for stale MiMo names in active `.tex`, `.bib`, tables, captions, PDF text and section comments; ensure the excluded Hosted revision aggregate has no orphaned claims. Search for global temperature statements, *raw-input compile* wording, unsupported McNemar/Holm revision claims, and contradictions between Methodology and Threats. Verify that the remaining scientific numbers match the frozen validated evidence **without recomputing them**.

**B. Citation and display integrity.** Reconcile the new V2.6 citation with the exact source; verify model roster names and roles; verify table captions/footnotes express units and cohort. Confirm no dangling `\label`, `\ref`, `\cite` or references to removed tables/figures. Preserve the exact figure data in the two retained graphics.

**C. Cross-section consistency.** Read **the entire compiled manuscript** (not just diffs). Trace each RQ from Introduction → Methodology/Setup → RQ Results → Conclusion. For each, ask: what is measured, on which population, with which evidence, and what is the bounded conclusion? The same cohort and model name must not silently mean something else in another section.

**D. Mandatory writing-skills audit.** Reload Guide 20, Guide 18 and all installed scientific-writing skills **after merging**. Conduct a fresh anti-slop, redundancy and clarity review. Specifically flag two or more instances of the same numeric result in narrative prose unless they serve clearly distinct argumentative functions; flag any paragraph that simply restates a table; flag excessive qualifications repeated across sections; flag metadiscursive filler and em dashes. Make one final concision pass, not a broad rewrite.

**E. SQJ compliance.** Check the official Instructions for Authors (do not rely solely on the archived proxy excerpt): abstract 150–250 words, 4–6 keywords, defined abbreviations, no citations in Abstract/Conclusion, decimal headings no deeper than 3 levels, editable `.tex`/`.bib`/figures, and author-confirmed Statements and Declarations including a Data Availability Statement. Preserve the single-blind review format. The collection page currently shows the submission deadline **15 January 2027**; confirm it before submission.

**F. Build & visual inspection.** Run the project's documented LaTeX build (for example `latexmk -pdf main.tex` in `sqj/`), check nonzero exit, unresolved references/citations, missing bibliography entries, overfull boxes, broken tables and captions, page count including declarations, and final PDF visual appearance. Compare the output to the 18-page starting PDF using the **same** class options; inspect each results table, footnotes, figure and first/last page. An `underfull` warning alone is not evidence of a factual error, but visible broken layout must be repaired.

**G. Final factual and administrative gate.** Do not mark `SUBMISSION_READY` until all author-owned facts are supplied and included, and all P0 factual conflicts are resolved. If a mandatory declaration is unknown, use `BLOCKED_AUTHOR_INPUT`, not a fictitious negative declaration.

## 8. Concrete audit search list

Use repository search to locate potential contradictions. Search is **inspection**, not authorization to replace every occurrence blindly:

```bash
rg -n -i 'mimo.?v2[.]5|mimo.?v2[.]6|mimo-v25|xiaomimimo2026mimov25' sqj/
rg -n -i 'temperature|all inference|1[.]0|0[.]0|sampling' sqj/
rg -n -i 'normalized candidate|raw generation|raw.input|compil(e|ation)|syntax' sqj/sections/
rg -n -i 'mcnemar|holm|bootstrap|permutation|p.value|significan' sqj/
rg -n -i 'hosted|three protocols|all three|revision|generation.*detection' sqj/sections/
rg -n -i 'statements and declarations|competing interests|funding|data availability|orcid|corresponding.author@example.com' sqj/
rg -n '—|–' sqj/sections/ sqj/main.tex
```

For `refs.bib`, ensure only **active, cited, relevant** entries are emitted in the bibliography. It is acceptable for historical references to remain in research archives; they must not remain as active, misleading citations for V2.6.

## 9. Deliverables and required report template

Create all outputs under `sqj/final_revision_reports/`; do not overwrite the exploration package or the Guide 18 audit. At minimum:

1. `00-LEAD-FINAL-REVISION.md`: baseline/final page count under identical layout, files changed, author decisions, resolved and unresolved issues, build status, scientific and editorial gate verdict.
2. `01-CLAIM-EVIDENCE-TRACE.csv`: `claim_id, manuscript_file, anchor, original_claim, revised_claim, evidence_file, evidence_anchor, edit_type, outcome, unresolved_flag`.
3. `02-CROSS-SECTION-REDUNDANCY-AUDIT.md`: repeated facts, decisions on where evidence appears once, anti-slop skills applied, final reviewer exceptions.
4. `03-CONSISTENCY-GATES.md`: stage inputs; temperature; compilation/Syntax; MiMo version; cohorts; exact McNemar/Holm scope; journal compliance; table/figure labels.
5. `04-AUTHOR-DECISIONS-AND-DECLARATIONS.md`: every missing or confirmed author fact, privacy-safe contact details (do not publish confidential information in diagnostics), current availability of signed-off statements, blocked vs ready.
6. `05-LATEX-BUILD-REPORT.md`: command, warnings/errors, missing cross-references, page count, table/figure visual QA, class geometry, report of any unavoidable overlength.
7. Separate concise writer reports `W00-...md` through `W09-...md` as assigned.
8. Compiled PDF **only when actually produced** and an exact link/path to the final source revision in the user's local project.

Each writer report must contain the short attestation:

> I read the current writing skills and Guides 18/20, made only evidence-grounded edits within my assigned file, then reread both guides and my final section to check for renewed table narration, numerical redundancy, unsupported causality, generic AI phrasing and excessive qualifications.

The lead must independently verify the substance; the attestation is not by itself sufficient.

## 10. Acceptance checklist (all gates required)

- [ ] Input representation correct: raw detector responses; normalized oracle and Phase 7 tools; archived Phase 5 extraction distinguished.
- [ ] Syntax 17/17 is honestly scoped to the archived recorded signal; no implication of independent universal Syntax coverage.
- [ ] Candidate-generation temperature is not falsely reported as 0.0; detector/teacher/feedback/revision stages correctly reported at 0.0; unrelated re-execution corpus not substituted.
- [ ] No active MiMo V2.5 version, reference or results are in the manuscript; the published V2.6 detector comparisons retain correct identity and unchanged numbers.
- [ ] Mixed Hosted revision aggregate excluded (or author-approved alternative with honest model provenance and **no** relabeling); Direct and Agentic results retained accurately.
- [ ] MiMo V2.6 citation and optional total-parameter figure verified; hosted-comparator roles accurate.
- [ ] No McNemar/Holm claim is attached to the published initial-to-final revision without matched output; reported bootstrap CIs retain their actual scope.
- [ ] No stale Phase 4/7 inferential p-values are presented as evidence for the current input hashes.
- [ ] No scientific point estimate, dataset partition, cohort or reference label silently recomputed or changed.
- [ ] Abstract still structured, 150–250 words, six or fewer approved keywords, no numerical inventory/citations; Conclusion has no citations.
- [ ] Every figure and table remains necessary, correctly labeled, referenced and visible; no deleted display is cited as a supplement unless an actual supplement exists.
- [ ] Author identity and required declarations are true, confirmed, present in the final PDF, and a Data Availability Statement is included.
- [ ] No author-unsupported claim that the manuscript is ready for submission.
- [ ] Every section writer completed its second skills/guides reread; the lead independently reread and checked the entire combined article.
- [ ] Final PDF builds cleanly with preserved template geometry and preferred page count ≤18 including references and declarations, or transparently reports why compliance/accuracy requires more pages.

**Final status values:**

- `READY_FOR_AUTHOR_SIGNOFF`: scientifically reconciled, format checked, only author final approval needed.
- `BLOCKED_AUTHOR_INPUT`: administrative declarations, unresolved author scope decision or missing contact metadata remain.
- `BLOCKED_EVIDENCE_CONFLICT`: a scientific inconsistency remains that cannot be supported by the frozen data.
- `BUILD_OR_LAYOUT_ISSUE`: document errors, unresolved citations, broken graphics or unacceptable layout remain.

**Remember:** The successful end state is **not** the maximum number of changes. It is the smallest evidence-grounded correction set that produces a clear, concise and scientifically faithful manuscript, followed by an independent editorial review that confirms the earlier redundancy problems have not returned.
