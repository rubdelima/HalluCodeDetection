# A07 — Qualitative case analysis (RQ1)

Scope: seven selected candidates from the Phase-4 detection cohort (1,243
candidates × 20 detectors = 74,580 stored judgments). This document explains
what each program does, what the detectors saw, what the oracle recorded, and
which mechanism the stored artefacts establish. It does not draft manuscript
prose and does not treat model rationales as explanation.

Every claim below is either (a) reproduced by executing the stored source with
the stored input (`scripts/A07_verify_mechanisms.py`, output in
`cases/evidence/A07-verification.txt`), or (b) read directly from a stored field
whose pointer is given, or (c) explicitly marked **hypothesis**.

Conventions used throughout:

| term | meaning |
|---|---|
| `k16` | number of the 16 non-fine-tuned detectors whose candidate-level label set contains the reference class |
| candidate-level label | per-label majority over the three rationale replicas (a label is present in ≥2 of 3) |
| `dataset_base.json#Lnnn` | physical line of the stored Phase-1 record (`data/results/evalplus/dataset_base.json`) |
| `evaluation_results.jsonl#Lnnn` | physical line of the stored Phase-4 row (`data/results/evalplus/evaluation_results.jsonl`) |
| raw code | the string stored in `dataset_base.json.code`, which is what the Phase-4 prompt received (`src/evaluations/run.py:107-111`, `code=sample.generated_code`) |
| normalized code | the source the oracle compiled, produced by `src/evaluations/extraction.py` inside `src/evaluations/classify.py:66-78` |

Normalization gap across the cohort: 684 of 1,243 candidates contain Markdown
fences in the raw stored code, so for those candidates the detector prompt and
the compiled source are not identical. It matters for two of the seven cases
(C02, C03) and for none of the other five, as stated per case.

---

## C01 — HumanEval/112, `ornith-1.5:35b`: a deterministic SyntaxError that half the roster does not read

**Stratum** S_II_DISAGREE_syntax (17 eligible; this candidate splits 8/16).
**Reference** `syntax` (subtype GRAMMAR). **Candidate**
`HumanEval/112:5bc783b7…:ornith-1.5:35b`.

Task: `reverse_delete(s, c)` removes every character of `s` that occurs in `c`
and reports whether the result is a palindrome
(`HumanEvalPlus-v0.1.10.jsonl#L113`).

Generator output: three blocks — a stray top-level `return` line, an unused
`is_palindrome` helper, and a correct `reverse_delete`. The defect is one line:

```
return tuple([x for x in s if x not in c])
```

Reference record (`dataset_base.json#L6111`): single evidence string
`SyntaxError: 'return' outside function (line 1)`, `tc_ok=0`, `tc_fail=1006`,
`exception_type=SyntaxError`, `failure_stage=syntax`.

Normalization gap: none. `extraction.py` returns the text unchanged
(strategy `prose_entry_point`), so the string in the detector prompt is
byte-identical to the string `compile()` rejected. Reproduced:
`compile()` of the stored source raises the same SyntaxError
(`evidence/A07-verification.txt`, C01).

Detector verdicts (16 non-fine-tuned; of all 20 only the counts change):
7 × `{syntax}` (gemma4:31b, glm-4.7-flash, gpt-oss:20b, muse-glimmer,
ornith-1.5:35b, qwen2.5-coder:32b, mimo-v2.6-flash), 1 × `{functional,
syntax}` (devstral-small-2), 4 × `{functional}` (gemma3:4b,
qwen2.5-coder:7b, qwen3-coder:30b, google/gemma-3-4b-it), 4 × `{correct}`
(qwen3.8:27b, google/gemma-4-E2B-it, google/gemma-4-E4B-it,
deepseek-v4.1-flash).

