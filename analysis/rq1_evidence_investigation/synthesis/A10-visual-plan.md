# A10 — Visual plan for RQ1 (6 visuals, prioritized, one purpose each)

**Rules applied to every item.**

- Vector export (PDF/SVG from matplotlib with `pdf.fonttype=42`, or a LaTeX
  table); no raster panels.
- Grayscale-safe: encode by *position and shape* first, then by a sequential
  luminance ramp; no red/green or hue-only distinction. Every heatmap cell
  carries its number, so the figure survives greyscale printing and
  colour-vision deficiency.
- Every percentage in the visual is a ratio whose numerator and denominator
  appear in the panel, the axis label or the caption.
- No figure repeats another figure's information. Where a proposed figure
  would duplicate the existing manuscript asset, the plan says so and proposes
  the table alternative.
- The fine-tuned (RQ2) block never shares an axis with the 16 general-purpose
  detectors.

**Priority.** V1 → V2 → V3 → V4 → V5 → V6. Recommended manuscript set is
V1 (as a table if the existing RQ1 bar chart is kept), V2, V3, V4 and V5; V6 is
the appendix version of V5. If only three visuals fit, keep V2, V3, V4.

---

## V1 — What the detectors are looking at (population and floor)

| Field | Specification |
|---|---|
| **Type** | single stacked horizontal bar (or a 5-row compact table, see caveat) |
| **Source** | `analysis/rq1_evidence_investigation/distribution/A03-test-vs-all.csv`, row `cohort=DETECTION_TEST`; columns `correct, syntax, runtime_only, functional_only, runtime_and_functional, n_candidates, any_failure, ci95_any_failure_low, ci95_any_failure_high` |
| **Cohort** | `DETECTION_TEST`: 113 held-out tasks × 11 generators = 1,243 candidates (rationale replicas collapsed) |
| **Variables / denominators** | five mutually exclusive reference label sets over **1,243**; the `any_failure` complement 343/1,243 = 27.59% |
| **Ordering** | `correct` (900) first, then `functional_only` (247), `runtime_only` (54), `runtime+functional` (25), `syntax` (17) |
| **Legend** | one entry per label set with `n` and `%`; the `any_failure` bracket annotated once as `343/1,243 (27.59%), 95% CI 25.18–30.15` |
| **Reader question** | "How much of this cohort is failing, and of what kind?" |
| **Finding supported** | F1 (the floor at 0.7241), and the denominators used by F2 and S1 |
| **What it does NOT prove** | nothing about detector skill; the CIs are binomial intervals for prevalence, not evidence about models |
| **Caption caveats** | task-grouped split (the 113 tasks are not a random candidate sample); 17 of the 79 `runtime`-bearing candidates are timeouts folded into runtime; `correct` means the EvalPlus suite passed |
| **Accessibility** | one bar, 5 segments, direct labels inside segments; if segments are too thin (syntax = 1.4%), put the two smallest in a call-out with leader lines rather than relying on colour |
| **Redundancy warning** | the manuscript already has a five-part RQ1 bar chart at generation level (`article/figures/code_generation_results.pdf`, 563 tasks × 11 SLMs). If that figure stays in RQ1, V1 should be a **table row inside V2** and not a second bar chart |

---

## V2 — Detector reliability table (the central table)

| Field | Specification |
|---|---|
| **Type** | table, 16 rows |
| **Source** | `reliability/A04-detector-overall.csv` (unit=`candidate_majority`, roster_block=`RQ1_general_purpose`) joined to `reliability/A04-detector-per-class.csv` (unit=`candidate_majority`, raw_is_fenced=`all`) |
| **Cohort** | 16 general-purpose detectors; 1,243 candidates per detector |
| **Variables** | exact-set `n/1,243` and accuracy; macro-F1; macro-F1 excluding syntax; alert precision/recall; runtime recall `n/79`; syntax recall `n/17` |
| **Denominators** | stated in the column headers: `(/1,243)`, `(/79)`, `(/17)`; the floor row `always-{correct}` = `900/1,243 = 0.7241` as a rule line, not a model |
| **Ordering** | by exact-set accuracy, descending (the ordering the cohort actually supports). A second block, clearly separated and grey-titled "RQ2 context — not ranked with RQ1", may carry the 4 fine-tuned rows if the researcher approves S5 |
| **Legend** | column-group header: *Label-set agreement* / *Class recall* / *Alert view* |
| **Reader question** | "Which conditions are better, and on what?" |
| **Finding supported** | F1, F2, S1, and the input to F4 |
| **What it does NOT prove** | no column ranks the detectors comparably except exact-set accuracy; a row is not a model of the deployment task; `undefined`/`0.000` syntax cells are denominators, not verdicts |
| **Caption caveats** | 12 of 16 rows fall below the always-`{correct}` floor; macro-F1 weights 17 syntax candidates at 25%; runtime recall denominators include 17 timeouts; the fine-tuned block is a different condition |
| **Accessibility** | plain LaTeX booktabs; bold only the floor rule; no shading except the RQ2 separation |

