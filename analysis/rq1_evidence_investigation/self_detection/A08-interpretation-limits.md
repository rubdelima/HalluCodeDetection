# A08 — Self-detection versus generation: results, context and limits

Producer: `scripts/A08_self_detection.py` (read-only on the repository; no model
calls, no network, no training). Inputs are the frozen canonical joins
`provenance/canonical_rq1_rows.csv` (74,580 Phase-4 judgment rows) and
`provenance/canonical_rq1_candidates.csv` (1,243 test candidates), plus the two
Phase-1 corpora read for descriptive context only. Reproduction command:

```bash
/tmp/rq1-venv/bin/python analysis/rq1_evidence_investigation/scripts/A08_self_detection.py
```

Every denominator below names its population. "undefined" marks a rate whose
denominator is zero; "NOT OBSERVABLE FROM AVAILABLE RECORDS" marks a quantity
the frozen files cannot answer.

---

## 0. Answer in one paragraph

Eleven exact generator/detector identity pairs exist, and only these: the 11
local Ollama models generated the 1,243 held-out candidates **and** judged them.
On the 343 candidates those models got wrong, the generating model flagged at
least one error in **218/343 = 63.6%** (candidate-level, majority of 3 replicas)
and reproduced the exact reference label set in **161/343 = 46.9%**; **125/343 =
36.4%** of its own failures received no error label at all. Compared with the 10
other local detectors judging the *identical* candidates, the generator's own
judgment is **5.3 pp less likely** to flag an error (63.6% vs 68.8%, task-
clustered 95% CI −9.5 to −1.1), but that pooled number hides the real structure:
4 of 11 generators flag their own failures *more* than other detectors do
(+9.0 to +14.4 pp), 5 flag them substantially *less* (−15.0 to −34.5 pp), and 2
are indistinguishable. The raw cross-model ranking of "self-detection" is
therefore not a ranking of self-knowledge: it correlates almost perfectly with
each model's general propensity to emit error labels (ρ = 0.927 against its
alert rate on all 1,243 candidates), it is only weakly related to how detectable
that model's failures are to others (ρ = 0.400), and it moves by only two
adjacent transpositions when failure-class mix is standardised (ρ = 0.982). Models that
generate the most correct code (pass@1 80.5–83.2%) occupy the bottom three
self-detection ranks because they are the most conservative detectors overall,
and because the failures they still make are the ones every detector finds
hardest.

---

## 1. Who can be a self-detector: exact identity, no fabricated pairs

Identity is resolved on the same string in `detector_model` and
`generator_model` for the same `candidate_key`; nothing is inferred from a
family name or a model size.

| Group | Models | Generated the 1,243 judged candidates? | Eligible self-detector? |
|---|---|---|---|
| Local Ollama generators | `gpt-oss:20b`, `gemma3:4b`, `qwen2.5-coder:7b`, `gemma4:31b`, `muse-glimmer:30b`, `qwen3.8:27b`, `devstral-small-2:24b`, `qwen2.5-coder:32b`, `qwen3-coder:30b`, `glm-4.7-flash:latest`, `ornith-1.5:35b` | yes, 113 each | **yes, 11 exact pairs** |
| HF Gemma baselines | `google/gemma-3-4b-it`, `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` | no, 0 candidates | no — they have no own failures in this corpus |
| Fine-tuned Gemma 4 E4B | `trained/gemma-4-e4b-best`, `…-weighted-macro-f1-best`, `…-balanced-macro-f1-best`, `…-balanced-accuracy-retrained` | no, 0 candidates | no — fine-tuned artifacts, not the generating checkpoint |
| Hosted detectors | `deepseek-v4.1-flash`, `mimo-v2.6-flash` | no — their generations are a separate temperature-0.0 corpus | no |
| `mimo-v2.5` | absent from the canonical join | — | excluded (out of scope) |

The 11 × 20 generator/detector grid in
`A08-generation-detection-pairs.csv` assigns every cell one class:
`exact_identity_self_pair` **11** (eligible), `same_family_different_artifact`
77, `different_model_hosted_detector` 22, `different_model` 110, and
`self_pair_not_observable_different_corpus` 3 (the two hosted generators plus a
`mimo-v2.5` record). No pair is claimed beyond the 11 exact matches.

Three facts make the pairing interpretable and bound what "self" means:

