# Where the manuscript's results live

The manuscript is not part of this repository. This page is the short bridge: for
each question it names the operation, the stored files and the metric function
that produces the numbers. Analyses read stored results; they never call a model
or run the benchmark.

## Populations (the denominators matter more than the rounding)

- Generation corpus: 563 tasks (HumanEval+ 164, MBPP+ 399) × 11 local
  generators = 6,193 candidates; 2 hosted baselines are a separate collection.
- Split by task: 366 train / 84 validation / 113 test tasks.
- Detection side: the rationale-expanded test view has 3,729 rows (3 per
  candidate); after collapsing the three responses there are 1,243 unique
  candidates from 113 tasks. Of these, 900 reference `correct` and 343 carry at
  least one error label; 272 reference `functional` and 79 reference `runtime`.
  Labels overlap, so those counts do not sum to 1,243.
- Detection storage: 20 detectors × 3,729 rows = 74,580 judgements.
- Feedback: one judgement per unique candidate with compile/Pyright feedback;
  the paired contrast keeps 24,835 valid pairs out of 24,860 attempted.
- Revision: 542 evaluable tasks, 5,962 individual-protocol records and 5,957
  dual-protocol records (not 6,193 — the difference is the evaluable cohort).
- Static analysis: 6 tools × 6,193 candidates = 37,158 tool rows; held-out
  test tasks (T) and all unique generated code (G) are reported separately.

## Question → operation → files → metric

| Question | Operation | Files | Metric |
|---|---|---|---|
| How often is generated code correct, and which errors co-occur? | `generate` (frozen) | `original/candidates.jsonl` | label counts, exact outcomes (`analysis/rq1.py`) |
| Do detectors find errors? | `detect` | `detection/judgments.jsonl` + `original/sample_indices.csv` | `metrics.multilabel.evaluate`, alert scores (`analysis/rq1.py`) |
| What does specialisation change? | `train` + `detect` | `training/trials.jsonl`, `detection/judgments.jsonl` | paired per-task deltas vs. the base (`analysis/rq2.py`) |
| How good are static tools? | `static` | `static/diagnostics.jsonl` | runtime/syntax recall on T and G, timing (`analysis/static.py`) |
| Does static feedback change detection? | `feedback` | `feedback/{local,hosted}.jsonl` | paired before/after, whole-set majority on the before arm (`analysis/feedback.py`) |
| Does revision improve generated code? | `revise` | `revision/{single,dual}.jsonl`, `revision/initial_outcomes.csv` | initial vs. final paired outcomes (`analysis/revision.py`) |

## Aggregation rules that must not be mixed

Three different aggregations exist and are not interchangeable
(`metrics/aggregation.py`):

- `majority_labels` — a label present in at least two of three responses; this
  is what the detection tables use, and the alert is derived from that set.
- `majority_alert` — a direct vote on the binary error indicator; historical
  analyses that say so explicitly.
- `majority_set` — two identical whole label sets; `None` when no two responses
  agree. Used by the historical feedback contrast for the *before* arm.

For three responses `{functional}`, `{runtime}`, `{syntax}` these give an empty
label set, an alert of `true`, and no whole-set majority. All three are correct
answers to different questions.

## Uncertainty

`analysis/bootstrap.py` resamples whole tasks (all candidates of a sampled task
stay together): 10,000 draws for the detection/static contrasts, sharing draws
between paired arms, and 2,000 draws for the global feedback bootstrap. Seeds
are explicit. The current manuscript is exploratory and does not claim
multiplicity-adjusted inference; do not import Holm/McNemar from a different
version as if it were part of these tables.

## What these scripts do not do

They do not re-run EvalPlus, do not call an LLM, and do not reconstruct a
result from rounded tables. If a raw file is missing, the command must fail
naming the path instead of silently reducing the denominator.

`docs/implementation.md` records which of these analyses were executed on the
shipped packages and the headline numbers obtained.
