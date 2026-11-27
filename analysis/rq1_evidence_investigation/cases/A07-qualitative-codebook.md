# A07 — Qualitative codebook

Derived only from the programs actually read and executed in this workstream
(seven cards, three secondary observations, and the eleven nominated programs
inspected and rejected — see `A07-selection-audit.md`). Tags are descriptive
labels, not explanations; a program can carry more than one tag. Every tag is
marked **observed** when a stored field or an executed reproduction establishes
it, and **hypothesis** when only the detector's behaviour (not the code) is
stored.

A tag is not a claim about prevalence. The seven cards were drawn from the
extreme strata of the cohort, so tag frequencies here say nothing about the
1,243-candidate population.

---

## 1. How to read the tags

| field | meaning |
|---|---|
| `observable because` | the stored field or reproduction that establishes the tag |
| `evidence` | minimal pointer; full material under `cases/evidence/` |
| `status` | `observed` = established from code + stored record; `hypothesis` = the label pattern is stored but the causal reading is not |

---

## 2. Tags

### T01 — Stray module-level statement (hygiene defect)
A complete, correct function is preceded by a statement that is illegal at
module scope, so the module never compiles while the intended function is
right. Shortest possible defect, hardest possible reading requirement.

- Cases: C01.
- Observable because: `compile()` of the stored text raises
  `SyntaxError: 'return' outside function (line 1)`, identical to the stored
  evidence string; the body alone passes all seven task assertions
  (`A07-verification.txt`, C01).
- Cohort context: all 17 syntax-positive candidates are split (none is
  unanimously missed or unanimously detected); 13 of the 17 are
  `IndentationError` (truncated or misindented dumps), 4 are `SyntaxError`.
- Status: observed.
- Careful: this tag is about the *text*, not about the generator's intent. Why
  four detectors returned `{correct}` is hypothesis (T11).

### T02 — Arity / type confusion against an unstated input shape
A helper hardcodes the shape or element type of an argument (2-tuples;
homogeneous comparable lists) and raises as soon as the task's own data or the
plus suite supplies another shape.

- Cases: C02 (2-tuple unpacking vs 3-tuple inputs), S1/Mbpp/249 (`sort()` on a
  mixed `int`/`str` set), S3/HumanEval/151 (`type(n) is int` excludes `bool`).
- Observable because: stored `ValueError: too many values to unpack (expected
  2, got 3)` with the base input; stored `TypeError: '<' not supported between
  instances of 'int' and 'str'` with the plus inputs; both reproduced.
- Status: observed for C02 and S1; S3 is observed from the two stored bool
  inputs and the code, not executed here.
- Distinguishes from T04: the defect is a wrong assumption about the input's
  *structure*, not about the output's *format*.

### T03 — Invalid argument to a standard-library call (precondition violation)
An intermediate value leaves the documented domain of a library function
(negative factorial argument in a Bell-number formula).

- Cases: C06.
- Observable because: `bell_Number(1..3)` all raise
  `ValueError: factorial() not defined for negative values`, matching the 23
  stored evidence strings, the first from the task's own assertion input `2`.
- Status: observed.

### T04 — Output-format convention conflict
The program satisfies the documented example but not the convention the oracle
enforces: it zero-pads a date component where the canonical solution echoes the
input's digits.

- Cases: C03.
- Observable because: `'2024-02-2' → '02-02-2024'` while the stored expected
  value is `'2-02-2024'`; the canonical solution is a regex substitution that
  preserves the original groups; the task statement shows only a padded
  example.
- Status: observed for the difference; whether the task *intends* padding is
  not stated anywhere in the record (T08).

### T05 — Specification misreading with cost blow-up
A reading error that also makes the implementation's cost proportional to the
numeric range, so the run is killed before any comparison can reveal the
misreading.

- Cases: C05.
- Observable because: `generate_integers(10, 14)` returns `[0, 2, 4]` where the
  statement says `[]`; the plus suite stores an argument of `987654326`; a
  2,000,000-iteration probe takes 1.12 s and extrapolates to ≈550 s for that
  one input against a 30 s budget.
- Status: observed for the misreading and for the cost; the identity of the
  input that exhausted the budget is **not observable** (`Timeout` is the only
  stored evidence).

### T06 — Dead-code correction (ineffective guard)
A correction branch evaluates an expression that cannot change the result
because its operand has already been reduced to zero by the preceding loop.

- Cases: C07.
- Observable because: `total - 2 * (abs(num) % 10)` runs after `num` reaches 0;
  `count_nums([-1, -2, 0]) → 2` where the stored expected value is 0, and
  `count_nums([-1, 11, -11]) → 3` against the docstring's 1.
- Status: observed.
- Note: this tag is about why the program is wrong; it is *not* why detectors
  catch it. The detectors see the wrong output; the dead line is invisible to
  them unless they simulate the loop.

### T07 — Valid-but-non-obvious identity (unsupported alarm)
The program uses a shortcut that is algebraically identical to the canonical
formula, and detectors report a functional error anyway.

- Cases: C04.
- Observable because: 0 mismatches against `round(mean(range(n, m+1)))` over
  7,260 pairs; the canonical solution is `round((n + m) / 2)`; the stored
  counters are `951/951` passing tests; all 20 detectors return `{functional}`.
