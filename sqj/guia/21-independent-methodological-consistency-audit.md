# Guide 21 — Independent Methodological Consistency and Experimental Provenance Audit

**Project:** HalluCodeDetection  
**Manuscript:** *Can Small Language Models Reliably Detect Failures in Generated Code? An Empirical Study of Automated Validation and Static-Analysis Feedback*  
**Target:** Software Quality Journal  
**Audience:** Research exploration / scientific audit agent, not the writing agent  
**Language:** English for all deliverables  
**Mode:** Read-only audit of the entire study, followed by author review. No manuscript editing, implementation changes or experimental execution.  
**Output root:** `analysis/methodological_consistency_audit/`

## 0. Execution instruction and purpose

Execute this audit now. Do not return merely a plan, and do not dispatch a manuscript writer. Act as a skeptical empirical software engineering reviewer with access to the research repository. Investigate the actual experiments independently of previous agents' sign-offs. The task is not to prove that the paper is correct, nor to maximize the number of objections. Establish what the evidence supports, what it contradicts, what remains unknown, and the scientific consequences.

The immediate trigger is a discrepancy between the author's recollection of Direct and Agentic generation and the current manuscript's presentation of both as iterative protocols. Historical reports also list Hosted as a third protocol, although hosting is an infrastructure attribute rather than necessarily a generation strategy. This suggests a potential mismatch between experimental constructs, implementation identifiers, datasets, and manuscript prose. Investigate this problem and actively search for other discrepancies across all research questions and the complete experimental pipeline.

**Central principle:** numerical reproducibility does not establish methodological validity. A correctly calculated statistic can measure a different construct, population or treatment from the one claimed in the manuscript. For every important claim, establish the chain from research question to operational definition, executed configuration, raw observations, inclusion rule, statistic and interpretation.

The author currently recalls:

- Direct generation: one generation from the problem specification, with no subsequent static-feedback revision.
- Agentic generation: an initial generation, static analysis, feedback supplied to the model, and the model may modify or retain the code. The number of permitted rounds is not currently recalled with confidence.
- Hosted: models accessed through a remote API, rather than a distinct generation strategy by definition.

These recollections are **author-reported intended meanings**, not proof of what the historical code actually executed. Do not silently enforce them on archived data. Do not assume that `direct` in Phase 6 has the same meaning as one-shot generation in Phase 1. Both the author and prior reports may have incomplete information. Report the disagreement rather than resolving it through renaming, filtering, or rewriting.

## 1. Nonnegotiable read-only boundaries

Allowed:

- Read tracked and untracked research artifacts, manifests, historical commits, configurations, prompts, notebooks, raw logs, datasets, result exports, analysis scripts, guides and manuscript sources.
- Use `git status`, `git log`, `git show`, `git diff`, `rg`, file hashes and safe local parsers to inspect evidence; do not switch or reset the working tree.
- Create audit-only scripts and outputs exclusively under the new output root. Perform bounded independent recomputation of existing reported quantities, join/coverage checks, arithmetic checks, and descriptive sensitivity checks when needed to establish the impact of a concrete discrepancy. This is verification of persisted records, not a new scientific campaign. Preserve originals and label all derived checks as audit-only.
- Produce recommendations and proposed remedies for author review, including whether new analysis or an experiment would be necessary. Do not implement them.

Forbidden:

- Modify any existing manuscript `.tex`, `.bib`, PDF, figures, guides, source code, notebooks, training configs, original data, predictions, cached benchmark, oracle labels, split files, result tables or historical reports.
- Run new inference, API requests to models, generation, revision, fine-tuning, teacher rationale generation, hyperparameter search, Pyright, compilation or EvalPlus on the study corpus. Do not execute model-generated code, including isolated case reproductions. Inspect saved diagnostics and traces instead.
- Launch new experiments or estimate new inferential comparisons to strengthen a claim. Do not replace published point estimates, confidence intervals or p-values. Reproduce existing estimates only when required for verification, recording exact inputs and algorithms. If a new inferential procedure or a rerun is needed, list it as a proposal.
- Install dependencies, download models, regenerate missing records, overwrite caches or repair missing outputs. Do not fabricate logs, timestamps, IDs, model settings, citations, costs or causal explanations.
- Treat a filename, current source implementation, aggregate CSV, prior guide, signed handoff or agent assertion alone as proof that a historical run used that configuration.
- Silently select a favorable cohort, relabel a legacy model, classify a missing response as Correct, merge incomparable conditions or invent author approval.
- Draft revised manuscript prose, compile the manuscript, edit Guide 20, initiate another writing pass, or mark the paper submission-ready.

Record baseline and final tracked-tree status and fingerprints of audited source/data/manuscript files. Existing dirty changes belong to the author; do not revert them. Save the final audit status and explain any pre-existing changes. Redact credentials, API keys, private paths or personal data from the portable evidence package; use repository-relative paths where possible.

## 2. Evidence inventory and authority

### 2.1 Read the manuscript and guides

Locate the actual current `sqj/main.tex`, active included `sqj/sections/*.tex`, `sqj/refs.bib`, compiled `sqj/main.pdf`, and figure/table data. Inspect the entire paper, not just RQ3. Verify whether the current checkout matches the 18-page version supplied to the author. Use stable section/table labels as well as page numbers. Distinguish active source from unused drafts, comments and supplementary material.

