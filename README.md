# HalluCodeDetection

Reference implementation of the HalluCodeDetection study: generate code for
HumanEval+/MBPP+ tasks, collect teacher rationales, train specialised detectors,
classify held-out code with and without static feedback, measure static-analysis
tools, and run two code-revision protocols (individual self-review and a
Developer/Analyzer pair).

The frozen experimental data ships as compressed files under `data/raw/`; no
model weight, adapter, checkpoint or secret is distributed here. The manuscript
is intentionally not part of this repository — `docs/results.md` maps its
results to the operations, files and metrics below. The original study branch
(manuscript and editorial material) remains available as the `evalplus` branch,
untouched.

## Install

Python 3.12+ and [uv](https://docs.astral.sh/uv/). Install only the capability
you need:

```bash
uv sync                                     # CLI, YAML, metrics, configs
uv sync --extra ollama                      # local Ollama backend
uv sync --extra hf --extra training         # Hugging Face generation, QLoRA/LoRA, Optuna
uv sync --extra oracle                      # EvalPlus execution harness
uv sync --extra tools                       # Pyright (main static tool)
uv sync --extra tools-extra --extra analysis # Ruff/Pylint/Semgrep/CrossHair, figures
uv sync --group dev                         # pytest, ruff, mypy
```

`--help`, `import hallucode`, reading JSONL and the analyses never load Torch,
TRL, bitsandbytes or EvalPlus.

### Running without a second environment

If the machine cannot host another virtualenv (for example a nearly full disk),
use an existing environment that already satisfies the extras and put the
package on the path:

```bash
PYTHONPATH=src python -m hallucode --help
PYTHONPATH=src uv run --no-project --python /path/to/python -m hallucode --help
```

Both were exercised during validation; see `docs/implementation.md`.

## Data

```bash
mkdir -p data/processed
for package in data/raw/*.tar.gz; do tar -xzf "$package" -C data/processed; done
```

`data/processed/` is git-ignored and is created by the commands. See
[docs/data.md](docs/data.md) for every package, its files and its identifiers.

## Commands

One subcommand per invocation; the YAML declares the condition.

```bash
uv run hallucode --help
uv run hallucode generate  --config configs/experiments/01_generation.yaml
uv run hallucode rationalize --config configs/experiments/02_rationales.yaml
uv run hallucode train     --config configs/experiments/03_balanced.yaml
uv run hallucode detect    --config configs/experiments/04_detection.yaml
uv run hallucode static    --config configs/experiments/05_static.yaml
uv run hallucode feedback  --config configs/experiments/06_feedback.yaml
uv run hallucode revise    --config configs/experiments/07_single.yaml
uv run hallucode revise    --config configs/experiments/07_dual.yaml
```

Common options: `--config`, `--model` (repeatable), `--limit`, `--retry`,
`--no-ui`, `--log-level`. Outputs, logs and studies are written under
`run.output_dir` (default `runs/<name>/`). Explicit `--model/--limit/--retry`
overrides are only accepted with `run.smoke: true`, so a limited run can never
write into a scientific destination.

Exit codes: `0` success, `1` operational failure, `2` invalid configuration or
input, `130` interrupted.

## Analysis

```bash
uv run python -m analysis.rq1     --input data/processed --output runs/analysis/rq1
uv run python -m analysis.rq2     --input data/processed --output runs/analysis/rq2
uv run python -m analysis.static  --input data/processed --output runs/analysis/static
uv run python -m analysis.feedback --input data/processed --output runs/analysis/feedback
uv run python -m analysis.revision --input data/processed --output runs/analysis/revision
```

These read stored results only: no GPU, no API key, no benchmark execution.

## Minimal verification

```bash
uv run pytest -m "not integration and not training"
uv run pytest tests/integration/test_static.py --live      # real compile + Pyright
uv run pytest tests/integration/test_ollama.py --live      # one real local call
uv run pytest tests/integration/test_hf_training.py --live # 2-step QLoRA + reload
```

The smoke profiles under `configs/smoke/` are short, isolated and use at most
two tasks, two optimizer steps and one request per unit. They never touch the
frozen data or the scientific output directories.

## Documentation

- [docs/architecture.md](docs/architecture.md) — layers, contracts, resume and error policy.
- [docs/data.md](docs/data.md) — packages, files, identifiers.
- [docs/models.md](docs/models.md) — backends, exact references, how to obtain weights.
- [docs/experiments.md](docs/experiments.md) — every YAML and how smoke differs.
- [docs/results.md](docs/results.md) — where the manuscript's results live.
- [docs/implementation.md](docs/implementation.md) — what was executed and what is not tested.

## Commands verified in the validation environment

These exact smoke commands were executed end to end (see
`docs/implementation.md` for the evidence and the external limitations):

```bash
PYTHONPATH=src python -m hallucode generate   --config configs/smoke/01_generation.yaml  --no-ui
PYTHONPATH=src python -m hallucode rationalize --config configs/smoke/02_rationales.yaml --no-ui
PYTHONPATH=src python -m hallucode static     --config configs/smoke/05_static.yaml      --no-ui
PYTHONPATH=src python -m hallucode detect     --config configs/smoke/04_detection.yaml   --no-ui
PYTHONPATH=src python -m hallucode feedback   --config configs/smoke/06_feedback.yaml    --no-ui
PYTHONPATH=src python -m hallucode revise     --config configs/smoke/07_single.yaml      --no-ui
PYTHONPATH=src python -m hallucode revise     --config configs/smoke/07_dual.yaml        --no-ui
PYTHONPATH=src python -m hallucode train      --config configs/smoke/03_training.yaml    --no-ui
PYTHONPATH=src python -m hallucode train      --config configs/smoke/03_search.yaml      --no-ui
PYTHONPATH=src python -m hallucode detect     --config configs/smoke/04_detection_adapter.yaml --no-ui
PYTHONPATH=src python -m analysis.rq1         --input data/processed --output runs/analysis/rq1
```

Re-running any of them reuses completed rows instead of calling the model again.
The scientific profiles in `configs/experiments/` describe the full study and
require the model inventory listed in `docs/models.md`.
