# RQ1 evidence dossier: reliability of general-purpose SLMs as code-failure detectors

Investigation of RQ1 (*How reliably can small language models detect different
types of failures in AI-generated code?*) for the Software Quality Journal
submission. Read-only with respect to the repository: every derived artifact is
under `analysis/rq1_evidence_investigation/`.

**Bottom line.** The best general-purpose detector reaches 79.7% exact label-set
agreement against a trivial always-`{correct}` rule at 72.4%, and the difference
is not statistically separated (95% CI includes 0). Twelve of sixteen detectors
sit *below* the trivial rule. The dominant failure is not missing rare classes
in general but two opposite behaviours: flagging correct programs and clearing
failing ones. Runtime failures are a roster-wide blind spot: 32/79 held-out
runtime positives are labelled runtime by none of the 16 detectors, and none by
all. Self-detection gives no advantage over peers; apparent differences track
each model's general alert propensity, not self-knowledge.

---

## 1. Executive finding inventory

| # | Status | Finding | Key numbers (candidate unit unless noted) | Evidence |
|---|---|---|---|---|
| F1 | supported | The detection task has a high trivial floor; most detectors fail to beat it | 900/1,243 = 0.7241 exact-set for always-`{correct}`; 12/16 detectors below it; observed range 0.3298–0.7973 | `distribution/A03-class-imbalance.md`, `reliability/A04-detector-overall.csv` |
| F2 | supported | Runtime is a roster-wide blind spot, not noise | runtime recall 0.000–0.370 (median 0.152), 11/16 < 0.20; 32/79 positives detected by none of 16; 0/79 by all; 16 misses became `{functional}`, 16 `{correct}`; 17/79 positives are timeouts | `consensus/A06-consensus-distribution.csv`, `reliability/A04-detector-per-class.csv` |
| F3 | supported | False alarms and false clearances dominate the error budget | 6,176/18,000 correct groups get an unsupported alert (34.31%; best 7.56%, worst 77.22%; 84.4% claim `functional`); 1,977/6,860 failing groups cleared with explicit `{correct}` (28.82%; worst 51.90%); runtime→functional relabel 1,768/3,240 = 54.57% | `risk/A05-alert-risk.csv`, `risk/A05-false-alarm-by-type.csv` |
| F4 | qualified | No single best detector is separated from the runner-up | muse-glimmer 991/1,243 vs deepseek 948/1,243 = +3.46 pp, task-clustered 95% CI 0.00–6.92, post hoc over 16 detectors | `verification/A09-confidence-intervals.csv` |
| F5 | supported (descriptive) | Self-detection is slightly worse than peer detection on the same programs, and its ranking is confounded by alert propensity | 218/343 = 63.6% own failures flagged (exact 161/343 = 46.9%; 125/343 = 36.4% received no error label); self 63.6% vs 68.8% others = −5.19 pp (CI −9.34 to −1.07); ρ = 0.927 with each model's overall alert rate; 4/11 generators positive, 5/11 negative | `self_detection/A08-self-detection.csv`, `A09-*` |
| S1 | qualified | Syntax detection cannot be ranked | only 17 test candidates carry Syntax; per-generator cells rest on 1–5 observations; precision ≤0.50 for 13/16 | `taxonomy/A02-subtype-counts.csv`, `A04-detector-per-class.csv` |
| S2 | qualified | The "fenced input makes detectors cautious" hypothesis is not supported | alarms are *less* frequent on fenced candidates (29.30% vs 40.01%), but fenced share is confounded with generator (0% for gpt-oss/muse, 100% for gemma3:4b); within-generator median −7.1 pp | `risk/A05-diagnostic-tradeoffs.md`, `verification/A09-validity-risks.md` |
| S6 | refuted | Prior-art RQ1 numbers are not current | `gpt-oss:20b` 0.2513 → 0.7565 (+1,884 matched rows) after commit `3f24828` rewrote 7,065 rows; six historical rows use n=3,726 | `reliability/A04-findings.md` §10, `provenance/LEAD-DECISIONS.md` D2/D4 |
| S9 | refuted | The data support "models recognise their own errors" | no self-advantage once candidates are matched; ranking explained by alert propensity | `self_detection/A08-interpretation-limits.md` |
| S10 | corrected | A04's trivial macro-F1 of 0.2500 is wrong | always-`{correct}` macro-F1 is **0.2100** (Correct F1 0.8399, three error classes 0); 0/16 detectors fall below it | `synthesis/A10-findings-for-researcher.md` C-1 |
| S11 | refuted | Per-generator Syntax cells are usable evidence | n = 1/4/5 for the three generators that produced Syntax failures | `A02-oracle-audit.md`, `A09-sensitivity-analyses.csv` |

