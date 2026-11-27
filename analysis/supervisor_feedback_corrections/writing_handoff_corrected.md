# Corrected writing handoff (for author approval; manuscript untouched)

This supersedes the numerical handoff used for the current manuscript only where listed. Do not
edit the manuscript until the author approves these corrections. Frozen labels, cohorts and
recorded outcomes are unchanged.

## Corrections to apply

### 1. RQ2 informedness differences (material)

The previous point estimates were computed from the final bootstrap sample. Correct values:

- Accuracy-oriented vs E4B base: **+0.266** (95% CI 0.147 to 0.380), not +0.229 (0.152 to 0.380).
- Weighted Macro-F1 vs base: **+0.257** (0.147 to 0.361), not +0.243 (0.152 to 0.360).
- Balanced accuracy vs base: +0.124 (0.002 to 0.243) under the main seed; the independent seed
  gives −0.002 to 0.245, so this one remains borderline.
- J points unchanged: base 0.312; accuracy-oriented 0.579; weighted 0.569.

Source: `tables/rq2_informedness_vs_base.csv`, `tables/rq2_informedness.csv`.

### 2. Table 6 balanced-accuracy false alarms removed

Change **339 to 340**. Direct recount: 556 base false alarms, 216 retained, 340 cleared. All other
Table 6 counts are unchanged. Source: `tables/rq2_transitions_both_conventions.csv`.

### 3. Pyright name-binding sentence

Current wording says 260 name-binding cells, all unsupported. Correct: **260 cells total = 60
supported + 200 unsupported**; 13 candidates. The 200 unsupported cells mention undefined `List`
(10 candidates). Overall: 23 candidates, 460 cells, 140 supported, 320 unsupported, 560
diagnostics; no missing pairs. Source: `tables/rq3_pyright_group_summary.csv`,
`tables/rq3_pyright_totals.csv`.

### 4. Training provenance

Current wording says 29 trials across two studies, 21 complete. Correct: **three databases, four
studies, 54 trials, 41 complete, 9 pruned, 1 failed, 3 running**. Main database: 29 trials (21
complete); balanced: 24 (19); accuracy retrain: 1 (1). All four checkpoints map to local trial IDs:
best 15 (0.6665), weighted 28 (0.5239), balanced Macro-F1 17 (0.4381), balanced accuracy 1
(0.6970). Source: `tables/training_provenance.csv`, `tables/checkpoint_trial_mapping.csv`.

### 5. Feedback intervals

Corrected main-seed intervals: exact −1.07 pp (−4.58 to +1.56); recall +5.15 (+1.23 to +9.85); FPR
+4.49 (+0.08 to +10.33). The FPR lower bound is **not robust**: an independent seed gives −0.0016 to
+0.1057. Report the FPR change as borderline and do not claim a definite increase. Exact remains
indistinguishable from zero; recall increase is robust. Source: `tables/rq3_feedback_ci.csv`,
`06-INDEPENDENT-VERIFICATION.md`.

### 6. Single-response sensitivity

Report all three repetition indices. On the 24,835 matched pairs: exact −0.96/−1.07/−1.05 pp,
recall +5.26/+5.15/+5.14, FPR +4.42/+4.48/+4.49 for indices 0/1/2. On all 24,854 available pairs
(including former ties): exact −0.95/−1.06/−1.05. Do not select index 0 as the result. Source:
`tables/rq3_one_response_all_indices.csv`.

### 7. Empty predictions and unanimity convention

- Individual predictions are never empty; **nine** cells have non-empty individual sets but an
  empty per-label aggregate. These are the only cells where binary-majority alert and alert-of-set
  differ. Add one sentence if the aggregation paragraph is revised.
- Unanimity: binary majority gives 98 all-alert (84 failing) and 69 all-silent (65 correct); the
  set convention gives 97 and 69. The manuscript's 98/84 is the historical binary rule; disclose it
  if Table 4's set rule is described as global.
Source: `evidence/empty_aggregate_cells.csv`, `tables/rq1_unanimity.csv`.

### 8. Exact-set comparison against Always-Correct

Corrected paired estimates (same 1,243 candidates): accuracy-oriented +5.71 pp (0.72 to 10.94);
Gemma 4 31B +0.40 (−3.62 to 4.26); Muse +7.32 (3.54 to 11.18); E4B base −26.15 (−35.24 to −16.49).
The manuscript's Gemma 4 31B sentence remains valid after rounding; use this table if adding other
models. Source: `tables/rq1_exact_vs_always_correct.csv`.

### 9. Table 4 intervals

Optional refresh: corrected CIs differ from the current table by at most about 0.3 percentage
points (e.g., base exact 40.1–52.7 vs 40.1–52.8; precision 29.4–43.9 vs 29.4–43.7). If the table is
regenerated, use `tables/rq1_metrics_ci.csv`; otherwise retain and note that intervals are
resampling-based.

## Allowed claims

- Specialization improves exact agreement, precision and informedness with CIs excluding zero for
  the accuracy-oriented and weighted checkpoints; recall falls and missed failures rise.
- Feedback shifts the alert operating point without improving exact agreement; exact CI includes
  zero; recall increase is robust; FPR change is borderline.
- Revision is net positive within its cohorts; no iteration-only control; initial side retrospective.
- Nine empty aggregates explain the set/binary convention gap; unanimity is convention-dependent.

## Prohibited claims

- Do not report +0.229/+0.243 as informedness differences.
- Do not report 339 cleared false alarms for balanced accuracy.
- Do not say all 260 name-binding warnings are unsupported.
- Do not describe 29 trials as the full search history.
- Do not claim a robust FPR increase from feedback.
- Do not claim causal effects of rationales, weighting, balancing, tools, or agent architecture.
- Do not claim measured cost, latency, or deployment benefit.

## Status

The manuscript currently contains the uncorrected values in RQ2, Table 6, RQ3 Pyright text, and the
training sentence. It was not edited in this task. Apply these replacements only after author
approval; then rebuild and re-check the 18-page limit.
