#!/usr/bin/env python3
"""PT-AI-Detector (documento e sentenca) - GPU-first, sem truncamento silencioso.

Detectores (Grupo C, portugues):
  pt-document  Detecting-ai/pt-ai-detector       (BERTimbau-base, 512 tokens)
  pt-sentence  Detecting-ai/pt-ai-detector-sent  (BERTimbau-base, 512 tokens)

Contrato:
  * o limite de 512 tokens e' limite duro. Texto maior e' dividido em janelas
    registradas no relatorio (`windows`); nada e' truncado em silencio e o
    script falha se a cobertura de caracteres nao fechar;
  * `--device` e' explicito. Em CUDA ha assercao de que parametros e entradas
    estao no device, `torch.cuda.synchronize()` e leitura de VRAM de pico.
    Fallback CPU so' ocorre quando pedido e fica registrado no JSON;
  * rotulos do model card: 0 = human, 1 = ai (verificadores/README). O score e'
    diagnostico nao calibrado, nao prova de autoria.

Uso:
  python run.py --detector pt-document --file ...\\samples\\pt_short.txt --out <dir>
  python run.py --detector pt-sentence --file ...\\samples\\pt_one_sentence.txt --out <dir>
  python run.py --detector pt-document --chunks <chunks.json> --out <dir>
  python run.py --summarize --out <grupo-c/resumo.json>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# paths and offline HF cache (must be set BEFORE importing transformers)
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent.parent / ".runtime"
HF_CACHE = RUNTIME / "hf-cache"
DEFAULT_OUT = RUNTIME / "relatorios"

os.environ.setdefault("HF_HOME", str(HF_CACHE))
os.environ.setdefault("HF_HUB_CACHE", str(HF_CACHE / "hub"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import torch  # noqa: E402
import transformers  # noqa: E402
from transformers import AutoModelForSequenceClassification, AutoTokenizer  # noqa: E402

# detector id -> (hf repo, token limit, nivel, descricao)
SPECS = {
    "pt-document": (
        "Detecting-ai/pt-ai-detector",
        512,
        "documento",
        "paragrafo/documento em portugues",
    ),
    "pt-sentence": (
        "Detecting-ai/pt-ai-detector-sent",
        512,
        "sentenca",
        "sentenca isolada em portugues (>=4 palavras no treino)",
    ),
}

# model cards: 0 = human, 1 = ai. id2label ausente no config.json -> fixado aqui.
LABELS = {0: "human", 1: "ai"}

WARNING = (
    "Escores nao calibrados: sao diagnosticos do classificador, nao prova de "
    "autoria. Um score alto indica proximidade da classe 'ai' do modelo neste "
    "trecho; nao estabelece quem escreveu o texto nem e' comparavel entre "
    "modelos. Os dois checkpoints foram treinados em portugues; texto em outra "
    "lingua e' fora de dominio."
)

THRESHOLD_CARD = 0.70  # faixa "provavel IA" do model card
THRESHOLD_MID = 0.50   # corte binario neutro, apenas para contagem

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str | None:
    try:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        return h.hexdigest()
    except OSError:
        return None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def resolve_device(requested: str) -> tuple[torch.device, dict]:
    """Resolve o device pedido e registra a justificativa no relatorio."""
    info: dict = {"requested": requested, "cuda_available": torch.cuda.is_available()}
    if requested == "auto":
        if not torch.cuda.is_available():
            raise SystemExit(
                "device=auto sem CUDA: use --device cpu explicitamente para "
                "registrar o fallback."
            )
        dev = torch.device("cuda:0")
        info["resolution"] = "auto -> cuda:0 (CUDA disponivel)"
    elif requested.startswith("cuda"):
        if not torch.cuda.is_available():
            raise SystemExit(
                f"device={requested} pedido, mas torch.cuda.is_available()=False. "
                "Use --device cpu para fallback registrado."
            )
        idx = int(requested.split(":", 1)[1]) if ":" in requested else 0
        if idx >= torch.cuda.device_count():
            raise SystemExit(f"device={requested} invalido: {torch.cuda.device_count()} GPU(s).")
        dev = torch.device(f"cuda:{idx}")
        info["resolution"] = f"{requested} explicito"
    elif requested == "cpu":
        dev = torch.device("cpu")
        info["resolution"] = "cpu explicito (fallback pedido pelo usuario)"
        info["cuda_available"] = torch.cuda.is_available()
    else:
        raise SystemExit(f"device invalido: {requested!r} (use cuda:0, cpu ou auto)")

    if dev.type == "cuda":
        torch.cuda.set_device(dev)
        props = torch.cuda.get_device_properties(dev)
        info.update(
            {
                "gpu": torch.cuda.get_device_name(dev),
                "vram_total_mb": round(props.total_memory / 2**20, 2),
                "capability": f"{props.major}.{props.minor}",
                "cuda_runtime": torch.version.cuda,
            }
        )
    return dev, info


_SENT_SPLIT = re.compile(r"(?<=[\.\!\?…])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÀÇ\"“'\(\d])")
_PARA_SPLIT = re.compile(r"\n\s*\n")


def sentence_units(text: str) -> list[str]:
    """Divide em sentencas preservando o texto (sem perder caracteres)."""
    units: list[str] = []
    for para in _PARA_SPLIT.split(text):
        para = para.strip()
        if not para:
            continue
        for sent in _SENT_SPLIT.split(para):
            sent = sent.strip()
            if sent:
                units.append(sent)
    return units


def word_units(text: str) -> list[str]:
    return [w for w in re.split(r"(\s+)", text) if w]


def n_tokens(tok, text: str) -> int:
    return len(tok(text, add_special_tokens=True)["input_ids"])


def split_by_words(tok, unit: str, limit: int, joiner: str) -> list[str]:
    """Quebra uma unidade grande por palavras, sem truncar tokens."""
    pieces: list[str] = []
    buf: list[str] = []
    for piece in word_units(unit):
        trial = joiner.join(buf + [piece]) if buf else piece
        if n_tokens(tok, trial) <= limit:
            buf.append(piece)
        else:
            if buf:
                pieces.append(joiner.join(buf))
                buf = [piece]
            else:
                pieces.append(piece)
    if buf:
        pieces.append(joiner.join(buf))
    return pieces


def pack_units(tok, units: list[str], limit: int, joiner: str) -> tuple[list[str], list[dict]]:
    """Empacota unidades em janelas <= limit tokens. Unidade grande -> split por palavras."""
    windows: list[str] = []
    splits: list[dict] = []
    cur: list[str] = []

    def flush() -> None:
        if cur:
            windows.append(joiner.join(cur))
            cur.clear()

    for unit in units:
        candidate = joiner.join(cur + [unit]) if cur else unit
        if n_tokens(tok, candidate) <= limit:
            cur.append(unit)
            continue
        flush()
        if n_tokens(tok, unit) <= limit:
            cur.append(unit)
            continue
        # unidade sozinha excede o limite: quebra por palavras (registrado)
        pieces = split_by_words(tok, unit, limit, joiner)
        splits.append(
            {
                "unit_sha256": sha256_text(unit),
                "unit_chars": len(unit),
                "unit_tokens": n_tokens(tok, unit),
                "pieces": len(pieces),
                "reason": f"unidade acima de {limit} tokens; quebrada por palavras",
            }
        )
        windows.extend(pieces)
    flush()

    windows = [w for w in windows if w.strip()]
    return windows, splits


# ---------------------------------------------------------------------------
# model
# ---------------------------------------------------------------------------


def load_model(detector: str, device: torch.device, local_files_only: bool):
    repo, limit, level, desc = SPECS[detector]
    tok = AutoTokenizer.from_pretrained(repo, local_files_only=local_files_only)
    model = AutoModelForSequenceClassification.from_pretrained(
        repo, local_files_only=local_files_only
    )
    model.to(device).eval().to(torch.float32)

    missing = [p for p, t in model.named_parameters() if t.device.type != device.type]
    if missing:
        raise SystemExit(f"{len(missing)} parametros fora de {device}: {missing[:3]}")
    if model.config.num_labels != 2:
        raise SystemExit(f"esperado head binario, obtido num_labels={model.config.num_labels}")

    return tok, model, {"repo": repo, "limit": limit, "level": level, "desc": desc}


def classify(tok, model, device: torch.device, windows: list[str]) -> list[dict]:
    rows: list[dict] = []
    for i, text in enumerate(windows):
        n = len(tok(text, add_special_tokens=True)["input_ids"])
        # sem truncation: o texto ja' foi empacotado dentro do limite
        enc = tok(text, return_tensors="pt", truncation=False)
        moved = {k: v.to(device) for k, v in enc.items()}
        with torch.inference_mode():
            logits = model(**moved).logits
            probs = torch.softmax(logits, dim=-1)[0].float().cpu().tolist()
        rows.append(
            {
                "window": i,
                "tokens": n,
                "chars": len(text),
                "text_sha256": sha256_text(text),
                "text": text,
                "probs": [round(p, 6) for p in probs],
                "p_human": round(probs[0], 6),
                "p_ai": round(probs[1], 6),
                "verdict_0_70": "ai" if probs[1] > THRESHOLD_CARD else (
                    "human" if probs[1] < 0.30 else "uncertain"
                ),
                "verdict_0_50": "ai" if probs[1] >= THRESHOLD_MID else "human",
            }
        )
    return rows


def aggregate(windows: list[dict]) -> dict:
    if not windows:
        return {"n": 0}
    p_ai = [w["p_ai"] for w in windows]
    return {
        "n": len(p_ai),
        "mean_p_ai": round(sum(p_ai) / len(p_ai), 6),
        "max_p_ai": round(max(p_ai), 6),
        "min_p_ai": round(min(p_ai), 6),
        "frac_ge_0_50": round(sum(1 for p in p_ai if p >= THRESHOLD_MID) / len(p_ai), 6),
        "frac_ge_0_70": round(sum(1 for p in p_ai if p >= THRESHOLD_CARD) / len(p_ai), 6),
        "tokens_total": sum(w["tokens"] for w in windows),
    }


def run_source(text: str, tok, model, device: torch.device, spec: dict, force_sentence: bool):
    """Processa um texto: janelas de documento ou sentencas individuais."""
    if force_sentence:
        units = sentence_units(text)
        # pt-sentence: CADA sentenca e' uma unidade de inferencia (sem repacking)
        windows: list[str] = []
        splits: list[dict] = []
        for unit in units:
            if n_tokens(tok, unit) <= spec["limit"]:
                windows.append(unit)
            else:
                pieces = split_by_words(tok, unit, spec["limit"], " ")
                splits.append(
                    {
                        "unit_sha256": sha256_text(unit),
                        "unit_chars": len(unit),
                        "unit_tokens": n_tokens(tok, unit),
                        "pieces": len(pieces),
                        "reason": f"sentenca acima de {spec['limit']} tokens; quebrada por palavras",
                    }
                )
                windows.extend(pieces)
        rows = classify(tok, model, device, windows)
        for r in rows:
            r["unit_kind"] = "sentenca"
        return rows, splits, {"granularity": "sentenca", "units": len(units)}

    units = sentence_units(text) or [text]
    windows, splits = pack_units(tok, units, spec["limit"], " ")
    rows = classify(tok, model, device, windows)
    for r in rows:
        r["unit_kind"] = "janela_documento"
    return rows, splits, {
        "granularity": "janela_documento",
        "units": len(units),
    }


# ---------------------------------------------------------------------------
# input loading
# ---------------------------------------------------------------------------


def load_chunks(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("chunks", [])
    if not isinstance(data, list):
        raise SystemExit("chunks.json deve ser lista ou {'chunks': [...]}")
    out: list[dict] = []
    for i, item in enumerate(data):
        if isinstance(item, str):
            out.append({"id": f"c{i:03d}", "source": path.name, "text": item})
        elif isinstance(item, dict):
            text = item.get("text") or item.get("content") or ""
            if not text.strip():
                continue
            out.append(
                {
                    "id": item.get("id", f"c{i:03d}"),
                    "source": item.get("source", path.name),
                    "section": item.get("section"),
                    "line": item.get("line"),
                    "text": text,
                }
            )
        else:
            raise SystemExit(f"item {i} de chunks invalido: {type(item)}")
    return out


def analyze(
    detector: str,
    device_arg: str,
    texts: list[dict],
    out_path: Path,
    max_tokens: int | None,
    force_sentence: bool,
    local_files_only: bool,
) -> dict:
    t0 = time.time()
    device, dev_info = resolve_device(device_arg)
    tok, model, spec = load_model(detector, device, local_files_only)
    limit = max_tokens or spec["limit"]
    if limit > spec["limit"]:
        raise SystemExit(
            f"max_tokens={limit} acima do limite posicional do modelo ({spec['limit']})"
        )
    spec["limit"] = limit

    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)

    inputs: list[dict] = []
    total_windows = 0
    total_splits = 0
    for item in texts:
        rows, splits, meta = run_source(
            item["text"], tok, model, device, spec, force_sentence
        )
        total_windows += len(rows)
        total_splits += len(splits)
        inputs.append(
            {
                "id": item.get("id", "input"),
                "source": item.get("source"),
                "section": item.get("section"),
                "line": item.get("line"),
                "chars": len(item["text"]),
                "tokens": n_tokens(tok, item["text"]),
                "text_sha256": sha256_text(item["text"]),
                "granularity": meta["granularity"],
                "units": meta["units"],
                "windows": rows,
                "window_splits": splits,
                "aggregate": aggregate(rows),
                "_raw": item["text"],
            }
        )

    if device.type == "cuda":
        torch.cuda.synchronize(device)
        peak = round(torch.cuda.max_memory_allocated(device) / 2**20, 2)
        reserved = round(torch.cuda.max_memory_reserved(device) / 2**20, 2)
    else:
        peak, reserved = None, None

    all_rows = [w for i in inputs for w in i["windows"]]
    gpu_verified = bool(device.type == "cuda" and all(
        t.device.type == "cuda" for t in model.parameters()
    ))

    report = {
        "generated_at": utc_now(),
        "detector": detector,
        "model_id": spec["repo"],
        "level": spec["level"],
        "level_description": spec["desc"],
        "label_map": {str(k): v for k, v in LABELS.items()},
        "ai_score_definition": "softmax(logits)[1] = p(ai) conforme model card (0=human, 1=ai)",
        "thresholds": {"ai_if_gt": THRESHOLD_CARD, "binary_mid": THRESHOLD_MID},
        "device": str(device),
        "device_resolution": dev_info,
        "gpu": dev_info.get("gpu"),
        "gpu_verified": gpu_verified,
        "peak_vram_mb": peak,
        "peak_vram_reserved_mb": reserved,
        "token_limit": limit,
        "truncation": "none",
        "windows_total": total_windows,
        "window_splits_total": total_splits,
        "elapsed_s": round(time.time() - t0, 2),
        "dtype": "float32",
        "torch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "python": platform.python_version(),
        "cpu_fallback": device.type == "cpu",
        "inputs": inputs,
        "aggregate_all": aggregate(all_rows),
        "warning": WARNING,
    }

    # checagem de cobertura: nenhuma window pode violar o limite e nenhum
    # caractere nao-branco pode desaparecer entre entrada e janelas.
    over = [w for w in all_rows if w["tokens"] > limit]
    if over:
        raise SystemExit(f"{len(over)} janelas acima de {limit} tokens - abortando")

    def _norm(s: str) -> str:
        return re.sub(r"\s+", "", s)

    src_total = _norm("".join(i["_raw"] for i in inputs))
    win_total = _norm(" ".join(w["text"] for w in all_rows))
    if src_total != win_total:
        raise SystemExit(
            "cobertura falhou: caracteres nao-brancos desapareceram entre entrada "
            "e janelas (truncamento). Abortando."
        )
    report["coverage_check"] = {
        "windows_over_limit": 0,
        "chars_in": sum(i["chars"] for i in inputs),
        "chars_in_windows": sum(w["chars"] for w in all_rows),
        "chars_delta": sum(w["chars"] for w in all_rows) - sum(i["chars"] for i in inputs),
        "whitespace_only_delta": True,
        "normalized_sha256_source": hashlib.sha256(src_total.encode("utf-8")).hexdigest(),
        "normalized_sha256_windows": hashlib.sha256(win_total.encode("utf-8")).hexdigest(),
        "note": (
            "chars_delta negativo = separadores de sentenca removidos no modo "
            "sentenca; o hash normalizado (sem espacos) prova que nenhum "
            "caractere de conteudo foi perdido."
        ),
    }
    for i in inputs:
        i.pop("_raw", None)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


# ---------------------------------------------------------------------------
# summarize
# ---------------------------------------------------------------------------


def summarize(report_paths: list[Path], out_path: Path) -> dict:
    entries = []
    for p in report_paths:
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        entries.append(
            {
                "detector": r.get("detector"),
                "report": str(p),
                "model_id": r.get("model_id"),
                "device": r.get("device"),
                "gpu": r.get("gpu"),
                "gpu_verified": r.get("gpu_verified"),
                "cpu_fallback": r.get("cpu_fallback"),
                "peak_vram_mb": r.get("peak_vram_mb"),
                "elapsed_s": r.get("elapsed_s"),
                "token_limit": r.get("token_limit"),
                "windows_total": r.get("windows_total"),
                "window_splits_total": r.get("window_splits_total"),
                "inputs": [
                    {
                        "id": i.get("id"),
                        "source": i.get("source"),
                        "chars": i.get("chars"),
                        "tokens": i.get("tokens"),
                        "granularity": i.get("granularity"),
                        "n": i.get("aggregate", {}).get("n"),
                        "mean_p_ai": i.get("aggregate", {}).get("mean_p_ai"),
                        "max_p_ai": i.get("aggregate", {}).get("max_p_ai"),
                        "frac_ge_0_70": i.get("aggregate", {}).get("frac_ge_0_70"),
                    }
                    for i in r.get("inputs", [])
                ],
                "aggregate_all": r.get("aggregate_all"),
            }
        )
    resumo = {
        "generated_at": utc_now(),
        "num_reports": len(entries),
        "reports": entries,
        "warning": WARNING,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumo


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="PT-AI-Detector (documento/sentenca) com device explicito e sem truncamento silencioso."
    )
    p.add_argument("--detector", choices=sorted(SPECS))
    p.add_argument("--file", type=Path, help="arquivo de texto unico (.txt/.md)")
    p.add_argument("--chunks", type=Path, help="JSON de trechos (lista ou {'chunks': [...]})")
    p.add_argument(
        "--out",
        type=Path,
        help=f"arquivo .json ou diretorio de saida (padrao: {DEFAULT_OUT})",
    )
    p.add_argument(
        "--device",
        default="cuda:0",
        help="device explicito: cuda:0 | cpu | auto (padrao: cuda:0)",
    )
    p.add_argument("--max-tokens", type=int, default=None, help="limite <= 512 (padrao 512)")
    p.add_argument(
        "--as-sentences",
        action="store_true",
        help="forca granularidade de sentenca (padrao para pt-sentence)",
    )
    p.add_argument(
        "--online",
        action="store_true",
        help="permite download HF (padrao: somente cache local)",
    )
    p.add_argument("--summarize", action="store_true", help="consolida relatorios em resumo.json")
    p.add_argument("--reports", nargs="*", type=Path, help="relatorios para --summarize")
    args = p.parse_args(argv)

    if args.summarize:
        out = args.out or (HERE / "resumo.json")
        paths = args.reports or sorted(DEFAULT_OUT.glob("pt-*/*.json"))
        resumo = summarize(paths, out)
        print(json.dumps({"out": str(out), "num_reports": resumo["num_reports"]}, ensure_ascii=False))
        return 0

    if not args.detector:
        p.error("--detector e' obrigatorio (ou use --summarize)")
    if not args.file and not args.chunks:
        p.error("informe --file ou --chunks")

    texts: list[dict] = []
    if args.file:
        text = args.file.read_text(encoding="utf-8").strip()
        if not text:
            raise SystemExit(f"{args.file} vazio")
        texts.append(
            {
                "id": args.file.stem,
                "source": args.file.name,
                "text": text,
                "file_sha256": sha256_file(args.file),
            }
        )
    if args.chunks:
        texts.extend(load_chunks(args.chunks))

    if args.out is None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out_path = DEFAULT_OUT / args.detector / f"{stamp}.json"
    elif args.out.suffix.lower() == ".json":
        out_path = args.out
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out_path = args.out / f"{stamp}.json"

    force_sentence = args.as_sentences or args.detector == "pt-sentence"
    report = analyze(
        args.detector,
        args.device,
        texts,
        out_path,
        args.max_tokens,
        force_sentence,
        local_files_only=not args.online,
    )

    summary = {
        "detector": report["detector"],
        "report": str(out_path),
        "device": report["device"],
        "gpu": report["gpu"],
        "gpu_verified": report["gpu_verified"],
        "cpu_fallback": report["cpu_fallback"],
        "peak_vram_mb": report["peak_vram_mb"],
        "windows_total": report["windows_total"],
        "window_splits_total": report["window_splits_total"],
        "inputs": [
            {
                "id": i["id"],
                "granularity": i["granularity"],
                **i["aggregate"],
            }
            for i in report["inputs"]
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