Read the available Guides 01–06, 07–13, 18 and 20, and the latest author scope decisions. The supplied filenames may include upload suffixes. In particular:

| Guide | Relevant historical lead |
|---|---|
| 04-methodology-guide | Section 9: one tool-assisted revision protocol, up to five cycles; taxonomy and precedence; statistics |
| 05-experimental-setup-guide | Section 8.2: compiler first, Pyright after successful compile, revise/submit decision, fifth-cycle rule; no EvalPlus feedback in the loop |
| 07-RQ1 investigation | Candidate/replica keys, input and corpus assumptions, reference audit |
| 08-RQ1 writing | Per-label majority then binary alert; conflicting reduction in A04/A05; raw vs normalized input; possible MBPP oracle equivalence discrepancy |
| 09/10-RQ2 investigation and writing | Matched base/fine-tuned conditions, selection provenance, training/metric comparability |
| 11-RQ3 investigation | E07/E08: recover actual initial/final records, cycle and stop definitions |
| 12-RQ3 final verification | V05: explicit Direct/Agentic/Hosted cohorts, counts and missingness |
| 13-RQ3 writing | Section 3.5: all three said to allow five cycles; reported cohort statistics |
| 20-final revision | Sections 2.1–2.7: input representation, archived compiler signal, temperatures, model versions, statistical provenance, retained cohort scope |

The above locations are investigation leads from the supplied guides, not proof of execution. Among those guides, explicit three-cohort counts appear in Guide 12 and the all-three-cycle statement in Guide 13. Trace them back to the actual reports from the Guide 11 investigation and earlier manuscripts, logs and implementation. Do not assume the first document found is the first historical occurrence. If original conversations or older files are unavailable, report this without inventing a chronology.

### 2.2 Primary and derived evidence to locate

- Actual Phase 1–7 source, entry points, commands, run manifests, prompt templates, parser, oracle, benchmark cache/version, diagnostic mapping, training and model-selection artifacts. Discover phase meanings from code; do not force assumed numbering.
- `data/results/evalplus/dataset_base.json`, `data/results/evalplus/judge/dataset_judge.jsonl`, `data/results/evalplus/evaluation_results.jsonl`, `sqj/revisao/a4_split_dump.json` (if present).
- `src/models/base.py`, `src/evaluations/run.py`, `src/evaluations/classify.py`, `src/evaluations/metrics.py`, `src/dataset/judge_dataset.py`, `src/dataset/taxonomy.py`, `src/phase7/run.py`, `src/phase7/feedback.py` and actual Phase 6 implementation paths found by inspection.
- `analysis/rq1_evidence_investigation/`, `analysis/rq2_evidence_investigation/`, `analysis/rq3_evidence_investigation/` and especially RQ3 `revision/`, `provenance/`, `validation/`, `final_verification/`.
- `RQ3-cycle-histogram.csv`, `RQ3-stop-decisions.csv`, `RQ3-tool-call-counts.csv`, `RQ3-initial-final-transitions.csv`, `RQ3-revision-bootstrap.csv`, `V05-revision-and-uncertainty.md`, `V05-revision-cohorts.csv`, `V05-transition-checks.csv` (names/locations are leads, not assumed existence).
- `pre_submission_exploration_v2_2026-11-25.zip`, its manifest and A–E evidence tracks, if available; `sqj/review_reports/` and `sqj/final_revision_reports/` including the claim-evidence trace and consistency gates.
- Original PDFs/drafts, historical implementation revisions and archived output files, when locally accessible.

Do not use a file's recency as proof of authority. Inventory absent sources and their effect on verification. If sources are only in an archive, inspect in a read-only fashion or extract a copy under the audit root. Verify recorded manifests where possible, without modifying them.

### 2.3 Establish provenance quality per claim

Use raw observations and the source revision/configuration demonstrably associated with the run as the strongest evidence. Current code may describe a different historical implementation. Verify linkage via commit IDs, run metadata, hashes, timestamps and trace consistency; distinguish exact linkage from plausible inference. Prior derived tables and reports are secondary evidence. Author decisions establish intended scope, not historical execution. Where sources disagree, preserve both and record the contradiction.

Create `00-source-manifest.csv` with source ID, relative path, role, size, SHA-256, run/commit linkage, record count, timestamps if trustworthy, evidence quality and limitations. Record each missing item. Create `01-phase-and-cohort-map.md` and a machine-readable map of phases, run IDs, datasets, model roles, treatments and manuscript consumers. Explicitly document raw/normalized candidate identity and the relation between independent runs.

## 3. Execution architecture

Use a lead auditor plus seven disjoint workstreams A01–A07, if the local environment supports parallel agents. Launch independent source discovery in parallel after recording the source baseline. A01 owns the Phase 6 investigation, which has highest priority. A02–A06 own other scientific layers. A07 performs a skeptical whole-paper reconciliation after the others deliver. The lead controls the shared evidence keys, resolves duplicate findings and assembles the final portable package. Each workstream writes only inside its own audit subdirectory. Do not let one agent edit another's output or the repository's original artifacts.

If subagent execution is unavailable, complete the same seven workstreams sequentially, with separate scripts/outputs, and disclose the fallback. Do not claim independent agent review if only one process performed the work. Use an independently written calculation or distinct trace route for high-impact metrics when feasible. Avoid repeated broad exploratory campaigns. The finish line is a decision-ready diagnosis, not a repaired experiment.

