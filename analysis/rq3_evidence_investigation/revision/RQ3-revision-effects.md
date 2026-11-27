# RQ3 iterative revision outcomes

Phase 6: each model produced an initial code and could revise it in up to five tool-assisted
cycles. Initial labels were derived by executing the stored initial code with the study's EvalPlus
harness; final labels are the stored Phase 6 labels. There is **no iteration-only control**, so
these are before/after outcomes under the combined protocol, not a causal effect of static tools.

## 1. Initial to final (paired, per protocol)

| Protocol | Runs evaluated | Both correct | Both failing | Failing to correct | Correct to failing | Net exact | Net rate (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---|
| direct | 5,962 | 3,912 | 1,323 | 472 | 255 | +217 | +3.64 pp (2.55 to 4.81) |
| agentic | 5,957 | 3,931 | 1,348 | 533 | 145 | +388 | +6.51 pp (5.24 to 7.94) |
| hosted | 1,084 | 818 | 195 | 67 | 4 | +63 | +5.81 pp (4.06 to 7.56) |

The intervals are task-clustered bootstraps over 542 tasks (2,000 draws, seed 20261124). Every
protocol improves on average, and every protocol also introduces regressions.

## 2. Per-model heterogeneity (direct protocol, 542 tasks per model)

| Model | Evaluated | Failing to correct | Correct to failing | Net |
|---|---:|---:|---:|---:|
| glm-4.7-flash:latest | 542 | 106 | 15 | +91 |
| muse-glimmer:30b | 542 | 91 | 1 | +90 |
| ornith-1.5:35b | 542 | 56 | 13 | +43 |
| qwen3.8:27b | 542 | 36 | 5 | +31 |
| gpt-oss:20b | 542 | 34 | 0 | +34 |
| gemma4:31b | 542 | 35 | 7 | +28 |
| qwen2.5-coder:32b | 542 | 49 | 19 | +30 |
| devstral-small-2:24b | 542 | 10 | 5 | +5 |
| qwen3-coder:30b | 542 | 22 | 48 | -26 |
| qwen2.5-coder:7b | 542 | 15 | 27 | -12 |
| gemma3:4b | 542 | 18 | 115 | -97 |

`gemma3:4b` is the counterexample to the average: 115 initial correct programs become failing under
revision. `glm-4.7-flash:latest` and `muse-glimmer:30b` dominate the gains.

## 3. What the revised programs do

- 472 direct runs move from failing to correct; 255 move the other way. Some revisions fix a static
  diagnostic while preserving a functional defect (`RQ3-R3`, ornith-1.5:35b on HumanEval/100:
  initial syntax, final functional, final compile and Pyright clean).
- Some revisions introduce a grammar failure: `RQ3-R2` (muse-glimmer:30b, Mbpp/585) starts correct
  and ends with a compilation failure.
- 231 direct runs are not evaluable because 21 MBPP tasks are absent from the cached release; 0
  direct runs lack a final code (6 agentic runs do).

## 4. Interpretation boundary

The net gains are observed before/after effects of a protocol that includes generation, tool
feedback, review and a submission decision. Nothing in the stored data separates the contribution of
the static diagnostics from the extra generation attempt. The model-level heterogeneity is the
strongest evidence that the protocol does not uniformly help.