1. **The detector prompt does not reveal authorship.** `generate_judge`
   (`src/models/base.py:310-330`) sends only the task description (system
   prompt, `src/models/prompts.py:188`) and the code (user turn). No generator
   identity, no Phase-2 rationale, no reference label, no EvalPlus output. So
   "self-detection" here means *the same weights authored the program and later
   judged it*, nothing more. No statement about model awareness or intention is
   warranted.
2. **Generation and judgment used different sampling temperatures.** The frozen
   detection corpus was generated at temperature 1.0
   (`data/results/evalplus/dataset_base.json`); Phase-4 judgments ran at
   temperature 0.0. A temperature-0.0 re-execution of the same 11 generators
   exists (6,193 rows, `phase1_temp0/ollama/`) but **no detector ever judged
   it**. Matched-temperature self-detection is therefore **NOT OBSERVABLE FROM
   AVAILABLE RECORDS**. The T=0.0 corpus is used below only to show that the
   pass@1 *ranking* is not an artefact of the high-temperature corpus.
3. **`mimo-v2.5` never enters the detection join** (0 occurrences in both
   canonical files). The string survives only in legacy material, including 563
   rows of `phase1_opencode_baselines/dataset_base.json`; the detector roster
   uses its successor `mimo-v2.6-flash`. Neither is a self-detector here.

The three judgment replicas per (detector, candidate) share this identical
prompt; they differ only by run-to-run nondeterminism (see §4.4).

---

## 2. Populations (RQ1 §3.1) and their counts

| Population | Definition | Candidates | Judgment rows |
|---|---|---|---|
| `CORPUS_ALL` | all finalized generations, 563 tasks × 11 local models | 6,193 | 0 (generation only) |
| `DETECTION_TEST` | 113 held-out tasks × 11 generators | 1,243 | 74,580 = 1,243 × 20 detectors × 3 replicas |
| `DETECTION_MATCHED` | candidates covered by all 20 detector conditions | 1,243 (0 excluded; coverage 20/20) | 74,580 |
| `OWN_FAILURES` | `DETECTION_TEST` candidates with an error reference whose generator equals the detector | 343 | 1,029 = 343 × 3, for the 11 self pairs |
| `REFERENCE_CORRECT` | `DETECTION_TEST` candidates labeled exactly `{correct}` | 900 | 2,700 = 900 × 3, for the 11 self pairs |

Reference mix inside `OWN_FAILURES`: functional primary 247 (72.0%), runtime
primary 79 (23.0%), syntax primary 17 (5.0%); 25 candidates carry two labels
(`functional|runtime`), which is why the per-class denominators below can exceed
the primary-stratum counts. Reference labels equal `expected_labels` on all
74,580 rows and reproduce the stored `exact_match` flag on all 74,580 rows
(asserted by the script).

---

## 3. Generation side: pass@1 and each generator's own failure mix

One candidate per (generator, task), so pass@1 is the share of the generator's
113 held-out candidates labeled exactly `{correct}`; it is not a pass@k
estimator over several samples. Full columns, including the 563-task corpus at
both temperatures, are in `A08-self-detection.csv`.

| Generator | pass@1 (113) | own failures | syntax / runtime / functional primary | multilabel |
|---|---|---|---|---|
| `gpt-oss:20b` | 94 = 83.2% | 19 | 0 / 7 / 12 | 5 |
| `muse-glimmer:30b` | 92 = 81.4% | 21 | 0 / 4 / 17 | 1 |
| `gemma4:31b` | 91 = 80.5% | 22 | 3 / 6 / 13 | 2 |
| `qwen3-coder:30b` | 87 = 77.0% | 26 | 0 / 5 / 21 | 1 |
| `qwen3.8:27b` | 86 = 76.1% | 27 | 0 / 4 / 23 | 0 |
| `qwen2.5-coder:7b` | 83 = 73.5% | 30 | 0 / 7 / 23 | 0 |
| `devstral-small-2:24b` | 76 = 67.3% | 37 | 0 / 11 / 26 | 4 |
| `glm-4.7-flash:latest` | 76 = 67.3% | 37 | 1 / 5 / 31 | 1 |
| `qwen2.5-coder:32b` | 76 = 67.3% | 37 | 0 / 12 / 25 | 3 |
| `ornith-1.5:35b` | 74 = 65.5% | 39 | 13 / 8 / 18 | 2 |
| `gemma3:4b` | 65 = 57.5% | 48 | 0 / 10 / 38 | 6 |
| **total** | **900 = 72.4%** | **343** | **17 / 79 / 247** | **25** |