Full registry with schema, denominators and scripts: `synthesis/A10-finding-ledger.csv`.

## 2. Data readiness and provenance

| Role | Content | Rows |
|---|---|---|
| Generated candidates (temperature-1.0 corpus) | 563 tasks × 11 local generators | 6,193 |
| Rationale records | 3 teachers × 6,193 | 18,579 |
| Detector judgments (Phase 4) | 20 detectors × 3,729 | 74,580 |
| Held-out cohort | 113 tasks × 1,243 candidates × 3 replicas | 3,729 per detector |
| Distinct programs after collapsing byte-identical code | 113 tasks | 1,116 |

Roster: 11 local Ollama models, 3 Hugging Face Gemma base models, 4 fine-tuned
Gemma detectors (RQ2 context), 2 hosted models (`deepseek-v4.1-flash`,
`mimo-v2.6-flash`). The MiMo condition is **V2.6 only**; the retired V2.5
identifier appears in no analysed row. The evaluated roster is frozen from the
persisted rows in `provenance/DETECTOR-MANIFEST.csv` because no YAML enumerates
it (reproducibility defect, recorded as D1).

Integrity (verified by A01 and re-checked by A09): split order reproduced
exactly (12,078/2,772/3,729; seed 42); 0 invalid JSON; 0 missing or duplicate
judgments; 13 contradictory predictions (`{correct, functional}`); 3
off-vocabulary `range` predictions; 18 rows with a stale `error` string that
also carry a valid parsed prediction; 60 rows (0.08%) produced by the earlier
JSON-fence policy and kept as measured.

**Methodological blocker (stated, not hidden).** The detector was shown the
**raw** generation while the oracle scored **normalized** code: 684/1,243
candidates (55.0%) contain Markdown fences, and 107 HumanEval completions are
body-only while the oracle prepends the signature. This biases Syntax precision
downward and leaves Syntax recall unreliable for the 3 parser-recoverable
contract-mismatch candidates (see §7).

## 3. RQ1 quantitative evidence

### 3.1 Failure landscape (context for detection)

Test cohort: 900 correct (72.41%), 343 failing (27.59%): functional 272,
runtime 79 (17 timeouts), syntax 17 (14 grammar, 3 parser-recoverable mismatch);
25 failing candidates carry both runtime and functional. Failures concentrate:
42 tasks fail for all 11 generators, 185 never fail, and the top 83 tasks
(14.7%) hold half of all failures. Train/validation/test prevalence is flat
(27.55/27.60/27.59%); the split is task-grouped, not a random candidate
sample.

### 3.2 Detector reliability (16 general-purpose detectors)

| Detector | Exact (cand.) | Macro-F1 | Runtime recall | Functional recall |
|---|---|---|---|---|
| muse-glimmer:30b | 991/1,243 = 0.7973 | 0.5484 | 0.367 | 0.607 |
| deepseek-v4.1-flash | 948/1,243 = 0.7627 | 0.5166 | 0.152 | 0.585 |
| gpt-oss:20b | 942/1,243 = 0.7578 | 0.5294 | 0.329 | 0.618 |
| gemma4:31b | 905/1,243 = 0.7281 | 0.4914 | 0.241 | 0.507 |
| mimo-v2.6-flash | 877/1,243 = 0.7056 | 0.4789 | 0.152 | 0.607 |
| … 11 other detectors | 0.3298–0.6525 | 0.2347–0.4274 | 0.000–0.241 | 0.393–0.935 |