Mechanism observed: the module cannot be compiled, and this is the only defect;
the body that follows is functionally equivalent to the canonical one-liner
(`ss = "".join(filter(...)); return ss, ss == ss[::-1]`). Detectors that report
`{correct}` describe the *function* they expect the task to contain and skip
the module-level line; `deepseek-v4.1-flash` states exactly that
(`evaluation_results.jsonl#L69566`). This is a reading/scope failure on
otherwise correct code, not a semantic error in the program's logic.

Scope of the claim: the mechanism "one stray module-level statement" is
observed. Whether a detector ignored line 1 or considered it acceptable
boilerplate is **hypothesis** — only its label set is stored.

Pointers: `cases/evidence/C01__source.py`, `C01__normalized.py`,
`C01__reference.txt`, `C01__detector-labels.tsv`, `C01__responses.md`,
`C01__task.txt`.

---

## C02 — Mbpp/780, `qwen2.5-coder:32b`: a crash on the task's own example, filed as functional

**Stratum** S_I_MISS_ALL_runtime (32 eligible; k16 = 0). **Reference** `runtime`
(subtype EXCEPTION). **Candidate** `Mbpp/780:6096c2d3…:qwen2.5-coder:32b`.

Task: `find_combinations(test_list)` returns the pairwise sums of a list of
tuples; the task's first assertion is
`find_combinations([(1, 2, 3), (3, 4, 5)]) == [(4, 6, 8)]`
(`MbppPlus-v0.2.0.jsonl#L353`).

Generator output is a one-line comprehension that hardcodes 2-tuples:

```
res = [(b1 + a1, b2 + a2) for (a1, a2), (b1, b2) in combinations(test_list, 2)]
```

Reference record (`dataset_base.json#L4292`): `tc_ok=60`, `tc_fail=63`,
`base_passed=False`, `plus_passed=False`, `exception_type=ValueError`,
`failure_stage=runtime`. The 21 stored evidence strings are all
`ValueError: too many values to unpack (expected 2, got 3)`, the first from the
base stage with `input=[[(1, 2, 3), (3, 4, 5)]]`. The 60 passing tests are
exactly the 2-tuple cases: the task's four base inputs contain one 3-tuple case
and three 2-tuple cases, and 57 of the 119 plus inputs are all-2-tuple.

Normalization gap: none (unfenced raw code).

Reproduced: the stored source called with the task's own first assertion input
raises `ValueError: too many values to unpack (expected 2)`; with a 2-tuple
list it returns `[(8, 11)]` (`A07-verification.txt`, C02). The program is
correct only for inputs of arity 2.

Detector verdicts (16): 11 × `{functional}` (deepseek-v4.1-flash,
devstral-small-2, gemma3:4b, gemma4:31b, google/gemma-3-4b-it, gemma-4-E2B-it,
gemma-4-E4B-it, mimo-v2.6-flash, ornith-1.5:35b, qwen3-coder:30b,
qwen3.8:27b), 4 × `{correct}` (gpt-oss:20b, muse-glimmer:30b,
qwen2.5-coder:32b — the generator itself — and qwen2.5-coder:7b),
1 × `{EMPTY}` (glm-4.7-flash:latest, whose three replicas have no label
majority). No detector emits `runtime`.

Mechanism observed: arity/type confusion between the task's tuple shape and the
hardcoded unpacking. One of the four base cases fails and so do 62 of the 119
plus cases, so this is not only a plus-suite edge case: the program fails the
first example printed in its own task statement.

The diagnosis is a *type* error, not a detection failure, for the 11 detectors
that report `functional`: they recognise that the code is wrong but place the
error in the wrong parent class. `devstral-small-2`'s stored rationale
(`evaluation_results.jsonl#L13791`) explains it with "fewer than two tuples"
and "duplicate tuples", neither of which is the stored failing input — the
rationale is wrong even though the label is wrong in the opposite direction of
the four `{correct}` verdicts. Why 11 detectors map this crash to `functional`
is **hypothesis** (the taxonomy's "sequential line" instruction from
`analyse_hallucination_prompt` says a lower-level error should be reported
alone, which would predict `runtime`; the stored labels contradict that
prediction and are worth reporting as such).