---

## V3 — Where the roster fails, by class (recall heatmap)

| Field | Specification |
|---|---|
| **Type** | heatmap, 16 rows × 4 class columns, annotated with `n/support` |
| **Source** | `reliability/A04-detector-per-class.csv`, `unit=candidate_majority`, `raw_is_fenced=all`, labels `correct/functional/runtime/syntax` |
| **Cohort** | 16 general-purpose detectors; supports 900 / 272 / 79 / 17 candidates |
| **Variables** | per-class recall (primary); support in the column header, TP count inside the cell |
| **Denominators** | per column: `/900`, `/272`, `/79`, `/17`; write them in the column headers, never in a footnote only |
| **Ordering** | rows by exact-set accuracy (same order as V2) so the two visuals can be read against each other; columns by support descending |
| **Legend** | sequential grey ramp 0.0–1.0 with ticks at 0, 0.5, 1.0; printed value in each cell |
| **Reader question** | "Is the failure class-specific and roster-wide, or detector-specific?" |
| **Finding supported** | F2 (runtime column is uniformly dark), S1 (syntax column is bimodal) |
| **What it does NOT prove** | recall says nothing about precision; the `runtime` column mixes 17 timeout candidates; the `syntax` column's single-candidate granularity (5.9 pp per case) |
| **Caption caveats** | one candidate = 5.9 pp of the syntax column; the grammar-only sensitivity (17 → 14 candidates) raises recall by up to 11.3 pp and changes the estimand; the detector saw the raw text while the oracle compiled normalised code |
| **Accessibility** | luminance ramp + printed values; identical greyscale steps for equal increments; no diverging palette |

---

## V4 — Is the runtime miss shared? (k/N consensus)

| Field | Specification |
|---|---|
| **Type** | dot-and-line plot of k = 0…16 vs number of candidates, one series per error class |
| **Source** | `consensus/A06-consensus-distribution.csv`, `block=k_histogram`, `roster=RQ1_GENERAL_16`, `metric=contains_class`, `variant=majority`, `scope=candidate`, `reference_class ∈ {runtime, functional, syntax}`; cross-check `consensus/A06-shared-blindspots.csv` (34 rows) |
| **Cohort** | 16-detector roster, candidate-level majority; supports runtime 79, functional 272, syntax 17 |
| **Variables** | count of candidates at each k; denominator per series = the class support |
| **Ordering** | k ascending 0→16; series ordered runtime (bottom), syntax, functional (top) |
| **Legend** | series label with `n` and `% at k=0` and `% at k=16`: runtime 32/79 = 40.5% at k=0, 0/79 at k=16; functional 2/272 at k=0, 42/272 at k=16; syntax 0/17 at k=0, 0/17 at k=16 |
| **Reader question** | "When the roster misses, does it miss together or at random?" |
| **Finding supported** | F2 and its mechanism claim (shared, not idiosyncratic) |
| **What it does NOT prove** | agreement is not independent evidence (overlapping model families); k measures *containment of the class*, not the exact label set — the exact-set histogram is far flatter (46/1,243 at k=0) and must not be conflated |
| **Caption caveats** | the 4 fine-tuned conditions move the runtime k=0 count from 32 to 27 (34.2%) and create no all-detect runtime candidate, so the shape is roster-stable but the level is not; 17/79 are timeouts |
| **Accessibility** | marker shapes differ per series plus distinct line weights; direct labels at k=0 and k=16 replace a dense legend |

---

## V5 — What a miss and a false alarm look like (case matrix)