The mix is far from homogeneous: functional-primary failures range from 12/19
(63.2%, `gpt-oss`) to 38/48 (79.2%, `gemma3`); runtime-primary from 4/21 (19.0%,
`muse-glimmer`) to 12/37 (32.4%, `qwen2.5-coder:32b`); 13 of the 17 syntax
failures belong to one generator (`ornith-1.5:35b`). Ranking generators by any
self-detection rate therefore compares different failure populations.

Context, not a correction: on the 563-task corpus the same 11 models reach
pass@1 62.2–80.8% at temperature 1.0 and 62.0–81.7% at temperature 0.0
(`A08-self-detection.csv`, `pass_at_1_corpus563_temp*`). The full-corpus order is
close but not identical to the 113-task order (e.g. `muse-glimmer:30b` 80.8% vs
`gpt-oss:20b` 79.0% over 563 tasks, reversed on the held-out 113). The detection
corpus remains the temperature-1.0 one.

---

## 4. Self-detection on the generator's own failures

Two units are reported because the 3 replicas are not independent evidence:
row level (denominator = 3 × candidates) and candidate level (majority of 3).
Point estimates are essentially identical; the candidate level is the unit used
for all cross-model statements.

### 4.1 Headline rates (candidate level, majority of 3)

| Generator | own failures | flags any error | exact label set | missed entirely |
|---|---|---|---|---|
| `glm-4.7-flash:latest` | 37 | 33 = 89.2% | 21 = 56.8% | 4 |
| `ornith-1.5:35b` | 39 | 33 = 84.6% | 21 = 53.8% | 6 |
| `gemma3:4b` | 48 | 38 = 79.2% | 29 = 60.4% | 10 |
| `qwen3.8:27b` | 27 | 20 = 74.1% | 18 = 66.7% | 7 |
| `devstral-small-2:24b` | 37 | 26 = 70.3% | 20 = 54.1% | 11 |
| `qwen2.5-coder:7b` | 30 | 19 = 63.3% | 17 = 56.7% | 11 |
| `qwen3-coder:30b` | 26 | 13 = 50.0% | 11 = 42.3% | 13 |
| `qwen2.5-coder:32b` | 37 | 18 = 48.6% | 16 = 43.2% | 19 |
| `muse-glimmer:30b` | 21 | 7 = 33.3% | 4 = 19.0% | 14 |
| `gemma4:31b` | 22 | 6 = 27.3% | 3 = 13.6% | 16 |
| `gpt-oss:20b` | 19 | 5 = 26.3% | 1 = 5.3% | 14 |
| **total** | **343** | **218 = 63.6%** | **161 = 46.9%** | **125** |

Row-level equivalents: exact 476/1,029 = 46.3%, any-failure 650/1,029 = 63.2% (see
`self_exact_row_*`, `self_anyfail_row_*`). The 18-point gap between any-failure
and exact match is the substantive difference between "noticed something" and
"reproduced the oracle's label set".

### 4.2 Per-class self-detection on own failures (candidate level)

`any-failure within the primary stratum` is the quantity whose mixture drives
the overall rate; `class recall` is whether the model actually named that class.