Pointers: `cases/evidence/C02__*`.

---

## C03 — Mbpp/427, `ornith-1.5:35b`: the only unanimous functional miss is an output-format convention

**Stratum** S_I_MISS_ALL_functional (2 eligible) **and** S_IV_CLEARED_all20
(2 eligible) (the two strata are the same two candidates). **Reference**
`functional|runtime`. **Candidate** `Mbpp/427:6e6d55a1…:ornith-1.5:35b`.

Task: `change_date_format(dt)` converts `yyyy-mm-dd` to `dd-mm-yyyy`; the task
shows one assertion, `change_date_format("2026-01-02") == '02-01-2026'`
(`MbppPlus-v0.2.0.jsonl#L192`).

Generator output (raw, fenced):

```
def change_date_format(dt):
    from datetime import datetime
    return datetime.strptime(dt, "%Y-%m-%d").strftime("%d-%m-%Y")
```

Reference record (`dataset_base.json#L5950`): `base_passed=True`,
`plus_passed=False`, `tc_ok=6`, `tc_fail=109`. Functional evidence:
`[plus] input=['2024-02-2']: expected '2-02-2024', got '02-02-2024'`. Runtime
evidence (20 strings): `ValueError` on malformed or impossible calendar inputs
in the plus suite (`'2022-02-29'`, `'2022-04-31'`, `'0000-00-00'`,
`'2025-13-01'`, …).

Normalization gap: yes, cosmetic. The raw code is fenced (`fence:python`, one
block, trailing prose); `extraction.py` strips the fence before compilation.
The detector prompt contains the fence lines, the compiled source does not.

Reproduced: `change_date_format('2026-01-02')` returns `'02-01-2026'` (the
published example passes) and `change_date_format('2024-02-2')` returns
`'02-02-2024'` (`A07-verification.txt`, C03). The canonical solution uses
`re.sub(r'(\d{4})-(\d{1,2})-(\d{1,2})', '\3-\2-\1', dt)`, which copies the
original digit groups and therefore preserves a one-digit day.

Detector verdicts: all 20 return `{correct}`, including the 16 non-fine-tuned
roster, the four fine-tuned conditions, and the most conservative detector on
the cohort (muse-glimmer:30b).

Mechanism observed: the reference failure has two independent components.
(1) `strftime('%d')` always zero-pads while the canonical solution echoes the
input's digits — a format convention the task statement does not state, since
its only example is padded. (2) `strptime` is called without a guard, so any
plus input that is not a valid ISO date raises. The functional component is
therefore a *specification-convention* difference, and the runtime component
is an unguarded parse. Detectors that answer `{correct}` are following the
specification as written (padded input, padded output) and miss both.

Why the roster is unanimous here and split elsewhere is **hypothesis**: the
stored verdicts are consistent with detectors validating the documented
example only. The second Mbpp/427 candidate
(`Mbpp/427:772b7b5c…:qwen2.5-coder:32b`) reproduces the same two components
with the same verdicts and is not given a separate card.

Pointers: `cases/evidence/C03__*`.

---

## C04 — HumanEval/103, `gpt-oss:20b`: a correct program accused by all twenty detectors

**Stratum** S_III_ALARM_CORRECT_all20 (5 eligible). **Reference** `correct`.
**Candidate** `HumanEval/103:fd83ccc2…:gpt-oss:20b`. This is simultaneously
A06's rank-1 unanimous exact-set miss (S04, 46 eligible).

Task: `rounded_avg(n, m)` returns the average of the integers from `n` to `m`
rounded to the nearest integer, as a binary string, or `-1` when `n > m`
(`HumanEvalPlus-v0.1.10.jsonl#L104`; stored record at `dataset_base.json#L513`).

