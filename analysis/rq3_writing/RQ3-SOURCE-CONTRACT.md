# RQ3 SOURCE CONTRACT — shared definitions for W01–W08

**Date:** 2026-11-24. **Owner:** lead. **Status:** binding for all RQ3 writers.
**RQ3:** *How do static-analysis tools complement SLM-based failure detection, and how does their feedback affect automated code validation?*
**Evidence root:** `analysis/rq3_evidence_investigation/final_verification/` only, plus approved case packets under `analysis/rq3_evidence_investigation/cases/`.

## 1. Three settings, three units, never merged

| Setting | Unit | Size | Question |
|---|---|---|---|
| Standalone static tools and offline combination | candidate × tool | 1,243 test; 4,950 non-test; 6,193 all | what compilation and Pyright see, and what fixed OR/AND rules add |
| Paired static feedback | detector-candidate pair | 24,835 valid of 24,860 attempted; 20 detectors | how the same detector's judgment changes when diagnostics are added |
| Iterative revision | model-task run | 5,962 direct, 5,957 agentic, 1,084 hosted; 542 tasks | whether the final candidate passes after up to five tool-assisted cycles |

Do not add effects across settings. The offline union is not the feedback experiment. The revision gain is not the isolated effect of Pyright or compilation.

## 2. Canonical anchors

### Standalone (test cohort, 1,243)
- Compilation versus composite Syntax: 17 TP, 0 FP, 0 FN, 1,226 TN; precision 1.000, recall 1.000.
- Pyright versus Runtime: 7 TP, 20 FP, 72 FN, 1,144 TN; precision 0.259, recall 0.089.
- Pyright detects 7 of 62 exception-runtime candidates and 0 of 17 timeouts.
- Syntax is composite: 15 grammar failures, 1 no-usable-code case, 1 contract-recoverable case. Do not report a stable grammar/contract rate.
- Wider corpus, labeled separately: non-test 4,950 compile 73/2, Pyright 38/115/291; all 6,193 compile 90/2, Pyright 45/135/363.

### Offline combination (20 detectors, test cohort)
- SLM-only mean TP 243.85, FP 308.15, FN 98.85; precision 0.483, recall 0.712.
- Tools only mean TP 26.00, FP 14.00, FN 316.70; precision 0.650, recall 0.076.
- OR mean TP 247.30, FP 314.45, FN 95.40; precision 0.479, recall 0.722.
- AND mean TP 22.55, FP 7.70, FN 320.15; precision 0.756, recall 0.066.
- Union: +1.0 recall point and about +6.3 false alerts per detector. Tools alone cover 26 of 343 failing candidates.
- These are means over detector conditions, not distinct programs pooled.

### Paired feedback (24,835 valid)
- Attempted 24,860; 19 Phase 4 majority ties and 6 missing/error Phase 7 responses excluded. Missing responses are not empty predictions.
- Exact-set transitions: 13,526 both right; 7,782 both wrong; 1,631 corrected; 1,896 regressed; net -265.
- Mean per-detector exact change -1.07 pp; mean alert-recall change +5.15 pp.
- Alert transitions: 565 failing candidates newly alerted, 212 lost; on correct candidates, 1,639 false alarms introduced, 831 removed.
- 12 of 20 detectors improve exact agreement, 8 worsen.
- `qwen2.5-coder:7b`: exact 0.623 to 0.369 (-25.3 pp, 95% CI -0.327 to -0.181); alert recall 0.519 to 0.918; false alarms 253 to 688.
- `qwen3.8:27b`: exact +6.4 pp (CI 0.036 to 0.096); alert recall 0.796 to 0.738.
- Fine-tuned: -2.9 to +2.2 pp; hosted +0.5 and +1.0 pp.
- Conditional evidence (mutually exclusive, 24,835 pairs):
  - compile fails, Syntax: 333 cells, 170 corrected, 1 regressed.
  - compile passes, Syntax: 2 cells, 0 corrected, 1 regressed (MiMo V2.6; recoverable cases).
  - Pyright diagnostic, Runtime: 140 cells, 49 corrected, 8 regressed.
  - no Pyright diagnostic, Runtime: 1,435 cells, 9 corrected, 83 regressed.
  - Pyright diagnostic, no Runtime: 320 cells, 1 corrected, 136 regressed.
  - no Pyright diagnostic, no Runtime: 22,605 cells, 1,402 corrected, 1,667 regressed.
