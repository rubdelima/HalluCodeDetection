"""Self-contained runtime paths for the HalluCodeDetection detector run.

Adapted from ``scenarioshallucination/article/helpers/environment.py``.  The
upstream detector sources are copied verbatim under ``fontes/``; this module
only redirects application caches into ``verificadores/.runtime`` and keeps
every run offline after the models have been fetched once.

Nothing here writes to the HalluCodeDetection project packages, configuration,
data or manuscript.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parent
VERIFICADORES = CORE.parent
RUNTIME = VERIFICADORES / '.runtime'
SOURCES = CORE / 'fontes'
REPORTS = CORE / 'relatorios'
CHUNKS = RUNTIME / 'chunks'

HF_HOME = RUNTIME / 'hf-cache'
HF_HUB_CACHE = HF_HOME / 'hub'
AITEXTJURY_HOME = RUNTIME / 'aitextjury'

# Revisions observed in the local Hub cache; also recorded in
# ``.runtime/chunks/source-map.json`` provenance for the manuscript text.
MODEL_REVISIONS = {
    'openai-community/gpt2': '607a30d783dfa663caf39e06633721c8d4cfcd7e',
    'desklib/ai-text-detector-v1.01': '5fdea974cd4287c61674951ec78803aa274e2fb7',
    'Qwen/Qwen2.5-1.5B-Instruct': '989aa7980e4cf806f80c7fef2b1adb7bc71aa306',
    'Qwen/Qwen2.5-1.5B': '8faed761d45a263340a0528343f099c05c9a4323',
}


def enable(offline: bool = True) -> None:
    """Prepend the pinned sources to ``sys.path`` and point caches at .runtime."""
    paths = [SOURCES / 'aitextjury' / 'apps' / 'api',
             SOURCES / 'clarity' / 'src',
             SOURCES / 'ai-detect']
    sys.path[:0] = [str(p) for p in paths]

    HF_HOME.mkdir(parents=True, exist_ok=True)
    HF_HUB_CACHE.mkdir(parents=True, exist_ok=True)
    AITEXTJURY_HOME.mkdir(parents=True, exist_ok=True)

    os.environ['HF_HOME'] = str(HF_HOME)
    os.environ['HF_HUB_CACHE'] = str(HF_HUB_CACHE)
    os.environ['AITEXTJURY_HOME'] = str(AITEXTJURY_HOME)
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    os.environ['HF_HUB_DISABLE_XET'] = '1'
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    os.environ['OMP_NUM_THREADS'] = '4'
    os.environ['MKL_NUM_THREADS'] = '4'
    if offline:
        os.environ['HF_HUB_OFFLINE'] = '1'
        os.environ['TRANSFORMERS_OFFLINE'] = '1'
    else:
        os.environ.pop('HF_HUB_OFFLINE', None)
        os.environ.pop('TRANSFORMERS_OFFLINE', None)


def model_path(model_id: str) -> Path:
    """Resolve a pinned Hub snapshot from the local cache (never the network)."""
    revision = MODEL_REVISIONS.get(model_id)
    if revision is None:
        raise KeyError(f'No pinned revision for {model_id!r}')
    path = HF_HUB_CACHE / ('models--' + model_id.replace('/', '--')) / 'snapshots' / revision
    if not path.is_dir():
        raise FileNotFoundError(
            f'Model not present in local cache: {model_id} @ {revision}; '
            f'expected {path}')
    return path.resolve()


def model_snapshot_info() -> dict:
    out = {}
    for model_id, revision in MODEL_REVISIONS.items():
        path = HF_HUB_CACHE / ('models--' + model_id.replace('/', '--')) / 'snapshots' / revision
        out[model_id] = {'revision': revision, 'path': str(path), 'present': path.is_dir()}
    return out


def read_manifest(path: Path | None = None) -> dict:
    path = path or (CHUNKS / 'source-map.json')
    return json.loads(Path(path).read_text(encoding='utf-8'))
