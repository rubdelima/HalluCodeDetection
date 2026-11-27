# Track D — Statistical evidence already in the record

No test was recomputed. This track locates stored outputs, checks their cohort/unit/provenance and
compares them with the methods text.

## D.1 What the manuscript declares

`02_methodology.tex:156-166` says:

- uncertainty is task-level;
- the specialized-vs-base comparison uses a paired task-clustered bootstrap;
- "For the revision protocol, the outcome is binary, correct or not correct, and a two-sided exact
  McNemar test is applied to paired discordant tasks, with Holm adjustment for the pre-specified
  model-level family."

## D.2 Stored outputs

| Declared method | Artifact | Cohort / unit | Result exists | Reported in manuscript | Status |
|---|---|---|---|---|---|
| Exact McNemar + Holm for revision | `artifacts/statistics/rq4_phase6_generation_comparisons.csv` | **Phase 6 final vs Phase 1 original**, 563 tasks, **2 hosted models** (DeepSeek, `mimo-v2.5`) | yes: p=4.47e-7 / 1.24e-6, Holm same; +7.28 / +6.57 pp | **no** (manuscript reports initial→final CIs, no McNemar p) | `CONFLICTING_OUTPUT` |
| Feedback with/without tools | `artifacts/statistics/rq4_phase7_detection_comparisons.csv` | Phase 7 vs Phase 4, 1,243 samples, 113 tasks, **2 hosted models**, 16 metric comparisons, task-clustered paired permutation + Holm | yes | no | `OUTPUT_FOUND_AND_SCOPED` (different cohort) |
| Specialization vs base | `artifacts/statistics/rq3_specialization_comparisons.csv` | 8 base-vs-specialized comparisons, 3,726 valid rows, 113 tasks, task-clustered paired permutation + Holm | yes | CI +31.9 (24.9–39.1) matches RQ2 dossier | `OUTPUT_FOUND_AND_SCOPED` |
| RQ1 pairwise model comparisons | `artifacts/statistics/rq1_pairwise_mcnemar.csv` | 78 Phase-1 model pairs, 563 tasks, exact McNemar + Holm | yes | descriptive only; no p-values printed | `OUTPUT_FOUND_AND_SCOPED` |

## D.3 Input provenance check

`artifacts/statistics/analysis_metadata.json` records the inputs used on 2026-09-20 (commit
`6fdcacd`, seed 20260920, 10,000 resamples). Current hashes:

| Input | Metadata SHA-256 prefix | Current SHA-256 prefix | Match |
|---|---|---|---|
| `dataset_base.json` | 0a85fdc4a0bc2730 | 0a85fdc4a0bc2730 | yes |
| `evaluation_results.jsonl` | 8eab8b396ff2c129 | 0983f945910550a5 | **no** (94,534,939 vs 90,287,834 bytes) |
| `phase5/static_analysis_results.jsonl` | 3372bfa646178f6d | 3372bfa646178f6d | yes |
| `phase6/generation_with_tools.jsonl` | 6c42f42c5e550138 | 6c42f42c5e550138 | yes |
| `phase7/classification_with_tools.jsonl` | 9eccb5f7176416bb | d3700f4e6d1a6d75 | **no** |

The stored inferential tables for Phase 4/Phase 7 were computed on a **superseded**
`evaluation_results.jsonl` and hosted Phase 7 file. They cannot be cited as estimates for the
current judgments without re-running (forbidden here). The manuscript's RQ1/RQ2/RQ3 numbers come
from the current files via the RQ1/RQ2/RQ3 validated dossiers, not from these stale tables.

## D.4 Unit and cohort checks

- RQ1/RQ2: 113 tasks, 1,243 candidates; repeated detector calls aggregated per candidate; 3,726
  valid rows in the specialization comparison (three CUDA-OOM indices excluded). Consistent with
  the dossier.
- RQ3 feedback: 24,860 attempted = 24,835 valid + 19 ties + 6 missing responses; the manuscript
  reports this and uses 1,631/1,896 and -1.07 pp. Consistent.
- RQ3 revision: reported cohorts are Direct 5,962, Agentic 5,957, Hosted 1,084 over 542 tasks, with
  task-clustered bootstrap CIs. These are **not** the cohorts in the stored McNemar table (563
  tasks, Phase 1 vs Phase 6, 2 hosted models).
- The McNemar table's revision cohort includes `mimo-v2.5`, an obsolete label, and compares Phase 6
  final against **Phase 1 original**, not revision initial (round 1) against final.

## D.5 Verdict

For the revision protocol the documented status is **`CONFLICTING_OUTPUT`**: a McNemar/Holm output
exists, but for a different comparison, cohort and model set than the one the manuscript reports; no
stored McNemar/Holm output exists for the reported initial→final revision cohorts. For the other
tables, outputs exist and are scoped, with the input-hash caveat above.

Consequences for the later writer (no text proposed here):

- The methods sentence about McNemar/Holm must be reconciled with what the Results actually report
  (task-clustered bootstrap intervals for initial→final revision).
- Alternatively, the stored Phase 6-vs-Phase 1 comparison can be reported as a separate,
  explicitly scoped result (2 hosted models, 563 tasks) with its V2.5 label handled under AD-3.
- No p-value, interval or significance statement may be transferred between cohorts.

Machine-readable ledger: `D-statistical-ledger.csv`.

Evidence: `artifacts/statistics/*.csv`, `analysis_metadata.json`,
`scripts/run_statistical_analysis.py:495-545` (Phase 6 block),
`analysis/rq3_evidence_investigation/validation/RQ3-revision-bootstrap.csv`,
`sqj/sections/02_methodology.tex:156-166`, `06_results_rq3.tex:145-155`.