| Generator | functional any / recall | runtime any / recall | syntax any / recall |
|---|---|---|---|
| `devstral-small-2:24b` | 19/26 (73.1%) / 20/30 (66.7%) | 7/11 (63.6%) / 1/11 (9.1%) | 0/0 / 0/0 |
| `gemma3:4b` | 30/38 (78.9%) / 34/44 (77.3%) | 8/10 (80.0%) / 0/10 (0.0%) | 0/0 / 0/0 |
| `gemma4:31b` | 1/13 (7.7%) / 1/15 (6.7%) | 3/6 (50.0%) / 1/6 (16.7%) | 2/3 (66.7%) / 1/3 (33.3%) |
| `glm-4.7-flash:latest` | 27/31 (87.1%) / 22/32 (68.8%) | 5/5 (100%) / 1/5 (20.0%) | 1/1 (100%) / 1/1 (100%) |
| `gpt-oss:20b` | 2/12 (16.7%) / 2/17 (11.8%) | 3/7 (42.9%) / 0/7 (0.0%) | 0/0 / 0/0 |
| `muse-glimmer:30b` | 6/17 (35.3%) / 5/18 (27.8%) | 1/4 (25.0%) / 1/4 (25.0%) | 0/0 / 0/0 |
| `ornith-1.5:35b` | 16/18 (88.9%) / 16/20 (80.0%) | 5/8 (62.5%) / 1/8 (12.5%) | 12/13 (92.3%) / 5/13 (38.5%) |
| `qwen2.5-coder:32b` | 14/25 (56.0%) / 14/28 (50.0%) | 4/12 (33.3%) / 2/12 (16.7%) | 0/0 / 0/0 |
| `qwen2.5-coder:7b` | 16/23 (69.6%) / 16/23 (69.6%) | 3/7 (42.9%) / 1/7 (14.3%) | 0/0 / 0/0 |
| `qwen3-coder:30b` | 11/21 (52.4%) / 11/22 (50.0%) | 2/5 (40.0%) / 0/5 (0.0%) | 0/0 / 0/0 |
| `qwen3.8:27b` | 17/23 (73.9%) / 17/23 (73.9%) | 3/4 (75.0%) / 1/4 (25.0%) | 0/0 / 0/0 |
| **all 11** | **159/247 (64.4%) / 158/272 (58.1%)** | **44/79 (55.7%) / 9/79 (11.4%)** | **15/17 (88.2%) / 7/17 (41.2%)** |

Sparse cells are counts, not percentages in any prose claim: syntax failures
exist for only 3 of 11 generators (13, 3, 1 candidates). Runtime is the class
where models flag something but almost never name it: 44/79 (55.7%) flag *an*
error on their own runtime failures, 9/79 (11.4%) say `runtime`. Of the 79
runtime-primary candidates, **17 are execution timeouts**
(`exception_type = Timeout`, 8 on `HumanEval/163`, 8 on `Mbpp/260`, 1 on
`Mbpp/620`) — a mechanism that leaves no trace in the source text, so no
static judgment can recover it except by guessing "risk".

### 4.3 False alarms on the generator's own reference-correct code

Sensitivity without specificity would reward trigger-happy detectors.

| Generator | own correct | flags an error | own-correct false-alarm rate |
|---|---|---|---|
| `glm-4.7-flash:latest` | 76 | 50 | 65.8% |
| `gemma3:4b` | 65 | 34 | 52.3% |
| `ornith-1.5:35b` | 74 | 31 | 41.9% |
| `devstral-small-2:24b` | 76 | 30 | 39.5% |
| `qwen3.8:27b` | 86 | 28 | 32.6% |
| `qwen2.5-coder:7b` | 83 | 23 | 27.7% |
| `qwen3-coder:30b` | 87 | 24 | 27.6% |
| `qwen2.5-coder:32b` | 76 | 17 | 22.4% |
| `gemma4:31b` | 91 | 17 | 18.7% |
| `muse-glimmer:30b` | 92 | 12 | 13.0% |
| `gpt-oss:20b` | 94 | 8 | 8.5% |
| **total** | **900** | **274** | **30.4%** |

### 4.4 Replica behaviour

Across 24,860 (detector, candidate) groups, the 3 replicas disagree on the
predicted label set in 765 groups (3.1%); 19 groups show three different sets
and 9 have no label set reaching 2/3 votes (0 of them inside the 11 self pairs,
so every self-detection candidate-level rate is well defined). Because the
prompt is identical across replicas (§1), this 3.1% is run-to-run
nondeterminism of the backends, not sensitivity to different evidence. It also
means row-level denominators (3×) inflate precision without adding independent
information.

---

## 5. Matched self-versus-other contrast (same candidate)

For each own-failure candidate the generator's own judgment is compared with the
judgment of the *other* detectors of the same candidate: 10 other local
detectors (primary block, same backend and corpus), 15 other general-purpose
detectors (adds the 3 HF Gemma and 2 hosted models), 19 others (adds the 4
fine-tuned conditions). "Other mean rate" is the unweighted mean over those
judges of their candidate-level majority any-failure indicator. Intervals are
task-clustered percentile bootstraps (2,000 resamples of the 113 tasks), which
is descriptive, not a hypothesis test.

