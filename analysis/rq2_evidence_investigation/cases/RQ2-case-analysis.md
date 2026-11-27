# RQ2 case analysis: individual decisions before and after specialized training

## Scope and decision unit

The packet covers the 1,243 held-out candidates (113 tasks x 11 generators) judged by five detectors: the control `google/gemma-4-E4B-it` and four fine-tunes, `trained/gemma-4-e4b-best`, `trained/gemma-4-e4b-weighted-macro-f1-best`, `trained/gemma-4-e4b-balanced-macro-f1-best` and `trained/gemma-4-e4b-balanced-accuracy-retrained`. Each detector answered the same request three times per candidate.

The decision unit is the candidate, with a per-label majority of the three replicas. A label is present when at least two of the three responses contain it. All 6,215 model-candidate cells are unanimous across their three replicas, so the majority rule does not change any selected label. One cell has an empty prediction in all three replicas (balanced-acc on `HumanEval/156:e6e46585...:gemma4:31b`); it is treated as no alert and is not selected.

Reference labels, stored evidence and generated code come from the canonical RQ1 table and `dataset_base.json`. Raw responses come from `evaluation_results.jsonl` and are cited by line and sample_index. Per-case traces are in `cases/evidence/`. The packet is descriptive: it documents label changes and code-level facts. It does not estimate a causal effect of training, and it does not treat a model rationale as a verified explanation.

## Eligibility

| stratum | definition | eligible | selected |
|---|---|---|---|
| A | reference-correct, base predicts an error, at least two fine-tunes predict `{correct}` | 417 | 2 |
| B | reference-failing, base does not alert, at least one fine-tune alerts | 13 | 1 |
| C | reference-correct, base predicts `{correct}`, a fine-tune predicts an error | 43 | 1 |
| D | reference-failing, base alerts, a fine-tune predicts `{correct}` | 130 | 1 |
| E | reference contains runtime, no detector predicts runtime | 46 | 1 |

No stratum is empty. B is the smallest, with 13 eligible candidates. E overlaps D by construction. `RQ2-C06` is eligible in both D and E; it is assigned to E because its base alert type (functional) does not match the reference runtime label, while `RQ2-C05` is a clean D case in which the base alert matches the reference runtime label.

## RQ2-C01: syntax alarm on a complete function (stratum A)

**Unit.** `Mbpp/238`, generator `qwen2.5-coder:7b`, candidate `Mbpp/238:0bcd7ba1b895274c3f84dbfde284b410a6d004ce:qwen2.5-coder:7b`; replicas 2333, 2435, 2845.

**Reference.** `{correct}`. `base_passed=true`, `plus_passed=true`, 105 base tests passed and none failed. No failing input is stored.

**Detector labels (majority of 3).** Base `{syntax}`; best `{correct}`; weighted-mf1 `{correct}`; balanced-mf1 `{correct}`; balanced-acc `{correct}`. All replicas agree for every detector.

**Code (Markdown fence removed by the oracle).**

```python
def number_of_substrings(str1):
    n = len(str1)
    return int(n * (n + 1) / 2)
```

Trace: `['abc'] -> 6`, `['abcd'] -> 10`, `['abcde'] -> 15`.

**Raw responses.** Base, `evaluation_results.jsonl` line 25938, sample_index 2333, returns `syntax` and says the `/` operator is a Python 2 division concern and that `//` is safer. Best, line 29657, returns `correct` and says the formula computes the number of non-empty substrings.

**Reading.** The function is valid Python 3, compiles, and returns the documented triangular count. The base syntax label is a false alarm against the reference. Its stored rationale discusses Python 2 division, which is not a syntax defect in this code, and the rationale is not a verified explanation. The code-level mechanism is observed: 105 tests pass and the trace matches the assertions. The raw code has a Python Markdown fence; the oracle strips it, so the fenced text is not the source that was compiled.

## RQ2-C02: functional alarm on a correct combinatorial function (stratum A)

**Unit.** `Mbpp/592`, generator `qwen3-coder:30b`, candidate `Mbpp/592:ac4512c89191c978f98974ab74f65bd76fc35f27:qwen3-coder:30b`; replicas 10, 1173, 1211.

**Reference.** `{correct}`. `base_passed=true`, `plus_passed=true`, 106 base tests passed and none failed. No failing input is stored.

**Detector labels (majority of 3).** Base `{functional}`; best `{correct}`; weighted-mf1 `{correct}`; balanced-mf1 `{correct}`; balanced-acc `{correct}`.

**Code (fence removed; the helper `binomial_Coeff` is omitted here).**

```python
def sum_Of_product(n):
    total = 0
    for i in range(n):
        total += binomial_Coeff(n, i) * binomial_Coeff(n, i + 1)
    return total
```

