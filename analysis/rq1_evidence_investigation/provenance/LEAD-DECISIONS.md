# Lead decisions (recorded as they were taken)

## D1 — Detector manifest frozen from the data (2026-11-24)

No configuration file in the repository enumerates the 20 evaluated detectors:
`config.yaml` lists 17 ids (still including the retired hosted id) and
`config_phase3_balanced.yaml` lists 6. The evaluated cohort exists only in
`data/results/evalplus/evaluation_results.jsonl`.

Decision: freeze `DETECTOR-MANIFEST.csv` from the persisted rows themselves
(20 models x 3,729 rows, SHA-256 of the file recorded in `README.md`), and
report the configuration gap as a reproducibility defect in the final dossier.
The manifest, not the YAML, is the authoritative roster for this analysis.

## D2 — Stored predictions are the measurement

60 rows were produced by the earlier parser (first JSON fence); the current
parser takes the last fence and would disagree on those 60 rows (0.08%).
Decision: do not recompute. Report the drift as a documented measurement fact
and as a limitation. Re-running the detectors is out of scope for RQ1.

## D3 — Candidate unit

`candidate_key` (task_id + code sha + generator) = 1,243 candidates, exactly 3
rationale replicas each. `candidate_id` (task + sha) collapses byte-identical
code from different generators (1,116 values) and must not be used for
candidate-level metrics.

## D4 — Obsolete denominator

The historical "3,726 valid rows" is not valid for the current file: the three
excluded indices were the three rationale replicas of one candidate, and the
file now has zero error rows and zero empty predictions. RQ1 reports 3,729
row-level judgments and 1,243 candidates.

## D5 — Temperature statement

Detector inference ran at temperature 0.0. The detected code population is the
historical temperature-1.0 corpus (`dataset_base.json`); the temperature-0.0
corpus (`phase1_temp0/`) is a separate generation replication and is not mixed
into RQ1 detection metrics. The manuscript must state both temperatures
explicitly rather than "0.0 throughout".