### 5.1 Pooled over the 343 own failures

| Contrast | self | others (mean) | paired difference | 95% CI | both | self only | others only | neither |
|---|---|---|---|---|---|---|---|---|
| any error vs 10 local | 218/343 = 63.6% | 68.8% | −5.3 pp | −9.5 to −1.1 | 194 | 24 | 73 | 52 |
| exact set vs 10 local | 161/343 = 46.9% | 50.1% | −3.2 pp | −6.9 to 0.4 | 136 | 25 | 67 | 115 |
| exact set vs 15 general | 161/343 = 46.9% | 51.6% | −4.7 pp | −8.3 to −1.2 | 132 | 29 | 59 | 123 |
| any error vs 15 general | 218/343 = 63.6% | 71.2% | −7.6 pp | −11.4 to −3.8 | 192 | 26 | 71 | 54 |
| any error vs 19 total | 218/343 = 63.6% | 71.6% | −8.0 pp | −12.1 to −3.9 | 195 | 23 | 71 | 54 |
| exact set vs 19 total | 161/343 = 46.9% | 52.8% | −5.9 pp | −9.9 to −2.2 | 133 | 28 | 61 | 121 |

By reference class (vs 10 local detectors): functional any 159/247 (64.4%) vs
67.9% (−3.5 pp, CI −8.3 to 1.5); runtime any 44/79 (55.7%) vs 67.8% (−12.2 pp,
CI −20.9 to −3.9); syntax any 15/17 (88.2%) vs 87.1% (+1.2 pp, CI −13.5 to
12.9). Exact set: functional 147/247 (59.5%) vs 62.7%; runtime 7/79 (8.9%) vs
10.3%; syntax 7/17 (41.2%) vs 52.9%.

### 5.2 Per generator (own failures, any error, vs 10 local detectors)

| Generator | n | self | others | difference | 95% CI | self only | others only |
|---|---|---|---|---|---|---|---|
| `qwen3.8:27b` | 27 | 74.1% | 59.6% | **+14.4** | +2.2 to +26.3 | 3 | 2 |
| `glm-4.7-flash:latest` | 37 | 89.2% | 77.0% | **+12.2** | +1.6 to +21.9 | 3 | 2 |
| `ornith-1.5:35b` | 39 | 84.6% | 73.8% | **+10.8** | +1.8 to +19.0 | 2 | 2 |
| `gemma3:4b` | 48 | 79.2% | 70.2% | +9.0 | −3.8 to +21.7 | 8 | 6 |
| `devstral-small-2:24b` | 37 | 70.3% | 70.5% | −0.3 | −11.9 to +10.5 | 2 | 4 |
| `qwen3-coder:30b` | 26 | 50.0% | 50.8% | −0.8 | −16.9 to +15.8 | 4 | 5 |
| `qwen2.5-coder:7b` | 30 | 63.3% | 78.3% | −15.0 | −31.7 to +0.3 | 1 | 9 |
| `gpt-oss:20b` | 19 | 26.3% | 53.7% | **−27.4** | −45.8 to −7.9 | 1 | 9 |
| `qwen2.5-coder:32b` | 37 | 48.6% | 78.4% | **−29.7** | −42.7 to −17.6 | 0 | 15 |
| `muse-glimmer:30b` | 21 | 33.3% | 63.8% | **−30.5** | −47.6 to −13.3 | 0 | 8 |
| `gemma4:31b` | 22 | 27.3% | 61.8% | **−34.5** | −49.1 to −20.0 | 0 | 11 |

Read descriptively: the candidate is held fixed, so this is not a
sample-composition artefact, but the judges are still different models — the
contrast measures *how the generator's judgment deviates from other detectors'
judgments of the same code*, not a causal effect of authorship.

The most consequential cell is `qwen2.5-coder:32b`: other detectors flag 15 of
the failures this model produced and it flags none of those 15. The opposite
cell is `qwen3.8:27b`, which flags 3 of its own failures that no majority of the
other local detectors flags.

---

## 6. Prevalence, difficulty and detector bias: what the ranking actually measures

### 6.1 Failure-class mix