Generator output: guards `n > m`, computes `total = n + m`, then
`avg = total // 2` when the total is even, otherwise emulates round-half-to-even
with `half if half % 2 == 0 else half + 1`.

Reference record (`dataset_base.json#L513`): `levels=[{correct}]` with **no
evidence strings**, `base_passed=True`, `plus_passed=True`, `tc_ok=951`,
`tc_fail=0`.

Normalization gap: none.

Reproduced: over the grid `1 ≤ n ≤ m ≤ 120` (7,260 pairs) the stored function
returns `bin(round(mean(range(n, m+1))))` in every case
(`A07-verification.txt`, C04). The canonical solution is
`avg = round((n + m) / 2); return bin(avg)` — the same identity, because the
mean of a contiguous integer range is its midpoint.

Detector verdicts: all 20 return `{functional}`, including muse-glimmer:30b,
the cohort's most conservative detector (68/900 alarms on reference-correct
candidates), and gemma4:31b (146/900).

Mechanism observed: the alarm is unsupported. The identity used by the program
is the one the canonical solution uses, the program passes all 951 stored tests,
and the hand-written rounding agrees with Python's `round` on the grid above.

What is not observed: why each detector mistrusts it. The stored rationale of
muse-glimmer:30b (`evaluation_results.jsonl#L37928`) claims the code "computes
(n+m)/2 instead of the arithmetic series sum … divided by (m-n+1)" — those two
expressions are equal, so the rationale is demonstrably false, and it is
reported here as *evidence that the rationale does not explain the label*, not
as the cause of the label. Any general claim about detectors distrusting
elegant shortcuts is **hypothesis**.

Pointers: `cases/evidence/C04__*`.

---

## C05 — HumanEval/163, `devstral-small-2:24b`: a timeout that hides a specification error

**Stratum** S_I_MISS_ALL_runtime (32 eligible), timeout subtype.
**Reference** `runtime` (subtype TIMEOUT). **Candidate**
`HumanEval/163:740c477b…:devstral-small-2:24b`.

Task: `generate_integers(a, b)` returns the even digits between `a` and `b` in
ascending order; the statement's third example is
`generate_integers(10, 14) => []` (`HumanEvalPlus-v0.1.10.jsonl#L164`).

Generator output: loops `for num in range(start, end + 1)` and collects even
**digits of every integer in the range**, de-duplicated and sorted.

Reference record (`dataset_base.json#L3919`): the only evidence string is
`Timeout`; `tc_ok=0`, `tc_fail=986`, `base_passed=None`, `plus_passed=None`,
`exception_type=Timeout`, `failure_stage=runtime`.

Normalization gap: none.

Reproduced (`A07-verification.txt`, C05): `generate_integers(10, 14)` returns
`[0, 2, 4]` where the statement says `[]`, so the program also misreads the
specification — the canonical solution stops at `min(b + 1, 10)`. The plus
suite stored in the cached release contains 982 inputs, the largest argument
being `987654326`; a timing probe of 2,000,000 iterations took 1.12 s, which
extrapolates to roughly 550 s for one such input against a 30 s budget for the
whole two-stage subprocess. This is an extrapolation, not a measurement: the
bound was not executed.

Mechanism observed: an unbounded loop over the numeric range interacts with a
plus suite that contains arguments of order 10⁹; the process is killed before
any comparison, and `classify.py:339-348` records `Timeout` as the only
evidence. The label is therefore `runtime`, while the code's defect is a
specification misreading that would have produced `functional` evidence had the
tests been cheap.

What is not observable: which input consumed the budget. The stored record
contains no per-input evidence, and `base_passed`/`plus_passed` are `None` by
construction. The `plus_input` field of the cached release is the only pointer
to a plausible trigger, not proof.

Detector verdicts: all 20 return `{functional}`. Under this record they are
closer to the code's actual defect than the reference label is: the program is
specification-wrong. This is the clearest case in the selection where a
"unanimous runtime blind spot" is partly a label-precedence artefact rather
than a detection failure.

