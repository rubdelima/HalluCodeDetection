# Guide 19 (Revised): Final Evidence-Only Exploration Before SQJ Manuscript Revision

**Project:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Target venue:** *Software Quality Journal* (SQJ), special collection on AI and agentic-based software testing  
**Mission:** verify existing research evidence and collect submission requirements **before any additional scientific writing or manuscript edits**  
**Audience:** lead exploratory agent and parallel read-only specialist agents  
**Scope:** the current 18-page manuscript, the original experiment code/logs, the frozen validation packs, the two attached concision-review reports, and the binding author clarifications  
**Language of deliverables:** English  
**Status:** investigation instructions, not a record of findings

> **HARD PHASE BOUNDARY: THIS IS EXPLORATION ONLY.** Do not edit `.tex`, `.bib`, figures, source datasets, result tables, configs, or any manuscript asset. Do not draft replacement paragraphs, a revised abstract, bibliography entries, declarations, or a final manuscript. Do not run LLM inference, generation, training, code revision, new model comparisons, or new inferential statistics. Produce *evidence* and a prioritized list of independently verifiable factual findings. The writer will act only in a later, separately authorized phase.

---

## 0. Read these sources first, in this order

1. **`review_reports/FACT_CHECK_BLOCKERS.md`**: B1–B7; specific `.tex` lines where factual issues were retained, including the deferred two-cell anomaly and the figure-font note. Locate its actual path; do not assume the prefix above.
2. **`review_reports/MASTER_REVIEW.md`**: the concision-editing record, source ownership map, what was preserved, what displays were removed, which skills were applied, and unresolved blockers. The author supplied this report. Treat its claims as *audit reports*, not as raw experimental proof.
3. **Guide 19 v1** (`19-pre-submission-evidence-only-exploration-guide.md`) and **Guide 19a** (`19a-author-decisions-final-reconciliation.md`). This v2 incorporates their useful technical checks and supersedes their instructions wherever they suggest writing or applying a patch during exploration. Neither v1 nor 19a should be necessary to interpret the deliverables of v2.
4. **Current research project**, specifically `main.tex`, `sections/*.tex`, its actual bibliography, `analysis/`, scripts, archived experiment outputs, result manifests and immutable/run snapshots. Use the source version corresponding to the **18-page** manuscript. Verify with source hashes, git commit or timestamps where feasible; do not silently mix it with the older 25-page manuscript.
5. **Latest PDF** (`main(3).pdf` / the actual current `sqj/main.pdf`) solely to identify publication-visible claims, labels, page numbers and table wording.
6. **Other concision reports**, if present: `EVIDENCE_PRESERVATION.md`, `FINAL_REDUNDANCY_AUDIT.md`, `CROSS_SECTION_REQUESTS.md`, per-section `00_*.md`–`08_09_*.md`. They are useful pointers but must not override raw/frozen scientific evidence.
7. **Previously validated experiment exports**, if present: `final_verification.zip`, `rq3_evidence_investigation.zip`, `rq2_evidence_investigation_2.zip`, `rq1_evidence_investigation.zip`, and existing RQ1/RQ2/RQ3 sign-offs. Inspect their actual member paths rather than guessing folder structure.
8. **Official SQJ submission guidelines and collection page** only for current journal requirements. Cite actual policy passages and access date in the compliance report.

### 0.1 What the two attached reports already establish as documentary leads

The concision agent reported: 25 pages in the old PDF and 18 pages in the current PDF; body prose approximately 10,070 → 6,700 words; section files edited by separate agents; tables 1–9 and Figures 1–2 retained; the RQ1 consensus figure, RQ2 precision–recall figure, Pyright grouping table and two case tables removed. **This is the editing history, not evidence of a scientific change.** Importantly, the 25-page PDF and 18-page PDF used different column layouts, so the page-count decrease is not a like-for-like estimate of textual savings.

The blocker report lists:

| Blocker | Recorded location (verify current line) | Current handling |
|---|---|---|
| **B1** detector input vs raw generation vs normalized code vs raw compilation signal | `sections/02_methodology.tex:146`; `sections/08_threats_to_validity.tex:19`; `sections/06_results_rq3.tex:20` | Evidence trace required; author's normalization purpose is already settled |
| **B2** comparative `0.0` vs historical candidate-sampling setting | `sections/03_experimental_setup.tex:71` and header comment | Author's intended stage distinction is settled; verify run-by-run parameters |
| **B3** obsolete hosted MiMo name vs **MiMo V2.6 Flash** | `sections/03_experimental_setup.tex:62,83`; `sections/04_results_rq1.tex:80,142` | Author's intended manuscript identity settled; verify actual run ID and metadata |
| **B4** author affiliation/email placeholders | `main.tex:41-42` | Obtain questions for authors; do not fill |
| **B5** `Statements and Declarations` input commented out | `main.tex:75`; `sections/10_statements_declarations.tex` | Confirm SQJ requirements and missing declarations; do not un-comment |
| **B6** two-cell MiMo pipeline difference retained in a frozen CSV | `analysis/rq3_evidence_investigation/final_verification/tables/V02-pipeline-differences.csv` | Verify only when material to an active retained claim; otherwise mark deferred |
| **B7** font-descriptor warning for feedback figure | `figures/rq3-feedback-transitions.pdf` | Packaging note; not a scientific blocker |