The raw rates in §4.1 are computed on different mixtures: a generator whose own
failures are mostly functional (where self-detection is easiest in aggregate,
64.4%) looks better than one with a runtime-heavy tail (55.7%). Direct
standardisation to the pooled primary mix — functional 75.8%, runtime 24.2%,
syntax excluded because 8 of 11 generators have **zero** own syntax failures —
changes little: the standardised order differs from the raw order by exactly two
adjacent transpositions, ranks 7–8 and 10–11 (ρ = 0.982). Concretely `gemma4:31b` moves 10→11, `gpt-oss:20b`
11→10, `qwen2.5-coder:32b` 8→7, `qwen3-coder:30b` 7→8. Class mix alone does not
explain the ranking.

| Generator | own failures | functional / runtime / syntax share | self any-failure | others on same candidates |
|---|---|---|---|---|
| `glm-4.7-flash:latest` | 37 | 83.8% / 13.5% / 2.7% | 89.2% | 77.0% |
| `ornith-1.5:35b` | 39 | 46.2% / 20.5% / 33.3% | 84.6% | 73.8% |
| `gemma3:4b` | 48 | 79.2% / 20.8% / 0.0% | 79.2% | 70.2% |
| `qwen3.8:27b` | 27 | 85.2% / 14.8% / 0.0% | 74.1% | 59.6% |
| `devstral-small-2:24b` | 37 | 70.3% / 29.7% / 0.0% | 70.3% | 70.5% |
| `qwen2.5-coder:7b` | 30 | 76.7% / 23.3% / 0.0% | 63.3% | 78.3% |
| `qwen3-coder:30b` | 26 | 80.8% / 19.2% / 0.0% | 50.0% | 50.8% |
| `qwen2.5-coder:32b` | 37 | 67.6% / 32.4% / 0.0% | 48.6% | 78.4% |
| `muse-glimmer:30b` | 21 | 81.0% / 19.0% / 0.0% | 33.3% | 63.8% |
| `gemma4:31b` | 22 | 59.1% / 27.3% / 13.6% | 27.3% | 61.8% |
| `gpt-oss:20b` | 19 | 63.2% / 36.8% / 0.0% | 26.3% | 53.7% |

Read side by side, mix and rate do not order the models: `gemma3:4b` and
`muse-glimmer:30b` have nearly the same functional share (79.2% vs 81.0%) and
self-detection rates 45.9 pp apart (79.2% vs 33.3%), while `qwen3.8:27b` and
`gpt-oss:20b` differ by 22.0 pp in functional share (85.2% vs 63.2%) and invert
the rate (74.1% vs 26.3%). What tracks the rate is the alert propensity in
§6.3, not the failure mix.

Class-conditional rankings are less stable: ρ(overall, functional-class) = 0.973
but ρ(overall, runtime-class) = 0.752 and ρ(functional, runtime) = 0.693. Models
that look alike in aggregate can invert when the failure class is held fixed
(`muse-glimmer:30b` is last on runtime 1/4 but 9th on functional 6/17).

### 6.2 Difficulty of the residual failures

How detectable a generator's own failures are to *other* detectors varies from
50.8% (`qwen3-coder:30b`) to 78.4% (`qwen2.5-coder:32b`) — a 27.6 pp spread in
the matched control. That control rate correlates negatively with pass@1
(ρ = −0.618, n = 11): the failures a strong generator still makes are the hard
ones for everyone. `gpt-oss:20b`'s 19 residual failures are flagged by only
53.7% of other local detectors, while `qwen2.5-coder:32b`'s 37 failures are
flagged by 78.4%. A raw self-detection comparison across generators therefore
mixes ability with the difficulty of what is left to detect. The matched
contrast in §5 removes this term by construction.

### 6.3 The dominant confound: general alert propensity

A model's self-detection rate is almost a monotone function of how often that
same model emits any error label on the whole corpus:

| Model as detector | alert rate on all 1,243 candidates | self any-failure on own failures |
|---|---|---|
| `gemma3:4b` | 996/1,243 = 80.1% | 79.2% |
| `glm-4.7-flash:latest` | 736 = 59.2% | 89.2% |
| `ornith-1.5:35b` | 680 = 54.7% | 84.6% |
| `devstral-small-2:24b` | 645 = 51.9% | 70.3% |
| `qwen3.8:27b` | 603 = 48.5% | 74.1% |
| `qwen3-coder:30b` | 573 = 46.1% | 50.0% |
| `qwen2.5-coder:7b` | 431 = 34.7% | 63.3% |
| `qwen2.5-coder:32b` | 379 = 30.5% | 48.6% |
| `gemma4:31b` | 347 = 27.9% | 27.3% |
| `gpt-oss:20b` | 330 = 26.5% | 26.3% |
| `muse-glimmer:30b` | 270 = 21.7% | 33.3% |