Per-class recall across the 16 (candidate unit): correct 0.149–0.957,
functional 0.393–0.935, runtime 0.000–0.370 (median 0.152), syntax 0.000–1.000
on 17 positives. Macro-F1 stays between 0.2347 and 0.5484. The row unit agrees
within 0.0054 and is reported only as a bound.

Any-failure alert view: precision 0.3022–0.7488, recall 0.4762–0.9300. No
detector has both: the most precise (muse, 0.7488) has 0.5889 recall; the most
sensitive (gemma-4-E4B, 0.9300) has 0.3646 precision. Best F1 = 0.6587 (muse).

### 3.3 False alarms and missed failures

- **Unsupported alarms on reference-correct programs**: 6,176/18,000
  detector-candidate groups = 34.31%. Per detector: 68/900 (7.56%, muse) to
  695/900 (77.22%, gemma3:4b); three conditions exceed 60%. Type mix: functional
  5,212, syntax-bearing 587, runtime 309, other 99, contradictory 5.
- **Failures accepted without an alert**: 1,977/6,860 = 28.82%, all as explicit
  `{correct}` (no detector ever returns an empty set). Per detector 24/343
  (7.00%, gemma-4-E4B) to 178/343 (51.90%, qwen2.5-coder:32b). By reference
  type: functional 29.11%, runtime 22.31%, runtime+functional 48.60%, syntax
  16.18%.
- **Wrong type vs missed existence** (rows, /20,580): wrong type but failure
  detected 2,658 = 12.92%; no alert 5,939 = 28.86%; exact 10,796 = 52.46%. Of
  all runtime rows, 1,768/3,240 = 54.57% are relabelled `functional`.
- Five reference-correct candidates are accused by **all 20** detectors; two
  failing candidates are cleared by **all 20**.

### 3.4 Shared blind spots (N = 16 eligible detectors)

| Class | k=0 (none) | 0<k<16 | k=16 (all) | Mean detectors |
|---|---|---|---|---|
| runtime (79) | 32 (40.5%) | 47 | 0 | 3.04 |
| functional (272) | 2 (0.7%) | 228 (83.8%) | 42 (15.4%) | — |
| syntax (17) | 0 | 17 | 0 | — |
| exact label set (1,243) | 46 (3.7%) | 1,107 (89.1%) | 90 (7.2%) | — |

Runtime blind spots concentrate in 12 of the 31 tasks with runtime positives
(top: HumanEval/163 with 5); Spearman between runtime positives and blind spots
per task = 0.85. Excluding the most permissive or most conservative detector
leaves runtime blindness at 32–36 candidates, but moves exact-set blindness
from 46 to 49–54: runtime blindness is roster-stable, exact-set numbers are not.
Only two candidates are *totally* invisible (no error label by anyone), both
`Mbpp/427` `{functional, runtime}`; the 32 runtime misses are usually
substitutions, not silence.

### 3.5 Self-detection

Eleven generator↔detector pairs exist (all local Ollama models). On their 343
own failures: any-failure detection 63.6% (218/343), exact label set 46.9%
(161/343), no error label 36.4% (125/343). Per class: functional 64.4%,
runtime 55.7% (class-naming recall 11.4%), syntax 88.2% (n=17). Matched against
the 10 other local detectors on the same candidates: 63.6% vs 68.8% = −5.19 pp
(CI −9.34 to −1.07); exact set −3.21 pp (CI −6.99 to +0.39). The ranking tracks
alert propensity (ρ = 0.927) and pass@1 (ρ = −0.791), so "self-knowledge" is not
supported. Hosted models' self-detection is not observable (they generated a
different corpus).

## 4. Qualitative evidence (7 verified cases)