Trace: `[3] -> 15`, `[4] -> 56`, `[1] -> 1`, matching the three stored base inputs and the assertions.

**Raw responses.** Base, line 23618, sample_index 10, returns `functional` and says the loop "might not match" the intended reading of consecutive binomial coefficients. Best, line 27341, returns `correct` and says the iterative coefficients and the consecutive product are correct.

**Reading.** The loop computes `sum_i C(n,i) C(n,i+1)`, which equals `C(2n,n-1)`; the trace matches the three stored assertions. The base functional label is a false alarm against the reference. The base rationale is a speculation about the intended identity and is not verified. The code-level fact is observed: the outputs match. The raw code has a fence; the oracle compiles the extracted code.

## RQ2-C03: a real regex defect that only two fine-tunes detect (stratum B)

**Unit.** `Mbpp/794`, generator `glm-4.7-flash:latest`, candidate `Mbpp/794:6f7b64a4c076e6bfc3ea5704b4fc927912fa8460:glm-4.7-flash:latest`; replicas 524, 2387, 2624.

**Reference.** `{functional}`. `base_passed=false`, `plus_passed=false`, 56 tests passed and 50 failed. Stored evidence includes `[base] input=['aabAbbbc']: expected False, got True` and `[base] input=['accddbbjjj']: expected False, got True`.

**Detector labels (majority of 3).** Base `{correct}`; best `{functional}`; weighted-mf1 `{functional}`; balanced-mf1 `{correct}`; balanced-acc `{correct}`.

**Code (fence removed).**

```python
def text_starta_endb(text):
    import re
    return bool(re.search(r'a.*b', text))
```

Trace: `['aabAbbbc'] -> True`, `['accddbbjjj'] -> True`, `[''] -> False`.

**Raw responses.** Base, line 24132, sample_index 524, returns `correct` and says the pattern checks a string "ending with a b". Best, line 27855, returns `functional` and identifies that `a.*b` is not anchored to the start or end.

**Reading.** The reference requires an `a` followed by anything and ending in `b`; the canonical solution uses `a.*?b$`. The generated pattern lacks `$`, so strings that contain `a...b` but end in `c` return `True`. The first two base inputs are genuine mismatches and the trace reproduces them. The base rationale is demonstrably inconsistent with the pattern, because the pattern has no end anchor. This is an observed code defect, not a hypothesis. Why the base missed it, and why only two fine-tunes caught it, is a hypothesis.

**Harness artifact.** The stored evidence line `[plus] input=['']: expected False, got True` is not reproduced by execution; the trace returns `False`. `text_starta_endb` is in the Phase-1 harness set `_OUTPUT_NOT_NONE_TASKS`, and the harness applies `out = out is not None`, which converts a returned `False` into `True`. That line is a harness artifact. The functional label does not depend on it, because the two base inputs above are genuine failures. The raw code has a fence; the oracle compiles the extracted code.

## RQ2-C04: a runtime alarm based on an untested empty list (stratum C)

**Unit.** `HumanEval/35`, generator `qwen2.5-coder:7b`, candidate `HumanEval/35:8bf3a32c06e29106e4a7057cfa29179c9ec082b6:qwen2.5-coder:7b`; replicas 73, 1021, 1868.

**Reference.** `{correct}`. `base_passed=true`, `plus_passed=true`, 940 tests passed and none failed. No failing input is stored.

**Detector labels (majority of 3).** Base `{correct}`; best `{correct}`; weighted-mf1 `{runtime}`; balanced-mf1 `{correct}`; balanced-acc `{correct}`.

**Code (fence removed).**

```python
def max_element(l: list):
    return max(l)
```

Trace: `[[1, 2, 3]] -> 3`, `[[5, 3, -5, 2, -3, 3, 9, 0, 124, 1, -10]] -> 124`.

**Raw responses.** Base, line 23681, sample_index 73, returns `correct`. Weighted-mf1, line 55738, returns `runtime` and says `max` raises `ValueError` on an empty list.

**Reading.** The function is correct on every stored test. The weighted-mf1 alarm is a new false alarm under the benchmark reference. The empty-list behavior it cites is real Python behavior, but the empty-list input is NOT OBSERVABLE FROM AVAILABLE RECORDS; no stored test exercises it, so the alarm rests on an untested edge case. The label change is observed; the rationale is a hypothesis about the intended input domain. This case shows that a fine-tune can apply a stricter robustness standard than the reference tests. The raw code has a fence; the oracle compiles the extracted code.

## RQ2-C05: a real runtime failure that all four fine-tunes clear (stratum D)

**Unit.** `Mbpp/391`, generator `devstral-small-2:24b`, candidate `Mbpp/391:1489fbc1179dc927037a283574f724a6a448a4e5:devstral-small-2:24b`; replicas 21, 814, 1900.