The MASTER_REVIEW reports no undefined references, zero overfull boxes, and 37 cited references in the compiled manuscript. **Do not treat those as guarantees of compliance or factual correctness.**

---

## 1. Binding decisions from the human author: do not re-litigate them

The author has explicitly settled the manuscript's intended scope on three issues. These are not competing hypotheses to be chosen by an agent. **Nevertheless, the precise implementation must still be traced to existing records.** Keep the two dimensions separate: `AUTHOR_DECISION` and `ARTIFACT_VERIFIED`.

### AD-1. Extraction/normalization is an intentional compatibility mechanism

The team used a fixed procedure to recover Python code from varied model response formats **without modifying the program's logic**. This is intended to maximize the comparability and usability of generated responses. **Do not label this design itself as an error or defect.**

Exploratory task: determine exactly which raw/normalized representation was used at each phase and how recorded Syntax labels were produced, including format or delivery-contract violations. The author has explained *why* normalization was used, but has not supplied the exact call graph, stage-by-stage input representation, or compile-signal derivation. Those details remain investigable.

### AD-2. Comparative evaluations were conducted at temperature `0.0`

The author confirms that the **comparative evaluations** used temperature `0.0`. Other generation/sampling was performed to obtain diverse examples; those samples belong to a different acquisition stage. The author does **not** want the manuscript to casually mention a second numeric temperature in a way that suggests the comparisons used it.

Exploratory task: identify the precise sampling/decoding configuration **separately** for (a) initial candidate/example collection, (b) teacher rationales and training data preparation, (c) evaluated baseline detectors, (d) fine-tuned detector comparisons, (e) detectors with static feedback, and (f) iterative revision. Verify recorded request parameters, defaults and provider behavior to the extent logged.

**Important scientific guardrail:** Do not conclude that a nonzero temperature was *only* used for training examples unless the preserved cohort provenance confirms this restriction. The report says a detection corpus was previously generated under a different sampling configuration. Distinguish **where candidate programs came from** from **how downstream judgments were sampled**. Report exact historical values in the *internal evidence ledger* even when the author prefers a concise, non-misleading article presentation. Never overwrite or conceal experimental logs.

### AD-3. The only MiMo version authorized for the manuscript is **MiMo V2.6 Flash**

This decision is final. **Do not suggest keeping MiMo V2.5 in the article.** The obsolete name must not appear in the eventual manuscript, its model roster, results, captions, citations or bibliography. Do not modify experimental outcomes or retag historical raw records to force this decision.

Exploratory task: verify the actual hosted endpoint/model ID used, identify obsolete mentions throughout the source, and check whether the published parameter count and reference really apply to **V2.6 Flash**. If the precise parameter count or official source cannot be substantiated, flag that metadata as unsupported for the later writer to omit or replace based on verified evidence. A historical obsolete version name may appear in *this audit report* only as a searchable legacy artifact and not as a recommended manuscript label.

### AD-4. All scientific outcomes remain frozen

No new inference, no new models or results, no reclassification of candidates, no altered denominators, no reinterpretation of four top-level labels into additional classes, no new ablations, no synthetic missing samples, and no unsupported causal attribution. The correction must describe the **existing** research truth, not manufacture a tidier experiment.

---

## 2. What the explorer is allowed and forbidden to do

### Allowed: strictly read-only verification

- Read code, config files, training scripts, existing prompts, model payload logs, JSONL/CSV/Parquet/SQLite, experiment manifests, run IDs, checkpoints' metadata, results and frozen audit packages.
- Inspect the latest PDF and `.tex` **without editing**, and cite exact locations where the statement to be verified appears.
- Trace a value through data flow: source response → extraction → reference labeling → tool diagnostic → model judgment → exported result. Read executed code and logs, but never rerun evaluated models.
- Use simple **deterministic** commands to inspect schemas, list distinct stored identifiers, check file checksums, verify joins or inspect frozen records. New aggregate findings are not permitted; any deterministic verification that checks an existing reported total must be labeled as a consistency check, not a newly conducted study.
- Read previously computed inferential-statistics outputs. Verify units, cohorts, script provenance and interpretation without re-running tests.
- Access official, public Springer instructions and check current submission requirements, without initiating a submission.
- Write **only to a new audit-report directory**, with no changes to source, raw data, `.tex`, `.bib`, figures, generated PDF or frozen audits.