## 4. A01 — Generation strategy, infrastructure and revision semantics (highest priority)

### 4.1 Reconstruct Phase 1 versus Phase 6

Determine whether Phase 1 is the one-shot generation baseline and whether Phase 6 has internal modes named `direct`, `agentic`, `hosted` or other identifiers. For each real cohort, establish:

- Exact raw mode name, actual operational strategy, model IDs and backend (local/API), configuration, entry point, run IDs, dates and code revision if recoverable.
- Whether the initial candidate is newly generated, loaded from Phase 1, or taken from another corpus. Determine whether initial/final programs are from the same run, linked by an explicit ID/hash, or merely joined on task/model.
- Whether the model receives the problem only, prior code, static diagnostics, a history of prior attempts, tool-call schema, editing instructions or other information.
- Whether code changes are full regeneration, whole-code replacement, patches/edits, structured action calls, or none. Distinguish an opportunity to edit from an actual changed candidate.
- Who executes checks, who controls the loop, who decides to submit, whether the model can revise on clean diagnostics or stop despite warnings, and whether compiler-first/Pyright-short-circuit rules hold in each implementation.
- Whether actual prompts, tool observations, temperature, budgets, retry rules, context retention, output constraints and stop logic differ across conditions.
- Whether reference tests were used during the loop, only for offline initial/final evaluation, or for selection of candidates. If information flowed into generation or selection, identify the evidence and impact.

### 4.2 Separate the axes and comparison estimands

Create a matrix with one row per actual executed mode/backend/model cohort. Include separate columns for internal mode identifier, strategy, local/hosted, feedback exposure, revision mechanism, number of allowed steps, model roster, initial candidate source, evaluation version and analysis unit. Mark unobserved combinations explicitly; do not manufacture a factorial design.

A hosted model could in principle use either strategy. Determine which actually occurred. Check whether Hosted also differs in model family, inference settings, prompt or orchestration. Decide whether the manuscript's three-label taxonomy confounds backend with strategy, or whether the labels are legitimate shorthand for demonstrably distinct workflows. Report why the distinction matters for scientific interpretation and which comparisons remain descriptive. Do not claim a difference between local and hosted inference, or between generation modes, is caused by that one dimension if multiple factors changed.

Recover exact model identity for historical hosted revision and separate it from valid hosted detection comparisons. Verify the prior MiMo-version scope decision. Do not reintroduce the excluded legacy hosted row into the manuscript. Audit it internally for provenance only.

### 4.3 Define every counter rather than assuming what a cycle means

Inspect the code that increments counters and all saved fields, including `cycles`, attempts, model requests, retries, generation actions, tool calls, revisions, accepted edits, unchanged submissions and termination reason. Determine:

- Whether initial generation counts as a cycle; whether a cycle is one model request, tool-feedback round, generation attempt, candidate version, retry, or a compound sequence.
- Whether five is a runtime configuration, hardcoded limit, actual observed maximum, or reporting convention. Verify each mode independently and identify off-by-one behavior.
- Whether a limit of five cycles implies four edits, five edits or another number. Establish actual control flow; do not assume.
- Whether failed requests and retries increment the same counter; whether tool calls can occur multiple times in one cycle; whether a changed hash reflects a meaningful edit or formatting only.
- Which records enter the mean, cycle-cap rate and histogram (all attempts, evaluable runs or another cohort); how missing/zero counts are treated.

Produce a counter dictionary with code path/line, raw field, unit, start, increment trigger, maximum, exceptions and cohort. Create a cycle histogram only from existing stored records and label it audit-only. If counter semantics cannot be recovered, mark all corresponding manuscript metrics unsupported rather than guessing.

### 4.4 Trace the currently reported numerical anchors

These are **claims to test**, not accepted facts or target numbers. Historical Guide 13 and the current PDF report:

| Metric | Direct | Agentic | Historical Hosted |
|---|---:|---:|---:|
| Attempted runs | 6193 | 6193 | 1126 |
| Evaluable runs | 5962 | 5957 | 1084 |
| Mean cycles | 1.854 | 1.534 | 1.143 |
| Reached five-cycle cap | 985 | 405 | 10 |
| Initially failing to final correct | 472 | 533 | 67 |
| Initially correct to final failing | 255 | 145 | 4 |
| Net | +217 | +388 | +63 |
| Net change, pp | +3.64 | +6.51 | +5.81 |
| 95% task-clustered CI | [2.55, 4.81] | [5.24, 7.94] | [4.06, 7.56] |

Check the raw records, inclusion/exclusion reasons, exact program identities and source analysis. Verify whether both local modes actually contain distinct paired initial/final code and whether the reported corrections/regressions are within-run transitions or between-run comparisons. A one-shot protocol should not have within-run code revisions; if the records seem to show them, explain the evidence rather than changing the definition.

Reconcile 563 benchmark tasks, 542 evaluated revision tasks and 21 missing MBPP tasks. Historical guides say six Agentic missing final outputs, while 542 × 11 = 5962 and 5962 − 5957 = 5; determine whether exclusions overlap or another denominator/rule applies. These are numerical audit leads, not a proven inconsistency. Account for every exclusion using mutually exclusive reason codes and retain secondary flags. Verify the 11 local model roster and two hosted model roster, duplicates, missing initial/final code, oracle validity, timing and cache scope.

