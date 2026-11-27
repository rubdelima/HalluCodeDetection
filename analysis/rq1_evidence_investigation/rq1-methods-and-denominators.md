# RQ1 methods and denominators

Scope: RQ1 asks how reliably general-purpose SLMs detect failures in
AI-generated Python. This file records exactly which records were used, how
they were joined, and how every reported number was computed. RQ2 (specialized
fine-tuning) and RQ3 (static tools and feedback) are out of scope.

## 1. Inputs (read-only, frozen)

| ID | Path | SHA-256 |
|---|---|---|
| SRC-01 | `data/results/evalplus/dataset_base.json` (6,193 generated candidates, temperature-1.0 corpus) | `0a85fdc4a0bc27304ba8dcb7b496abaa2fe1fa22e4bd1367bf50e90c0587b07e` |
| SRC-02 | `data/results/evalplus/judge/dataset_judge.jsonl` (18,579 rationale records, 3 teachers) | `487afa8da66827e03dea175c08b861935e6e02ecc6b37290b6e4e00dea454033` |
| SRC-03 | `data/results/evalplus/evaluation_results.jsonl` (74,580 detector judgments) | `0983f945910550a54090f2e7f770834de9f4de64815edc3365c02c2892a17f3c` |
| SRC-04 | `sqj/revisao/a4_split_dump.json` (split reproduction used as an external check) | `3ee04312267589ca327889d9bad34fb9e3b7e9b73b8be015aa75ab5b581e327c` |
| SRC-05 | `config_phase3_balanced.yaml` (dataset split settings) | `3782b252163bc6e354f5d05d60acb0fe78221e069e6cce1de49bc0beffec0a91` |

The manifest of the 20 evaluated detectors is frozen from SRC-03 in
`provenance/DETECTOR-MANIFEST.csv`; no YAML in the repository enumerates them.

## 2. Populations

| Population | Definition | Tasks | Candidates | Rows |
|---|---|---|---|---|
| `CORPUS_ALL` | all finalized generations, temperature-1.0 corpus | 563 | 6,193 | 6,193 |
| `DETECTION_TEST` | task-level held-out split | 113 | 1,243 | 3,729 per detector |
| `DETECTION_TEST` (programs) | byte-identical code from different generators collapsed | 113 | 1,116 | — |
| `OWN_FAILURES` | test candidates whose generator is also a detector and whose reference has an error | 113 | 343 | — |
| `REFERENCE_CORRECT` | test candidates whose reference is exactly `{correct}` | 113 | 900 | — |

Reference prevalence in `DETECTION_TEST` (candidate unit): correct 900
(72.41%), functional 272, runtime 79 (17 of them timeouts), syntax 17,
runtime+functional 25. Any failure: 343 (27.59%). `CORPUS_ALL`: any failure
1,707 (27.56%).

## 3. Candidate identity and units

- A **candidate** is one generated program for one task by one generator:
  `candidate_key = task_id + sha1(code) + generator`. There are 1,243 in the
  test split, exactly one per (task, generator).
- A **rationale record** pairs a candidate with one teacher explanation. Each
  candidate has three; the detector prompt contains only task description and
  code, so the three records are identical requests and are **not** independent
  observations.
- Units reported everywhere:
  - **row unit**: 3,729 judgments per detector (each candidate three times);
  - **candidate unit (primary)**: 1,243 candidates, label sets obtained by
    majority of the three replicas; 19 detector-candidate ties are reported
    separately and excluded from majority accuracy;
  - **all-3-agree** and **any-of-3** variants are sensitivity analyses.
- The row unit inflates n threefold and is too narrow for the unstable
  detectors (Section 6).

## 4. Labels

Detector outputs use four labels: `syntax`, `runtime`, `functional`,
`correct`. The reference assigns `correct` exclusively; errors may co-occur
(`runtime+functional`). Predictions are parsed by the stored scoring path
(`src/models/base.py` + `src/evaluations/run.py`), and are treated as sets.
Three rows store a duplicated `functional`; set equality is used, which changes
the stored `correct` flag on those three rows only.

Reference subtypes (audited by A02, not relabelled): syntax = grammar 14 vs
parser-recoverable contract mismatch 3 (test candidates); runtime = exception
62 vs timeout 17. Timeouts cannot be diagnosed from source by design; contract
mismatch may be unobservable to a detector that receives normalized code.