### Forbidden, even if convenient

- No model inference, including asking evaluated SLMs to answer one more prompt, running their detectors, calling hosted model APIs, teacher rationale generation or a new static-feedback/revision protocol.
- No new training, fine-tuning, hyperparameter selection or dataset alteration.
- No new inferential tests (`McNemar`, Holm, bootstrap, significance calculations or new confidence intervals), even when the required raw data exist. Locate previously computed results only.
- No fresh reexecution of the reference test harness, Python compiler checks, Pyright or the revision agent on candidates to produce replacement measured outcomes. This includes “just verifying” the Syntax row with a different implementation. Trace original code and **existing logged outputs** instead. Read-only file inspection and arithmetic checking are allowed.
- No automatic code repair or edits to manuscript files. No replacement manuscript paragraphs, LaTeX patch, new figure, additional table for the article, editorial rewrites, abstracts, declarations or reformatting. No generating a revised PDF.
- No invented model parameter count, API version, author e-mail, affiliation, funding status, competing interest status, public data URL or approval of ethics statements.
- No assumption that every cited older audit is reliable because it uses the word “validated.” Its input and definition must be inspectable.
- No blanket “submission ready” claim before the author confirms administrative items and the subsequent writing/layout pass is done.

**Phase boundary for all agents:** deliver an evidence map, raw references, statuses and unresolved questions. The writing team will later decide how and where to alter prose.

---

## 3. Team and parallel working protocol

Launch **five read-only specialists** in parallel, coordinated by one **exploration lead**. More agents are unnecessary. Do not let each track perform the same repository-wide search indiscriminately: each has a unique primary responsibility.

| Specialist | Scope | Primary artifact |
|---|---|---|
| **A — Pipeline/Taxonomy** | response extraction, raw vs normalized code, Syntax semantics, compiler signals, role-specific data flow | `A-pipeline-syntax.md` |
| **B — Sampling/Temperature** | stage-specific temperatures, training-data provenance, baseline/specialized/feedback/revision sampling configs | `B-temperature-provenance.md` |
| **C — Model Identity** | MiMo V2.6 Flash endpoint, legacy-name inventory, model roster, parameter count and references, other model ID inconsistencies | `C-model-identity.md` |
| **D — Statistics** | previously computed bootstrap/McNemar/Holm evidence, paired units, cohorts and exact reporting status | `D-statistical-evidence.md` |
| **E — SQJ Compliance** | official guidelines, metadata/declarations, source packaging, layout questions, author-only facts | `E-sqj-compliance.md` |
| **Lead** | independent claim-to-source review, reconciliation between tracks, final evidence-only handoff | `00-final-exploration-handoff.md` |

**Parallelization rule:** every specialist may read any file, but must not write outside its own audit report. The lead works after reports arrive, verifies their crucial claims independently, resolves or explicitly preserves conflicts and produces a shared ledger. Agents must not approve their own unverified conclusions by consensus with one another.

**Context preservation:** a source line number in the *2026-11-24 blocker report* may no longer match current `.tex`. Search for the exact claim to establish the current anchor, then record both the historic lead and the current location. The writing agent will later patch by a stable source anchor, not by a stale line number.

---

## 4. Track A — Source-representation and Syntax/compilation forensics

### A.1 Questions to answer from implementation and stored records

1. Where is the raw generator response stored? Name the field and a representative existing record ID or hash.
2. Which extraction/normalization function transforms it, what cases does it accept, and which operations are disallowed? Distinguish **recovering delivered code** from **fixing missing or incorrect program logic**.
3. For each condition and run family, exactly which text did the **general-purpose detector**, **specialized detector**, **feedback-conditioned detector**, **rationale teachers**, **compilation stage**, **Pyright stage**, **reference harness**, and **revision agent** receive? A single blanket statement that “the model saw code” is insufficient.
4. Are teacher rationales allowed to see execution-derived evidence during *training-data creation*? Did detectors see oracle-derived evidence during *evaluation*? Trace the actual prompt payloads, not just prose.
5. Which data representation triggers assignment of the top-level **Syntax** label? When is a delivery-contract mismatch assigned? Is the recovered code still evaluated, and if so does that separate diagnostic get a top-level runtime/functional label or remain merely available for analysis?
6. Which previously recorded compilation signal populates the **`Compilation vs Syntax`** row: raw response, raw code fragment, normalized source, syntax-parent labeling signal or a composite? Is it independent of the reference label, or partly the same source of evidence (possible circularity)?
7. Reconcile the reported **17** held-out Syntax positives with the documented **15 grammar / 1 unusable / 1 contract-recoverable** split, **without redefining the class**. Examine previously recorded raw-versus-normalized compile differences and the frozen ledger.
8. For the reported **17 TP / 0 FP / 0 FN**, trace the original record keys and matching tool output. Explain why this row does or does not support a claim of universal Syntax coverage by Python compilation.
9. What exact part of `Threats to Validity` concerns a real measurement limitation rather than the deliberately broad compatibility handling? Does the text misdescribe which representation the detector saw? Record the discrepancy, not a rewrite.

