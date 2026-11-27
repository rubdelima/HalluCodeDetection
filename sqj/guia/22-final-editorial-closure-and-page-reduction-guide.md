# Guide 22 — Final Editorial Closure and Page Reduction

**Project:** HalluCodeDetection  
**Target:** Software Quality Journal (SQJ)  
**Manuscript:** Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback  
**Role:** Final manuscript editor, not experimental investigator.  
**Language:** English.  
**Goal:** Close the scientific writing phase and deliver a concise, accurate manuscript of at most 18 pages, including required declarations, while preserving the frozen experimental evidence.

## 1. Binding author decisions and limits

This guide supersedes the proposed scientific reanalysis and reexecution stages following Guide 21. The author has closed the experimental phase. Do not reopen it. The author explicitly accepts the revised protocol terminology, declines further experimental work, retains the benchmark-specific behavior of MBPP/249, and prioritizes writing and page reduction.

- Preserve the existing three RQs, scientific focus, four detector outputs, checkpoints, reference labels, predictions, and numerical results. Preserve the title unless a demonstrably necessary correction is approved.
- Do not run inference, training, benchmark execution, compilation of candidate programs, Pyright, statistical tests, new metric computations, sensitivity analyses, oracle checks, or other experimental analyses. Manuscript compilation with LaTeX and editorial inspection are allowed and required.
- Do not edit experimental source code, configurations, datasets, checkpoints, original results, previous audit files, or evidence. Changes are limited to manuscript sources and presentational assets; existing verified numbers may be transcribed or reformatted, never recomputed.
- Leave MBPP/249 and its order-sensitive evaluation unchanged. Do not introduce it into the paper, the threats section, or a new experimental workstream. Do not claim the local oracle has been independently shown equivalent to every official EvalPlus behavior.
- Keep the hosted revision cohort out of the revision protocol comparison. Retain the hosted detection comparators where already supported. Do not conflate MiMo V2.5 archived revision outputs with MiMo V2.6 Flash detection outputs.
- Do not introduce new RQs, experiments, ablations, figures, broad related-work expansions, or lengthy audit narratives. No new discussion section. Use the existing section structure, journal-compatible layout and one-column figures where readable.
- Keep required declarations, truthful limitations, and necessary methodological definitions even under page pressure. If author metadata is unavailable, flag it rather than inventing it.

## 2. Sources and editorial preflight

Use the newest actual `sqj/` LaTeX tree and PDF, not an obsolete draft. Read Guide 20, the Guide 21 audit and its primary excerpts, and the existing validated RQ dossiers as needed to confirm definitions and numbers. The current author decisions govern scope; primary records govern factual descriptions. Do not reinstate historical issues already fixed.

Inspect `methodological_consistency_audit_2026-11-25.zip` (or its extracted directory), particularly:

- `00-EXECUTIVE-REPORT.md`, `02-issue-register.csv`, `03-author-decision-queue.md`;
- `A01/protocol-matrix.csv`, `A01/metric-provenance.csv`, `A01/trajectory-evidence.md`, `A01/cycle-stats.csv` if present, and `evidence/phase6/run_py_200_300.txt`;
- `A02/oracle-contract.md`, `A02/label-and-subtype-audit.csv`, `A04/scoring-contract.md`, `A05/paired-feedback-contract.md`;
- `A06/threats-audit.csv`, `evidence/manuscript/manuscript-anchors.txt`, and the signed RQ3 evidence and Guide 20.

The audit contains historical findings already addressed in the current manuscript: hosted revision row removal, MiMo V2.6 Flash 309B detection metadata, phase-specific temperatures, and bootstrap instead of unrelated McNemar/Holm results. Check current text before editing. Do not label a historical observation a current defect without seeing it in the current source.

If a real factual conflict remains, qualify or omit the affected claim rather than silently resolving it or opening a new investigation. Record the exact unresolved point for the author. Do not fabricate a uniform protocol that was not used.

## 3. Mandatory terminology and protocol definitions

| Internal/historical name | Publication terminology | Definition |
|---|---|---|
| Phase 1 | One-shot generation | One initial code generation from the programming specification, without static-feedback revision. |
| Phase 6 `direct` | Single-agent revision | Fresh initial generation, static checking, and optional full-code replacement by the same model acting as generator and reviewer. |
| Phase 6 `agentic` | Dual-agent revision | Developer and Analyzer roles use separate interaction histories; the Developer generates/revises code, the Analyzer reviews code and static diagnostics and chooses submit or revise. |
| Hosted | Hosted-model cohort / hosted detection comparators | Remote API inference; not an experimental revision architecture. The archived hosted revision runs followed the single-agent path and remain excluded from the revision comparison. |
| `cycles` / `len(rounds)` | Static-analysis rounds | One stored check of the current candidate, using compilation and Pyright only when compilation succeeds. Not a count of edits, model calls, or independent generation attempts. |