ρ(self rate, alert rate) = **0.927** (n = 11); ρ(self rate, alert rate on foreign
failures) = 0.745; ρ(self rate, how often others flag the same own failures) =
0.400. In other words the "best self-detectors" are the models that call
everything erroneous: `glm-4.7-flash` flags 65.8% of its own *correct* code and
89.2% of its own failures, and `gemma3:4b` flags 52.3% of its own correct code.
The "worst self-detectors" are the models that almost never flag anything:
`gpt-oss:20b` flags 8.5% of its own correct code and 26.3% of its own failures.

Own-versus-foreign 2 × 2 (descriptive, **not** a clean control because the
candidate populations differ in class mix and difficulty): `gpt-oss:20b` flags
26.3% of its own failures but 65.1% of the other 343−19 foreign failures;
`gemma4:31b` 27.3% vs 60.7%; `muse-glimmer:30b` 33.3% vs 60.6%. On the
false-alarm side `gpt-oss:20b` flags 8.5% of its own correct code and 13.2% of
foreign correct code. These gaps are consistent with a lower alert threshold on
own code, but they cannot be separated here from a lower threshold overall plus
harder own failures, because no design fixes both candidate and judge at once
for the foreign cells.

### 6.4 What survives conditioning

Three statements survive; three do not.

Survive: (a) the per-generator matched contrast — on the identical candidates,
self-judgment differs from other-judge consensus by −34.5 to +14.4 pp, with 4 of
11 intervals excluding zero on the negative side and 3 on the positive side;
(b) the class pattern — self-detection is worst, relative to other detectors,
for runtime failures (−12.2 pp, CI −20.9 to −3.9) and indistinguishable for
syntax; (c) the specificity trade-off — the aggregate any-failure rate ranks
models by how often they shout, not by how well they discriminate
(`glm` 89.2% self-detection with 65.8% false alarms vs `gpt-oss` 26.3% with
8.5%).

Do not survive: (d) a claim that models "detect their own errors worse" as a
general law — the pooled −5.3 pp is an average over opposite-signed effects;
(e) a claim that a high self-detection rate indicates self-knowledge — it is
ρ = 0.927 with generic alert propensity; (f) a claim that models recognise code
as their own — the prompt never says who wrote it, and the evidence is a
statistical difference in emitted labels, nothing about recognition.

---

## 7. Case nominations for A07 (in `A08-case-nominations.csv`)

Selection is stratified on fixed criteria; the eligible counts are the
population of candidates that meet each criterion, and the selected cases were
capped at 2 per generator (misses) / 1 per generator (successes) / 3 total
(false alarms) with task diversity preferred.

| Stratum | Criterion | Eligible | Selected |
|---|---|---|---|
| `self_miss_others_flag` | own failure; own majority says no error; strict majority of the other 10 local detectors flags an error | 55 | 14 |
| `self_success_others_miss` | own failure; own majority flags an error; fewer than half of the other 10 local detectors do | 24 | 8 |
| `self_false_alarm_on_own_correct` | own reference-correct candidate; own majority flags an error; fewer than half of others do | 121 | 3 |

Each row carries `candidate_id`, `candidate_key`, reference labels, all three
own replica predictions, the own majority set, the count and *label
distribution* of the other 10 local detectors' majorities, and the exact-match
count among them. Example: `CASE-A08-005` (`gemma4:31b`, `HumanEval/99`,
reference `functional|runtime`) — all three own replicas answer `correct`, while
10/10 other local detectors flag an error (9 `functional`, 1 `runtime`).
`CASE-A08-013` (`ornith-1.5:35b`, `HumanEval/159`, reference `syntax`) — own
replicas `correct`, others 6 `syntax`, 2 `correct`, 2 `functional`. The
false-alarm stratum supplies the contrasting direction: `CASE-A08-025`
(`gemma4:31b`, `Mbpp/740`, reference `correct`) — own 3/3 replicas answer
`runtime`, 3/10 others flag a runtime risk.