### A.2 Required source leads

- `sections/02_methodology.tex`, especially §§3.2–3.3.
- `sections/03_experimental_setup.tex`, especially parsing and §4.5.
- `sections/06_results_rq3.tex`, especially the compilation row and its context.
- `sections/08_threats_to_validity.tex`, especially the raw-versus-normalized assertion.
- Existing `V02-syntax-ledger.csv`, `V02-pipeline-differences.csv`, `V03-tool-scopes.csv`, RQ3 claim ledger, code paths for parser, compiler and Pyright invocations.

### A.3 Required output tables

**Stage-to-input provenance:** `run_family | role | stage | source_field | exact_input_representation | preprocessing_function | logged_artifact | record_key | status`.

**Syntax decision ledger:** `record_key | reference_label | grammar_status | contract_status | raw_compile_signal | normalized_compile_signal | tool_comparison_signal | evidence_file:row | status`. Reuse frozen columns when present; mark absent columns `NOT_RECORDED`, not guessed.

**Potential circularity assessment:** state whether the tool signal and label share a generation source or identical compiled artifact; separate *agreement with a derived label* from *independent predictive validity*.

**Bounded verdict:** whether the manuscript's competing sentences can be reconciled with existing data, what cannot be known, and which claims the later writer must re-check. **Do not write the replacement sentences.**

---

## 5. Track B — Temperature and cohort-provenance verification

This track is **new and mandatory**. It was not adequately separated in Guide 19 v1, and the author has explicitly identified the correct conceptual distinction.

### B.1 Trace distinct operations, not one global temperature

Produce a matrix for **each** run family:

| Operation | Required evidence |
|---|---|
| Code candidate collection / generator runs | prompt template, model configuration, explicit temperature or provider default, run ID, date, generated candidate IDs, destination dataset |
| Dataset split and source provenance | which candidate programs entered train/validation/test, whether examples collected under a variable/nonzero setting also became held-out detector inputs |
| Teacher-rationale creation | teacher IDs, source candidate IDs, prompt evidence visible to teacher, actual decoding configuration if logged |
| Specialized fine-tuning | training split identity, optimization settings, any sampling steps and selection logs; **do not confuse training randomness with inference temperature** |
| General-purpose detector comparison | per-condition request settings, prompt, repeated calls, actual temperature field/default |
| Base vs fine-tuned detector comparison | exact inference setting for both conditions, including paired candidate IDs |
| Detector with/without static feedback | temperature equality across paired judgments and preserved request payloads |
| Direct, agentic and hosted revision | settings **per protocol**; explicit versus default temperature, any agentic framework overrides |

### B.2 Explicit questions

1. Which comparative evaluations **actually** have recorded temperature `0.0`, and where is that value enforced? Is it part of an API request, environment config, model runtime default or documentation only?
2. Does any comparative branch have a stored different value, or missing/implicit parameter? If so report `CONFLICT` or `NOT_RECORDED`, without silently overriding the author's statement.
3. Were candidates used for the held-out detector cohort originally generated using a separate acquisition temperature? If yes, that fact remains part of dataset provenance even when subsequent detector comparisons used `0.0`.
4. Are training examples, validated candidate programs, teacher explanations and final revision outputs different populations, and do the manifests distinguish them?
5. Is there evidence that the special sampling configuration was restricted **only** to examples used for specialized training? If not, flag the restriction as unsupported. Never assert that the held-out cohort shares a decoding setting with the detector merely because it is later used in the same experiment.
6. Does the historic experiment archive contain sufficient information for another researcher to reproduce the candidate-generation process without an invented setting? Record any documentation gap for the author/writer to decide later.

### B.3 Internal reporting policy

- The internal report must give the *actual recorded values*, including any value other than `0.0`, as evidence. **Do not erase historical truth to satisfy an editorial preference.**
- The binding manuscript intention is to foreground `0.0` for the comparative evaluations and describe earlier candidate collection separately, without falsely claiming every stage used `0.0`.
- Do **not** propose a polished sentence or edit the manuscript here. Report a stage-by-stage verified mapping and any unresolved configurations.