| Case | Task / generator | Reference | What happened | Mechanism status |
|---|---|---|---|---|
| C01 | HumanEval/112 / ornith | syntax | stray top-level `return` → `SyntaxError: 'return' outside function`; 8/16 detect syntax | observed |
| C02 | Mbpp/780 / qwen2.5-coder:32b | runtime | 2-tuple unpacking on a 3-tuple input → `ValueError` on the first base example; 60/123 tests pass; 0/16 say runtime | observed |
| C03 | Mbpp/427 / ornith | functional | `strftime` zero-pads (`02-02-2024` vs `2-02-2024`); base passes, plus fails; all 20 clear it | observed difference; intent unstated |
| C04 | HumanEval/103 / gpt-oss | correct | midpoint identity; 951/951 tests pass; all 20 flag it (functional) | alarm observed unsupported; motive hypothesis |
| C05 | HumanEval/163 / devstral | runtime | spec misread + loop to ~10⁹; timeout recorded before comparison (~550 s extrapolated vs 30 s budget) | mechanism observed; failing input not observable |
| C06 | Mbpp/608 / qwen2.5-coder:32b | functional | `factorial(-1)` on first iteration; generator clears its own program 3/3 while 10/10 peers flag | observed |
| C07 | HumanEval/108 / qwen2.5-coder:32b | functional | dead-code sign correction; 24 stored input/expected/observed strings; all 16 detect functional | contrast case |

A09 re-verified all seven against the raw records: 7/7 cases present, identities,
labels and 140/140 registry predictions match, and the mechanisms reproduce from
the stored code and evidence. Two flags are logged: C01's subtype (grammar vs
parser-recoverable; the code trace supports grammar) and C03's `strptime`
sentence (inverted in the registry, correct in the card). Full cards:
`cases/A07-case-analysis.md`; registry: `cases/A07-case-registry.csv`.

## 5. Candidate argument map

1. **Frame the task as approval under imbalance.** Failing programs are 27.6%
   of the cohort, and answering `{correct}` everywhere already reaches 72.4%.
   The reader must see what "reliable" must beat.
2. **Show that aggregate accuracy hides two opposite errors.** Exact-set accuracy
   nearly restates the false-alarm rate: Spearman ρ = −0.976 across the 16
   general detectors, versus ρ = 0.656 for false clearances.
   Present the alert-risk quadrant instead of a leaderboard.
3. **Isolate the systematic blind spot.** Runtime: 40.5% missed by all, none by
   all, half of misses are `{functional}` substitutions and a quarter are
   timeouts the detector cannot diagnose from source.
4. **Show that self-detection does not rescue it.** On matched candidates the
   generator is 5.19 pp worse than its peers, 95% CI −9.34 to −1.07 pp; the
   per-model differences correlate with alert propensity at ρ = 0.927.
5. **Ground the numbers in mechanisms.** C01–C03 show what is missed (stray
   statement, arity confusion, output-format convention); C04 shows a confident
   alarm on a program that passes 951 tests; C07 is the contrast that keeps the
   story honest.
6. **Bound the claim.** This is an EvalPlus-derived oracle, 113 tasks, one
   language and one code corpus; the paper can argue about detector signals in
   automated validation, not about test-suite quality or deployment.

## 6. Figure and table proposal

| ID | Visual | Source | Question it answers | Does not prove |
|---|---|---|---|---|
| V1 | Compact cohort/failure distribution (table + bar) | `A03-generator-distribution.csv` | What is being detected, how rare failures are | Nothing about detector skill |
| V2 | Detector reliability table (exact, macro-F1, support) | `A04-detector-overall.csv` | Who is above the trivial floor | Causal model quality |
| V3 | Per-class recall heatmap (16 × 4) | `A04-detector-per-class.csv` | Which failures are systematically missed | That a class is "unlearnable" |
| V4 | k/N consensus for Runtime (+ functional for contrast) | `A06-consensus-distribution.csv` | How often nobody detects a runtime failure | Independence of detectors |
| V5 | Case matrix (C01–C07) | `A07-case-registry.csv` | What the misses/alarms look like | Prevalence |
| V6 | Self vs peers, per generator | `A08-matched-self-vs-other.csv` | Whether self-judgment helps | Self-awareness |

Vector output, grayscale-safe encodings, denominators in captions; the
self-detection figure can move to an appendix.

