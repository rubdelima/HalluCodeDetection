# A10 — Section outline and length budget for RQ1

No prose is drafted here. Each block states **what the paragraph must
establish, which numbers must appear, which visual it points to, and which
ledger finding it is allowed to draw on**. Claim statuses are those in
[A10-finding-ledger.csv](A10-finding-ledger.csv); the chain is
[A10-argument-map.md](A10-argument-map.md).

---

## Recommended length

| Block | Words | Visual | Findings |
|---|---:|---|---|
| RQ1.1 Design and cohort (opening) | 180–220 | V1 or V2's first rows | F1, S3, S4 |
| RQ1.2 The accuracy floor | 300–360 | V2 (table) | F1 |
| RQ1.3 Failure-type profile: runtime | 380–450 | V3, V4 | F2 |
| RQ1.4 Failure-type profile: syntax and functional | 260–320 | V3 | S1, F3 |
| RQ1.5 Silent clearance and unsupported alarms | 300–360 | — (numbers in text) | F3 |
| RQ1.6 What the misses look like (cases) | 320–400 | V5 | F3, F2, F5, A07 cases |
| RQ1.7 Is there a best general-purpose detector? | 320–380 | V2 | F4 |
| RQ1.8 Self-detection | 300–360 | V6 (appendix) | F5 |
| **Total** | **2,360–2,850** | 2 tables + 3 figures (+1 appendix figure) | |

A 1,800-word fallback is given in §9. Do not exceed ~3,000 words: the
Limitations material (S2, S8, S6, S10) does not belong here and will inflate it.

---

## Rhetorical sequence

### RQ1.1 — Design and cohort (opening)

1. State the unit of analysis before any result: 1,243 held-out candidates
   (113 task-grouped tasks × 11 generators), 20 detector conditions, three
   replicas per candidate that are the **same** prompt re-run (S3).
2. State that the 3,729 rows are not independent observations and that all RQ1
   percentages use the candidate unit, with the row-unit bound (≤0.0054) named
   once (S3, S4).
3. State the reference mix: 900 `{correct}`, 247 `{functional}`, 54
   `{runtime}`, 25 `{functional, runtime}`, 17 `{syntax}`; 343/1,243 = 27.59%
   any failure (V1, F1).
4. **Do not** open with a ranking, a "state of the art" sentence, or a summary
   of the whole section.

### RQ1.2 — The accuracy floor

1. Present V2's first columns: exact-set accuracy from 0.3298 to 0.7973.
2. Immediately place the floor: 900/1,243 = 0.7241 for always-`{correct}`;
   12 of 16 conditions below it (F1).
3. Show the trade-off that makes the floor uninformative: the two highest alert
   recalls (93.00% and 87.76%) belong to conditions below the floor, and the
   most precise condition (74.81%) is the leader (F3, extremes table).
4. Close the paragraph on the metric decision: RQ1 therefore reports per-class
   recall and the binary alert view alongside label-set agreement.
5. **Must appear:** `900/1,243`, `0.7241`, `12 of 16`, one example pair of
   accuracy vs alert recall.

### RQ1.3 — Runtime is the roster-wide blind spot

1. Class-level statement with the denominator: runtime recall 0.0253–0.3291,
   median 0.1456, 11 of 16 below 0.20 (F2).
2. Consensus statement: 32/79 (40.5%) labelled runtime by none of the 16;
   0/79 by all; 27/79 (34.2%) with the 20-condition roster (F2, V4).
3. Mechanism: the misses are substitutions — 16 to `{functional}`, 16 to
   `{correct}` — not silence (F2, A06 §8).
4. Construct qualifier in the same paragraph: 17 of 79 are timeouts with no
   stored failing input; on the 62 exception-only candidates recall rises by
   1.2–6.0 pp (F2, changed estimand, A09 S4.5b).
5. Hand to C02 and C05.
6. **Must appear:** the recall range with median, `32/79`, `0/79`, the two
   substitution counts, `17/79` timeouts, the exception-only pair of
   denominators for at least one detector (e.g. `22/79` vs `21/62`).

### RQ1.4 — Syntax and functional

1. Syntax: `17` candidates, recall 0.0588–0.9412; only two conditions exceed
   0.25 precision (6/10 = 0.60 and 1/2 = 0.50), 13 of 16 below; most
   permissive 16 TP/141 FP (S1).
2. State in the same paragraph that the detector reads raw fenced text while
   the oracle compiles normalised code, so syntax precision is a lower bound
   (S1, S2 — description only, no causal claim).
3. Functional: not a blind spot — 2/272 all-miss and 42/272 detected by all 16
   (V4); the roster can name the dominant failure class.
4. **Must appear:** `17`, `6/10`, `16/141`, `2/272`, `42/272`, `13 of 16`, one
   grammar-only denominator pair (`9/17` vs `8/14`).

### RQ1.5 — Silent clearance and unsupported alarms

1. Two events, two numbers: 1,977/6,860 (28.82%) failing groups cleared with an
   explicit `{correct}`; 6,176/18,000 (34.31%) unsupported alarms on
   reference-correct groups (F3).