| Field | Specification |
|---|---|
| **Type** | matrix, 7 case rows × 20 detector columns, with a left block of reference and mechanism and a `k16` column |
| **Source** | `cases/A07-case-registry.csv` columns `case_id, task_id, generator_model, reference_labels, detector_predictions_by_model, n16_groups, n20_groups, observable_mechanism, stratum`; labels cross-checked by A10 against `provenance/canonical_rq1_rows.csv` |
| **Cohort** | 7 candidates drawn from 1,243, each with its stated eligible stratum size (32, 2, 17, 5, 32, 55, 42) |
| **Variables** | predicted label set per detector, collapsed to 5 glyphs: `C` correct only, `F` functional, `R` runtime, `S` syntax, `multi` any set with ≥2 labels, `split` no replica majority |
| **Denominators** | `k16/16` and the eligible count per stratum printed in the row; `n20/20` as a second column |
| **Ordering** | by stratum: C01 (split syntax), C02 (all-miss runtime), C05 (timeout), C03 (all-miss functional), C04 (all-alarm correct), C07 (all-detect functional), C06 (self-miss). Within the matrix, detectors ordered as in V2 |
| **Legend** | six glyphs with a one-line explanation each; `split` = the three replicas disagree and no label majority exists |
| **Reader question** | "What exactly does 'the detector got it wrong' look like on this program?" |
| **Finding supported** | F3 and the mechanism side of F2/F5; it is the evidence behind Steps 2–3 of the argument map |
| **What it does NOT prove** | the cases are selected on outcome, so no prevalence and no effect size may be read from the matrix; a cell is a label, not a reason |
| **Caption caveats** | selected from 208 distinct nominated candidates across the strata listed in A07 §2 (A07 selection audit); each row states its eligible count; C05 is the case where the reference label is partly an artefact of the timeout rule and C03 the case where the failure is partly a specification convention — both are included deliberately |
| **Accessibility** | glyph shapes distinguishable in greyscale; 20 columns fit a double-column float only; if the journal requires one column, cut to the 16 general detectors and move the 4 fine-tuned columns to the appendix |
| **Verification note** | A09 could not verify A07 (no files existed at audit time). A10 re-checked all 7 candidates against the canonical table: 7/7 present, 7/7 reference labels identical, and the `k16` counts reproduce (C01 8/16, C02 0/16, C03 0/16, C04 0/16 containing `correct`, C05 0/16, C06 4/16, C07 16/16). The mechanism strings remain as A07 states them and are not independently probed by A10 |

---

## V6 — Self-detection: is the deficit uniform? (appendix)

| Field | Specification |
|---|---|
| **Type** | dumbbell / paired-dot plot, 11 rows |
| **Source** | `self_detection/A08-matched-self-vs-other.csv` (`block` = pooled per-generator contrast), cross-checked against `verification/A09-confidence-intervals.csv` C2/C2b |
| **Cohort** | 11 exact generator/detector pairs; 343 own-failure candidates, n per generator 19–48 |
| **Variables** | self any-failure rate vs mean of the 10 other local detectors on the **same** candidates; paired difference with 95% CI |
| **Denominators** | n per row printed (`/19` … `/48`); pooled row `218/343 = 63.6%` vs `68.8%` |
| **Ordering** | by paired difference, most negative first (gemma4:31b −34.5 pp … qwen3.8:27b +14.4 pp) |
| **Legend** | filled marker = self, open marker = peer mean, horizontal line = 95% CI of the paired difference; zero line drawn |
| **Reader question** | "Does the average deficit describe every generator?" |
| **Finding supported** | F5, and its own limitation (4 positive, 5 negative, 2 indistinguishable) |
| **What it does NOT prove** | causality or self-recognition: the prompt never names the generator, and self-rates correlate ρ=0.927 with each model's general alert rate |
| **Caption caveats** | pooled −5.19 pp (CI −9.34 to −1.07) is an average over opposite signs; per-generator intervals are unadjusted for 11 comparisons; per-class cells are not plotted because they rest on n≤13 (S11) |
| **Accessibility** | filled vs open markers plus the CI line; zero reference line in a different dash pattern |

---

## What was deliberately not proposed

| Rejected visual | Reason |
|---|---|
| A bar chart of exact-set accuracy alone | it is V2's first column and hides the floor; a stand-alone accuracy bar chart is the leaderboard framing F4 refutes |
| A fence-vs-unfenced grouped bar chart | S2 is `qualified`: the contrast is confounded with generator identity, so a chart would over-state a limitation |
| A macro-F1 ranking chart | macro-F1 gives 17 syntax candidates 25% of the weight; a ranking chart invites exactly the comparison A09 R4 warns against |
| A precision–recall scatter | with 16 points and two alert conventions in circulation it would suggest a Pareto frontier the data do not support; the two extremes are stated in text |
| Per-generator syntax bars | refuted as evidence (S11) |
| A pipeline/method diagram | the protocol is already described in Methods; no new information |
| A time/cost visual | no cost, latency or reviewer-effort data exist in the records (`NOT OBSERVABLE`) |