- Status: observed that the alarm is unsupported. The detectors' reason is
  hypothesis: the one stored rationale that addresses the formula
  (`evaluation_results.jsonl#L37928`) asserts an inequality that is false.
- Use in argument: this is the cleanest evidence that unanimous agreement is
  not evidence of correctness.

### T08 — Plus-suite-only defect / underdetermined specification
The program passes every base case and fails only on inputs the problem
statement does not constrain (non-padded dates, malformed calendar dates,
heterogeneous list elements, ranges of 10⁹).

- Cases: C03 (base passes), S1/Mbpp/249 (base fails only through the ordering
  artifact, plus-stage TypeErrors), S2/Mbpp/391 (base passes, plus perturbs
  lengths), S3/HumanEval/151 (1,004 of 1,006 tests pass).
- Observable because: `base_passed=True`, `failure_stage` plus, and the stored
  evidence strings are prefixed `[plus]`.
- Cohort context: 108 of the 343 reference-failing candidates pass the base
  suite; all 900 reference-correct candidates pass it.
- Status: observed as a record property. Whether such a defect *should* count
  as a fault is a normative question the record cannot settle, and this
  workstream takes no position on it.

### T09 — Label-precedence collision (timeout masks another class)
When the process is killed, `classify.py:339-348` records `runtime` with no
comparison, so a functional defect that would have produced `functional`
evidence is filed as `runtime`.

- Cases: C05.
- Observable because: 17 runtime-positive candidates have
  `exception_type=Timeout` and `base_passed=None`; C05's code is provably
  specification-wrong (`[0, 2, 4]` vs `[]`).
- Status: observed for the precedence rule (source) and for C05's misreading;
  the general frequency of masked functional errors is not measurable, because
  masked evidence is never stored.

### T10 — Oracle/harness divergence
The study's harness does not implement all of EvalPlus's special comparison
rules, so a label can differ from what the official oracle would produce.

- Cases: S1/Mbpp/249 (secondary).
- Observable because: `src/evaluations/classify.py:159-170` handles only
  `are_equivalent`, `sum_div`, `find_zero` and otherwise compares
  `out == exp`; the evalplus release in the uv cache lists
  `intersection_array` (Mbpp/249) in `MBPP_OUTPUT_SET_EQ_TASKS`
  (`evalplus/eval/_special_oracle.py:10-20`); the stored functional evidence is
  an order-only difference.
- Status: observed from code pointers, with one gap: the Mbpp/249 task
  statement is not in the cached release, so the task's own assertion text
  could not be read. The claim is about the *oracle*, not about the task text.
- Scope caution: this tag is not evidence that the corpus has many such labels.
  The eight set-equality tasks would need a separate enumeration; that is A02's
  territory and was not attempted here.

### T11 — Reading-scope failure (detectors answer a different question)
The detectors' labels are consistent with judging the *intended function* rather
than the *submitted text*: they ignore a module-level line (C01), or ignore the
input's structural precondition (C02), or accept the documented example as the
whole specification (C03).

- Cases: C01, C02, C03.
- Observable because: the label pattern (half the roster `{correct}` on a
  program that cannot compile; 4/16 `{correct}` on a program that raises on the
  first base case printed in its own task statement) is
  stored. The mental operation behind it is not.
- Status: **hypothesis**. The only stored detector-side artefact is the
  rationale, which is not a trace of the decision. C01 and C02 are the cases
  where this hypothesis is most testable in future work (e.g. by probing the
  same detector with the function body alone).

---

## 3. Case × tag matrix

| case | T01 | T02 | T03 | T04 | T05 | T06 | T07 | T08 | T09 | T10 | T11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 HE/112 syntax split | ● | | | | | | | | | | H |
| C02 Mbpp/780 runtime miss | | ● | | | | | | | | | H |
| C03 Mbpp/427 functional miss | | | | ● | | | | ● | | | H |
| C04 HE/103 all-20 alarm | | | | | | | ● | | | | |
| C05 HE/163 timeout miss | | | | | ● | | | ● | ● | | |
| C06 Mbpp/608 self-miss | | | ● | | | | | | | | |
| C07 HE/108 all-detect | | | | | | ● | | | | | |
| S1 Mbpp/249 | | ● | | | | | | ● | | ● | |
| S2 Mbpp/391 | | ● | | | | | | ● | | | |
| S3 HE/151 | | ● | | | | | | ● | | | |

● = observed · H = hypothesis (label pattern observed, mechanism not)

---

## 4. Tags that were considered and are *not* supported here

- *Missing branch*: no selected program omits a required case; C03 and C05
  substitute a different convention rather than omitting a branch.
- *Inconsistent data type* as a separate tag: it collapses into T02 in every
  program read, so keeping both would double-count.
- *Incorrect confidence in passing code*: this is a claim about detector
  calibration, not about a program; it belongs to A04/A05, and none of the
  stored rows records confidence.
- *Prompt-injection or fence confusion*: plausible in general (684/1,243 raw
  codes are fenced) but no selected case turns on the fence: C02 and C03 are
  the only fenced cases and both fail for reasons independent of the fence,
  which the oracle strips anyway.