These are nominations, not adjudications: A07 must inspect the code and the
reference evidence before a case card is written.

---

## 8. Interpretation limits and non-observables

1. **No awareness, no intention, no recognition.** The detectors never receive
   author identity; the only difference between a self and a non-self judgment
   is which weights produced the code. All statements above are about emitted
   labels on fixed candidates.
2. **Matched-temperature self-detection is NOT OBSERVABLE FROM AVAILABLE
   RECORDS.** The judged corpus is temperature 1.0; the temperature-0.0
   re-execution of the same 11 models was never scored by any detector, so a
   same-sampling self-detection rate cannot be computed.
3. **The "others" side is a fixed purposive roster**, not a random sample of
   detectors. The 10-local block is the most comparable; the 15- and 19-detector
   blocks change the estimand by adding HF Gemma, hosted and fine-tuned judges.
   Pooled differences are −5.3 / −7.6 / −8.0 pp respectively — the direction is
   stable, the magnitude is roster-dependent.
4. **Replicas are not independent samples.** 765/24,860 groups disagree (3.1%)
   under an identical prompt; 9 candidate-detector groups have no majority
   label set (none in the self pairs). Row-level denominators are 3 × candidate
   denominators and are reported only for comparability with the persisted
   Phase-4 file.
5. **Parser and format artefacts inside the 3,729 self-pair rows**: 10 rows
   where the current parser disagrees with the stored prediction (0.27%), 2 rows
   predicting `correct` plus an error label (both from `gemma4:31b` on the same
   reference-correct candidate, `HumanEval/148`), 0 stale-error rows. Under the
   rule "any error label counts as a flag", those 2 rows make `HumanEval/148`
   one of `gemma4:31b`'s 17 own-correct false alarms; requiring unanimity of the
   3 replicas instead would move its own-correct false-alarm rate from 17/91 to
   16/91. Corpus-wide, 3 rows predict an off-vocabulary `range`
   (all from one fine-tuned detector, outside the 11 pairs) and 18 rows carry a
   stale error field (none in self pairs).
6. **Candidate identity is `task_id:sha:generator`.** 74 code strings are shared
   by 2–6 generators (201 candidates), so those 201 are textually identical
   across models; they remain distinct observations under the pre-registered key
   but are not independent artifacts. Statistics that assume independent
   candidates should cluster by task at minimum.
7. **Runtime labels include 17 execution timeouts** (79 runtime-primary
   candidates total), a mechanism that source inspection cannot observe. Any
   claim about "runtime self-detection" inherits that ceiling; per-class counts
   should carry the timeout share.
8. **The 4 fine-tuned detectors and the 2 hosted detectors cannot be
   self-detectors**, and their judgments appear here only inside the
   15-/19-detector blocks. `mimo-v2.5` is out of scope and absent from the join.
9. **Unknown unknowns.** The Phase-4 prompt is a fixed instrument; a different
   prompt could change both alert propensity and self-consistency. Nothing here
   estimates that sensitivity.

---

## 9. Claimability summary

| Candidate statement | Status | Evidence |
|---|---|---|
| Only 11 generator/detector identity pairs exist, all local Ollama | supported | `A08-generation-detection-pairs.csv`, 11 eligible of 220 grid cells |
| Models flag some error in a majority of their own failures | supported | 218/343 = 63.6% (candidate level; 650/1,029 = 63.2% row level) |
| Models reproduce the exact oracle label set on their own failures | not supported | 161/343 = 46.9% |
| Self-judgment is, on average, less likely to flag the same candidate than other local detectors | supported (descriptive) | −5.3 pp, CI −9.5 to −1.1, 343 candidates |
| Some generators are stricter on their own failures than other detectors are | supported | +12.2/+10.8/+14.4 pp, 3 intervals excluding zero |
| Self-detection measures self-knowledge / recognition | not supported | ρ = 0.927 with general alert propensity; authorship never shown to the detector |
| Self-detection is uniformly worse for runtime failures | supported with counts | 44/79 = 55.7% self vs 67.8% others; 17/79 are timeouts |
| Ranking of generators by self-detection is stable to failure-class mix | supported, but barely informative | ρ = 0.982 after standardisation; class-conditional ρ drops to 0.752 for runtime |