**Deliverable:** `B-temperature-provenance.md`, including a reference matrix and a clear `AUTHOR_DECIDED / ARTIFACT_VERIFIED / UNRESOLVED` split.

---

## 6. Track C — MiMo V2.6 Flash and model identity

### C.1 Binding outcome and investigable evidence

The **only manuscript label permitted is MiMo V2.6 Flash**. The work here is to verify that the retained published results can be attributed to the corresponding experimental endpoint and to document the stale manuscript artifacts. Do not conduct an open-ended contest between alternative model versions; do not propose keeping the older one.

### C.2 Required checks

1. Locate the canonical hosted model ID in request logs and saved responses, e.g. `mimo-v2.6-flash` if confirmed. Do not assume that a narrative roster alone proves the endpoint actually called.
2. Trace `raw_id → aliases → saved prediction/result records → displayed model name`. Record the API provider/date and immutable revision if available. When the provider exposes only an alias, say precisely what is and is not known.
3. Inventory **every obsolete MiMo mention** in the active manuscript tree: `main.tex`, section files, `.bib`, table generators, plot sources, captions and references. The later writing phase should remove them; **do not remove them now**.
4. Identify which technical claims in the model roster (especially the parameter count) are supported by **V2.6 Flash documentation**, not earlier-version documentation. Distinguish official model documentation from secondary source or historical paper labels.
5. Check role separation: the 14 general-purpose local SLMs versus the two hosted comparators. Do not silently merge cohorts or relabel output rows.
6. Independently scan the other model names for mismatch between published tables and actual run IDs, particularly base/adapted Gemma family and any alias used in results.
7. For the phrase “small language models,” identify any **already documented operational selection criterion** and model roster boundary. If none exists, report that the author must define it; do not invent a universal parameter cutoff.

### C.3 Required outputs

- `C-model-identity.md`: a canonical roster with actual source IDs, roles, provenance and supported technical metadata.
- `C-obsolete-identifier-locations.csv`: `file | line/anchor | obsolete_text | existing_expected_id | evidence | author_decision_confirmed | verification_status`.
- A specific **MiMo V2.6 Flash evidence verdict**: `AUTHOR_DECIDED`, `ENDPOINT_CONFIRMED/UNVERIFIED/CONFLICT`, `PARAMETER_COUNT_CONFIRMED/UNVERIFIED`, `SOURCE_CONFIRMED/UNVERIFIED`.
- **No replacement model citation** created during this phase; only verified source links and excerpts for later bibliography editing.

---

## 7. Track D — Statistical evidence already in the research record

### D.1 Locate the exact unreported or underreported method

The manuscript's §3.6 states that the revision study used **two-sided exact McNemar** and **Holm adjustment** over a predefined model-level comparison family. The retained RQ3 results emphasize **task-clustered percentile bootstrap** intervals. The immediate question is whether the McNemar/Holm outputs actually exist for **revision** (not merely for RQ2) and whether the manuscript correctly describes what was run.

Search archived statistics reports, frozen per-model revision files, script outputs, analysis notebooks and validated audit packs for: stored discordant-pair counts, pre-specified comparison family, unadjusted and adjusted p-values, eligible units, excluded runs, script/commit ID and source cohort.

### D.2 No new testing

**Do not compute McNemar, Holm, a new bootstrap, new confidence intervals or new p-values.** If the methods are written in code but no preserved results show they were executed on the reported cohort, distinguish `IMPLEMENTED` from `EXECUTED_AND_RECORDED`. Source code implementing a test does not prove the reported study ran it. Do not copy McNemar results from the **RQ2** analysis and present them as the revision result.

### D.3 Other checks tied to interpretation

- For RQ1/RQ2: 113 tasks and 1,243 candidate programs; repeated detector calls aggregated per candidate; no pseudo-replication.
- For RQ2: four selected fine-tuned checkpoints are four conditions, not independent treatment replications; verify reported paired task-clustered bootstrap outputs.
- For RQ3 feedback: 24,860 attempted and 24,835 valid detector-candidate pairs, with 19 ties and 6 missing responses; verify stored exclusions and the repeated candidate structure.
- For RQ3 revision: distinct Direct/Agentic/Hosted eligible cohorts, evaluable counts, 542 eligible tasks and existing stored intervals; inspect whether task-level clustering and units described match the actual stored process.
- Distinguish the **exact-set** decision ledger from **binary failure-alert** transitions. They cannot be summed as one statistic.
- Confirm the denominator of the “always Correct” baseline, Runtime support, Syntax support and independent validation comparisons; no novel aggregates or reranking.
- Check any statement of statistical significance, equivalence or causality against preserved estimates; report conflicts only.