- A Pyright runtime diagnostic is a class-level match, not identification of the particular exception.

### Iterative revision
| Protocol | Attempted | Evaluable | Tasks | Mean cycles | Error→correct | Correct→error | Net | Net-rate (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Direct | 6,193 | 5,962 | 542 | 1.854 | 472 | 255 | +217 | +3.64 pp (2.55 to 4.81) |
| Agentic | 6,193 | 5,957 | 542 | 1.534 | 533 | 145 | +388 | +6.51 pp (5.24 to 7.94) |
| Hosted | 1,126 | 1,084 | 542 | 1.143 | 67 | 4 | +63 | +5.81 pp (4.06 to 7.56) |

- 21 MBPP tasks absent from the cached release; 231 direct/agentic runs and 42 hosted runs missing; agentic adds 6 runs without final code.
- 5-cycle caps: 985 direct, 405 agentic, 10 hosted.
- Direct extremes: `glm-4.7-flash` +91, `muse-glimmer` +90, `gemma3:4b` -97 net.
- No iteration-only, no-tools control. Gains belong to the whole protocol.
- Tests are not shown during revision; static feedback is compilation and Pyright.

## 3. Approved cases (use only these)

- **S1** HumanEval/103, DeepSeek: compiler reports indentation failure; prediction `{correct}` to `{syntax}`, exact. Single fragment.
- **S4** HumanEval/1, Gemma 4 31B: Pyright `List` warning accompanies a wrong Runtime alert on a benchmark-passing candidate; the warning is defensible on the snippet, the oracle supplies `List`. False alarm relative to the oracle environment.
- **S2** MBPP/160, Devstral: no Pyright warning; `{runtime}` retained and `{functional}` added, exact for a multi-label failure. Runtime was already flagged; the improvement is adding Functional.
- **R1** HumanEval/0, GPT-OSS direct: revision adds a missing import; Runtime to Correct. No control.
- **R3** HumanEval/100, Ornith direct: Syntax becomes Functionally incorrect; final compile and Pyright clean, tests still disagree.
- Reserve: S5, R2. Do not use S3 as a core case.

## 4. Forbidden claims

- Static tools as runtime or functional oracles.
- Revision gain caused by Pyright or compilation.
- Model-internal trust, reasoning, thresholds or confidence.
- Stable grammar/contract rate.
- Latency, token or cost savings from cycle counts.
- Deployment, repository-level or CI/CD generalization.
- Merging settings or adding their effects.
- Treating 24,835 pairs as independent programs.

## 5. Style

- English, argumentative: finding first, evidence with numerator/denominator and unit, contrast, bounded interpretation.
- No em dash or en dash as punctuation. No `\texttt` in manuscript prose. No repository paths, file names or phase names.
- Short captions: population, n, unit, one observation.
- No table narration, no "Table X shows", no generic closers.
- Every claim traceable to the validated evidence; no new analysis.

## 6. Outputs

- W01: `analysis/rq3_writing/W01-static-complementarity.md`.
- W02: `analysis/rq3_writing/W02-paired-feedback.md`.
- W03: `analysis/rq3_writing/W03-conditional-feedback.md`.
- W04: `analysis/rq3_writing/W04-iterative-revision.md`.
- W05: `analysis/rq3_writing/W05-case-vignettes-and-answer.md`.
- W06: `analysis/rq3_writing/W06-display-plan.md` and `displays/`.
- W07: review and unified outline.
- W08: `.tex` integration and report.