For each actual mode, recover two real trajectories if available: one early stop and one at the cap. Include run/task/model ID, ordered events, prompt/response excerpt or exact pointer, tool diagnostics, code hashes and minimal diff, submit/stop reason, initial/final reference outcomes and original file/record. Do not run or reconstruct missing events. If a one-shot mode has no cap trajectory, explicitly state not applicable. Include a real negative/regression case if distinct from these trajectories and available.

### 4.5 Required verdicts and outputs

Answer separately: (a) is one-shot generation present, (b) what does Phase 6 `direct` mean, (c) what is actually agentic, (d) what does Hosted encode, (e) what is a cycle, (f) are within-run metrics valid, (g) are cross-mode comparisons scientifically identifiable, and (h) what is affected if any claim fails. Give confirmed findings, unknowns, and author decisions separately. Identify the earliest traceable evidence that brought the disputed labels into Guide 12/13.

Deliver `A01/protocol-matrix.csv`, `A01/counter-dictionary.csv`, `A01/metric-provenance.csv`, `A01/coverage-flow.csv`, `A01/trajectory-evidence.md`, `A01/historical-trace.md` and `A01/findings.md`.

## 5. A02 — Corpus identity, data integrity and reference oracle

Reconstruct task -> raw response -> recovered executable source -> oracle outcome -> training/detection record. Verify the source benchmark release, task IDs, actual evaluator, process/timeout settings and candidate-to-label mapping. Inspect implementation and recorded traces, not just a guide's intended algorithm.

- Reconcile 563 tasks, 6193 candidates, 18579 rationale records and 366/84/113 task split; 1243 test candidates, 900 reference-Correct and 343 failing; Syntax 17, Runtime 79, Functional 272 and recorded multilabel overlaps. Verify exact keys, expected versus observed coverage, duplicates and stale hashes. Do not infer disjoint error labels from marginal counts.
- Examine whether the paper confuses raw generator nonresponses, API failures, empty/non-code responses, invalid grammar, delivery-contract violations, recoverable formats and parser errors. Separate generator failure from evaluator/infrastructure failure. Determine actual label precedence for recoverable contract mismatch and whether compilation/execution is attempted despite a Syntax label. Current §3.2 says Syntax prevents execution while also acknowledging recoverable valid Python: determine actual behavior.
- Audit all 17 held-out Syntax positives using existing records, including Mbpp/249 and Mbpp/638, and verify the reported 15 grammar / 1 no usable code / 1 recoverable contract breakdown. Compare archived vs current extraction, inspect whether normalization inadvertently repairs grammar/logic or changes semantic content, and distinguish overlap vs exclusive subtype flags. Do not relabel.
- Determine exact timeout scope (per process versus per test), how partially completed tests are handled, whether timeout and exception/Functional outcomes coexist, whether harness faults can be mistaken for candidate faults, and how missing failing inputs constrain interpretation. Check Table 1 against §4.2. Distinguish the prior temperature-0.0 timeout inventory from the retained corpus.
- Verify official EvalPlus semantics against the local oracle implementation using source/fixtures/recorded evidence already available: output comparison, unordered/set-equivalent values, numeric tolerances, exceptions, mutation, imports and execution namespaces, base/plus tests, time limits and unavailable benchmark tasks. Investigate the MBPP set-equivalence warning in Guide 08. Do not rerun tests or execute candidates. Report whether a discrepancy is confirmed, its affected IDs if knowable, or why impact cannot be measured.
- Audit whether raw and normalized candidates shown to detectors, tools and oracle are the same underlying program. Verify whether inconsistent historical normalizers change the measurement construct. Compare stage-specific representations, paths and hashes; do not silently correct historical labels.

Deliver `A02/data-lineage.csv`, `A02/oracle-contract.md`, `A02/label-and-subtype-audit.csv`, `A02/oracle-discrepancies.csv`, `A02/coverage-and-split.md`, `A02/findings.md`.

## 6. A03 — Experimental configurations, identities, information access and training validity

Build a stage-specific run/config manifest with actual candidate acquisition, teacher inference, Phase 4 detector, standalone tools, revision and Phase 7 feedback settings. Do not assume model names or temperature from current default configuration. Verify linkage to actual results.