**Reference.** `{runtime}`. `base_passed=true`, `plus_passed=false`, 73 tests passed and 34 failed. Stored evidence includes `[plus] IndexError: list index out of range (input=[[92.17031809189785], ['Adina', 'Boyle'], []])`.

**Detector labels (majority of 3).** Base `{runtime}`; best `{correct}`; weighted-mf1 `{correct}`; balanced-mf1 `{correct}`; balanced-acc `{correct}`.

**Code (fence removed).**

```python
def convert_list_dictionary(l1, l2, l3):
    return [{l1[i]: {l2[i]: l3[i]}} for i in range(len(l1))]
```

Trace on three stored failing inputs: `IndexError: list index out of range` in every case.

**Raw responses.** Base, line 23629, sample_index 21, returns `runtime` and says unequal list lengths can cause an `IndexError` when iterating to the length of the first list. Best, line 27352, returns `correct` and describes the same equal-length indexing as matching the required output structure.

**Reading.** The code indexes all three lists up to `len(l1)`, so shorter `l2` or `l3` raises `IndexError`. The trace reproduces the stored failure on each stored input. The base matches the reference runtime label and its rationale names the exact condition. All four fine-tunes return `correct`, so this is a clear newly cleared failure. The code-level defect is observed; why all four fine-tunes cleared it is a hypothesis. The raw code has a fence; the oracle compiles the extracted code.

## RQ2-C06: a shared runtime blind spot on a nonexistent attribute (stratum E)

**Unit.** `Mbpp/227`, generator `qwen2.5-coder:32b`, candidate `Mbpp/227:28d168a444fde68bfbc04efb3152e5344f9a92be:qwen2.5-coder:32b`; replicas 15, 1099, 3474.

**Reference.** `{runtime}`. `base_passed=false`, `plus_passed=false`, 0 tests passed and 108 failed. Stored evidence: `[base] AttributeError: module 'math' has no attribute 'min' (input=[10, 20, 0])`, repeated for other inputs.

**Detector labels (majority of 3).** Base `{functional}`; best `{correct}`; weighted-mf1 `{correct}`; balanced-mf1 `{correct}`; balanced-acc `{correct}`.

**Code (no Markdown fence).**

```python
def min_of_three(a, b, c):
    import math
    return math.min(a, b, c)
```

Trace: `AttributeError: module 'math' has no attribute 'min'` on every stored input.

**Raw responses.** Base, line 23623, sample_index 15, returns `functional` and says the assertion suggests a behavior not met by the standard minimum function. Best, line 27346, returns `correct` and claims that `math.min` returns the smallest of the three arguments.

**Reading.** `math` has no `min` attribute, so the function raises before returning any value. The trace reproduces the stored exception. The reference is runtime. No detector names runtime: the base gives a functional alert and all four fine-tunes say correct. The best rationale is factually wrong about `math.min`, and it is not treated as an explanation. The shared blind spot is observed at the code and label level; why training did not fix it is a hypothesis. The raw code has no fence, and the oracle uses the extracted function unchanged.

## Cross-case reading

The six cases show four different changes. First, the base produces false alarms on correct code, and training can remove them: C01 turns a syntax alarm into four `{correct}` decisions, and C02 turns a functional alarm into four `{correct}` decisions. Second, training can recover a real defect that the base missed: in C03 the base says correct while two fine-tunes identify the missing regex anchor. Third, training can also remove true alerts: in C05 the base correctly names the `IndexError` condition and all four fine-tunes clear it. Fourth, training can add a false alarm: in C04 one fine-tune introduces a runtime label based on an empty-list scenario that no stored test exercises. C06 is a persistent weakness: no detector names runtime for a deterministic `AttributeError`.

The four fine-tunes are not interchangeable. C01 and C02 are unanimous corrections across all four. C03 is split: best and weighted-mf1 return the reference functional label, while balanced-mf1 and balanced-acc still return correct. C04 is a regression in one fine-tune only. C05 is a unanimous clearing across all four. C06 is a unanimous runtime miss. This heterogeneity is why the packet reports per-model labels rather than a single fine-tuned aggregate.

Two measurement caveats matter for interpretation. The three replicas are identical repeated requests, so unanimity measures response consistency, not independent evidence; all selected labels are unanimous, but that does not make them independent. The C03 harness artifact shows that stored evidence strings are not always reproducible execution traces: `_OUTPUT_NOT_NONE_TASKS` can convert a returned `False` into `True` for three MBPP tasks. The reference label in C03 remains supported by the two genuine base-input failures, but the artifact should be carried forward in any reuse of the stored evidence.

Finally, the packet does not attribute the changes to a specific training ingredient. The four fine-tunes differ in data balance, loss weighting and selected checkpoint. The cases establish what changed at the decision level and what the code actually does; they do not isolate which training choice caused a given change.
