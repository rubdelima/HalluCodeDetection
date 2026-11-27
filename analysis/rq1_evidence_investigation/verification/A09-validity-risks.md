# A09 — Validity risks for the RQ1 detection claims

Each risk states the evidence, the **direction in which it would move the
reported numbers**, a severity judgement, and the wording that keeps the claim
honest. Risks are ordered by how much they can change a result the manuscript
would actually state. "Direction" is about the sign of the bias on the reported
metric, not about which detector benefits.

---

## R1 — The detector saw raw text; the oracle scored normalised code
**Severity: high.**

*Evidence.* `src/models/base.py:310-324` sends the stored `code` verbatim;
`src/evaluations/classify.py:66-78` extracts a fenced block, strips prose and,
for the 107 cohort candidates with no `def` line (all HumanEval), prepends the
benchmark signature before compiling. 684/1,243 candidates (55.03%) are fenced.

*Direction.* Two-sided and asymmetric by class:
* Syntax **precision is biased downward**: a detector that reports `syntax`
  because the response is wrapped in a fence or preceded by prose is a false
  positive against a reference that stripped those characters. The measured
  Syntax precision is a lower bound on grammar judgement.
* Syntax **recall can be biased in either direction** for the 3
  CONTRACT_RECOVERABLE candidates: the label came from a parser version that no
  longer reproduces it, so a detector's disagreement cannot be scored as a
  detection failure.
* On the 107 body-only candidates the reference is `correct`/`runtime` only
  because the harness supplied the enclosing signature; the detector is asked
  to judge a fragment and cannot know what will be added.

*Wording.* Report Syntax precision as "agreement with a label produced on
normalised code" and never as "the model cannot recognise invalid Python".
Never use fenced candidates (or the 3 contract candidates) as examples of
grammar failure.

---

## R2 — The "best detector" ranking is a post-hoc maximum with an interval that reaches zero
**Severity: high (for any ranking claim).**

*Evidence.* `muse-glimmer:30b` 991/1,243 = 0.7973 vs `deepseek-v4.1-flash`
948/1,243 = 0.7627. Paired task-clustered bootstrap (10,000 draws, 113 task
clusters, seed 20261124): **+3.46 pp, 95% CI 0.00 to +6.92**, with 32/10,000
draws exactly zero and 97.48% positive. 34 tasks favour the leader, 25 favour
the runner-up, 54 are tied. The pair was chosen *after* ranking 16 candidates.

*Direction.* Upward: the reported gap and its interval are optimistically
biased by selection (winner's curse). The honest interval is wider than the one
computed.

*Wording.* "`muse-glimmer:30b` ranked first (79.7% vs 76.3%), but a
task-clustered interval for the difference reaches zero, so the cohort does not
establish a single best general-purpose detector." Do not write "significantly
better" and do not rank by a difference of one or two candidates.

---

## R3 — Pseudo-replication: three replicas of one identical input
**Severity: high (for any CI computed at row level).**

*Evidence.* 74,580 rows = 20 detectors × 1,243 candidates × 3 rationale
replicas. The prompt is a deterministic function of task description and code
(neither varies within a candidate) and inference temperature is 0.0, so the
three rows are repeated measurements of the same stimulus. Replica disagreement
reaches 14.88% (`glm-4.7-flash:latest`), 11.26% (`gpt-oss:20b`) and 7.24%
(`mimo-v2.6-flash`) despite identical input.

*Direction.* Row-unit intervals are too narrow and row-unit point estimates hide
label instability; the apparent sample size is inflated by up to 3×. The
`all3` aggregation moves `gpt-oss:20b` by −3.14 pp, so the direction of the
result depends on a choice that is invisible if the unit is not stated.

*Wording.* Candidate-majority (1,243) is primary; row (3,729) is reported only
for comparability with the original pipeline; any interval must be
task-clustered. Never present 3,729 as the sample size for inference.

---

## R4 — Rare classes carry a quarter of macro-F1 each
**Severity: high (for macro-F1 comparisons).**

*Evidence.* Reference support: Syntax 17 candidates (1.37%), Runtime 79 (6.4%),
Functional 272 (21.9%), Correct 900 (72.4%). Macro-F1 weights all four equally,
so Syntax contributes 25% of the score from 17 candidates. Excluding Syntax
raises every detector's macro-F1 (muse 0.548 → 0.629; E4B 0.379 → 0.421; the
best fine-tune 0.526 → 0.632). One Syntax candidate is worth 0.06–0.12 of
Syntax recall, i.e. up to 0.015–0.03 of macro-F1.