2. Typology: 12.92% wrong type vs 28.86% no alert among failing rows; the
   runtime→functional substitution is 1,768/3,240 (54.57%) (F3).
3. Alarm composition: 84.31% of unsupported alarms claim `functional` (F3).
4. Name the false-omission-rate range (6.52%–20.60%) as the quantity a user
   feels, and the no-combination result (highest precision 74.81% at 58.89%
   recall; highest recall 93.00% at 36.46% precision) (F3).
5. **Do not** describe these as costs, review hours or defect-removal savings:
   no such data exist.

### RQ1.6 — What the misses look like (case block)

1. Open with the stratification logic, one sentence: cases were drawn from
   fixed strata with stated eligible counts, not chosen for vividness
   (A07 selection audit; 208 nominated candidates).
2. C02 (runtime reference; 11/16 `functional`, 4/16 `correct`, 1 replica split)
   — type error vs wrong class.
3. C05 (timeout; 20/20 `functional`; the program is also specification-wrong) —
   the case where the reference is arguably the weaker statement.
4. C04 (correct reference; 20/20 alarm; the leader's rationale is demonstrably
   false) — alarms can be true while explanations are not.
5. C07 vs C03 (same roster, 16/16 vs 0/20) — the contrast pair.
6. C06 (self-clearance) — one sentence now, expand in RQ1.8.
7. **Do not** present a case as a cause. Mechanism strings are observations;
   intent is `hypothesis` and must be labelled as such if mentioned at all.

### RQ1.7 — Is there a best general-purpose detector?

1. Statement of the observed ordering with the two leading counts and the gap:
   991/1,243 vs 948/1,243, +3.46 pp (F4 `qualified`).
2. The interval in the same sentence: task-clustered 95% CI 0.00 to +6.92 pp;
   34/25/54 task-level outcomes; post hoc from 16 conditions; no multiplicity
   control (F4).
3. Second ordering check: macro-F1 keeps the same top three and reorders the
   middle, so the ordering claim is metric-robust while the *gap* claim is not
   (F4).
4. Explicit prohibition sentence (the researcher decides the wording): RQ1 does
   not identify a best detector; it characterises the cohort.
5. Mention once that the strongest fine-tuned condition (0.7812) is RQ2 and is
   not ranked here (S5) — see the decision list.

### RQ1.8 — Self-detection

1. Population first: 11 exact generator/detector pairs only; 343 own failures
   (F5).
2. 218/343 (63.6%) flag some error; 161/343 (46.9%) exact label set (F5).
3. Pooled matched contrast −5.19 pp (CI −9.34 to −1.07) with the
   opposite-signed structure in the same sentence (F5).
4. The confound: ρ=0.927 with general alert propensity vs 0.400 with
   detectability by others; 9/79 own runtime failures named runtime (F5, S9).
5. Framing sentence: this measures how a generator's judgment differs from its
   peers', not self-knowledge.

---

## 9. Fallback structure (≈1,800 words, 1 table + 3 figures)

Merge RQ1.1+RQ1.2 (300 words), RQ1.3 (400), RQ1.4+1.5 (400), RQ1.6 cut to four
cases C02/C05/C04/C07 (350), RQ1.7 (250), RQ1.8 (200). Drop V1 (fold its
numbers into V2's header) and move V6 to the appendix.

---

## 10. What must not enter this section

| Material | Where it belongs |
|---|---|
| Fence asymmetry (S2) | Limitations — one sentence, description only |
| EvalPlus test-boundedness, "real-world effectiveness" (S8) | Limitations, mandatory; never claim EvalPlus establishes real-world testing effectiveness |
| Superseded prior-art numbers, retired MiMo row (S6) | data-availability note or footnote; never as current |
| A04's retracted trivial-macro-F1 sentence (S10) | nothing — do not draft from it |
| Per-generator syntax self-detection (S11) | nothing — refuted as evidence |
| Fine-tuned block results (S5) | RQ2 section; at most one pointer sentence in RQ1 |
| Phase-7 tool-assisted detection (22,374 rows) | RQ3 |
| Iterative-generation / Phase-6 results | RQ6 |
| SLM-vs-hosted pairwise tests (RQ7 material) | RQ7; note that RQ7's Holm family is a different claim from F4's post-hoc contrast |

---

## 11. Paragraph checklist before drafting

1. Does every percentage have its numerator and denominator in the same
   sentence? (Gates 2 and 4.)
2. Is the unit (candidate vs row) stated wherever a number could be read as the
   other? (S3, S4.)
3. Is every `qualified` finding (F4, S1, S2) carrying its qualifier in the same
   sentence?
4. Is any claim made about "(S)LMs" in general, or about model families,
   rather than about these 16 conditions? (F1–F5 are cohort claims.)
5. Do the four RQ2 conditions appear anywhere in a ranking or in a headline?
   They must not.
6. Is any case presented as a prevalence or an effect size? It must not be
   (outcome-selected).
7. Is any number taken from `artifacts/statistics/` or from a previous
   manuscript table? It must come from the canonical tables instead (S6).
