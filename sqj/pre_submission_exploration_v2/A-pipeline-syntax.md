# Track A — Source representation, Syntax and compilation forensics

Read-only inspection of `sqj/` (18-page manuscript, PDF built 2026-11-24 23:47), current pipeline code,
frozen results and the RQ3 final-verification tables. No code or data was modified.

## A.1 Stage-to-input provenance

| Run family | Role | Stage | Source field | Exact input representation | Preprocessing | Logged artifact | Record key | Status |
|---|---|---|---|---|---|---|---|---|
| Phase 1 / corpus | generator | generation | `dataset_base.json:code` | raw response text as returned by provider | none in `generate_code` (base.py:99-105) | `data/results/evalplus/dataset_base.json` | `(task_id, model)` | VERIFIED_FROM_RAW |
| Phase 4 | detector | judgment | `sample.generated_code` (run.py:109) | **raw** stored response, including fences/prose | none | `evaluation_results.jsonl` | `(model_id, sample_index)` | VERIFIED_FROM_RAW |
| Phase 7 | detector | judgment | `sample.base.code` (phase7/run.py:93) | **raw** stored response | none | `phase7*/classification_with_tools.jsonl` | `(model_id, sample_id)` | VERIFIED_FROM_RAW |
| Phase 7 | tools | compile/Pyright | `sample.base.code` → `build_candidate_code` (feedback.py:47) | normalized candidate (extract + signature/body adaptation) | current `extraction.py` | `tool_feedback` in Phase 7 rows | `(model_id, sample_id)` | VERIFIED_FROM_RAW |
| Phase 5 | tools | compile/Pyright | `row.code` → `build_candidate_code` (static_analysis/run.py:69) | **pre-fix normalized candidate** at run time (2026-09-20) | extraction version then current; `example is None` fallback to raw | `phase5/static_analysis_results.jsonl` | `(tool, sample_id)` | VERIFIED_FROM_FROZEN_AUDIT |
| Oracle | reference | labeling | generated code → `_build_candidate_code` (classify.py:66) | normalized candidate | current extraction at labeling time (frozen labels) | `dataset_base.json:levels` | `(task_id, model)` | VERIFIED_FROM_RAW |
| Teacher | rationale | training data | candidate + reference-derived evidence | reference evidence visible (methodology §3.4) | n/a | `judge/dataset_judge.jsonl` | `(task_id, model, judge)` | REPORTED_IN code; archived rows present |
| Revision | model | iterative | `rounds[].code`, `final_code` | model-produced code; tools on normalized candidate | `build_candidate_code` | `phase6*/generation_with_tools.jsonl` | `(model, task_id)` | VERIFIED_FROM_RAW |

Key consequence: the **detector** in Phase 4 and Phase 7 receives the raw stored response; the
**oracle** and the **Phase 7 tools** receive normalized code; the **Phase 5 tool file** records a
signal produced by the extraction version of 2026-09-20, which is not the current normalizer.

## A.2 The 17 held-out Syntax candidates

Frozen ledger: `A-syntax-record-ledger.csv` (17 rows, all from the 1,243-candidate test split).

| Criterion | Count | Definition |
|---|---:|---|
| raw text compiles | 0 | `compile(dataset_base.code)`; all 17 fail |
| current normalized candidate compiles | 1 | Mbpp/638 (gemma4:31b); delivery-contract case |
| current normalized candidate fails | 16 | 15 grammar failures + 1 no-usable-code case (Mbpp/249) |
| recorded Phase 5 compile signal = Syntax | 17 | `phase5/static_analysis_results.jsonl` |
| Phase 7 `compile_ok` false (19 detectors) | 17 | local and fine-tuned rows |
| Phase 7 `compile_ok` true (MiMo only) | 2 cells | Mbpp/638 and Mbpp/249 |

Thus the 16/1 and 14/3 splits are criterion-dependent. The defensible decomposition is **15 grammar +
1 no-usable-code + 1 contract-recoverable**; the parent count 17 is fixed. The 17/17 row is a
property of the **recorded Phase 5 signal**, not of the current normalizer and not of Python grammar
alone.

Why the recorded signal flags the contract candidate: the top-level `phase5/` file was written on
2026-09-20. In it, Mbpp/638 (gemma4:31b) fails with `SyntaxError: invalid syntax (line 21)`;
`phase5_raw_original/` (2026-09-14) fails at line 1; the current normalizer compiles the same
candidate, and the T=0.0 Phase 5 file (2026-11-24) records `predicted_syntax=False`. The 17/17 row
therefore reflects a **pre-fix extraction artifact plus the frozen label**, not a raw-text compile
signal as the RQ3 Results sentence implies.

## A.3 Mbpp/638 and Mbpp/249: what the two MiMo cells are

For both candidates, `compile_ok=True` for `mimo-v2.6-flash` and `False` for the other 19 detectors.
Tools run on the candidate, not on the detector, so this cannot be a model effect. The hosted MiMo
rows were produced with the current normalizer; the other rows carry the 2026-09-20-era result. It
is **extraction/run-version drift**, affecting 2 of 24,835 valid pairs and 2 conditional cells. The
manuscript reports the aggregate cells (170/333), not these two cells; no retained claim depends on
them. B6 remains deferred, now with a named mechanism.

## A.4 Circularity assessment

- The reference Syntax label and the Phase 5 signal both derive from compilation, but on different
  artifacts: the label from the frozen oracle normalization and contract rule; the Phase 5 signal
  from the 2026-09-20 extraction. Agreement is therefore **not independent predictive validity**;
  it is consistency between two compile-based procedures on the same corpus.
- The 17/17 row does not show that compilation detects "Syntax" as a construct; it shows that the
  recorded compile signal reproduces the 17 labels. For the contract candidate, the label comes from
  the delivery contract, not from grammar.
- No reclassification is proposed. The parent label remains as defined in `02_methodology.tex:57-64`.

## A.5 Bounded verdict

1. The manuscript's Threats sentence (`08_threats_to_validity.tex:19`) is correct: the detector read
   raw generations while the oracle scored normalized code.
2. The methodology sentence (`02_methodology.tex:107`) is wrong on one word: the detector receives
   the **raw** candidate, not the normalized one.
3. `02_methodology.tex:145-146` ("compilation is deterministic for the normalized source") describes
   the Phase 7 feedback tools, not the Phase 5 row; the sentence is true for Phase 7 and not the
   source of the 17/17 table.
4. `06_results_rq3.tex:20` ("recorded raw-input compile signal") is inaccurate: the recorded signal
   came from a pre-fix normalized candidate. The defensible wording is "recorded compile signal on
   the frozen candidate representation".
5. The 17/17 row is numerically correct for the recorded artifact and should carry the grammar /
   no-usable / contract caveat already present at `06_results_rq3.tex:22-25`.

Evidence anchors: `A-syntax-record-ledger.csv`; `V02-syntax-ledger.csv`;
`V02-pipeline-differences.csv`; `phase5/static_analysis_results.jsonl`; `phase5_raw_original/`;
`phase1_temp0/ollama/phase5/`; code files listed in the table.