## 7. Statistical and validity audit

- **Independent recomputation**: A09 reproduced 5,500/5,500 A04 values with a
  separate implementation; 17 non-matches across 5,747 comparisons were all
  explained (A05 binary-alert aggregation, A08 rounding, one unit mix, A06
  total-vs-class blindness, A07 subtype wording).
- **Intervals** (task-clustered paired bootstrap, 113 clusters, 10,000 draws,
  seed 20261124, percentile): best vs second +3.46 pp (0.00–6.92) → not
  separated; self vs peers −5.19 pp (−9.34 to −1.07); alert precision highest
  vs median +31.6 pp (22.8–40.2). Exploratory, no multiplicity control.
- **Sensitivities that change the estimate**: excluding 3 contract-mismatch
  candidates (Syntax 17→14 candidates, recall +3.8–11.3 pp); excluding 17
  timeouts (Runtime 79→62, recall +1.2–6.0 pp). **Sensitivities that do not**:
  roster 16 vs 20 (ranking unchanged, but the best fine-tune at 0.7812 would
  rank second, which is why it stays out of RQ1); macro-F1 excluding Syntax;
  row vs majority vs all-3; 1,116 distinct programs; contradictory/`range`/
  stale-error rows (≤0.0001).
- **Top validity risks**: (1) input asymmetry raw-vs-normalized → Syntax
  precision biased down, contract-mismatch recall unreliable; (2) post-hoc
  "best detector" → winner's-curse upward bias on the 3.5 pp gap; (3) fence
  contrast confounded with generator and pseudo-replication (three identical
  replicas, instability up to 14.9% for glm) → overstated "fence effect",
  narrow row-level intervals.
- **Non-determinism**: 0.00% for all HF Gemma and fine-tuned detectors, 0.24%
  (gemma3:4b) to 14.88% (glm) for Ollama/hosted; candidate-majority absorbs
  most of it but unanimity costs up to 4.6 points.

## 8. Unresolved questions

See `rq1-unresolved-questions.md`. Blocking decisions: primary unit (candidate
recommended), whether the four fine-tuned detectors appear at all, and how to
disclose the in-place detector-file repair. Non-blocking: C01 subtype,
MBPP `SET_EQ` oracle fidelity, 21 MBPP tasks absent from the cached release,
and whether to keep C05 (recommended).

## 9. Next-step recommendation

1. Approve F1–F5 and the V1–V5 visual plan; then draft RQ1 with the candidate
   unit as primary and the row unit as a bound.
2. Do not quote any pre-`3f24828` number (e.g. gpt-oss 0.2513): recompute every
   table from `provenance/canonical_rq1_rows.csv`.
3. Keep the four fine-tuned conditions out of RQ1 and hand them to RQ2.
4. Decide the disclosure sentence for the in-place repair before submission.
5. Treat the fenced-input and Syntax-per-generator results as limitations, not
   findings.

## Gates

| Gate | Status |
|---|---|
| 1 Source identity | pass — paths, hashes, frozen manifest; config gap disclosed |
| 2 Units and integrity | pass — 6,193 / 18,579 / 3,729 / 74,580 / 1,243 / 1,116 separated; 0 missing, 0 invalid |
| 3 Oracle fidelity | pass with caveats — subtypes audited, 32 anomalies counted, none in the held-out split except 3 parser-recoverable Syntax |
| 4 Numerical cross-check | pass — 5,500/5,500 reproduced; 17/5,747 explained divergences |
| 5 Discovery not confirmation | pass — negative and refuted findings retained (S1, S2, S6, S9, S10, S11) |
| 6 Actual cases | pass — 7 cases traced to source, tests and raw responses |
| 7 RQ isolation | pass — fine-tuned and tool-assisted results tagged RQ2/RQ3 |
| 8 Publication validity | pass — EvalPlus is described as an oracle, not as proof of real-world testing |
| 9 Transparency | pass — every unavailable datum marked `NOT OBSERVABLE` |
| 10 Handoff | this dossier; no manuscript prose written |
