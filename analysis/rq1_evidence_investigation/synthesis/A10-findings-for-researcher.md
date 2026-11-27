# A10 — Findings for the researcher: what to approve, what needs a decision

**Purpose.** This is the handoff document. It lists (1) what is ready to
approve, (2) the decisions only the researcher can take before prose is
written, (3) two corrections found during synthesis, (4) what is blocked, and
(5) what must be carried forward to other RQs. Nothing here is prose for the
manuscript.

Companion files: [A10-finding-ledger.csv](A10-finding-ledger.csv) (16 findings,
mandated schema), [A10-argument-map.md](A10-argument-map.md),
[A10-visual-plan.md](A10-visual-plan.md),
[A10-section-outline.md](A10-section-outline.md),
[A10-verification.txt](A10-verification.txt) (recomputed headline numbers, from
[A10_verify_headline_numbers.py](A10_verify_headline_numbers.py)).

---

## 1. Ready to approve (no decision needed, only sign-off)

| # | Statement | Status | Anchor |
|---|---|---|---|
| 1 | On 1,243 held-out candidates (113 tasks), 900 are `{correct}`; the always-`{correct}` rule scores 0.7241 exact-set accuracy and **12 of 16** general-purpose detectors fall below it | `supported` | F1 |
| 2 | Runtime is missed roster-wide: recall 0.0253–0.3291 (median 0.1456, 11/16 below 0.20); **32/79** runtime positives are labelled runtime by none of the 16, **0/79** by all | `supported` | F2 |
| 3 | Misses are substitutions, not silence: 16 of the 32 go to `{functional}`, 16 to `{correct}` | `supported` | F2 |
| 4 | **1,977/6,860** failing groups are cleared with an explicit `{correct}`; **6,176/18,000** correct groups receive an unsupported alarm, 84.31% of them claiming `functional` | `supported` | F3 |
| 5 | The dominant substitution is runtime→functional: **1,768/3,240** runtime rows (54.57%) | `supported` | F3 |
| 6 | Self-detection: **218/343** (63.6%) own failures flagged, **161/343** (46.9%) exact; pooled **−5.19 pp** (CI −9.34 to −1.07) over 11 exact pairs, an average of 4 positive, 5 negative, 2 null generator effects | `supported` (descriptive) | F5 |
| 7 | The three replicas per candidate are repeated measurements: 0.00% disagreement on all 7 HF-backed conditions vs 14.88% for `glm-4.7-flash:latest`; candidate unit is primary | `supported` | S3 |
| 8 | The cohort is row-complete (74,580 judgments, 0 missing, 0 invalid JSON); the small defects are enumerated (60-row parser drift, 18 stale `error` strings, 13 contradictions, 3 `range`, 6 duplicated-label lists) | `supported` | S4 |
| 9 | Misses are task-clustered (all 32 runtime blind spots in 12 of 31 tasks; 42/563 corpus tasks fail for all 11 generators) — task-clustered resampling is required | `supported` | S7 |
| 10 | No general-purpose detector is separately best: +3.46 pp, CI **0.00 to +6.92**, post hoc, 34/25/54 task outcomes | `qualified` | F4 |
| 11 | Syntax is rare and imprecise: 17 candidates, recall 0.0588–0.9412; only two conditions exceed 0.25 precision, on 10 and 2 predictions (6/10 = 0.60; 1/2 = 0.50), and 13 of 16 sit below 0.25 | `qualified` | S1 |

**Recommended wording for the two `qualified` items** (the researcher decides
the final phrasing):

- F4: *"the leader ranks first by 3.5 pp on 991/1,243 candidates, but a
  task-clustered interval for the paired difference reaches zero, so the
  ranking is not statistically separated; the pair was selected after
  examining the ranking."*
- S1: *"syntax recall ranges from 0.06 to 0.94 across 17 candidates (14 after
  excluding parser-contract cases, a changed estimand); only two conditions
  exceed 0.25 precision, and those rest on 10 and 2 predictions."*

---

## 2. Decisions needed before drafting

### D-A. Primary unit: candidate (recommended) or row?

- Evidence: three replicas are the same input re-run (S3); the row unit is not
  independent; row-vs-candidate differences are ≤0.0054 (A09 C4, S4.6).
- Recommendation: **candidate-majority primary, row unit reported once as a
  bound** ("row-level exact-set accuracy differs by at most 0.0054"). A09 §8
  reaches the same conclusion independently.
- Consequence if the row unit is chosen: every interval in RQ1 is too narrow
  by roughly √3, and the reviewer can reject the paper on pseudo-replication.
- **Decision: ______**

### D-B. How to phrase the baseline

- Facts: the trivial rule is 0.7241 exact-set accuracy (900/1,243) and 0.2100
  macro-F1. It is an analytical reference, not a model: it was not trained or
  tuned and must not be called a "baseline model".