- Trace the Guide 04/05/07 global temperature-0.0 claim and the later Guide 08/20 distinction: candidate corpus reportedly sampled at 1.0; teacher/detector/feedback/revision reportedly at 0.0; later 0.0 candidate re-execution separate. Check that RQ1/RQ2/RQ3 do not silently combine incompatible corpora or attribute their scores to the wrong setting. Determine whether differences create an actual confound or simply distinct documented stages. Verify prompt, backend, quantization, revision, seed, decoding limits, reasoning settings and retry configuration when recoverable. Do not claim temperature 0 alone ensures deterministic results.
- Verify the 11 generators, 14 general local detectors, 2 hosted detection comparators, 4 specialized conditions and 3 teachers by exact model/checkpoint ID and role. Distinguish Gemma 3 4B vs IT, E2B/E4B designations and total vs active parameter counts. Check hosted endpoint alias versus stored model ID; do not assert actual routing beyond evidence. Verify MiMo V2.6 detection records and historical revision exclusion. Verify DeepSeek identity by stage. Check whether Table 2 omits teacher roles.
- Trace information access at each step: task, raw candidate, normalized code, labels, failing inputs, expected/actual outputs, traceback, static diagnostics, hidden tests. Determine whether teacher supervision and blind detector evaluation are correctly separated and whether any reference-derived information leaked to detectors through prompts, dataset fields, examples, retrieval, checkpoint selection or filenames. Distinguish information deliberately given to teachers from evaluation leakage.
- Independently verify task-disjoint training/validation/test partitions, candidate hashes and near/identical task duplicates if already discoverable from stored data; distinguish cross-partition duplication from ordinary teacher augmentation and from unknown benchmark pretraining contamination. Do not assert absence of pretraining contamination.
- Recover actual configs, selected hyperparameters, objectives, balancing/undersampling, class exclusions, weights, seeds, trial selection and checkpoints for all four retained Gemma E4B variants. Distinguish searched ranges in Table 4 from chosen settings. Verify that selection was based on validation, not test results; if retained runs were chosen after inspecting test, report selection bias and scope. Do not assume identifiers such as `best` establish selection provenance. Identify missing training artifacts and reproducibility gaps.
- Verify whether the base and fine-tuned conditions differ only in training or also in prompt, parser, backend, quantization or other settings. Do not present a bundled adaptation procedure as isolated effects of rationales, weighting or balance without appropriate controls. Determine whether the three teacher rationales are separate records for identical candidates and whether repeated inference requests are independent or repeated identical inputs.

Deliver `A03/stage-config-manifest.csv`, `A03/model-role-matrix.csv`, `A03/information-flow.md`, `A03/training-selection-provenance.csv`, `A03/leakage-and-confounds.md`, `A03/findings.md`.

## 7. A04 — RQ1 and RQ2 scoring, aggregation, pairing and statistical validity

Reconstruct actual prediction parser, scoring function and analysis populations. Compare original detector outputs, per-request parsed labels, candidate aggregation, reference labels and reported metrics. Inspect older and current analyses to detect drift rather than treating all versions as interchangeable.

- Define candidate, task, generator, detector configuration, rationale record and repeated judgment. Verify that three detector requests per candidate do not become three independent programs. Check whether majority reduction operates per label, on whole sets, or on binary alerts, and how ties arise with three requests. Three per-label binary votes cannot tie if all three valid votes are present; a whole-set three-way disagreement or missing observations can behave differently. Trace exact actual tie and invalid-output rule, especially the reported 19 Phase 4 ties used by RQ3. Do not assume the two reductions are equivalent.
- Distinguish unparseable response, valid empty set, missing response, transport error, unknown key, contradictory Correct+error, and non-unanimous votes. Verify inclusion/exclusion and whether a malformed response becomes an empty prediction as §3.3 states. Check consistency between RQ1, RQ2 and RQ3. Evaluate denominator impact from stored records if a concrete discrepancy is found.
- Independently verify selected four-label exact-set, macro-F1, per-label confusion counts and binary-alert rules. Check undefined precision/F1 conventions and class supports. Confirm whether alert/no-alert is distinct from Correct-only and exact diagnosis. Verify baseline 900/1243 and macro-F1 ~0.210, 11/14 local SLMs below baseline, Runtime 26/79 maximum, 32/79 unnamed, 4/14 wrong unanimous cases, and self-detection scope and matched peer comparison. These are audit anchors, not presumed truth.
- Verify RQ2 matched candidate IDs for base and all retained fine-tunes, 575->971 exact matches, 556->130 false alarms, 24->95 missed failures, 469/73 transitions, and 433/33/3 correction breakdown; distinguish exact-set transitions from binary-alert transitions. Audit model/checkpoint selection before interpreting the best condition. Identify conclusions supported by paired comparison and those requiring ablations.
- Audit uncertainty methods, resampling unit, actual pairing, sample sizes, dependence within tasks and models, confidence interval inputs/hashes, seeds/draws, missingness, multiplicity and exploratory vs confirmatory status. Verify the archived McNemar/Holm comparison is not misassigned to current within-run revision statistics. Check claims of significance, equivalence or superiority against the actual tested estimand. Reproduce selected existing quantities where necessary; do not introduce a new significance test. Determine whether any old result table uses superseded input hashes.
- Verify qualitative cases against task, candidate, exact stored code, test and detector outputs. Include counterexamples and distinguish observed failure mechanism from proposed model reasoning. Check whether case selection is outcome-driven and incorrectly used to establish prevalence.

Deliver `A04/scoring-contract.md`, `A04/aggregation-crosswalk.csv`, `A04/metric-checks.csv`, `A04/statistical-provenance.csv`, `A04/case-integrity.csv`, `A04/findings.md`.

## 8. A05 — RQ3 static diagnostics and feedback classification (separate from A01)

Trace the standalone tool comparison, offline OR/AND decisions and matched feedback classification separately. Never merge these cohorts with initial/final revision outcomes.