*Direction.* Comparisons of macro-F1 between detectors are partly comparisons
of two or three lucky Syntax calls. The uncertainty on macro-F1 is dominated by
the 17-cluster class, not by the 900-cluster class. Direction is not
systematic, but the noise is large relative to the gaps usually quoted.

*Wording.* Report macro-F1 with the per-class supports, report MF1(NS)
alongside, and avoid claims of the form "detector A is more reliable than B"
based on a macro-F1 gap below ~0.02 unless a clustered interval is supplied.

---

## R5 — Label construct: timeout folded into Runtime, contract mismatch into Syntax
**Severity: medium-high (changes the level of rare-class recall).**

*Evidence.* 17 of the 79 Runtime-positive candidates are timeouts with no stored
failing input and no `base_passed`/`plus_passed`; excluding them raises Runtime
recall by 1.2–6.0 pp (muse 22/79 → 21/62; gpt-oss 24/79 → 22/62; E4B 26/79 →
22/62). Three of the 17 Syntax candidates are contract/normalisation cases
(`Mbpp/638`, `Mbpp/249`, `HumanEval/112`); excluding them raises Syntax recall
by 3.8–11.3 pp (gpt-oss 13/17 → 12/14). With the current extractor the first
two recover to compilable code; the third does not (its recovery depends on the
completion-wrapping branch, **NOT OBSERVABLE** here because the benchmark
loader is unavailable).

*Direction.* Downward for both classes: the primary numbers understate grammar
detection and exception detection by mixing in cases that are not grammar or
not exceptions. The direction is the same for every detector, so rankings are
unchanged, but the stated levels are conservative.

