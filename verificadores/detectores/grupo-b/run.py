#!/usr/bin/env python
"""Roda os detectores do grupo B (ConPara, DetectorScope, WaveDetect) sobre os
chunks de prosa do manuscrito, com CUDA como primeira opcao e fallback
explicito e registrado.

Uso
---
  python run.py --detector conpara       --chunks <chunks.json> --out <dir|arquivo.json>
  python run.py --detector detectorscope --chunks <chunks.json> --out <dir|arquivo.json>
  python run.py --detector wavedetect    --chunks <chunks.json> --out <dir|arquivo.json>
  python run.py --summarize --out resumo.json --relatorios <dir>

`--out` aceita:
  * um diretorio  -> grava `<out>/<detector>/<timestamp>.json` (convencao de
    `verificadores/.runtime/relatorios/<id>/<timestamp>.json`);
  * um caminho .json -> grava exatamente ali.

Nada aqui prova autoria: os escores sao diagnosticos nao calibrados.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent.parent / ".runtime"          # verificadores/.runtime
REPOS = HERE / "repos"
DEFAULT_CHUNKS = RUNTIME / "chunks" / "chunks.json"
DEFAULT_RELATORIOS = RUNTIME / "relatorios"
HF_HOME = RUNTIME / "hf-cache"
HUB_CACHE = HF_HOME / "hub"

DETECTORS = ("conpara", "detectorscope", "wavedetect")

# Modelos no cache local (HF_HOME/hub).
MODELS = {
    "conpara": {
        "repo": "SES-Lab-OTH/deberta-conpara",
        "artifact": "rawguard.pt",
        "label": "SES-Lab-OTH/deberta-conpara (rawguard.pt)",
    },
    "detectorscope": {
        "repo": "liamdugan/detector-scope-peer-review-gpt4o",
        "artifact": "features.jsonl",
        "label": "liamdugan/detector-scope-peer-review-gpt4o",
    },
    "wavedetect": {
        "repo": "KaitongQin/WaveDetect",
        "artifact": "wavedetect_all.bin",
        "label": "KaitongQin/WaveDetect",
    },
}

WARNING = (
    "Escores de detector sao diagnosticos nao calibrados, nunca prova de autoria. "
    "Um escore alto significa apenas que a saida do classificador se aproxima da "
    "classe 'maquina' neste trecho; nao estabelece quem escreveu o texto."
)

N_TOP_FEATURES = 8   # features do DetectorScope guardadas por chunk


# --------------------------------------------------------------------------
# utilitarios
# --------------------------------------------------------------------------
def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def prepare_env(allow_download: bool) -> dict:
    """Fixa HF_HOME/cache local antes de importar transformers/torch."""
    os.environ.setdefault("HF_HOME", str(HF_HOME))
    os.environ.setdefault("HF_HUB_CACHE", str(HUB_CACHE))
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    # Caches de compilacao do torch: fora do diretorio versionado.
    os.environ.setdefault("TORCHINDUCTOR_CACHE_DIR", str(RUNTIME / "torchinductor"))
    os.environ.setdefault("TRITON_CACHE_DIR", str(RUNTIME / "triton-cache"))
    if allow_download:
        os.environ.pop("HF_HUB_OFFLINE", None)
        os.environ.pop("TRANSFORMERS_OFFLINE", None)
    else:
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
    return {
        "HF_HOME": os.environ["HF_HOME"],
        "HF_HUB_CACHE": os.environ["HF_HUB_CACHE"],
        "offline": not allow_download,
    }


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_artifacts(paths: list[Path], budget_bytes: int = 64 << 20) -> dict:
    """sha256 dos arquivos pequenos + manifesto (nome, tamanho) dos grandes.

    Pesos com mais de `budget_bytes` entram no manifesto por tamanho, sem
    hash completo, para nao gastar minutos em 10 GB de shards; o
    `manifest_sha256` amarra a lista inteira.
    """
    manifest = hashlib.sha256()
    files = []
    for path in paths:
        if not path.exists():
            continue
        size = path.stat().st_size
        digest = sha256_file(path) if size <= budget_bytes else None
        files.append({
            "path": str(path),
            "size": size,
            "sha256": digest,
            "hashed_in_full": digest is not None,
        })
        manifest.update(f"{path.name}\t{size}\t{digest or ''}\n".encode("utf-8"))
    return {"manifest_sha256": manifest.hexdigest(), "files": files}


def repo_cache_dir(repo: str) -> Path:
    return HUB_CACHE / ("models--" + repo.replace("/", "--"))


def resolve_snapshot(detector: str, explicit: str | None) -> Path:
    """Diretorio do snapshot local (ou o caminho passado em --model)."""
    spec = MODELS[detector]
    if explicit:
        path = Path(explicit).expanduser()
        if path.is_file():            # rawguard.pt apontado diretamente
            return path.parent
        if not path.is_dir():
            raise FileNotFoundError(f"--model nao existe: {path}")
        return path
    base = repo_cache_dir(spec["repo"]) / "snapshots"
    if not base.is_dir():
        raise FileNotFoundError(
            f"cache HF ausente para {spec['repo']}: {base}"
        )
    candidates = [
        d for d in sorted(base.iterdir())
        if d.is_dir() and (d / spec["artifact"]).exists()
    ]
    if not candidates:
        raise FileNotFoundError(
            f"nenhum snapshot com {spec['artifact']} em {base}"
        )
    ref = repo_cache_dir(spec["repo"]) / "refs" / "main"
    if ref.is_file():
        wanted = ref.read_text(encoding="utf-8").strip()
        for cand in candidates:
            if cand.name == wanted:
                return cand
    return candidates[-1]


def load_chunks(path: Path, limit: int = 0) -> list[dict]:
    chunks = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(chunks, list):
        raise ValueError(f"{path} nao contem uma lista de chunks")
    return chunks[:limit] if limit and limit > 0 else chunks


def free_memory(torch, device: str) -> None:
    gc.collect()
    if device == "cuda" and torch.cuda.is_available():
        torch.cuda.empty_cache()
        try:
            torch.cuda.ipc_collect()
        except Exception:  # noqa: BLE001 - best effort
            pass


def is_oom(exc: BaseException) -> bool:
    text = f"{type(exc).__name__}: {exc}".lower()
    return "out of memory" in text or "cuda error" in text and "memory" in text


# --------------------------------------------------------------------------
# device / VRAM
# --------------------------------------------------------------------------
def resolve_device(requested: str, torch) -> dict:
    """Cadeia de device explicita: pedido -> cuda (com probe) -> cpu."""
    info = {"requested": requested, "attempts": []}
    if requested == "cpu":
        info.update(device="cpu", reason="pedido explicito (--device cpu)")
        return info
    if not torch.cuda.is_available():
        info.update(
            device="cpu",
            reason=(
                "torch.cuda.is_available()=False "
                f"(torch {torch.__version__}, build cuda {torch.version.cuda})"
            ),
        )
        return info
    try:
        probe = torch.zeros(1, device="cuda")
        probe.add_(1.0).item()
        del probe
        info["attempts"].append({"device": "cuda", "status": "ok"})
        info.update(device="cuda", reason="CUDA disponivel; probe de alocacao ok")
    except Exception as exc:  # noqa: BLE001
        info["attempts"].append({
            "device": "cuda", "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
        })
        info.update(device="cpu", reason=f"probe CUDA falhou: {type(exc).__name__}: {exc}")
    return info


def gpu_info(torch) -> dict:
    if not torch.cuda.is_available():
        return {"gpu": None, "gpu_total_mb": None, "gpu_compute_capability": None}
    props = torch.cuda.get_device_properties(0)
    return {
        "gpu": props.name,
        "gpu_total_mb": round(props.total_memory / 2 ** 20, 2),
        "gpu_compute_capability": f"{props.major}.{props.minor}",
    }


class Vram:
    """Pico de VRAM alocada/reservada desde o ultimo reset."""

    def __init__(self, torch, device: str):
        self.torch = torch
        self.device = device

    def reset(self) -> None:
        if self.device == "cuda":
            self.torch.cuda.reset_peak_memory_stats(0)
            self.torch.cuda.empty_cache()

    def peak(self) -> tuple[float | None, float | None]:
        if self.device != "cuda":
            return (None, None)
        return (
            round(self.torch.cuda.max_memory_allocated(0) / 2 ** 20, 2),
            round(self.torch.cuda.max_memory_reserved(0) / 2 ** 20, 2),
        )


def params_device(nn_module) -> str | None:
    for param in nn_module.parameters():
        return param.device.type
    return None


# --------------------------------------------------------------------------
# deteccao por detector
# --------------------------------------------------------------------------
def run_conpara(args, chunks: list[dict], dev: dict, torch) -> dict:
    sys.path.insert(0, str(REPOS / "deberta-conpara" / "src"))
    from conpara import ConPara  # type: ignore  # noqa: PLC0415

    snapshot = resolve_snapshot("conpara", args.model)
    ckpt = snapshot / "rawguard.pt"
    if not ckpt.is_file():
        raise FileNotFoundError(f"rawguard.pt nao encontrado em {snapshot}")

    vram = Vram(torch, dev["device"])
    vram.reset()
    started = time.perf_counter()

    det = None
    attempts: list[dict] = []
    # DeBERTa-v3-large: tokenizer.json nao esta no cache; fast tenta converter o
    # spm.model, slow le o sentencepiece direto. Registra qual funcionou.
    for use_fast in ([True, False] if dev["device"] == "cuda" else [False, True]):
        try:
            det = ConPara.from_pretrained(
                path=str(ckpt), device=dev["device"], use_fast_tokenizer=use_fast
            )
            attempts.append({"use_fast_tokenizer": use_fast, "status": "ok"})
            break
        except Exception as exc:  # noqa: BLE001
            attempts.append({
                "use_fast_tokenizer": use_fast, "status": "error",
                "error": f"{type(exc).__name__}: {exc}",
            })
            free_memory(torch, dev["device"])
    if det is None:
        raise RuntimeError(
            "ConPara nao carregou. Tentativas: "
            + json.dumps(attempts, ensure_ascii=False)
        )

    load_s = time.perf_counter() - started
    texts = [chunk["text"] for chunk in chunks]

    t0 = time.perf_counter()
    scores = [float(s) for s in det.score(texts, batch_size=args.batch_size)]
    score_s = time.perf_counter() - t0

    t0 = time.perf_counter()
    flags = [bool(f) for f in det.predict(texts)]
    predict_s = time.perf_counter() - t0

    bands = None
    band_s = None
    if args.bands:
        t0 = time.perf_counter()
        bands = list(det.band(texts))
        band_s = time.perf_counter() - t0

    threshold = float(det.threshold)
    # `predict` re-pontua internamente; conferir contra `score` detecta divergencia
    # entre as duas chamadas em vez de mascara-la.
    recomputed = [bool(s > threshold) for s in scores]
    mismatches = sum(1 for a, b in zip(flags, recomputed) if a != b)

    records = []
    for idx, chunk in enumerate(chunks):
        tokens = None
        if det.tokenizer is not None:
            try:
                tokens = len(det.tokenizer.encode(chunk["text"], truncation=True, max_length=512))
            except Exception:  # noqa: BLE001
                tokens = None
        record = {
            "id": chunk.get("id"),
            "source": chunk.get("source"),
            "line": chunk.get("line"),
            "section": chunk.get("section"),
            "n_chars": len(chunk["text"]),
            "tokens": tokens,
            "score": scores[idx],
            "flag": flags[idx],
            "label": "ai" if flags[idx] else "human",
            "threshold": threshold,
            "margin_over_threshold": round(scores[idx] - threshold, 6),
        }
        if bands is not None:
            record["band"] = bands[idx]
        records.append(record)

    peak_alloc, peak_reserved = vram.peak()
    total_s = time.perf_counter() - started
    report = {
        "detector": "conpara",
        "model_id": MODELS["conpara"]["label"],
        "model_path": str(ckpt),
        "load_seconds": round(load_s, 3),
        "score_seconds": round(score_s, 3),
        "predict_seconds": round(predict_s, 3),
        "band_seconds": round(band_s, 3) if band_s is not None else None,
        "seconds_per_chunk": round(score_s / max(len(records), 1), 4),
        "threshold_used": threshold,
        "threshold_source": "checkpoint (threshold_margin)",
        "ai_score_definition": (
            "margem de logito logit[ai]-logit[humano]; sem limite superior e nao "
            "calibrada. `label` usa o threshold do checkpoint; chunks_ge_0_5 "
            "existe apenas para comparacao de escala com os demais detectores."
        ),
        "predict_score_mismatches": mismatches,
        "tokenizer_attempts": attempts,
        "dtype": "float32",
    }
    report.update({
        "peak_vram_mb": peak_alloc,
        "peak_vram_reserved_mb": peak_reserved,
        "total_seconds": round(total_s, 3),
        "chunks": records,
    })
    if mismatches:
        report["warning_predict_mismatch"] = (
            f"{mismatches} chunks em que predict() e score()>threshold divergiram"
        )
    return report


def run_detectorscope(args, chunks: list[dict], dev: dict, torch) -> dict:
    sys.path.insert(0, str(REPOS / "detectorscope"))
    from detectorscope import AuditableDetector  # type: ignore  # noqa: PLC0415

    snapshot = resolve_snapshot("detectorscope", args.model)
    cfg = json.loads((snapshot / "config.json").read_text(encoding="utf-8"))
    base_kwargs = {
        "base_model": None,
        "hook_points": cfg.get("hook_points"),
        "head": cfg.get("head", "logreg"),
        "tau": float(cfg.get("tau", 0.85)),
    }

    vram = Vram(torch, dev["device"])
    vram.reset()
    started = time.perf_counter()

    if args.dtype:
        dtypes = [args.dtype]
    else:
        # Gemma-2-2B em fp32 ocupa ~10,4 GB; bf16/fp16 cabem em 16 GB.
        dtypes = ["bfloat16", "float16", None] if dev["device"] == "cuda" else ["float32"]

    attempts: list[dict] = []
    det = None
    dtype_used = None
    extractor_device = None
    for dtype in dtypes:
        label = dtype or "checkpoint (float32)"
        try:
            det = AuditableDetector.from_pretrained(str(snapshot), **base_kwargs, torch_dtype=dtype)
            dtype_used = label
            extractor_device = params_device(det.extractor.model) if det.extractor else None
            attempts.append({"device": dev["device"], "dtype": label, "status": "ok",
                             "extractor_device": extractor_device})
            break
        except Exception as exc:  # noqa: BLE001
            attempts.append({
                "device": dev["device"], "dtype": label, "status": "error",
                "oom": is_oom(exc),
                "error": f"{type(exc).__name__}: {exc}"[:500],
            })
            det = None
            free_memory(torch, dev["device"])

    if det is None and dev["device"] == "cuda" and args.device != "cpu":
        # O HFExtractor escolhe o device por torch.cuda.is_available() e faz
        # `.to(device)`; nao aceita device_map. Para cair em CPU de verdade e
        # preciso faze-lo acreditar que nao ha CUDA antes do load.
        attempts.append({
            "device": "cpu", "dtype": "float32", "status": "retry",
            "reason": "GPU esgotada em todos os dtypes; forçando CPU "
                      "(torch.cuda.is_available=False so durante o load)",
        })
        original_is_available = torch.cuda.is_available
        torch.cuda.is_available = lambda: False  # type: ignore[assignment]
        try:
            dev = dict(dev)
            dev["device"] = "cpu"
            dev["reason"] = "fallback CPU: todos os dtypes em CUDA falharam (OOM)"
            vram = Vram(torch, "cpu")
            vram.reset()
            det = AuditableDetector.from_pretrained(str(snapshot), **base_kwargs,
                                                   torch_dtype="float32")
            dtype_used = "float32"
            extractor_device = params_device(det.extractor.model) if det.extractor else None
            attempts.append({"device": "cpu", "dtype": "float32", "status": "ok",
                             "extractor_device": extractor_device})
        except Exception as exc:  # noqa: BLE001
            attempts.append({"device": "cpu", "dtype": "float32", "status": "error",
                             "error": f"{type(exc).__name__}: {exc}"[:500]})
            raise
        finally:
            torch.cuda.is_available = original_is_available  # type: ignore[assignment]

    if det is None:
        raise RuntimeError(
            "DetectorScope nao carregou. Tentativas: "
            + json.dumps(attempts, ensure_ascii=False)[:2000]
        )

    load_s = time.perf_counter() - started

    t0 = time.perf_counter()
    records = []
    for chunk in chunks:
        detection = det(chunk["text"])
        features = [
            {
                "id": int(feat.id),
                "importance": round(float(feat.importance), 6),
                "description": (feat.description or "")[:200] or None,
            }
            for feat in detection.features[:N_TOP_FEATURES]
        ]
        records.append({
            "id": chunk.get("id"),
            "source": chunk.get("source"),
            "line": chunk.get("line"),
            "section": chunk.get("section"),
            "n_chars": len(chunk["text"]),
            "score": float(detection.logit),
            "p_ai": float(detection.p_ai),
            "label": detection.label,
            "flag": detection.label == "ai",
            "logit": float(detection.logit),
            "bias": float(detection.bias),
            "residual": float(detection.residual),
            "n_features": len(detection.features),
            "features": features,
        })
    score_s = time.perf_counter() - t0

    peak_alloc, peak_reserved = vram.peak()
    total_s = time.perf_counter() - started
    head = base_kwargs["head"]
    tau = base_kwargs["tau"]
    report = {
        "detector": "detectorscope",
        "model_id": MODELS["detectorscope"]["label"],
        "model_path": str(snapshot),
        "load_seconds": round(load_s, 3),
        "score_seconds": round(score_s, 3),
        "seconds_per_chunk": round(score_s / max(len(records), 1), 4),
        "threshold_used": None,
        "head": head,
        "tau": tau,
        "hook_points": base_kwargs["hook_points"],
        "ai_score_definition": (
            "P(ai)=sigmoid(logit) do head logistico sobre features SAE "
            f"({head}, tau={tau}); `score`=logit (log-odds de IA). "
            "`label` usa o threshold do head (logit > threshold => 'ai')."
        ),
        "dtype": dtype_used,
        "extractor_device": extractor_device,
        "feature_snippet": N_TOP_FEATURES,
        "attempts": attempts,
    }
    report.update({
        "peak_vram_mb": peak_alloc,
        "peak_vram_reserved_mb": peak_reserved,
        "total_seconds": round(total_s, 3),
        "chunks": records,
    })
    if extractor_device != dev["device"]:
        report["warning_device_mismatch"] = (
            f"extractor em {extractor_device}, device do relatorio {dev['device']}"
        )
    return report, dev


def run_wavedetect(args, chunks: list[dict], dev: dict, torch) -> dict:
    snapshot = resolve_snapshot("wavedetect", args.model)
    sys.path.insert(0, str(snapshot))
    from wavedetect_hf import WaveDetectPredictor  # type: ignore  # noqa: PLC0415

    vram = Vram(torch, dev["device"])
    vram.reset()
    started = time.perf_counter()
    predictor = WaveDetectPredictor(model_dir=str(snapshot), device=dev["device"])
    load_s = time.perf_counter() - started
    qwen_dev = params_device(predictor.model.qwen_model)
    base_cfg = json.loads((snapshot / "config.json").read_text(encoding="utf-8"))
    base_hidden = base_cfg.get("hidden_size")
    base_layers = base_cfg.get("num_hidden_layers")

    t0 = time.perf_counter()
    records = []
    for chunk in chunks:
        result = predictor.predict(chunk["text"])
        score = float(result["ai_score"])
        records.append({
            "id": chunk.get("id"),
            "source": chunk.get("source"),
            "line": chunk.get("line"),
            "section": chunk.get("section"),
            "n_chars": len(chunk["text"]),
            "score": score,
            "p_ai": score,
            "ai_score": score,
            "label": result["label_name"],
            "flag": bool(result["label"]),
        })
    score_s = time.perf_counter() - t0

    peak_alloc, peak_reserved = vram.peak()
    total_s = time.perf_counter() - started
    report = {
        "detector": "wavedetect",
        "model_id": MODELS["wavedetect"]["label"],
        "model_path": str(snapshot),
        "load_seconds": round(load_s, 3),
        "score_seconds": round(score_s, 3),
        "seconds_per_chunk": round(score_s / max(len(records), 1), 4),
        "threshold_used": 0.5,
        "threshold_source": "WaveDetectPredictor.predict (label = ai_score >= 0.5)",
        "ai_score_definition": (
            "softmax(logits)[ai] do classificador wavelet+CNN sobre as "
            "probabilidades de token do LM causal embutido (config do snapshot: "
            f"qwen2, hidden_size={base_hidden}, num_hidden_layers={base_layers}); "
            "0.5 e o corte do proprio predictor."
        ),
        "max_length": predictor.max_length,
        "base_lm_config": {
            "model_type": base_cfg.get("model_type"),
            "hidden_size": base_hidden,
            "num_hidden_layers": base_layers,
            "vocab_size": base_cfg.get("vocab_size"),
        },
        "dtype": "bfloat16" if (torch.cuda.is_available() and predictor.device.type == "cuda")
                 else "float32",
        "extractor_device": qwen_dev,
    }
    report.update({
        "peak_vram_mb": peak_alloc,
        "peak_vram_reserved_mb": peak_reserved,
        "total_seconds": round(total_s, 3),
        "chunks": records,
    })
    if qwen_dev != dev["device"]:
        report["warning_device_mismatch"] = (
            f"Qwen embutido em {qwen_dev}, device do relatorio {dev['device']}"
        )
    return report


RUNNERS = {
    "conpara": run_conpara,
    "detectorscope": run_detectorscope,
    "wavedetect": run_wavedetect,
}

MODEL_ARTIFACTS = {
    "conpara": lambda snap: [snap / "rawguard.pt"],
    "detectorscope": lambda snap: sorted(
        p for p in [
            snap / "config.json",
            snap / "features.jsonl",
            snap / "model.safetensors",
            snap / "extractor" / "config.json",
            snap / "extractor" / "model.safetensors.index.json",
            snap / f"heads/{json.loads((snap / 'config.json').read_text(encoding='utf-8')).get('head', 'logreg')}"
                   f"_tau{float(json.loads((snap / 'config.json').read_text(encoding='utf-8')).get('tau', 0.85)):.2f}.safetensors",
        ] + sorted((snap / "extractor").glob("model-*.safetensors"))
    ),
    "wavedetect": lambda snap: [
        snap / "wavedetect_all.bin",
        snap / "config.json",
        snap / "wavedetect_hf.py",
    ],
}


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def report_path(out_arg: str, detector: str, stamp: str) -> Path:
    out = Path(out_arg)
    if out.suffix.lower() == ".json":
        out.parent.mkdir(parents=True, exist_ok=True)
        return out
    out = out / detector
    out.mkdir(parents=True, exist_ok=True)
    return out / f"{stamp}.json"


def score_run(args) -> int:
    env = prepare_env(args.allow_download)
    import torch  # noqa: PLC0415 - depois do env
    import transformers  # noqa: PLC0415

    chunks_path = Path(args.chunks)
    if not chunks_path.is_file():
        raise SystemExit(f"--chunks nao existe: {chunks_path}")
    chunks = load_chunks(chunks_path, args.limit)
    if not chunks:
        raise SystemExit("nenhum chunk carregado")

    dev = resolve_device(args.device, torch)
    gpu = gpu_info(torch)

    started = time.perf_counter()
    runner = RUNNERS[args.detector]
    outcome = runner(args, chunks, dev, torch)
    if isinstance(outcome, tuple):
        report, dev = outcome
    else:
        report = outcome
    wall_s = time.perf_counter() - started

    snapshot = Path(report["model_path"])
    if snapshot.is_file():
        snapshot = snapshot.parent
    artifacts = hash_artifacts(MODEL_ARTIFACTS[args.detector](snapshot))

    texts_sha = sha256_text("\n".join(chunk["text"] for chunk in chunks))
    report.update({
        "run_id": f"{args.detector}-{utc_stamp()}",
        "generated_at": utc_iso(),
        "chunks_file": str(chunks_path),
        "chunks_sha256": sha256_file(chunks_path),
        "text_sha256": texts_sha,
        "n_chunks": len(chunks),
        "n_chars_total": sum(len(chunk["text"]) for chunk in chunks),
        "limit": args.limit or None,
        "device": dev["device"],
        "device_requested": dev["requested"],
        "device_reason": dev["reason"],
        "device_attempts": dev.get("attempts", []),
        "gpu": gpu["gpu"],
        "gpu_total_mb": gpu["gpu_total_mb"],
        "gpu_compute_capability": gpu["gpu_compute_capability"],
        "gpu_verified": (
            dev["device"] == "cuda"
            and report.get("extractor_device") in (None, "cuda", "meta")
            and not (report.get("dtype") is None)
        ),
        "torch_version": torch.__version__,
        "cuda_version": torch.version.cuda,
        "transformers_version": transformers.__version__,
        "env": env,
        "model_artifacts": artifacts,
        "wall_seconds": round(wall_s, 3),
        "warning": WARNING,
    })

    output = report_path(args.out, args.detector, utc_stamp())
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    summary = {
        key: report.get(key) for key in (
            "detector", "device", "gpu", "gpu_verified", "peak_vram_mb",
            "n_chunks", "load_seconds", "wall_seconds", "dtype", "threshold_used",
        )
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    flags = sum(1 for rec in report["chunks"] if rec.get("flag"))
    print(f"chunks: {report['n_chunks']}  flags: {flags}  report: {output}")
    return 0


# --------------------------------------------------------------------------
# resumo
# --------------------------------------------------------------------------
# Campo com a escala "tipo probabilidade" de cada detector: e sobre ele que
# `chunks_ge_0_5` e `mean_ai_score` sao calculados, para o resumo nao somar
# escalas diferentes (margem de logito, P(ai), softmax).
PROB_FIELD = {
    "conpara": ("score", "margem de logito (sem limite; nao e probabilidade)"),
    "detectorscope": ("p_ai", "P(ai)=sigmoid(logit) do head"),
    "wavedetect": ("ai_score", "softmax(logits)[ai]"),
}


def summarize(out_path: Path, relatorios: Path) -> int:
    entries = []
    reports = sorted(relatorios.glob("*/*.json"), key=lambda p: p.stat().st_mtime)
    by_detector: dict[str, Path] = {}
    for report in reports:
        det = report.parent.name
        if det in DETECTORS:
            by_detector[det] = report  # o mais recente vence

    for det in DETECTORS:
        path = by_detector.get(det)
        if path is None:
            entries.append({
                "detector": det,
                "status": "sem_relatorio",
                "report": None,
            })
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        chunks = payload.get("chunks", [])
        raw_scores = [float(rec["score"]) for rec in chunks if rec.get("score") is not None]
        field, field_note = PROB_FIELD[det]
        prob_scores = [
            float(rec[field]) for rec in chunks if rec.get(field) is not None
        ]
        flags = [rec for rec in chunks if rec.get("flag")]
        ge_05 = [rec for rec in chunks if rec.get(field, None) is not None
                 and float(rec[field]) >= 0.5]
        entries.append({
            "detector": det,
            "status": "ok",
            "report": str(path),
            "model_id": payload.get("model_id"),
            "device": payload.get("device"),
            "device_reason": payload.get("device_reason"),
            "gpu": payload.get("gpu"),
            "gpu_verified": payload.get("gpu_verified"),
            "peak_vram_mb": payload.get("peak_vram_mb"),
            "peak_vram_reserved_mb": payload.get("peak_vram_reserved_mb"),
            "load_seconds": payload.get("load_seconds"),
            "score_seconds": payload.get("score_seconds"),
            "elapsed_s": payload.get("wall_seconds"),
            "seconds_per_chunk": payload.get("seconds_per_chunk"),
            "dtype": payload.get("dtype"),
            "chunks": len(chunks),
            "chunks_native_flags": len(flags),
            "frac_native_flags": round(len(flags) / len(chunks), 4) if chunks else None,
            "ai_score_field": field,
            "ai_score_note": field_note,
            "chunks_ge_0_5": len(ge_05),
            "mean_ai_score": round(statistics.fmean(prob_scores), 6) if prob_scores else None,
            "median_ai_score": round(statistics.median(prob_scores), 6) if prob_scores else None,
            "raw_score_field": "score",
            "raw_score_mean": round(statistics.fmean(raw_scores), 6) if raw_scores else None,
            "raw_score_median": round(statistics.median(raw_scores), 6) if raw_scores else None,
            "raw_score_min": round(min(raw_scores), 6) if raw_scores else None,
            "raw_score_max": round(max(raw_scores), 6) if raw_scores else None,
            "threshold_used": payload.get("threshold_used"),
            "ai_score_definition": payload.get("ai_score_definition"),
            "text_sha256": payload.get("text_sha256"),
            "chunks_sha256": payload.get("chunks_sha256"),
            "n_features_mean": (
                round(statistics.fmean([rec["n_features"] for rec in chunks]), 2)
                if chunks and "n_features" in chunks[0] else None
            ),
            "torch_version": payload.get("torch_version"),
            "transformers_version": payload.get("transformers_version"),
        })

    resumo = {
        "generated_at": utc_iso(),
        "chunk_source": str(DEFAULT_CHUNKS),
        "threshold": 0.5,
        "detectors": entries,
        "warning": WARNING,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(resumo, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(resumo, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    # Console do Windows usa cp1252 por padrao; os relatorios tem acentos.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:  # noqa: BLE001
            pass
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--detector", choices=list(DETECTORS))
    parser.add_argument("--chunks", default=str(DEFAULT_CHUNKS))
    parser.add_argument("--out", required=True,
                        help="diretorio de relatorios ou caminho .json exato")
    parser.add_argument("--device", choices=["auto", "cuda", "cpu"], default="auto")
    parser.add_argument("--dtype", choices=["float32", "bfloat16", "float16"],
                        default=None, help="forca o dtype (detectorscope)")
    parser.add_argument("--model", default=None,
                        help="snapshot/checkpoint local (default: cache HF)")
    parser.add_argument("--batch-size", type=int, default=16, help="batch do ConPara")
    parser.add_argument("--limit", type=int, default=0, help="primeiros N chunks (smoke)")
    parser.add_argument("--bands", action="store_true",
                        help="ConPara: inclui band() verbal por chunk")
    parser.add_argument("--allow-download", action="store_true",
                        help="permite rede (default: offline, usa so o cache)")
    parser.add_argument("--summarize", action="store_true",
                        help="monta resumo.json a partir dos relatorios")
    parser.add_argument("--relatorios", default=str(DEFAULT_RELATORIOS))
    args = parser.parse_args()

    if args.summarize:
        return summarize(Path(args.out), Path(args.relatorios))
    if not args.detector:
        parser.error("--detector e obrigatorio (ou use --summarize)")
    return score_run(args)


if __name__ == "__main__":
    raise SystemExit(main())