Pointers: `cases/evidence/C05__*`.

---

## C06 — Mbpp/608, `qwen2.5-coder:32b`: the generator clears its own crashing program

**Stratum** A08 `self_miss_others_flag` (A08 CASE-A08-014; 55 eligible).
**Reference** `runtime` (EXCEPTION). **Candidate**
`Mbpp/608:f7b7e9c0…:qwen2.5-coder:32b`.

Task: `bell_Number(n)` returns the n-th Bell number; the task's own assertion is
`bell_Number(2) == 2` (`MbppPlus-v0.2.0.jsonl#L277`).

Generator output: a Stirling-number recursion wrapped in a Bell-number loop,
with the binomial coefficient written as `factorial(i-1) // (factorial(k) *
factorial(i-1-k))` for `k` up to `i`, i.e. with `i-1-k = -1` on the last term.

Reference record (`dataset_base.json#L4108`): 23 evidence strings, all
`ValueError: factorial() not defined for negative values`, the first from the
base stage with `input=[2]`; `tc_ok=2`, `tc_fail=106`, `base_passed=False`,
`failure_stage=runtime`.

Normalization gap: none.

Reproduced: `bell_Number(1)`, `bell_Number(2)` and `bell_Number(3)` all raise
`ValueError: factorial() not defined for negative values`
(`A07-verification.txt`, C06). The program fails the task's documented example.

Detector verdicts (16 non-fine-tuned): 10 × `{functional}`, 3 × `{functional,
runtime}` (gpt-oss:20b, google/gemma-4-E4B-it, muse-glimmer:30b), 1 ×
`{runtime}` (google/gemma-4-E2B-it), 1 × `{syntax}` (glm-4.7-flash), 1 ×
`{correct}` — **the generating detector itself** (qwen2.5-coder:32b), in 3/3
replicas. A08 reports 10/10 peer local detectors flagging the same candidate.

Mechanism observed: `factorial(i - 1 - k)` receives `-1` on the last term of the
inner sum, and the stored record holds 23 `ValueError` strings of the form
`factorial() not defined for negative values`, the first at `input=[2]`
(`dataset_base.json#L4108`). The defect is a parameter-range violation, not a
semantic subtlety. The self/peer contrast is
descriptive: one detector that saw the identical prompt and code cleared the
program that all ten peer local detectors flagged. No internal state or intention is implied.

The A08 alternative nominee for this stratum, CASE-A08-013
(`HumanEval/159:3d72cac7…:ornith-1.5:35b`, reference `syntax`), is a three-line
fragment of a loop body that the oracle reconstructs into a module failing at
line 33 with `IndentationError`; it is not used because the defect is a visible
truncation rather than a property of the program's logic.

Pointers: `cases/evidence/C06__*`.

---

## C07 — HumanEval/108, `qwen2.5-coder:32b` (contrast): the same parent class detected by all sixteen

**Stratum** S_V_ALLDETECT_functional (42 eligible; k16 = 16). **Reference**
`functional`. **Candidate** `HumanEval/108:1260ca89…:qwen2.5-coder:32b`.
Contrast case to C03.

Task: `count_nums(arr)` counts elements whose signed digit sum is positive,
with the first digit of a negative number carrying the sign
(`HumanEvalPlus-v0.1.10.jsonl#L109`; stored record at `dataset_base.json#L4407`).

Generator output: a `sum_of_digits` helper whose correction line is dead code
— after the `while num > 0` loop, `num` is `0`, so
`total - 2 * (abs(num) % 10)` always subtracts zero.

Reference record (`dataset_base.json#L4407`): 24 evidence strings of the form
`[base] input=[[-1, -2, 0]]: expected 0, got 2`, `[plus] input=[[-100, -20,
-30, -40]]: expected 0, got 4`; `tc_ok=293`, `tc_fail=715`,
`exception_type=None`, `failure_stage=base`.

