# S4. Qualitative case audit and contract findings

Computed/verified by `scripts/S4_case_audit.py`; tables `RQ2-case-audit-registry.csv`,
`RQ2-c01-alternatives.csv`, `RQ2-case-label-checks.csv`, `RQ2-notnone-artifact-scope.csv`.

## 1. Case-by-case verdicts

| Case | Reference | Base | Fine-tunes | Fenced raw | Verdict |
|---|---|---|---|---|---|
| RQ2-C01 Mbpp/238, qwen2.5-coder:7b | correct, 105 tests pass | syntax | all four correct | yes | **replace**: the response is fenced, which the generation contract forbids and the oracle strips; the "correction" is agreement with normalized code, not a clean false alarm |
| RQ2-C02 Mbpp/592, qwen3-coder:30b | correct, 106 tests pass | functional | all four correct | yes | keep with disclosure: the fence does not explain a functional accusation, but the detector saw raw text while the oracle scored normalized code |
| RQ2-C03 Mbpp/794, glm-4.7-flash | functional, 56 pass / 50 fail | correct | best and weighted functional | yes | keep, quoting only the two genuine base inputs; the empty-input line is an oracle artifact |
| RQ2-C04 HumanEval/35, qwen2.5-coder:7b | correct, 940 tests pass | correct | weighted runtime | yes | **qualify**: false relative to the oracle, but `max([])` does raise and the statement does not exclude an empty list; use a non-fenced alternative if a clean one is preferred |
| RQ2-C05 Mbpp/391, devstral | runtime, IndexError on a plus input | runtime | all four correct | yes | keep: lost detection verified, 73 pass / 34 fail; fence is irrelevant to the runtime evidence |
| RQ2-C06 Mbpp/227, qwen2.5-coder:32b | runtime, AttributeError on every test | functional | all four correct | no | keep: all five conditions are wrong; the fine-tunes suppress the base's incorrect functional alert and do not earn an exact-match gain |

All six cases: identity, code hash, labels and per-detector predictions match the canonical records;
all replicas are unanimous; the stored code excerpts match the corpus.

## 2. Response contract versus normalization (item B5)

The generation instruction in `src/models/prompts.py` forbids extra output. For HumanEval
completions: "Return only the function body (properly indented), no extra text, no Markdown code
fences." For MBPP: "Return only the function implementation (no extra text)." The oracle
(`src/evaluations/extraction.py`) strips fences and leading prose before compiling, and
`src/dataset/taxonomy.py` defines a contract-mismatch subtype under Syntax for recoverable cases.

Consequence: a fenced but valid program is a contract violation by the task instruction, while the
stored reference labels it by the normalized code. The detector sees the raw response. C01 therefore
sits exactly on this asymmetry: the base's `syntax` call is defensible as a contract judgment, and
the reference's `correct` is defensible as a code judgment. It cannot be presented as a clean false
syntax alarm without resolving the contract. 5 of the 6 selected cases are fenced, and 684 of the
1,243 held-out candidates contain fences, so the asymmetry is a corpus-level condition, not an
isolated oddity.

**Recommended replacement (verified):** `Mbpp/238:cca...` actually
`Mbpp/238:cba8adfb04e0e7ff0c56a92af309e9ebc11e6c22:qwen2.5-coder:32b`. It is non-fenced, compiles,
passes 105 of 105 stored tests, the base predicts `syntax` (with a rationale that itself says the
code is fine in Python 3), and all four fine-tunes predict `correct`. There are 7 non-fenced
candidates with this structure; the full list is in `RQ2-c01-alternatives.csv`. Non-fenced
alternatives also exist for C02 (79) and C04 (10).

## 3. Harness artifact in C03 (item B6)

EvalPlus wraps three MBPP entry points with `MBPP_OUTPUT_NOT_NONE_TASKS` (`check_str`,
`text_match_three`, `text_starta_endb`), comparing `out is not None` instead of the value. In the
stored corpus, the empty-input line appears for 22 rows across two tasks (Mbpp/787 and Mbpp/794, 11
per task). Every one of those 22 rows also has 21 genuine failing lines; **no reference label
depends on the artifact**. The affected test-cohort candidates keep their labels. The correct
statement is: one recorded evidence line is an oracle artifact and must not be quoted; the
functional label of C03 rests on the two reproduced base-input mismatches
(`aabAbbbc` and `accddbbjjj`, expected False, observed True). The 22 rows are listed in
`RQ2-notnone-artifact-scope.csv`.

## 4. C04 scope

The HumanEval/35 statement is "Return maximum element in the list", with non-empty examples and no
exclusion of an empty list. `max([])` raises ValueError, so the weighted variant's runtime
accusation is false under the specified oracle but plausible for an input the suite does not test.
It is not evidence of a hallucinated failure. If a clean new-false-alarm case is wanted, the
non-fenced options include `HumanEval/117:...:muse-glimmer:30b` (weighted predicts syntax on a
correct program) and `Mbpp/740:...` (balanced Macro-F1 predicts functional).

## 5. C06 wording

All five conditions are wrong on Mbpp/227: the base predicts functional and the four fine-tunes
predict correct, while the reference is runtime. The fine-tunes do not improve exact agreement by
missing runtime; they suppress the base's incorrect functional alert, which is also wrong. The
sentence implying an exact-agreement gain from this case must be removed.

## 6. Deliverables

`RQ2-case-audit-registry.csv`, `RQ2-c01-alternatives.csv`, `RQ2-case-label-checks.csv`,
`RQ2-notnone-artifact-scope.csv`, `RQ2-case-corrections.md` (short per-case wording constraints),
`RQ2-contract-and-harness-findings.md` (expanded technical note).