Use these names consistently in Methods, Setup, RQ3, tables, captions, figures, abstract, conclusion and threats where relevant. Internal identifiers may remain in code, replication artifacts or a parenthetical mapping on first use; do not rename data keys or paths. Dual-agent means two roles, not necessarily two different checkpoints. Do not describe tool calling as autonomous when orchestration invokes the tools. Avoid implying that Phase 1 is a matched one-shot control for Phase 6: the latter uses fresh initial candidates and distinct generation conditions.

### Suggested replacement for the existing Setup paragraph

Adapt to the actual section and avoid repeating it in Results:

> We evaluated two static-feedback revision protocols. In single-agent revision, the generating model reviews the current candidate and may submit it or return replacement code. In dual-agent revision, a Developer generates or revises code, while an Analyzer with a separate interaction history decides whether to submit or request revision. Each static-analysis round checks compilation and runs Pyright only if compilation succeeds. Both protocols allow at most five rounds and four applied revision steps. At the final round, the single-agent protocol stops before review, whereas the dual-agent Analyzer may record a decision without a further revision. EvalPlus test results are not exposed during revision.

The four-step bound means a maximum of four opportunities to apply a revision, not four actual changes; revisions can be absent, unchanged or empty. Do not equate round counts with token use, latency or cost. If space is tight, include the cap asymmetry in a short clause rather than a separate subsection.

## 4. Preserve and qualify the RQ3 revision results

The audit confirms the stored arithmetic and same-run initial/final pairing, not identical oracle versions. Report the existing 11-local-model cohorts (6,193 attempted each), 542 of 563 tasks in the paired reanalysis, and the following frozen numbers:

| Protocol | Evaluable | Corrections | Regressions | Net change, pp (95% CI) | Mean rounds | At five rounds |
|---|---:|---:|---:|---|---:|---:|
| Single-agent | 5,962 | 472 | 255 | +3.64 (2.55 to 4.81) | 1.854 | 985 |
| Dual-agent | 5,957 | 533 | 145 | +6.51 (5.24 to 7.94) | 1.534 | 405 |

Retain the existing task-clustered percentile bootstrap intervals. Do not claim these are a direct between-protocol statistical contrast. Mean rounds and cap counts describe attempted runs; transition counts describe evaluable pairs. Explain the scope of 542 tasks: 21 MBPP tasks were absent from the cache used for retrospective initial evaluation. Six dual-agent final outputs were empty, one overlapping the missing-task exclusions; the remaining five reduce the paired denominator. The dual-agent implementation lacks the single-agent empty-revision guard. Disclose the exclusions and do not interpret the table as unconditional end-to-end reliability.

Suggested concise provenance statement:

> Initial outcomes were reconstructed retrospectively by evaluating stored first-round candidates, whereas final outcomes came from the archived execution records. The paired analysis covers 542 tasks; 21 MBPP tasks were unavailable in the retrospective benchmark cache, and five additional dual-agent runs lacked usable final code.

If describing all six empty finals, state the one overlapping exclusion. The extraction versions differed across initial and final evaluation; acknowledge this as a measurement limitation (direction and magnitude unquantified). Do not assert identical evaluators, common extraction versions, complete revalidation, or that the observed gain is immune to these differences. No new statistics or oracle evaluations are authorized.

Interpretation: corrections outnumbered regressions within each evaluated cohort under the observed full protocol. Neither the lack of an iteration-only control nor the distinct role/prompt/termination design permits isolating the causal effect of tools or agent architecture. Retain the verified qualitative residual-functional-failure example if it earns its space. Delete repeated round descriptions from Results after moving the operational definition to Setup.

For space, the revision table may omit the redundant absolute net column if the corrections, regressions, evaluable counts and percentage-point intervals remain. Do not create a new rounds chart. Keep any existing round summaries only if needed for interpretation.

## 5. Other essential writing corrections (no numerical changes)

### 5.1 Reference labeling and extraction

Keep Syntax, Runtime, Functional, Correct and the existing multilabel semantics. Syntax is an operational archived category that includes grammar failure and certain delivery/extraction failures. Do not describe all Syntax labels as invalid Python or assert that the current classifier contains an explicit contract-mismatch rule. The audit found that recovered compiling code is evaluated by the current classifier, and 20 frozen corpus labels (two held-out) depend on earlier extraction behavior. Describe the archived outcome definitions rather than retroactively attributing a universal rule to the current code. State the extraction-version limitation briefly; no relabeling. Avoid unsupported exclusive subtype counts or precedence rules. Runtime includes exceptions and timeouts; the 30-second limit is per launched execution process, not necessarily per test. Correct is relative to the available tests. Runtime and Functional can co-occur. Clarify that detector input is the raw stored response and the oracle uses extracted/normalized code without logic repair. Distinguish the detector from the oracle in every pronoun and description.

