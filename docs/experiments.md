# Experiment configurations

`configs/base.yaml` extends `configs/models.yaml` and holds the shared defaults;
every activity file extends `configs/base.yaml`, so `models.yaml` and
`base.yaml` are the only inherited layers. Mappings merge recursively; **lists
replace lists**. `extends` is resolved relative to the child file, and every
path in a configuration is resolved against the repository root, not the
current directory.

`configs/experiments/` declares the scientific conditions; `configs/smoke/`
is a separate functional profile. Smoke files never reuse the scientific
output directories and never replace the published parameters.

| File | Condition | What differs from the base |
|---|---|---|
| `experiments/01_generation.yaml` | Original local generation corpus | 11 local generators, temperature 1.0 (the frozen collection) |
| `experiments/01_generation_hosted.yaml` | Hosted no-tool baselines | 2 hosted models, temperature 0.0, isolated output |
| `experiments/02_rationales.yaml` | Teacher rationales | 3 teachers, temperature 0.0 |
| `experiments/03_training.yaml` | Standard SFT | Gemma 4 E4B, causal loss, 4 epochs, `all-linear`, `save_format: both` |
| `experiments/03_weighted.yaml` | Token-weighted loss | `loss: label_weighted`, `label_weight: 3.0`, study `macro_f1_weighted` |
| `experiments/03_balanced.yaml` | Train-only balancing | `data.balance` 1:3:3, syntax excluded from training, study `balanced_no_syntax` |
| `experiments/03_accuracy.yaml` | Accuracy-oriented repeat | one trial, pinned parameters, objective `accuracy` |
| `experiments/04_detection.yaml` | Detection without tools | 20 detectors, 3 responses per candidate |
| `experiments/05_static.yaml` | Static tools | six tools, Pyright target Python 3.13 as in the frozen diagnostics |
| `experiments/06_feedback.yaml` | Detection with feedback | 13 detectors, one response per unique candidate, compile+Pyright block |
| `experiments/07_single.yaml` | Individual revision | self-review, up to 5 rounds, temperature 0.0 |
| `experiments/07_dual.yaml` | Developer/Analyzer revision | two role histories, up to 5 rounds, temperature 0.0 |

## Parameters that change the procedure

- `training.loss`: `standard` vs `label_weighted` (class-name token weight).
- `training.search.objective`: `accuracy`, `macro_f1`, `macro_recall` — a new
  objective or search space needs a new study and output directory.
- `data.balance`: ratios are `runtime:functional:correct` and apply to the
  training split only; validation and test are never resampled.
- `training.save_format`: `adapter`, `merged` or `both`; the scientific profile
  uses `both` because the original study merged before validation.
- `tools.pyright_python_version`: the frozen diagnostics used 3.13; the smoke
  uses the interpreter's 3.12. State which one produced a number.
- `detection.responses_per_candidate`: 3 is the historical protocol; the
  feedback condition uses 1 and must not be described as a 3-vote reproduction.
- `revision.protocol` and `revision.max_rounds`: five rounds in the scientific
  profiles, two in smoke.

## Smoke profiles

`smoke/base.yaml` sets `run.smoke: true`, `strict: true`, one local model
(`gemma3:4b`), one request per unit, two tasks per generation run, two
optimizer steps, two revision rounds, and an output directory under
`runs/smoke/`. Overrides (`--model`, `--limit`, `--retry`) are rejected outside
a smoke profile precisely so that a limited run cannot contaminate a scientific
destination.

`smoke/03_training.yaml` and `smoke/03_search.yaml` use
`deepseek-ai/deepseek-coder-6.7b-base` because it was the only Hugging Face
base available locally without a download. That is a functional choice, not a
replacement for the Gemma 4 E4B scientific condition.