## 5. Metric definitions

For reference set `Y` and predicted set `P` over the four labels:

- **Exact-set accuracy**: `P == Y`, divided by the unit's denominator. This is
  the project's Accuracy.
- **Per-label confusion**: TP (in both), FP (in `P` only), FN (in `Y` only), TN
  (in neither); support = TP+FN; precision = TP/(TP+FP); recall = TP/(TP+FN);
  F1 = 2TP/(2TP+FP+FN); FPR = FP/(FP+TN); prediction rate = (TP+FP)/N.
  Undefined ratios are printed as `undefined`, never coerced to 0 or 100.
- **Macro-F1**: mean of the four per-label F1. The project formula assigns 0
  when the denominator is 0; an undefined-aware variant is also reported.
- **Any-failure alert view**: reference positive if `Y` contains syntax,
  runtime or functional; detector positive if `P` contains any of them.
  `correct` alone is negative. A prediction containing `correct` together with
  an error label is a contradictory alert and is kept as written.
- **Wrong type vs no alert**: a reference `runtime` predicted `functional` is a
  type error; predicted `{correct}` is a false clearance.

Trivial analytical references (not models): always-`{correct}` gives 72.41%
exact-set accuracy and macro-F1 0.25 on the test candidates.

## 6. Repeated requests and non-determinism

Detector inference ran at temperature 0.0. The three replicas per candidate are
the same input. Some serving backends still return different label sets:
instability ranges from 0.00% (all Hugging Face Gemma and all fine-tuned
detectors) to 14.88% (`glm-4.7-flash:latest`) of candidates; the hosted models
are 4.67% (DeepSeek) and 7.24% (MiMo V2.6). Candidate-majority absorbs most of
it (row vs candidate gap ≤0.0054), but requiring unanimity costs up to 4.6
points. Any interval computed on the row unit is too narrow.

## 7. Uncertainty

Contrasts use a task-clustered paired bootstrap: resample the 113 held-out
tasks with replacement, 10,000 draws, seed 20261124, percentile intervals.
The task is the independent unit because all candidates of a task share the
task, generator and oracle. Intervals are exploratory (no multiplicity
control); they are not confirmatory tests.

## 8. Sensitivity analyses (all labelled as changed or unchanged estimand)

Roster (16 general vs 20 with fine-tuned), macro-F1 excluding Syntax,
contract-mismatch exclusion (changed estimand), timeout exclusion (changed
estimand), grammar-only Syntax, row vs candidate-majority vs all-3,
1,243 candidates vs 1,116 distinct programs, include/exclude the 13
contradictory and 3 off-vocabulary (`range`) predictions, include/exclude the
18 stale-error rows, fenced-raw vs unfenced. Results in
`verification/A09-sensitivity-analyses.csv`.

## 9. Known deviations and limitations

- Stored predictions are the measurement. Sixty rows (0.08%) were produced by
  an earlier JSON-fence policy; re-parsing today would change them. They are
  not re-run.
- Eighteen rows carry a stale `error` string from a first attempt but also a
  parsed prediction; they are counted as judgments and flagged.
- The detector receives the **raw** stored generation, including Markdown
  fences in 684/1,243 candidates (55.0%), while the oracle compiled normalized
  code. This biases Syntax precision downward and makes Syntax recall
  unreliable for the 3 contract-mismatch candidates.
- Only 17 test candidates carry Syntax, so per-generator Syntax cells rest on
  1-5 observations and are refuted as evidence.
- The `classify.py` oracle does not implement EvalPlus's
  `MBPP_OUTPUT_SET_EQ_TASKS`; a secondary oracle-fidelity risk documented in
  `taxonomy/A02-oracle-audit.md`.
- The detection corpus was generated at temperature 1.0; detector inference was
  0.0. These are different temperatures and must be stated separately.

## 10. Reproduction

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A01_build_canonical.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A02_oracle_audit.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A03_failure_landscape.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A04_implementation.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A05_alert_risk.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A06_consensus.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A07_case_registry.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A08_self_detection.py
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A09_*.py
```

No script writes outside `analysis/rq1_evidence_investigation/`. A01 also
supports `--check-only`, which validates the join without writing.
