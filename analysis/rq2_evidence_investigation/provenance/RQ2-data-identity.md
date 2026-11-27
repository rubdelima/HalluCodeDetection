# RQ2 data identity and scope

RQ2 asks to what extent specialized fine-tuning improves the reliability of
code-failure detection. This dossier reuses the frozen RQ1 canonical table and
analyses only the five Gemma 4 E4B conditions: the base model and its four
retained fine-tunes.

## Inputs

| ID | Path | Role |
|---|---|---|
| SRC-RQ2-1 | `analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv` | 74,580 detector judgments, 20 conditions, 1,243 candidates, 3 replicas each |
| SRC-RQ2-2 | `data/results/evalplus/dataset_base.json` | generated code and stored oracle evidence strings |
| SRC-RQ2-3 | `data/results/evalplus/evaluation_results.jsonl` | raw detector responses (case pointers) |

The canonical table was built and validated in the RQ1 investigation: split
order reproduced exactly, 0 invalid outputs, 1,243 `candidate_key` values, 3
replicas per (detector, candidate). RQ2 does not re-derive it.

## Conditions

| Display | Model id | Training note |
|---|---|---|
| base-e4b | `google/gemma-4-E4B-it` | no task-specific fine-tuning |
| ft-best | `trained/gemma-4-e4b-best` | highest validation accuracy search |
| ft-weighted-mf1 | `trained/gemma-4-e4b-weighted-macro-f1-best` | class-weighted loss, Macro-F1 target |
| ft-balanced-mf1 | `trained/gemma-4-e4b-balanced-macro-f1-best` | class-balanced training, Macro-F1 target |
| ft-balanced-acc | `trained/gemma-4-e4b-balanced-accuracy-retrained` | class-balanced training, Accuracy target |

The four variants are different training designs, not four replicates of one
treatment. All were trained on label plus teacher-rationale data; the study has
no rationale-only or label-only ablation, so no gain can be attributed to the
rationales as such.

## Population and unit

Primary unit is the candidate (`candidate_key`): 113 held-out tasks x 11
generators = 1,243 candidates. Each condition judged every candidate three times
with an identical request; labels are collapsed by per-label majority. Zero
majority ties occur for these five conditions. Reference: 900 correct (72.41%),
343 failing (27.59%).

## Out of scope

- RQ1 general-purpose detectors, except where the base model is the control.
- RQ3 static tools and feedback; no Pyright or tool-assisted results enter this
  dossier.
- Earlier snapshots of the detector file. All numbers are recomputed from the
  frozen canonical table.

## Reproduction

```bash
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_core.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_risk.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_cases.py
/tmp/rq1-venv/bin/python analysis/rq2_evidence_investigation/scripts/RQ2_audit.py
```