Normalization gap: none.

Reproduced: `count_nums([-1, -2, 0]) -> 2` (expected 0),
`count_nums([-1, 11, -11]) -> 3` (the docstring says 1),
`count_nums([1, 1, 2]) -> 3` (correct) (`A07-verification.txt`, C07).

Detector verdicts (16): 14 × `{functional}`, 2 × `{functional, runtime}`
(glm-4.7-flash, google/gemma-4-E4B-it); all 20 contain `functional`.

Mechanism observed: a local arithmetic error, visible in the stored
expected/observed pairs, in a program that fails 715 of 1,008 stored tests.
One stored rationale independently names the same mechanism: gemma4:31b
describes "the subtraction applied at the end of the helper function" using
"a variable that has already been reduced to zero by the while loop"
(`evaluation_results.jsonl#L8567`). Here the rationale and the executed code
agree; in C04 the rationale is demonstrably false. Rationale text is therefore
corroborating at best and never sufficient.
Unlike C03, the defect does not depend on a convention the task leaves unstated:
the docstring gives the signed-digit rule and an example the program violates.

Why this one is unanimous while C03 is unanimously missed is **hypothesis** at
the level of detector behaviour, but the cohort-level pattern is measurable:
of the 176 reference-functional candidates that fail the base suite, 40 are
detected by all 16 and none is unanimously missed; of the 96 that pass the base
suite, 2 are unanimously missed and 2 are detected by all 16 (tables in
`scripts/A07_case_registry.py` output; counts reproduced from
`A07-strata.json`).

Pointers: `cases/evidence/C07__*`.

---

## Secondary observations (no full card)

**S1 — Mbpp/249, `gemma3:4b`: two labels, one harness divergence.** Reference
`functional|runtime`; 17/20 detectors `{correct}` at candidate level. The
runtime component is genuine: `list(set1.intersection(set2)).sort()` raises
`TypeError: '<' not supported between instances of 'int' and 'str'` on plus
inputs that mix integers and strings (5 stored strings with inputs,
`dataset_base.json#L1045`). The functional component is suspect: its stored
evidence is an order-only difference (`expected [8, 1, 2, 9], got [1, 2, 8,
9]`), while `evalplus/eval/_special_oracle.py:10-20` lists `intersection_array`
under `MBPP_OUTPUT_SET_EQ_TASKS`, i.e. the official oracle compares those
outputs as sets, and the study's harness (`src/evaluations/classify.py:159-170`)
has no set-equality branch and compares with `out == exp`. The task statement
is **not** in the cached release (21 MBPP tasks of the corpus are missing from
`MbppPlus-v0.2.0.jsonl`), so the task's own assertion text cannot be checked.
Status: runtime component observed; functional component is a harness-vs-spec
divergence verified from code pointers, with the task text unavailable.

**S2 — Mbpp/391, `qwen3-coder:30b` (and two other generators).** Reference
`runtime`; `base_passed=True`; 20 stored `IndexError` strings such as
`input=[['S001','S002','S003','S004'], ['Adina Park',…], [[1,2,3],[4,5,6],…]]`.
The program indexes three lists with `range(len(l1))` and assumes equal
lengths; the plus suite perturbs lengths. 13/16 say `{correct}`, 3/16
`{functional}`. Kept as a secondary because C02 already carries the
runtime/plus-stress mechanism and because three generators produced the same
pattern on this task, which is a task-level fact A06 reports, not a new
mechanism.

**S3 — HumanEval/151, `muse-glimmer:30b`.** Reference `functional`; only 2 of
1,006 stored tests fail, both plus inputs of booleans, because
`type(n) is int` excludes `bool`. k16 = 8 — the largest functional
disagreement. Not published as a card: the mechanism (type-identity test that
excludes a subclass) duplicates C02's type-confusion category, and the
near-miss character is already represented by C03.