### D.4 Required evidence ledger

`declared_method | RQ/protocol | target outcome | paired_unit | cluster | comparison_family | output_file | output_key | result_exists | result_reported_in_manuscript | evidence_status | concern`.

**Verdict:** for McNemar/Holm select one documented status: `OUTPUT_FOUND_AND_SCOPED`, `IMPLEMENTATION_ONLY`, `NO_STORED_OUTPUT`, `CONFLICTING_OUTPUT`, or `NOT_INSPECTABLE`. Explain what each status means for the future manuscript revision without preparing revised text.

---

## 8. Track E — SQJ guidelines, metadata, disclosures and layout

### E.1 Verify official sources at audit time

- Journal instructions: <https://link.springer.com/journal/11219/submission-guidelines>
- Special collection: <https://link.springer.com/collections/fhbcieibih>

Read the current journal-specific instructions and the applicable Springer Nature policies. Record the **date consulted**, the exact relevant instruction/paragraph and any ambiguity. Do not substitute another Springer journal's instructions.

Check the required or conditional status of: abstract length and labels, keyword count, required `sn-jnl` class/options, initial review layout versus publish layout (including `iicol`), figures and source assets, author/affiliation/corresponding-email fields, statements/declarations, competing interests, funding, contributions, data availability, research-code availability, ethics/consent if applicable, policy on AI use in research and manuscript preparation, citation/reference requirements, and special-issue submission workflow.

**Do not promise or infer that a two-column PDF is permitted** merely because it compiles. If instructions do not explicitly prohibit/require a mode, report the actual wording and `NOT_SPECIFIED`, not an invented rule. Likewise, the manuscript's 15–18-page goal is author-defined, not a journal-mandated maximum unless the official guidance says so.

### E.2 Read-only audit of current sources

Existing leads: `main.tex:41-42` contains placeholder affiliation and corresponding email; `main.tex:75` comments out the declarations file; the current PDF has **no declarations**, so the 18 pages do not yet include them. Verify these exact anchors against current files.

Inspect `sections/10_statements_declarations.tex` as a draft source: identify whether it contains placeholders, missing categories or unverified claims. **Do not activate it, fill it, compile or submit.**

Check whether all output assets are present in the actual project and whether the RQ3 feedback figure's reported font-descriptor issue is a packaging matter; no need to turn it into a scientific blocker. Check existing `main.tex` class options and identify whether a proper submission-format build will require a different option, but do not recompile during exploration.

### E.3 Author-owned information queue

Identify only questions the author must answer, without assuming answers:

- Correct full names, institutions, departments, cities/countries and corresponding author email(s).
- Actual funding and grant identifiers, or verified absence, per journal wording.
- Competing interests, actual author contributions and approval of the final manuscript.
- Which source code, datasets, trained adapters, prompts and results **actually exist**, are available for deposit and may be legally shared. Record verified URLs/DOIs only; do not claim material is public before it is.
- Whether human-participant, ethics or consent declarations apply to this particular study; do not fabricate approvals or “not applicable” statements.
- The exact role, if any, of generative AI assistance in drafting/editing and its disclosure requirements under current policy. Distinguish research use of models from editorial assistance.

Deliver a short author questionnaire containing only outstanding facts; the explorer must not write the actual declarations.

### E.4 Outputs

- `E-sqj-compliance.md` with matrix: `policy_item | official_source_url | exact_rule_or_section | required/conditional/recommended/not_specified | actual_manuscript_status | evidence | human_question`.
- An administrative readiness list separated from scientific evidence issues.
- A note on `iicol`/single-column status and why the 25→18 page comparison is layout-sensitive.

---

## 9. Additional cross-track science integrity checks

These checks require **no new empirical evaluation** and must not sprawl into a new research project.

**9.1 Detector versus teacher evidence.** Ensure teachers creating training rationales could receive execution outcomes only in the recorded training-data phase; detectors evaluated without an oracle should not be described as receiving reference outputs. Cross-check Tracks A and B.

**9.2 Definition-sensitive Syntax results.** A compiler row that matches a Syntax label constructed with compilation evidence cannot automatically be advertised as independent generalization. Keep the distinction between grammar, delivery-contract and output extraction in the evidence report, without changing labels or inventing new classes.

**9.3 Class recognition versus binary failure detection.** Misnaming Runtime as Functional often raises a failure alert despite incorrect diagnosis. Locate and flag any manuscript sentence implying that every Runtime class miss was a release of failing code. Verify against existing RQ1 contingency and case records.