*Wording.* Give both denominators ("Syntax recall 9/17 primary, 8/14 on
grammar-attributable candidates"; "Runtime recall 22/79 primary, 21/62
excluding timeouts") and label the second as a changed estimand.

---

## R6 — Fence contrast is confounded with generator identity
**Severity: medium (only if the fence contrast is interpreted).**

*Evidence.* Fences occur in 0% of `gpt-oss:20b` and 1.8% of `muse-glimmer:30b`
responses but 100% of `gemma3:4b`, 97% of `qwen3-coder:30b`, 88% of
`qwen2.5-coder:7b`, 86% of `devstral-small-2:24b`. The pooled fenced-vs-unfenced
false-alarm gap is −12.05 pp (16/16 detectors lower on fenced code), but within
generator (80 cells with ≥10 per side) the median is −7.12 pp with 54 negative
and 26 positive cells. On failing candidates the gap is −6.80 pp, and 15 of the
17 Syntax failures are unfenced, so class mix also differs.

*Direction.* The pooled contrast overstates any fence-specific effect, and the
failing-side contrast mixes class composition with formatting. A causal reading
in either direction is unsupported.

*Wording.* Keep it in limitations as "the detector's input contained response
artefacts that the oracle removed". Do not report "fenced candidates receive
fewer alarms" as a result, and do not use it to argue that detectors are more
careful on cleaned code.

---

## R7 — Prompt precedence contradicts the multilabel reference
**Severity: medium (systematic, affects functional/runtime recall and
exact-set accuracy).**

*Evidence.* `src/models/prompts.py:202` instructs that a lower-level error
"should only be classified as a syntax error", i.e. a hierarchical single-label
rule, while the reference keeps `runtime` and `functional` co-occurring (25
candidates with `{functional, runtime}`) and scores every label independently.

*Direction.* Downward for `functional` and `runtime` recall on the 25
co-occurring candidates and for exact-set accuracy on those rows: a detector
that follows the prompt returns only `syntax`, so it accumulates false negatives
on the error label it suppressed. The effect is the same across detectors and
cannot be removed without changing the prompt (out of scope for RQ1).

*Wording.* Note that the reference is multilabel while the prompt is
hierarchical, and do not interpret functional/runtime recall on co-occurring
candidates as a capability limit.

---

## R8 — Ground truth is test-bounded
**Severity: medium (affects the meaning of `correct`, not the arithmetic).**

*Evidence.* `correct` means base+plus EvalPlus tests pass. A program can pass
the tests and still be functionally wrong on untested inputs; conversely a
detector that flags a real but untested defect is scored as a false positive.

*Direction.* `correct` is over-assigned relative to true functional
correctness, so alert precision is biased **downward** (some "false alarms" may
be true defects) and `correct` recall is biased upward. Not quantifiable from
the available records.

*Wording.* Describe the labels as "execution-derived under HumanEval+/MBPP+",
not as "the code is correct".

---

## R9 — Two alert definitions coexist
**Severity: low-medium (only when A05 and A04 tables are combined).**

*Evidence.* A05 aggregates the binary any-failure indicator by replica majority;
A04/A09 aggregate per label and then derive any-failure. They differ for 3 of 20
detectors by 1–3 candidates (`glm-4.7-flash:latest` +2 TP/+3 FP, `gpt-oss:20b`
+3 FP, `qwen3-coder:30b` +1 TP/−1 FN), on candidates whose replicas each name a
different error class.

*Direction.* Not a bias but an inconsistency: mixing the two tables shifts
alert precision/recall by up to 0.6 pp for three detectors.

*Wording.* Use one definition throughout; the per-label rule is the one
consistent with the per-class metrics. If A05's table is reused, say so.

---

## R10 — The fine-tuned block is not a peer of the general detectors
**Severity: low (reporting discipline, not measurement error).**

*Evidence.* Under the full N=20 roster the second-best condition is
`trained/gemma-4-e4b-best` (0.7812), above the best hosted detector (0.7627).
The four fine-tunes were trained on the train split only; the split is
task-disjoint (0 shared task IDs across train/validation/test), so this is not
leakage. It is, however, a different experimental condition (supervised
fine-tuning, RQ2/RQ3 material).

*Direction.* If the blocks are ranked together, the RQ1 conclusion "general
models reach at most 79.7%" silently becomes "a fine-tuned model is the second
best", which is a different claim.

*Wording.* Keep the RQ1 roster at 16 general-purpose conditions and present the
fine-tuned block separately; state the task-disjointness check as the
no-leakage evidence.

---

## R11 — Selection of qualitative cases by outcome
**Severity: low (illustration only).**

*Evidence.* A07 produced no files. The existing nomination files
(A05 180 rows, A06 19, A08 25) are selected by outcome (`selection_reason` /
`stratum`: missed failures, shared blind spots, self-detection failures). All
223 candidate rows verified against the raw records: candidate key present,
reference labels identical.

*Direction.* None for counts; strong upward bias if any rate were estimated
from the nominated cases.

*Wording.* Use cases only as illustrations; the only total blind spot is the two
`Mbpp/427` candidates with `{functional, runtime}` that all 16 detectors call
`{correct}`.

---

## R12 — Shared upstream dependency of all Wave-1 numbers
**Severity: low (verified).**

*Evidence.* A01's join is the single source for every agent. This audit
re-read the raw `evaluation_results.jsonl` for all 74,580 rows: 0 expected-set,
predicted-set or exact-match mismatches against the canonical CSV. The only
data-integrity defect is 3 rows of `google/gemma-4-E2B-it` where the persisted
boolean differs from set-deduplicated equality.

*Direction.* None on metrics; the risk is that a future re-join could silently
change units. The hash manifest in `README.md`/`A01-join-quality.json` is the
control.

*Wording.* Cite the canonical file and its hash, not the raw pipeline, when
reporting numbers; note the 3-row defect in a data-availability statement.

---

## Claims that should move from `supported` to `qualified`

| claim (as it would appear) | verdict | reason |
|---|---|---|
| "`muse-glimmer:30b` is the most accurate general-purpose detector" | **qualified** | +3.46 pp, clustered CI 0.00–6.92, post-hoc maximum (R2) |
| "detectors are more cautious on fenced code" | **qualified** | pooled gap reproduces but is confounded with generator and class (R6) |
| "self-detection is worse than other detectors" | **supported, descriptive** | −5.19 pp, CI −9.34 to −1.07, but 4/11 generators positive and 2 indistinguishable (R3, C2) |
| "Syntax detection is weak" | **supported with denominators** | 17 candidates, 14 after contract exclusion; recall 0.18–0.86 across detectors (R4, R5) |
| "runtime failures are poorly detected" | **supported with denominators** | 22/79 primary, 21/62 exception-only; timeouts are a different phenomenon (R5) |
| "the strongest fine-tuned model beats most general detectors" | **out of RQ1 scope** | different condition; ranks 2nd only under N=20 (R10) |
| any claim built on a per-generator Syntax cell of A08 §5.2 | **refuted as stated** | cells rest on n = 1, 4, 5 candidates (R4) |