### 5.2 Aggregation and invalid responses

Do not silently standardize evaluation definitions to match an ideal design. Existing RQ1/RQ2 candidate labels use per-label majority; RQ3 feedback baseline uses whole-set majority of three responses, with all-distinct sets excluded. Phase 7 uses one response per pair. The feedback result is therefore a comparison of recorded conditions, not a pure intervention on an otherwise identical inference procedure. Specify the actual binary-alert reduction for each published table using its signed derivation (A04's scoring-contract and prior RQ1 guidance differ on binary reduction; resolve by inspecting the existing calculation code/ledger only, without running it). Do not assume a single rule throughout if evidence differs. If unresolved, narrow the metric description and flag it. Preserve the 24,835 valid of 24,860 potential pairs, 19 whole-set ties and six missing feedback responses; do not imply label-wise majority can tie with three valid binary votes. Keep actual invalid-output and missing-response policies distinct. Acknowledge the 18 historical Phase 4 error-flagged records with `syntax` predictions and the distinct RQ2 exclusion of three OOM indices as appropriate to the affected populations. Do not retroactively change scoring, describe infrastructure errors as genuine code defects, or claim all missing responses were treated uniformly. Prefer compact method sentences and one limitations clause over an extra table.

Suggested RQ3 qualification:

> The no-feedback condition reduces three responses by whole-set majority, whereas the feedback condition uses one response. The comparison therefore includes differences in both prompt content and prediction aggregation.

### 5.3 Static tools and statistical scope

Describe 17/17 as the archived compilation signal against the composite Syntax label under the recorded preprocessing pipeline, not independently verified grammar detection or validation by the current extractor. Pyright matches a parent Runtime class, not necessarily the observed exception mechanism. Keep offline OR/AND as retrospective combinations and preserve the existing figures and numeric findings. Feedback bundles diagnostic content and reliability instructions. Report the already used task-clustered bootstrap; do not reintroduce the mismatched historical McNemar/Holm results or stale significance outputs. Existing anchors verify phase-specific temperatures (candidate acquisition 1.0; teacher, detector, feedback and revision 0.0 as documented), hosted detection roster and 309B MiMo parameter count; do not regress them. Where configuration values are inferred rather than logged, avoid overclaiming verification.

### 5.4 Fine-tuning and claims

Keep all four evaluated specialized checkpoints and their reported metrics. Describe only verified training/selection provenance, acknowledge incomplete recovery of training configuration for two checkpoints as a reproducibility limitation if necessary, and do not imply that four checkpoints are independent replications or that teacher rationales alone caused observed differences. Keep the existing main RQ2 trade-off: fewer false alarms can coexist with lower failure recall. Do not expand the training section, add an ablation, or promise a rerun. Verify teacher roles in the model table against existing confirmed records if a simple editorial correction is needed.

## 6. Compact threats to validity

Do not turn the audit into a long catalogue of defects. Edit the existing threats section in place, ideally using no more than its current space. Retain the few material limitations and place operational definitions in Methods rather than duplicating them here. The author specifically wants only a concise treatment of external validity; distinguish that from internal/measurement issues, which may be handled in Setup or Results.

- External validity: function-level Python tasks from HumanEval+/MBPP+ and the particular model roster constrain generalization to repositories, other languages and industrial testing. Specialized results are limited to the evaluated Gemma family/configurations. Public benchmark exposure during pretraining cannot be ruled out; task-disjoint splits do not establish absence of pretraining contamination.
- Measurement/internal validity: archived extraction behavior and differing initial/final evaluation versions may affect revision transitions; no equivalent iteration-only control isolates feedback effects. Unequal detector repetition/aggregation and different stopping rules constrain interpretation. Disclose in the closest relevant section, not multiple times. Preserve test-suite-relative correctness.
- Reproducibility: note missing historical training artifacts only where relevant to reproducibility, without claiming access or completeness that has not been established.

Possible concise replacement paragraphs (adapt and merge with existing text; do not blindly append):

> The experiments use function-level Python tasks and a fixed set of model configurations, limiting generalization to other languages, repository-scale code, and industrial testing workflows. The task-disjoint split prevents overlap between experimental partitions but cannot rule out benchmark exposure during model pretraining. Specialization results concern the evaluated Gemma checkpoints.

> Revision transitions combine retrospectively evaluated initial candidates with archived final outcomes obtained under different extraction versions. Their sensitivity to this difference is unknown. Without a matched iteration-only control, the observed changes cannot isolate the effect of static feedback. Differences in response aggregation and stopping rules also constrain comparisons across conditions.

The second paragraph may be shortened if equivalent disclosures already appear in Methods or Results. Do not call internal validity issues external threats. Do not mention MBPP/249, propose new investigations, or make an unqualified assertion of oracle equivalence.

## 7. Page budget and editorial strategy

The author reports a current 19-page manuscript and a hard target of at most 18 pages including declarations. Establish the current page count by compiling the actual source; the audit snapshot had 18 pages before the reported latest state. Never report a page count for an uncompiled version. Do not rely on the older PDF as proof of the latest page count.

Work in this order:

1. Reserve space for author metadata and required Statements and Declarations. Keep the approved journal-compatible layout; no artificially small font, negative spacing hacks, aggressive margin manipulation or unreadable figure/table scaling.
2. Replace existing paragraphs for protocol definitions and essential qualifications rather than adding new paragraphs everywhere. Remove repeated methodology descriptions in RQ3 Results.
3. Tighten Introduction, Related Work and Conclusion by cutting generic motivation, redundant background, repeated result values and broad claims. Preserve the research gap, RQs, relevant citations and conclusion's interpretation of findings. Do not turn the conclusion into an abstract.
4. Reduce repetitive exposition around figures and tables in Results. Keep the strongest evidence and counterexamples; remove redundant examples rather than suppressing relevant negative findings. Remove redundant table columns and shorten captions where self-contained meaning is maintained. Keep figures one column when legible; use wider tables only when necessary.
5. Consolidate the threats section. Do not repeat each qualification in Methods, Results, Threats and Conclusion. Keep definitions at their point of use.
6. Compile, inspect page breaks, floats, captions, references, bibliographic consistency and declaration placement. Repeat editorial compression as needed. Avoid em dashes, en dashes as prose punctuation, generic AI-like benefit lists, and formulaic conclusions.

Do not remove required declarations, necessary reproducibility disclosures or scientifically material negative outcomes merely to hit the page limit. If the full required content still exceeds 18 pages after reasonable compression, report the exact blocker and achieved page count; do not claim success or distort the layout.

## 8. Administrative closure

Preserve or complete only author-confirmed information: author list/order, affiliation, corresponding author email, ORCID if supplied, funding, competing interests, contributions, data/code availability, applicable ethics/consent and AI-assisted writing disclosure. Use genuine repository links only. Do not invent identities, funding, availability statements or ethics facts. If missing, keep placeholders out of a submission-ready PDF where possible and mark `BLOCKED_AUTHOR_METADATA` in the report. Do not omit mandatory statements to save space. Check the current journal requirements using the existing verified guidance if available. No submission action is authorized.

## 9. Deliverables and final gates

Make the editorial changes in the actual manuscript. No broad multi-agent investigation; one editor and one independent editorial cross-check suffice, or a separate self-review pass with the limitation disclosed. Produce a compiled manuscript and a short report under `sqj/final_revision_reports/`:

- `21-FINAL-EDITORIAL-CLOSURE.md`: changed files/sections, terminology mapping, page count before and after, compact issue-to-action ledger, known limitations retained, any author metadata still missing.
- `22-FROZEN-RESULTS-AND-SCOPE-CHECK.md`: compare manuscript values against the existing frozen tables (transcription check only), verify no experimental computation or source/data modifications, list any unsupported statements removed or narrowed, and identify any unresolved scoring description.
- `23-FINAL-BUILD-REPORT.md`: actual LaTeX build status, pages, undefined references/citations, layout checks, mandatory declarations and exact PDF path.

Final gates: (1) correct protocol definitions; (2) no hosted architecture conflation; (3) accurate rounds and exclusions; (4) provenance and aggregation caveats stated without scope expansion; (5) all three RQs and frozen results preserved; (6) no new experiments, metrics, or relabeling; (7) current metadata/declarations verified or explicitly blocked; (8) clean compilation and at most 18 pages. Use `READY_FOR_AUTHOR_SIGNOFF`, `BLOCKED_AUTHOR_METADATA`, or `BLOCKED_EDITORIAL_CONSTRAINT`, as appropriate. Record any residual factual ambiguity rather than declaring it solved. This is editorial closure, not a claim that the remaining measurement limitations were experimentally eliminated.

Stop after this deliverable. Do not launch another audit or suggest an additional experiment as a condition of completing the writing pass.