- Verify actual Python/Pyright versions, invocation, extraction version, analysis environment, diagnostic severity/filter groups, rule-to-label mapping, missing/failed tool runs and short-circuit order. Determine whether a tool failure is incorrectly treated as no warning. Check whether diagnostic maps are fixed across cohorts and defined without using the reference labels at decision time.
- Verify archived Phase 5 17/17 compilation vs composite Syntax and later Phase 7 normalization. Identify construct overlap if compilation participates in the reference Syntax label; distinguish agreement from independent validation. Trace 7/79 Runtime TP and 20 FP among 1164 Runtime negatives, 0/17 timeouts, and class match versus observed exception. Check the `List` namespace case, S3 type warning vs IndexError, and the distinction between a warning being invalid in the target benchmark environment and being wrong in every environment.
- Verify offline union/intersection rules on identical candidate IDs and same roster. Check reported mean TP/FP/FN, 26/343 tool-only coverage, +1.0 pp mean recall and +6.3 false alarms. Reconcile any different support caused by missing predictions (e.g. Table 8 mean counts need not sum to the full candidate count). Distinguish Runtime false positives from binary any-failure false positives and means from pooled totals. Do not describe retrospective rules as a deployed pipeline.
- Reconstruct paired Phase 4/7 conditions: exact candidate identity, baseline reduction vs feedback reduction, number of requests, raw/normalized representation, prompt differences, reliability instructions, schema, temperature and timing. The paper says only an additional feedback block changed; determine whether any other differences matter. If baseline uses three requests and feedback uses one, assess the comparability of the aggregation procedures and explain impact without silently harmonizing them.
- Reconcile 24860 attempted pairs, 24835 valid pairs, 19 ties, 6 missing/error responses and any valid empty/invalid returned sets. Check exact transitions 1631 corrected, 1896 regressed, 13526 right in both, 7782 wrong in both, and binary alert transitions. Verify per-detector means versus pooled quantities and conditional strata (170/1; 49/8; 1/136; 9/83). Trace all exclusions and distinguish their effect on each estimand.
- Test whether the conditional grouping uses ground truth only for retrospective analysis, not for a deployed decision rule. Check that no claim attributes causality to diagnostics alone, warning text alone or an internal trust mechanism. If an equal-budget no-tools control exists, document actual evidence; otherwise retain it as a limitation and propose rather than run a control.

Deliver `A05/tool-provenance.csv`, `A05/paired-feedback-contract.md`, `A05/denominator-flow.csv`, `A05/metric-and-conditional-checks.csv`, `A05/findings.md`.

## 9. A06 — Adversarial cross-sectional validity and reproducibility review

Read the paper as a hostile but fair scientific reviewer. Use verified evidence when identifying issues, and clearly label open checks. Do not mistake a known, accurately disclosed limitation for a new factual error. Search beyond the seeded concerns; the fact that a previous guide says an issue was fixed does not remove the need to verify its current implementation and interpretation.

- **Construct validity:** Does Syntax mix protocol compliance and grammar? Does Runtime combine distinguishable outcomes? Does test-suite-relative Correct become a claim of semantic correctness? Does alerting become diagnosing, or static diagnostics become actual runtime proof? Does agentic refer to a defined experimental workflow, rather than a broad marketing label?
- **Internal validity:** Check leakage, candidate identity, unmatched contrasts, extra attempts, varying model/quantization/backend/prompt settings, tool reliability text, parser drift, missingness and possible post hoc selection. Identify the actual independent/dependent variables and unisolated factors per experiment. Do not imply that a baseline difference proves causation.
- **Conclusion validity:** Check statistical units, paired comparisons, class imbalance, sparse support, repeated requests, uncertainty, multiple comparisons, effect size interpretation, and subgroup versus whole-population claims. A descriptive observation can be valid without an inferential test; identify when the paper overclaims.
- **External validity:** Benchmark size and function-level Python scope, unknown pretraining contamination, one specialization family, finite tests, cached benchmark omissions and lack of demonstrated production deployment. Check what is already disclosed and what is materially missing.
- **Reproducibility:** Can a reader reconstruct the actual run from prompts, code, benchmark snapshot, model revisions/configs, training selection, splits, output schema, normalization, diagnostic rules, raw output provenance, analysis scripts, versions, seeds and environment? Distinguish missing logs from facts that cannot be recovered. Do not create a fake replication repository or invent declarations.
- Compare the abstract, introduction, related-work contribution framing, methodology, setup, each RQ, tables, captions, figures, threats, conclusion and future work. Verify that scope, model roster, quantities, names and interpretations match. Look for methodological caveats contradicted elsewhere, such as claims of isolated feedback effects after disclaiming absent controls.
- Flag manuscript-ready claims without evidence, overbroad novelty/comparative claims, ambiguous referents and misleading figure/table labels. Pure style/formatting issues are out of scope unless they change scientific meaning. Administrative submission requirements may be listed separately as non-methodological blockers, not conflated with scientific validity.

Deliver `A06/construct-and-variable-matrix.csv`, `A06/threats-audit.csv`, `A06/reproducibility-gaps.csv`, `A06/cross-section-conflicts.csv`, `A06/findings.md`.

## 10. A07 — Independent challenge and whole-paper claim trace

After A01–A06 finish, examine their evidence, not merely their verdicts. Independently verify the central Phase 6 interpretations, at least one scoring/aggregation check, one oracle or representation claim, one model/version claim and one statistical provenance claim. Investigate any serious findings with missing primary evidence. Record independent route and disagreement; do not manufacture a second agent's work.

Create a claim ledger for all substantive experimental claims in the active manuscript, including abstract and conclusion, every numbered result table/figure, comparison population, statistical method and central qualitative example. Each ledger row must contain:

`claim_id, manuscript_path, section_label, page_if_known, exact_claim_or_table_cell, research_question, construct, treatment, comparator, analysis_unit, cohort_id, metric_definition, evidence_refs, source_revision_linkage, verification_method, verdict, linked_issue_ids, proposed_action_class`

Use verdicts `SUPPORTED`, `SUPPORTED_WITH_QUALIFICATION`, `CONTRADICTED`, `UNVERIFIED`, `NOT_APPLICABLE`. Keep one claim per row where practical. For central quantitative claims, include numerator and denominator or exact pointer to them. Evidence references must identify actual files, line ranges/record IDs/hashes or executable derivation path. A report name alone is insufficient when underlying evidence should exist. Link any unsupported claim to a finding. If a conclusion depends on multiple claims, show those dependencies.

Deliver `A07/claim-evidence-ledger.csv`, `A07/independent-challenge.md`, `A07/discrepancy-reconciliation.md`.

## 11. Classification and impact assessment

For each finding, separate **what was intended**, **what code implements**, **what historical execution evidence establishes**, **what the analysis actually measures**, and **what the manuscript says**. Include the strongest evidence against your own interpretation. Identify whether the issue affects a numerical value, population, construct, conclusion, reproducibility, or only wording.

Use two independent classifications:

**Evidence status**

- `CONFIRMED_DIVERGENCE`: actual evidence contradicts a claim or another authoritative source; state exactly what conflicts.
- `SUPPORTED_NO_DIVERGENCE`: the specific concern was tested and no relevant conflict was found in available evidence.
- `KNOWN_LIMITATION`: a genuine design limitation, not necessarily an error; distinguish already disclosed vs omitted.
- `REPORTING_AMBIGUITY`: terminology/description prevents clear interpretation; no proof yet of erroneous computation.
- `UNVERIFIED_RISK`: plausible but not established; name the missing evidence and affected claim.
- `OUT_OF_SCOPE`: not a methodological issue or not part of the retained study.

**Severity**

- `P0`: threatens validity of a central result or its identity, pairing, oracle or interpretation; cannot responsibly approve the affected claim without resolution.
- `P1`: material comparability, measurement, statistical or reproducibility issue requiring author decision or significant clarification.
- `P2`: local reporting ambiguity or bounded gap that does not currently invalidate the principal result.
- `P3`: minor issue with no material scientific consequence demonstrated.

Do not automatically label every missing artifact or absent control P0. Do not downgrade a genuine P0 merely to preserve previous writing. Record scope separately: RQ1, RQ2, RQ3-static, RQ3-feedback, RQ3-revision, shared infrastructure or paper-wide. State whether impact is demonstrated, possible but unquantified, or not applicable.

For each issue provide an actionable **proposal only**:

- `DOCUMENTATION_ONLY`: implementation and result supported; revise description/terminology.
- `RESTRICT_CLAIM_OR_SCOPE`: result may be retained only with an honest qualification or reduced scope.
- `REANALYSIS_EXISTING_DATA`: later approved recalculation/aggregation would suffice.
- `REEXECUTION_REQUIRED`: existing data cannot support the desired claim; identify minimal experimental rerun and why (not authorized now).
- `REMOVE_CLAIM_OR_CONDITION`: evidence cannot support publication as described or author scope excludes it.
- `AUTHOR_DECISION_REQUIRED`: genuine choice of scope/estimand; list alternatives and consequences.
- `MORE_EVIDENCE_REQUIRED`: missing artifacts prevent a verdict; identify exact evidence to recover.
- `NO_CHANGE`: verified consistent or correctly disclosed limitation.

If multiple remedies are viable, present them as alternatives with their scientific trade-offs and dependencies. Do not implement or select a publication policy on the author's behalf. For confirmed deviations, quantify the affected records/claims if existing evidence permits. Never estimate a made-up impact percentage. Include an explicit `UNKNOWN` where appropriate.

## 12. Deliverable package for author and independent external review

The lead must produce the following under the audit root, in addition to all workstream outputs:

