#!/usr/bin/env bash
# Wrapper do painel em Python. Mantido para não quebrar o hábito de uso.
#   scripts/watch_progress.sh            -> foto do estado
#   scripts/watch_progress.sh --loop     -> atualiza a cada 15 s
#   scripts/watch_progress.sh --all      -> inclui as fases concluídas
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
exec env PYTHONPATH=. uv run python scripts/watch_progress.py "$@"