**9.4 Comparability and statistics.** Guard task clustering, paired conditions, repeated judgments, the two hosted comparators, and non-identical revision cohorts. Uncertainty methods cannot be transferred between cohorts simply because the outcome names look similar.

**9.5 Scientific preservation after concision.** Read `EVIDENCE_PRESERVATION.md` if available. Verify that critical RQ1/RQ2/RQ3 figures, conclusions and denominators in the **current** manuscript still correspond to stored results, without requiring the return of removed case tables or extra charts. Use `MASTER_REVIEW.md` as a preservation inventory, not as proof.

**9.6 Disabled declarations.** A clean build with no citations missing does not mean a complete submission. Missing declarations and placeholders are administrative evidence gaps, not research result gaps.

**9.7 Historical anomaly and image note.** B6 is deferred unless it materially contradicts a retained claim. B7 is a packaging/rendering observation only. Do not expand the scientific manuscript merely to mention them.

---

## 10. Evidence quality, citations and statuses

The explorer must keep **the author's decisions** apart from **what logs prove**.

Use two separate fields:

- `decision_status`: `AUTHOR_DECIDED`, `NOT_AUTHOR_DECIDED`, `AUTHOR_INPUT_REQUIRED`.
- `evidence_status`: `VERIFIED_FROM_RAW`, `VERIFIED_FROM_FROZEN_AUDIT`, `REPORTED_IN_REVIEW_ONLY`, `CONSISTENT_NOT_VERIFIED`, `CONFLICT`, `NOT_RECORDED`, `NOT_ACCESSIBLE`, `NOT_APPLICABLE`.

**Examples of proper classification:**

- “MiMo must be V2.6 Flash in the manuscript” → `AUTHOR_DECIDED`; until an original request log is found, its endpoint proof may remain `REPORTED_IN_REVIEW_ONLY`.
- “Comparison temperature was 0.0” → `AUTHOR_DECIDED`; verify it separately for detector baseline, specialized, feedback and revision settings, without silently assuming identical defaults.
- “Normalization maximized compatibility without logic repair” → `AUTHOR_DECIDED` for design intent; mark code-path mechanics as verified only after inspection.
- “Exact McNemar with Holm was executed and stored for revision” → `NOT_AUTHOR_DECIDED`; requires actual preserved statistical outputs.
- “No competing interests” → `AUTHOR_INPUT_REQUIRED`, regardless of whether the existing `.tex` is empty.

Every claim should contain **at least one concrete pointer** (`file`, line / section, stable row ID, manifest/run ID, source hash where possible). Do not substitute a prose report for a record when the record is present. If the source does not support the claim, say precisely what is missing.

**No false conflict resolution:** if the latest authored PDF contradicts logs, report the contradiction. Do not silently rewrite the evidence or call the author's instruction technically verified without source proof. A mismatch may require a later author decision, but exploratory agents do not take that decision on the author's behalf.

---

## 11. Deliverables: evidence-only, with no manuscript patches

Write the following files **only** inside `sqj/pre_submission_exploration_v2/` or another new, isolated audit directory. If the path already exists, use a new uniquely named investigation directory without overwriting the previous audit.

```text
pre_submission_exploration_v2/
  00-final-exploration-handoff.md
  01-evidence-ledger.csv
  02-source-provenance-manifest.md
  03-unresolved-author-questions.md
  04-cross-section-factual-conflicts.md
  A-pipeline-syntax.md
  A-syntax-record-ledger.csv
  B-temperature-provenance.md
  C-model-identity.md
  C-obsolete-identifier-locations.csv
  D-statistical-evidence.md
  E-sqj-compliance.md
  05-read-only-activity-log.md
```

### 11.1 Minimum schema for `01-evidence-ledger.csv`

`issue_id,priority,decision_status,evidence_status,question,manuscript_file,manuscript_anchor,source_artifact,source_location,source_run_or_row_key,source_hash,reference_definition,verified_fact,remaining_gap,impact_on_current_claim,requires_author_input`

Do not place a suggested replacement paragraph in this CSV. A later writing agent will determine wording using the verified facts and writing skills.

### 11.2 Final handoff headings (use exact names)

1. **Executive evidence summary** (max 250 words).
2. **Author decisions preserved** (AD-1, AD-2, AD-3, AD-4, each with separate verification status).
3. **B1 — Representation and Syntax/compilation findings**.
4. **B2 — Temperature by experiment stage**.
5. **B3 — MiMo V2.6 Flash identity and obsolete-name inventory**.
6. **Statistical outputs: found, missing or mismatched**.
7. **SQJ requirements and author-owned declarations**.
8. **Other factual conflicts affecting the current 18-page paper**.
9. **Evidence-backed issues to hand to the later writer** (just file/claim/evidence, **no rewritten text**).
10. **Unresolved questions and access limitations**.
11. **Read-only and no-new-inference certification**.
12. **Exploration completion verdict**.