1. `00-EXECUTIVE-REPORT.md`: concise (roughly 3–6 pages of Markdown) verdict, strongest new findings first, confirmed vs unresolved counts by severity, Phase 6 operational answer, RQ-level impact, what is safe to keep, and the decisions required. Include direct links/relative paths to evidence.
2. `00-source-manifest.csv` and `01-phase-and-cohort-map.md` with an accompanying CSV or JSON. Provide an as-executed pipeline/data-flow diagram (Mermaid or textual), not an idealized design. Mark uncertain edges.
3. `02-ISSUE-REGISTER.csv` with stable IDs `M001`, `M002`, etc.; columns: `issue_id, title, evidence_status, severity, affected_rq, manuscript_anchor, intended_protocol, implemented_protocol, observed_execution, actual_analysis, manuscript_claim, divergence, evidence_refs, contradictory_evidence, impact_type, affected_records_or_unknown, affected_claim_ids, current_disclosure, proposed_action_classes, recommendation_and_alternatives, required_author_decision, missing_evidence, owner`.
4. `03-PROTOCOL-AND-COMPARISON-MATRIX.md`: clear Phase 1/Phase 6 strategy-by-backend reconstruction, exact cycle definitions, comparison units, matched vs unmatched candidates, reference outcome timing and control differences. Include all observed combinations and mark non-observed ones. Include historical Hosted solely for internal provenance.
5. `04-CLAIM-EVIDENCE-LEDGER.csv`: consolidated A07 ledger and links to findings; cover all substantive experimental claims. Include table/figure data provenance and actual source derivations.
6. `05-QUANTITATIVE-VERIFICATION.md` and `05-metric-checks.csv`: existing reported values versus audit-confirmed values, denominators, hashes, method, discrepancy and impact. No new primary research results. If computation is not possible, document why. Include audit scripts/commands under workstream folders or `scripts/`.
7. `06-THREATS-AND-REPRODUCIBILITY.md`: threats already disclosed, incomplete disclosures, new confirmed validity problems, genuine unknowns, and prioritized recoverability gaps. Separate publication wording issues from research-design problems.
8. `07-AUTHOR-DECISIONS.md`: a decision queue, ordered by dependency and severity. For each, include evidence, alternatives, what is scientifically permissible, cost/effort category (documentation, reanalysis, rerun), and whether a decision blocks writing. Do not ask questions already answered by primary evidence.
9. `08-EVIDENCE-INDEX.md` plus `evidence/`: small sanitized source excerpts with line anchors and raw record excerpts with IDs/hashes; include actual Phase 6 trajectories, exact relevant config/prompt excerpts, and the evidence necessary to assess central issues without local repository access. Copy existing records only as needed. Never include API keys, private credentials, model weights or entire giant datasets. For evidence that cannot be included, provide exact paths/hashes and explain limitations.
10. `09-READ-ONLY-AND-COVERAGE-CHECK.md`: initial/final repository status, source hash checks, workstream coverage, missing files, commands run, confirmation that no manuscript/data/code was changed, and explicit statement that no experiment/inference was executed. Include review disagreements and whether parallel agents actually ran.
11. `README.md`: navigation, limitations, and instructions for reproducing audit-only checks using existing local records. Add a manifest of the portable files with SHA-256 (excluding the manifest itself).

Package these reports, audit scripts and minimal evidence excerpts into `methodological_consistency_audit_YYYY-MM-DD.zip` (actual execution date). The package must be readable by an external reviewer, including a ChatGPT conversation without access to the repository. Do not send only summaries that repeatedly refer to unavailable local files. Provide enough concrete evidence to independently review each P0/P1 finding while keeping sensitive or large data excluded. Mark any evidence that could not be made portable.

### 12.1 Required issue card format (Markdown report)

For every P0/P1 issue, include:

- **ID and severity / evidence status**
- **Exact disputed claim** and manuscript location
- **Expected or intended protocol** and source
- **Actual implementation and executed evidence** (distinguish them)
- **What is measured and what is not**
- **Counterevidence / alternative explanations considered**
- **Consequences:** affected records, metrics, manuscript sections and RQs; note unaffected claims
- **Recommendation for later author decision:** minimally sufficient alternatives; rerun required or not and why
- **Remaining evidence gap**, if any

Example of a legitimate conclusion format (not a finding): “Internal mode X implements Y according to source revision Z; the associated stored trace confirms A and B. The manuscript calls this C. The numerical statistic is supported for Y, but the interpretation as C is not. A terminology correction may suffice, pending author confirmation.” Never populate the example with invented results.

## 13. Acceptance gates and final response

Report PASS / FAIL / PARTIAL / NOT APPLICABLE separately for:

- G1 Primary-source coverage and historical run linkage.
- G2 Direct/Agentic/Hosted and counter semantics, with actual traces and comparison interpretation.
- G3 Corpus, label, oracle and representation consistency.
- G4 Configuration, identity, information access and training/selection provenance.
- G5 Scoring, pairing, denominator and statistical provenance.
- G6 RQ3 tool/feedback validity and phase separation.
- G7 Whole-paper claim trace, threats and reproducibility coverage.
- G8 Read-only integrity and portable evidence package completeness.

Choose one overall audit verdict:

- `AUDIT_COMPLETE_NO_MATERIAL_DIVERGENCE_FOUND`: only if core checks have primary evidence and no material discrepancy remains; not equivalent to submission readiness.
- `AUDIT_COMPLETE_AUTHOR_DECISIONS_REQUIRED`: material findings are diagnosed and alternatives are ready for author review.
- `AUDIT_PARTIAL_PRIMARY_EVIDENCE_MISSING`: one or more central claims remain unverified because source evidence is unavailable.
- `AUDIT_BLOCKED_CRITICAL_CONFLICT`: evidence establishes a critical unresolved conflict that prevents validation of central claims.

A completed audit can report serious flaws. The success criterion is evidence quality and honest coverage, not a clean paper. If evidence is missing, complete all unaffected workstreams and provide the best partial diagnosis instead of stopping globally.

Return to the author:

1. Overall verdict and gate table.
2. Direct answers about what Direct, Agentic, Hosted and `cycles` actually mean, with evidence and uncertainty.
3. Top confirmed divergences and unresolved high-risk findings, including any newly discovered outside Phase 6.
4. RQ impact matrix: which claims remain supported, need clarification, reanalysis, potential rerun or exclusion.
5. Exact paths to the executive report, issue register, claim ledger, author decision queue and portable ZIP.
6. Explicit assurance of what was and was not executed or modified, with audit evidence.

**STOP after delivering the audit.** The author will submit the package for independent methodological review and decide which corrections, reanalyses or experiments to authorize. Do not contact the writing agent, modify the manuscript, or begin remediation. Neither this guide nor a prior sign-off grants permission to change scientific records.
