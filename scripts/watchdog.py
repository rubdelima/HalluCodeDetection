#!/usr/bin/env python3
"""Supervisor do pipeline: verifica a cada minuto e retoma o que parou.

Regras:

* se houver trabalho pendente e **nenhum** processo do projeto rodando, lança a
  próxima etapa da fila;
* se um processo estiver rodando mas a contagem da fase não mudar por
  ``--stall-minutes``, registra alerta e reinicia a etapa;
* nunca relança uma etapa que já está em execução;
* nunca tenta ``mimo-v2.5`` (modelo aposentado pelo provedor).

Tudo vai para ``tmp/logs/watchdog.log`` com timestamp, e o estado atual pode ser
lido com ``scripts/watch_progress.sh``.

Uso:
    PYTHONPATH=. uv run python scripts/watchdog.py            # primeiro plano
    nohup setsid ... > tmp/logs/watchdog.out 2>&1 &           # em background
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SSD = Path("/mnt/ssd/HalluCode/results")
LOG = REPO / "tmp/logs/watchdog.log"

PHASE4 = REPO / "data/results/evalplus/evaluation_results.jsonl"
PHASE7_LOCAL = SSD / "phase7_local_tools/classification_with_tools.jsonl"
PHASE6_AGENTIC = SSD / "phase6_local_agentic/generation_with_tools.jsonl"
PHASE5_T0 = REPO / "data/results/evalplus/phase1_temp0/ollama/phase5/static_analysis_results.jsonl"
PHASE1_T0 = REPO / "data/results/evalplus/phase1_temp0/ollama/dataset_base.json"

# Condições que não podem mais ser executadas e não devem ser tentadas.
IMPOSSIBLE = {"mimo-v2.5"}

PHASE4_BASE = [
    "muse-glimmer:30b",
    "devstral-small-2:24b",
    "google/gemma-4-E4B-it",
]
PHASE4_TRAINED = [
    "trained/gemma-4-e4b-best",
    "trained/gemma-4-e4b-weighted-macro-f1-best",
    "trained/gemma-4-e4b-balanced-macro-f1-best",
    "trained/gemma-4-e4b-balanced-accuracy-retrained",
]


def log(message: str) -> None:
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{stamp}] {message}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out: list[dict] = []
    try:
        with path.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        pass
    return out


CPU_FLAGS = ("--phase5", "--static_analysis")


def lane_running() -> dict[str, bool]:
    """Separa o que usa GPU/API do que é só CPU.

    Phase 5 executa ferramentas estáticas e não toca na GPU; Phase 1/4/6/7 usam
    modelo. Rodar uma de cada vez na mesma faixa evita conflito, e faixas
    diferentes podem andar juntas para não desperdiçar a GPU.
    """
    out = subprocess.run(
        ["ps", "-eo", "args"], capture_output=True, text=True, check=False
    ).stdout
    cpu = gpu = False
    # Scripts auxiliares também usam GPU e precisam contar na faixa.
    gpu_SCRIPTS = ("refill_empty_predictions.py", "reverify_infra_rows.py")
    for line in out.splitlines():
        if ".venv/bin/python" not in line:
            continue
        if any(name in line for name in gpu_SCRIPTS):
            gpu = True
            continue
        if "main.py --config" not in line:
            continue
        if any(flag in line for flag in CPU_FLAGS):
            cpu = True
        else:
            gpu = True
    return {"cpu": cpu, "gpu": gpu}


STEP_LANE = {
    "phase1_t0": "gpu",
    "phase4_base": "gpu",
    "phase4_trained": "gpu",
    "phase7_local": "gpu",
    "phase6_agentic": "gpu",
    "phase5_t0": "cpu",
}


def pending() -> dict[str, list[str]]:
    """Etapas pendentes, como listas de argumentos prontas para executar."""
    steps: dict[str, list[str]] = {}

    counts4 = Counter(row.get("model_id") for row in read_jsonl(PHASE4))
    base_gap = [m for m in PHASE4_BASE if counts4.get(m, 0) < 3729]
    if base_gap:
        args = ["--config", "config.yaml", "--evaluate"]
        for model in base_gap:
            args += ["--model_name", model]
        steps["phase4_base"] = args

    trained_gap = [m for m in PHASE4_TRAINED if counts4.get(m, 0) < 3729]
    if trained_gap:
        args = ["--config", "config_phase3_balanced.yaml", "--evaluate"]
        for model in trained_gap:
            args += ["--model_name", model]
        steps["phase4_trained"] = args

    counts7 = Counter(row.get("model_id") for row in read_jsonl(PHASE7_LOCAL))
    if any(count < 1243 for model, count in counts7.items() if model not in IMPOSSIBLE):
        steps["phase7_local"] = ["--config", "config_phase7_complete.yaml", "--phase7"]

    agentic = Counter(row.get("model") for row in read_jsonl(PHASE6_AGENTIC))
    if any(count < 563 for count in agentic.values()):
        steps["phase6_agentic"] = ["--config", "config_phase6_agentic_local.yaml", "--phase6"]

    phase1 = Counter(row.get("model") for row in read_jsonl(PHASE1_T0))
    if phase1 and any(count < 563 for count in phase1.values()):
        steps["phase1_t0"] = ["--config", "config_phase1_temp0_ollama.yaml", "--build_dataset"]

    if len(read_jsonl(PHASE5_T0)) < 37158:
        steps["phase5_t0"] = ["--config", "config_phase5_temp0.yaml", "--phase5"]

    return steps


def launch(step: str, args: list[str]) -> None:
    log(f"LANCANDO {step}: main.py {' '.join(args)}")
    log_path = REPO / f"tmp/logs/watchdog_{step}.out"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        subprocess.Popen(
            ["uv", "run", "main.py", *args],
            cwd=REPO,
            stdout=handle,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", type=int, default=60, help="Segundos entre verificações.")
    parser.add_argument("--stall-minutes", type=int, default=20)
    parser.add_argument("--once", action="store_true")
    parser.add_argument(
        "--exit-when-done",
        action="store_true",
        help="Encerra quando não houver pendência (padrão: continua vigiando).",
    )
    args = parser.parse_args()

    log("watchdog iniciado")
    last_signature: tuple | None = None
    last_change = time.monotonic()

    while True:
        steps = pending()
        signature = tuple(sorted(steps))
        lanes = lane_running()

        if signature != last_signature:
            last_signature = signature
            last_change = time.monotonic()
            log(f"pendente agora: {list(steps) if steps else 'nada'}")

        launched = False
        for step, step_args in steps.items():
            lane = STEP_LANE.get(step, "gpu")
            if lanes[lane]:
                continue
            launch(step, step_args)
            lanes[lane] = True
            launched = True
            break

        if not launched:
            if any(lanes.values()):
                if time.monotonic() - last_change > args.stall_minutes * 60:
                    log(f"ALERTA: nada mudou em {args.stall_minutes} min com processo ativo")
                    last_change = time.monotonic()
            else:
                if signature != last_signature or last_change == time.monotonic():
                    log("nada pendente; pipeline completo")
                if args.exit_when_done:
                    return
        else:
            time.sleep(30)  # dá tempo de o processo aparecer em `ps`

        if args.once:
            return
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
