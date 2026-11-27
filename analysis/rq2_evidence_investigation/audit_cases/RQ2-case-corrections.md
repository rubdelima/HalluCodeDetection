# Case corrections (per case)

Short, actionable constraints for any later writing. No corpus change is implied.

| Case | Decision | Required wording constraint |
|---|---|---|
| C01 (Mbpp/238, qwen2.5-coder:7b) | **replace** | The raw response is fenced; the generation contract forbids fences and the oracle strips them. Do not call the base's `syntax` a clean false alarm. Use the verified non-fenced replacement `Mbpp/238:cba8adfb...:qwen2.5-coder:32b` (compiles, 105/105 tests pass, base `syntax` with a self-contradictory rationale, all four fine-tunes `correct`). |
| C02 (Mbpp/592, qwen3-coder:30b) | keep, qualify | State that the detector sees the raw response while the oracle scores normalized code. The fence does not explain the false functional alarm, but the asymmetry is disclosed. A non-fenced alternative exists (`Mbpp/788:...:glm-4.7-flash:latest`) if a fully clean case is preferred. |
| C03 (Mbpp/794, glm-4.7-flash) | keep | Quote only the two reproduced base-input mismatches (`aabAbbbc`, `accddbbjjj`). Never quote the `input=['']` line: it is an oracle artifact of the `out is not None` wrapper. The functional label is supported by 21 genuine failing lines in that record. |
| C04 (HumanEval/35, qwen2.5-coder:7b) | qualify or replace | The runtime accusation is false under the specified oracle, but `max([])` raises and the statement does not exclude an empty list. It is not evidence of a hallucinated failure. A non-fenced alternative is `HumanEval/117:...:muse-glimmer:30b` (weighted predicts syntax). |
| C05 (Mbpp/391, devstral) | keep | The base detects the `IndexError`; all four fine-tunes clear it. This is a lost detection, not a changed diagnosis. The fence is irrelevant to the runtime evidence. |
| C06 (Mbpp/227, qwen2.5-coder:32b) | keep | All five conditions are wrong. The fine-tunes suppress the base's incorrect functional alert and are also wrong. Do not say this case improves exact agreement. |

Case-table row for the replacement: reference `correct` (105/105 stored tests); base `syntax`; best,
weighted, balanced Macro-F1 and balanced Accuracy all `correct`; non-fenced, compiles.