- Recommendation: one sentence — *"a rule that answers `{correct}` for every
  program attains 900/1,243 = 0.7241 label-set agreement"* — plus the count
  `12 of 16` below it. Do not show its macro-F1 (see correction C-1).
- **Decision: ______** (wording; whether to keep macro-F1 at all)

### D-C. The four fine-tuned conditions: context, footnote, or nothing?

- Facts: the strongest fine-tune is 971/1,243 = 0.7812, i.e. it would be
  second if merged; two of the four never emit `syntax` (recall 0.000, a
  training-set artefact); the block raises the 20-condition cohort mean from
  0.5982 to 0.6205.
- Recommendation: **exclude from every RQ1 number and ranking**; at most one
  pointer sentence in RQ1.7 ("the fine-tuned conditions are analysed in the
  RQ2 section and are not ranked here") and, if the researcher wants
  transparency, a footnoted row block in V2 labelled "RQ2 context".
- Consequence if merged: the manuscript claims a fine-tuning benefit inside
  RQ1 and loses Gate 7 (RQ isolation).
- **Decision: ______**

### D-D. The obsolete prior-art numbers

- Facts: `gpt-oss:20b` was 0.2513 and is now 0.7565 (+1,884 matched rows on
  the same 3,729); `google/gemma-4-E2B-it` 1,794→1,944; `muse-glimmer:30b`
  2,727→2,975; `qwen2.5-coder:32b` 2,269→2,431; the prior-art MiMo row names a
  retired model absent from the current roster; six historical rows use
  n=3,726.
- Cause is established, not suspected: commit `3f24828` rewrote 7,065 rows
  including 3,774 retired-MiMo rows.
- Recommendation: (a) **recompute every RQ1 number from the canonical tables**;
  (b) add one sentence in the data-availability statement that the detector
  file was repaired in place after the corpus was frozen and that the
  historical statistics CSV describes a previous snapshot; (c) **never** quote
  the historical CSV as current, and do not show the old/new pair in RQ1 (it
  invites a reviewer to ask which other numbers moved — the answer is that all
  of them were re-derived).
- **Decision: ______** (whether to disclose the repair in RQ1 or only in the
  data-availability statement)

### D-E. Case C05 and the reference label

- Facts: C05 (HumanEval/163, `devstral-small-2:24b`) is labelled `runtime`
  because the process timed out; all 20 detectors say `{functional}`, and the
  code is genuinely specification-wrong. 17 of 79 runtime positives are
  timeouts with no stored failing input; the timeout is one budget for the
  whole subprocess.
- This is the one case where including it *strengthens* the paper (it shows the
  construct limits of an execution oracle) and also *costs* something (a
  reviewer may ask why the oracle is trusted for the rest).
- Recommendation: keep C05, and pair it with the explicit statement that
  runtime recall is also reported on the 62 exception-only candidates
  (changed estimand). Do not silently drop the case.
- **Decision: ______**

### D-F. Are `v1`-style subtype splits reported at all?

- Available: syntax → grammar 14 / contract-recoverable 3 (test candidates);
  runtime → exception 62 / timeout 17 (A02). These are descriptive subtypes,
  not new ground truth.
- Recommendation: report them only as the two changed-estimand denominator
  pairs (`9/17` vs `8/14`; `22/79` vs `21/62`), inside RQ1.3/RQ1.4, not as new
  tables.
- **Decision: ______**

### D-G. Consensus (k/N) inside RQ1 or in Limitations?

- Facts: 32/79 runtime positives at k=0 (N=16), 27/79 at N=20, 0/79 at k=16;
  exact-set consensus is much weaker (46/1,243 at k=0).
- Recommendation: keep V4 in RQ1.3 as the evidence that the miss is shared;
  state in the caption that consensus is not independent evidence (overlapping
  model families).
- **Decision: ______**

### D-H. Self-detection framing

- Recommendation: adopt A08/A09's wording — a **matched description**, not a
  law and not self-knowledge (ρ=0.927 with general alert propensity; authorship
  is never shown to the detector). No causal verb.
- **Decision: ______**

### D-I. Do the fine-tuned and hosted conditions share the RQ1 table at all?

This is the same decision as D-C but at visual level: V2 with or without the
grey "RQ2 context" block; V5 with 20 or 16 columns.
- **Decision: ______**

---

## 3. Two corrections produced during synthesis

### C-1. A04's trivial-macro-F1 sentence is wrong (S10) — do not draft from it

A04's Summary says the always-`{correct}` policy scores macro-F1 **0.2500** and
that **1 of 16** detectors falls below it. Recomputed from
`canonical_rq1_candidates.csv`: F1(`correct`) for that policy is
**0.8399**, the four-class macro is **0.2100**, and **0 of 16** detectors fall
below 0.2100 (the minimum is `gemma3:4b` at 0.2347). A03 §4 already states
0.2100 correctly; 0.2500 is what one gets by assuming F1(`correct`)=1.0, i.e.
by not counting the policy's 343 false `correct` predictions.

Consequence: the accuracy floor (0.7241, 12/16) is unaffected and remains the
usable statement; the macro-F1 comparison must be dropped.

A09 did not catch this because it audited A04's *tables* (5,500/5,500 match)
and not this summary sentence.

### C-2. A07 postdates the A09 audit; A10 cross-checked it

A09 §9 records that A07 had produced no files and that no case could be
verified. A07's files now exist. A10 re-checked all seven cases against the
canonical table:

| Case | Present in canonical | Reference labels match | `k16` recomputed | A07 stated |
|---|---|---|---|---|
| C01 | yes | yes | 8/16 | 8/16 |
| C02 | yes | yes | 0/16 | 0/16 |
| C03 | yes | yes | 0/16 | 0/20 |
| C04 | yes | yes | 0/16 containing `correct` | 20/20 alarm |
| C05 | yes | yes | 0/16 | 0/20 |
| C06 | yes | yes | 4/16 | 4/16 (10 `functional` + 3 `functional+runtime` + 1 `runtime`) |
| C07 | yes | yes | 16/16 | 16/16 |

The detector-level label sets in A07 also reproduce exactly (C01: 7 `{syntax}`,
1 `{functional, syntax}`, 4 `{functional}`, 4 `{correct}`; C02: 11
`{functional}`, 4 `{correct}`, 1 replica-split; C04/C05: 16/16
`{functional}`; C07: 14 `{functional}` + 2 `{functional, runtime}`). What A10
did **not** verify is the mechanism text and the executed traces (A07's
`scripts/A07_verify_mechanisms.py` and `cases/evidence/`), which remain A07's
own evidence. This is a partial verification, not an A09 sign-off.

---

## 4. Blocked / not observable

| Item | Status | Why |
|---|---|---|
| Which input timed out for the 17 timeout candidates | `NOT OBSERVABLE` | the record stores only `"Timeout"`, `base_passed=None`, `tc_ok=0` |
| `HumanEval/112` contract-recoverability (3rd of the 3 recoverable cases) | `NOT OBSERVABLE` in this environment | recovery needs the benchmark loader (`datasets`), absent from `/tmp/rq1-venv`; A02's evidence string is consistent with recoverability |
| Per-run provenance (date, git commit, resolved-config hash, temperature per row) | `NOT OBSERVABLE` | not stored in `dataset_base.json` / `evaluation_results.jsonl` |
| The per-detector reason for a runtime→functional substitution | `NOT OBSERVABLE` | the canonical rows store labels and parse flags, not rationale text; A07 read rationales only for 7 cases |
| Whether "correct" programs are functionally correct beyond the EvalPlus tests | `NOT OBSERVABLE` | test-bounded oracle (S8) |
| Reconciliation of A09's per-generator syntax cell sizes (n=1, 4, 5) with A08 §4.2 (1, 3, 13) | `BLOCKED` | different cells are being counted; needs a read of A08's strata definitions before any per-generator syntax statement |
| Whether the 60 parser-drift rows would change any conclusion under the current parser | `BLOCKED` | D2 decided not to recompute; the audit-only estimate is 0.08% of rows |
| Any cost, review-effort, latency or deployment metric | `NOT OBSERVABLE` | no such fields exist |

---

## 5. Carry-forward to other RQs (do not lose)

- **RQ2:** the four fine-tuned conditions (0.6412, 0.6806, 0.7361, 0.7812
  exact-set) with the caveat that two never emit `syntax`; the base-vs-trained
  comparison uses the 3,726-row paired denominator documented in `AGENTS.md`,
  which is **not** the RQ1 denominator.
- **RQ3:** Phase-7 tool-assisted classification (22,374 local rows) — out of
  RQ1 entirely.
- **RQ5/RQ6:** nothing from this dossier transfers; the detector-support
  asymmetry (S2) is a *different* phenomenon from tool feedback benefit.
- **RQ7:** F4 is a post-hoc single-pair contrast with no multiplicity control;
  RQ7's pairwise model comparisons use an explicit Holm family. Do not let the
  RQ1 "no best detector" statement be read as contradicting RQ7's
  multiplicity-controlled pairwise results — they answer different questions on
  different outcomes (detection vs generation).
- **Reproducibility defect worth one sentence somewhere:** no current YAML
  enumerates the 20 Phase-4 detectors; `config.yaml` still lists a retired
  hosted identifier, and the frozen roster exists only in
  `evaluation_results.jsonl` (D1 in `LEAD-DECISIONS.md`).

---

## 6. Suggested next step

1. Approve or amend §1 and take decisions D-A to D-I (D-A, D-C and D-B in that
   order; the rest can follow during drafting).
2. Then request the RQ1 writing guide, using
   [A10-section-outline.md](A10-section-outline.md) as the paragraph contract
   and [A10-finding-ledger.csv](A10-finding-ledger.csv) as the only permitted
   source of numbers.
3. Send the corrected numbers (C-1) back to whoever owns `A04-findings.md` so
   the summary sentence stops propagating into prose.
