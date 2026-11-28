# analysis/ — frozen-corpus analyses

Deterministic, offline analyses over the packaged corpus in `data/processed`
(extracted from `data/raw/*.tar.gz`). No model, GPU, network, oracle or
EvalPlus call is made. Candidate identity everywhere is the legacy string
`benchmark:benchmark_id:generator` (e.g. `mbpp:566:gpt-oss:20b`), never a row
position.

Run from the repository root with `PYTHONPATH=src:.` (the origin interpreter
has numpy/pandas/matplotlib):

```bash
python -m analysis.rq1     --input data/processed --output runs/analysis/rq1
python -m analysis.rq2     --input data/processed --output runs/analysis/rq2
python -m analysis.static  --input data/processed --output runs/analysis/static
python -m analysis.feedback --input data/processed --output runs/analysis/feedback
python -m analysis.revision --input data/processed --output runs/analysis/revision
python -m analysis.figures --input runs/analysis --output runs/analysis/figures
```

Every module exposes `main(argv=None) -> int` and accepts `--draws`/`--seed`
where bootstrap draws are used. `runs/` is gitignored. `export.py` rounds only
at the final rendering step; calculations use unrounded floats.

| Script | Reads | Writes |
|---|---|---|
| `rq1.py` | `original/candidates.jsonl`, `original/task_splits.json`, `original/sample_indices.csv`, `detection/judgments.jsonl` | `rq1_metrics.csv`, `rq1_baseline.csv`, `rq1_validation.json` |
| `rq2.py` | same as `rq1.py` | `rq2_conditions.csv`, `rq2_paired.csv`, `rq2_transitions.csv`, `rq2_subtypes.csv`, `rq2_validation.json` |
| `static.py` | `static/diagnostics.jsonl` | `static_recall.csv`, `static_diagnostics.csv`, `static_validation.json` |
| `feedback.py` | `feedback/{local,hosted}.jsonl`, `detection/judgments.jsonl` | `feedback_detectors.csv`, `feedback_global.csv`, `feedback_sensitivity.csv`, `feedback_transitions.csv`, `feedback_validation.json` |
| `revision.py` | `revision/{single,dual}.jsonl`, `revision/initial_outcomes.csv` | `revision_protocols.csv`, `revision_models.csv`, `revision_transitions.csv`, `revision_validation.json` |
| `figures.py` | the CSVs above under `--input` | `fig_rq1_detectors`, `fig_rq2_paired`, `fig_static_recall`, `fig_feedback_delta`, `fig_revision_net` (`.pdf` + `.png`) |

## Populations and aggregation rules

- **RQ1** — 1,243 unique original candidates on 113 held-out tasks (900
  Correct, 343 with at least one error; 272 Functional and 79 Runtime
  references). Each detector has three stored responses per candidate; labels
  are collapsed **per label** with `majority_labels` (≥2 votes). The
  always-Correct rule is an analytic baseline, not the Gemma base detector.
- **RQ2** — five fixed conditions (base Gemma 4 E4B plus four fine-tunes).
  Each condition is a modal whole label set; ties become an empty prediction
  and count as wrong. Fine-tunes are paired with the base on identical
  candidates; exact transitions, alert cells by reference stratum, subtype
  deltas and a paired task-clustered bootstrap are reported.
- **Static** — six tools; `T` = 1,243 held-out candidates, `G` = all 6,193
  unique programs, `corpus` = the 4,950 non-test stratum that the frozen E02
  scripts actually used. A row with `status != "ok"` is a `not_run` state:
  non-alert for recall, counted separately, never treated as clean.
- **Feedback** — 20 detectors × 1,243 candidates = 24,860 attempted pairs.
  Before arm = whole-set majority over the three stored detections (unknown
  labels stay as their own state); after arm = one tool-assisted response.
  24,835 pairs are valid (19 before-arm ties, 6 after-arm empty/errored cells
  are excluded). Global intervals resample detectors and tasks independently
  (2,000 draws); a named sensitivity analysis uses the first before response.
- **Revision** — paired initial/final outcomes from the frozen CSV and JSONL;
  import not re-run. Denominator = paired population: 542 evaluable tasks,
  5,962 direct and 5,957 agentic records (231/236 raw rows are unevaluable).

Bootstrap seeds follow the frozen scripts: `20261124` for RQ1/RQ2/static and
per-detector feedback intervals, `20261125` for the two-way feedback bootstrap.
`tests/test_analysis.py` covers bootstrap determinism, zero paired delta for
identical arms, identity-based pairing, whole-task resampling and end-to-end
runs on a synthetic input directory.