### 11.3 The exploration completion verdict

Choose exactly one:

- `EVIDENCE_COMPLETE_FOR_WRITING`: mandatory scientific factual questions have traceable answers; human-owned declarations may remain explicitly queued.
- `EVIDENCE_COMPLETE_WITH_AUTHOR_QUESTIONS`: scientific data are sufficiently traced; unresolved author decisions or administrative disclosures remain.
- `EXPLORATION_BLOCKED`: source records required to correct a materially misleading method/result claim are unavailable or irreconcilable.

These verdicts authorize **only a subsequent human review** of the evidence report. They do not themselves authorize edits, submission or a “ready-to-publish” declaration.

---

## 12. Acceptance gates for the exploration lead

The lead must review each specialist report and independently inspect the cited source for **at least one decisive claim per track**, plus every high-priority conflict, before signing off.

| Gate | Pass criterion |
|---|---|
| **G1 — Author decisions** | AD-1/2/3 explicitly recognized; no subagent attempts to overturn them through editorial preference |
| **G2 — Pipeline map** | Exact raw/normalized inputs and role/phase provenance recorded, including detector and oracle |
| **G3 — Syntax signal** | The 17/0/0 comparison is traced to its actual logged signal, and potential label/tool circularity is assessed |
| **G4 — Temperature** | All comparison families checked separately; candidate collection and training-data origin not conflated |
| **G5 — MiMo** | Endpoint provenance, model metadata, obsolete mentions and source applicability documented without changing outcomes |
| **G6 — Statistics** | Existing bootstrap/McNemar/Holm outputs located or clearly marked absent; correct cohort/unit; no new inferential calculations |
| **G7 — SQJ** | Current official requirements documented, missing declarations and author metadata queued, layout ambiguity checked |
| **G8 — Cross-paper truth** | Claimed corrections do not assume new results, new RQs, unobserved model behavior or unsupported causal effects |
| **G9 — Source integrity** | No source/artifact/manuscript modifications, and read-only activity is logged |
| **G10 — Quality control** | Second pass against this guide finds no unsupported promotion from author decision or audit report to raw-data proof |

**Gate failures are not invitations to improvise results.** Identify the blocked evidence, whether a known existing repository/archive could contain it, and the minimum human action needed to retrieve it.

---

## 13. Lead agent execution protocol

**Wave 0 — Discovery:** Confirm the current source snapshot, verify attachment/report locations, enumerate experimental audit assets, and record a source manifest. No source edits.

**Wave 1 — Parallel evidence recovery:** Launch Tracks A–E. Each subagent reads only; its output must identify paths, rows/line anchors, status, and uncertainties. Each must stop if the required material is absent instead of fabricating facts.

**Wave 2 — Cross-track verification:** Compare A vs B on candidate and detector populations; A vs D on Syntax and feedback units; C vs A/D on model aliases; E vs the latest project tree on declarations and layout. Track every contradiction to its source.

**Wave 3 — Independent audit:** Lead rereads this guide, the author's decisions, `FACT_CHECK_BLOCKERS.md`, `MASTER_REVIEW.md` and the five reports. For every claimed resolution, inspect at least one primary source. Audit for accidental conflation of raw/normalized sources, training/inference temperature, older/newer hosted IDs, RQ2/RQ3 statistical procedures, and independent vs derived tool labels.

**Wave 4 — Deliver evidence-only handoff:** Produce the output package, short verified conclusions and unresolved queue. Do not draft manuscript language, open a writing task, edit LaTeX or recompile. **STOP** and request human review before any writing-phase task.

### Message the lead should send when done

> The final exploratory evidence audit is complete. No new model inference, statistical testing, experiment, or manuscript editing was performed. The attached reports distinguish the author's settled decisions from implementation-verified facts, record stage-specific sampling/temperature, trace the Syntax/compilation signal, establish the supported MiMo identity and metadata, identify preserved statistical outputs, and list SQJ author-owned requirements. Any remaining uncertainty is documented with its source gap. The manuscript remains unchanged, pending a separately authorized writing pass.

---

## 14. Exit condition

**The exploration is finished when we know exactly what the preserved artifacts support, not when the text has already been rewritten.** A narrow, source-backed investigation with explicit unresolved facts is preferable to a broad, reassuring report that silently conflates candidate generation with detector evaluation or treats an obsolete model label as a valid identity. The writing agent can later apply the project's scientific writing skills, preserve concision, and recompile the journal submission **only after the human author accepts this exploratory handoff**.
