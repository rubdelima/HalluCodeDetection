#!/usr/bin/env python3
"""Painel de acompanhamento: o que roda agora e o que falta, modelo a modelo.

Substitui o painel em shell, que listava processos já terminados e escondia as
fases 2 e 5. Este mostra, para cada fase, quanto falta por modelo, e separa
explicitamente o que está em execução do que está concluído.

Uso:
    PYTHONPATH=. uv run python scripts/watch_progress.py
    PYTHONPATH=. uv run python scripts/watch_progress.py --loop
    PYTHONPATH=. uv run python scripts/watch_progress.py --all   # inclui concluídos
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SSD = Path("/mnt/ssd/HalluCode/results")

PHASE1_T0_LOCAL = REPO / "data/results/evalplus/phase1_temp0/ollama/dataset_base.json"
PHASE1_T0_HOSTED = REPO / "data/results/evalplus/phase1_temp0/hosted/dataset_base.json"
JUDGE = REPO / "data/results/evalplus/judge/dataset_judge.jsonl"
PHASE4 = REPO / "data/results/evalplus/evaluation_results.jsonl"
PHASE5 = REPO / "data/results/evalplus/phase5/static_analysis_results.jsonl"
PHASE6_DIRECT = SSD / "phase6_local_tools_legacy_direct/generation_with_tools.jsonl"
PHASE6_AGENTIC = SSD / "phase6_local_agentic/generation_with_tools.jsonl"
PHASE6_HOSTED = REPO / "data/results/evalplus/phase6/generation_with_tools.jsonl"
PHASE7_HOSTED = REPO / "data/results/evalplus/phase7/classification_with_tools.jsonl"
PHASE7_LOCAL = SSD / "phase7_local_tools/classification_with_tools.jsonl"

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
CYAN = "\033[36m"
DIM = "\033[2m"


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows: list[dict] = []
    try:
        with path.open(encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        return []
    return rows


def load(path: Path, model_field: str) -> Counter[str]:
    return Counter(
        str(row.get(model_field) or row.get("model") or "?") for row in read_jsonl(path)
    )


def running() -> list[dict]:
    """Processos ``main.py`` reais, com fase e config inferidos."""
    out = subprocess.run(
        ["ps", "-eo", "pid,etime,args"], capture_output=True, text=True, check=False
    ).stdout
    procs: list[dict] = []
    for line in out.splitlines()[1:]:
        if "main.py" not in line or "watch_progress" in line:
            continue
        if ".venv/bin/python" not in line:
            # o processo `uv run` é só o lançador; o python é o trabalho real
            continue
        parts = line.split(None, 2)
        if len(parts) < 3:
            continue
        pid, etime, args = parts
        config = ""
        match = re.search(r"--config\s+(\S+)", args)
        if match:
            config = match.group(1)
        phase = "?"
        for flag, name in (
            ("--build_dataset", "Phase 1 (geração)"),
            ("--dataset_judge", "Phase 2 (juiz)"),
            ("--evaluate", "Phase 4 (avaliação)"),
            ("--phase5", "Phase 5 (ferramentas)"),
            ("--static_analysis", "Phase 5 (ferramentas)"),
            ("--phase6", "Phase 6 (iterativo)"),
            ("--phase7", "Phase 7 (assistida)"),
            ("--train_model", "Phase 3 (treino)"),
        ):
            if flag in args:
                phase = name
                break
        procs.append({"pid": pid, "etime": etime, "phase": phase, "config": config})
    return procs


def ollama_loaded() -> list[str]:
    try:
        with urllib.request.urlopen("http://localhost:11434/api/ps", timeout=2) as response:
            data = json.load(response)
        return [model["name"] for model in data.get("models", [])]
    except Exception:
        return []


def gpu() -> tuple[str, str]:
    try:
        out = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=memory.used,memory.total,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        used, total, util = [part.strip() for part in out.split(",")]
        return f"{int(used) / 1024:.1f}/{int(total) / 1024:.0f} GB", f"{util}%"
    except Exception:
        return "n/a", "n/a"


def is_blank(value: object) -> bool:
    """``predicted_levels`` é lista; os campos de código são strings."""
    if isinstance(value, list):
        return not value
    return not (value or "").strip()


def bar(done: int, total: int, width: int = 20) -> str:
    if total <= 0:
        return ""
    filled = int(width * min(done / total, 1.0))
    return f"[{'█' * filled}{'·' * (width - filled)}]"


def render(show_all: bool) -> None:
    os.system("clear")
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"{BOLD}HalluCodeDetection — {now}{RESET}")

    gpu_mem, gpu_util = gpu()
    loaded = ollama_loaded()
    print(
        f"{DIM}GPU {gpu_mem} ({gpu_util})  ·  Ollama: "
        f"{', '.join(loaded) if loaded else 'nenhum modelo carregado'}{RESET}"
    )
    print()

    procs = running()
    print(f"{BOLD}{CYAN}EM EXECUÇÃO{RESET}")
    if not procs:
        print(f"  {DIM}(nada rodando){RESET}")
    for proc in procs:
        # Fase 5 não usa modelo; mostrar o nome do Ollama ali confunde.
        uses_model = any(tag in proc["phase"] for tag in ("Phase 1", "Phase 3", "Phase 4", "Phase 6", "Phase 7"))
        model_hint = f"  modelo: {loaded[0]}" if (loaded and uses_model) else ""
        print(
            f"  {BOLD}{proc['phase']:<24}{RESET} pid {proc['pid']:<8} {proc['etime']:>8}"
            f"  {DIM}{proc['config']}{RESET}{model_hint}"
        )
    print()

    phases: list[tuple[str, Path, str, int, str]] = [
        ("Phase 1 · T=0.0 Ollama", PHASE1_T0_LOCAL, "model", 563, "code"),
        ("Phase 1 · T=0.0 hospedados", PHASE1_T0_HOSTED, "model", 563, "code"),
        ("Phase 2 · juiz", JUDGE, "judge_model", 6193, None),
        ("Phase 4 · avaliação", PHASE4, "model_id", 3729, "predicted_levels"),
        ("Phase 6 · direto", PHASE6_DIRECT, "model", 563, "final_code"),
        ("Phase 6 · agentic", PHASE6_AGENTIC, "model", 563, "final_code"),
        ("Phase 6 · hospedados", PHASE6_HOSTED, "model", 563, "final_code"),
        ("Phase 7 · hospedados", PHASE7_HOSTED, "model_id", 1243, "predicted_levels"),
        ("Phase 7 · locais", PHASE7_LOCAL, "model_id", 1243, "predicted_levels"),
    ]

    missing_lines: list[str] = []
    done_lines: list[str] = []

    for label, path, field, target, required in phases:
        counts = load(path, field)
        if not counts:
            missing_lines.append(f"  {YELLOW}{label:<26}{RESET} sem dados em {path.name}")
            continue
        gaps = {
            model: target - count
            for model, count in counts.items()
            if target - count > 0
        }
        total_done = sum(min(count, target) for count in counts.values())
        total_target = target * len(counts)
        if not gaps:
            done_lines.append(
                f"  {GREEN}{label:<26} {total_done:>6}/{total_target:<6} "
                f"{len(counts)} modelos ✓{RESET}"
            )
            continue
        # A avaliação grava em lotes (checkpoint_interval), então o arquivo
        # pode ficar minutos sem mudar enquanto o processo está trabalhando.
        # Só faz sentido alarmar quando não há processo ativo.
        freshness = ""
        if not procs:
            try:
                age = (time.time() - path.stat().st_mtime) / 60
                if age >= 5:
                    freshness = f"{YELLOW}parado há {age:.0f} min{RESET}"
            except OSError:
                freshness = ""
        head = (
            f"  {YELLOW}{label:<26}{RESET} {bar(total_done, total_target)} "
            f"{total_done}/{total_target} · {len(gaps)} de {len(counts)} incompletos {freshness}"
        )
        missing_lines.append(head)
        for model, gap in sorted(gaps.items(), key=lambda kv: -kv[1]):
            note = ""
            if model == "mimo-v2.5":
                note = f" {RED}[impossível: modelo aposentado]{RESET}"
            missing_lines.append(f"      {model:<50} faltam {gap:>4}{note}")
        if required:
            empty = sum(1 for row in read_jsonl(path) if is_blank(row.get(required)))
            if empty:
                missing_lines.append(
                    f"      {DIM}vazios/ilegíveis neste arquivo: {empty}{RESET}"
                )

    print(f"{BOLD}{CYAN}FALTA{RESET}")
    if missing_lines:
        print("\n".join(missing_lines))
    else:
        print(f"  {GREEN}nada pendente{RESET}")
    print()

    # Phase 5 é por ferramenta, não por modelo.
    tool_counts = Counter(
        str(row.get("tool")) for row in read_jsonl(PHASE5)
    )
    print(f"{BOLD}{CYAN}PHASE 5 · ferramentas (corpus T=1.0){RESET}")
    if tool_counts:
        parts = [f"{tool}={count}" for tool, count in sorted(tool_counts.items())]
        complete = all(count >= 6193 for count in tool_counts.values())
        mark = f"{GREEN}✓{RESET}" if complete else f"{YELLOW}parcial{RESET}"
        print(f"  {' · '.join(parts)}  {mark}")
    else:
        print("  sem dados")
    print()

    if show_all and done_lines:
        print(f"{BOLD}{CYAN}CONCLUÍDO{RESET}")
        print("\n".join(done_lines))
        print()
    elif done_lines:
        print(f"{DIM}{len(done_lines)} fases concluídas (use --all para listar){RESET}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--loop", action="store_true", help="Atualiza a cada 15 s.")
    parser.add_argument("--all", action="store_true", help="Lista também o que concluiu.")
    parser.add_argument("--interval", type=int, default=15)
    args = parser.parse_args()
    if not args.loop:
        render(args.all)
        return
    try:
        while True:
            render(args.all)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
