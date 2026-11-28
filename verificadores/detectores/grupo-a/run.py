#!/usr/bin/env python3
"""Run one AI-text detector over the shared manuscript chunks (GPU-first).

Detectors (Grupo A):
  modernbert  GeorgeDrayson/modernbert-ai-detection-raid-mage  (512 tokens)
  gpttrace    nakas/gpttrace-v5-1b                             (512 tokens,
              official normalize_text from repos/gpttrace)
  tropa       wasitaigeneratedcom/tropa-mini-ai-text-detector  (768 tokens,
              custom AIDetectionModel class from the reference code)

Contract:
  * token limits are hard limits; a chunk that exceeds one is split and every
    split is registered in the report (no silent truncation);
  * CUDA is used when available and `all(p.device.type == "cuda")` is asserted;
    a CPU fallback is recorded explicitly in the report;
  * scores are uncalibrated diagnostics, not proof of authorship.

Usage:
  python run.py --detector modernbert --chunks <chunks.json> \
      --out <relatorios-dir>
  python run.py --summarize --out <grupo-a/resumo.json>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# paths
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent.parent / ".runtime"
DEFAULT_CHUNKS = RUNTIME / "chunks" / "chunks.json"
DEFAULT_SOURCE_MAP = RUNTIME / "chunks" / "source-map.json"
DEFAULT_RELATORIOS = RUNTIME / "relatorios"

GPTTRACE_REPO = HERE / "repos" / "gpttrace"

# detector id -> (hf repo, optional subfolder, token limit)
SPECS = {
    "modernbert": ("GeorgeDrayson/modernbert-ai-detection-raid-mage", None, 512),
    "gpttrace": ("nakas/gpttrace-v5-1b", "model", 512),
    "tropa": ("wasitaigeneratedcom/tropa-mini-ai-text-detector", None, 768),
}

WARNING = (
    "Scores are uncalibrated diagnostics, not proof of authorship. "
    "A high ai_score means the classifier output is close to its 'machine' "
    "class on this text span; it does not establish who wrote the text."
)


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


def resolve_local_snapshot(repo: str, subfolder: str | None, hub_cache: Path) -> tuple[str, Path | None]:
    """Prefer the local HF cache snapshot; fall back to the hub repo id."""
    model_dir = hub_cache / ("models--" + repo.replace("/", "--"))
    snapshots = model_dir / "snapshots"
    if not snapshots.is_dir():
        return repo, None
    candidates = []
    ref = model_dir / "refs" / "main"
    if ref.is_file():
        head = ref.read_text(encoding="utf-8").strip()
        if (snapshots / head).is_dir():
            candidates.append(snapshots / head)
    candidates.extend(sorted((p for p in snapshots.iterdir() if p.is_dir()), reverse=True))
    for snap in candidates:
        root = snap / subfolder if subfolder else snap
        if not root.is_dir():
            continue
        # a snapshot is only usable if the weights are actually there
        if any(root.glob("*.safetensors")) or any(root.glob("*.bin")):
            return str(root), root
    return repo, None


LADDER = (("paragraph", "\n\n"), ("sentence", " "), ("word", " "), ("char", ""))


def build_splitter(tok, nmax: int):
    """Greedy splitter that keeps the token limit without silent truncation.

    Fixed granularity ladder: paragraph -> sentence -> word -> character.
    The character level always terminates, so a piece can never exceed nmax.
    """

    def ntok(text: str) -> int:
        return len(tok(text, add_special_tokens=True)["input_ids"])

    def atoms_at(text: str, level: int) -> list[str] | None:
        name = LADDER[level][0]
        if name == "paragraph":
            parts = text.split("\n\n")
        elif name == "sentence":
            parts = re.split(r"(?<=[.!?])\s+", text)
        elif name == "word":
            parts = text.split(" ")
        else:
            return None
        return [p for p in parts if p.strip()]

    def char_chunks(text: str) -> list[str]:
        pieces, i, step = [], 0, max(1, nmax * 4)
        while i < len(text):
            j = min(len(text), i + step)
            while j > i + 1 and ntok(text[i:j]) > nmax:
                # binary-shrink the candidate window
                lo, hi = i + 1, j
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    if ntok(text[i:mid]) <= nmax:
                        lo = mid
                    else:
                        hi = mid - 1
                j = lo
            # a single character can still exceed the limit only for a
            # pathological tokenizer; keep it and let the caller fail loudly
            pieces.append(text[i:j])
            i = j
        return pieces

    def split_at(text: str, level: int) -> list[tuple[str, str]] | None:
        name, joiner = LADDER[level]
        if name == "char":
            return [("char", p) for p in char_chunks(text)]
        atoms = atoms_at(text, level)
        if not atoms or len(atoms) <= 1:
            return None  # nothing to gain at this level
        out: list[tuple[str, str]] = []
        current = ""
        for atom in atoms:
            cand = atom if not current else current + joiner + atom
            if ntok(cand) <= nmax:
                current = cand
                continue
            if current:
                out.append((name, current))
                current = ""
            if ntok(atom) <= nmax:
                current = atom
                continue
            sub = None
            for nxt in range(level + 1, len(LADDER)):
                sub = split_at(atom, nxt)
                if sub and all(ntok(p) <= nmax for _, p in sub):
                    break
                sub = None
            if sub is None:
                return None
            out.extend(sub)
        if current:
            out.append((name, current))
        return out

    def split(text: str) -> list[tuple[str, str]]:
        """Return [(granularity, piece)] covering `text` in order."""
        if ntok(text) <= nmax:
            return [("whole", text)]
        for level in range(len(LADDER)):
            pieces = split_at(text, level)
            if pieces and all(ntok(p) <= nmax for _, p in pieces):
                return pieces
        raise RuntimeError("splitter could not reduce the chunk to the token limit")

    return ntok, split


def aggregate(segments: list[dict]) -> tuple[list[float], float]:
    """Combine segment probabilities; token-count weighted mean."""
    dim = len(segments[0]["probs"])
    weights = [max(1, s["tokens"]) for s in segments]
    total = float(sum(weights))
    probs = [sum(s["probs"][k] * w for s, w in zip(segments, weights)) / total for k in range(dim)]
    return probs, total


# ---------------------------------------------------------------------------
# detectors
# ---------------------------------------------------------------------------
def hub_cache_dir() -> Path:
    env = os.environ.get("HF_HUB_CACHE")
    if env:
        return Path(env)
    return Path(os.environ.get("HF_HOME", ".")) / "hub"


def load_hf_classifier(detector: str, torch, device: str, allow_download: bool):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    repo, subfolder, nmax = SPECS[detector]
    hub_cache = hub_cache_dir()
    path, local = resolve_local_snapshot(repo, subfolder, hub_cache)
    if local is None and not allow_download:
        raise RuntimeError(
            f"{repo} not found in local cache {hub_cache}; pass --allow-download to fetch it"
        )
    tok = AutoTokenizer.from_pretrained(path, local_files_only=local is not None)
    model = AutoModelForSequenceClassification.from_pretrained(
        path, local_files_only=local is not None
    ).to(device).eval()
    meta = {
        "hf_repo": repo,
        "subfolder": subfolder,
        "resolved_path": str(local) if local else repo,
        "local_snapshot": local is not None,
    }
    return tok, model, nmax, meta


class AIDetectionModel:  # noqa: D401 - stand-in kept for reference parity
    """Marker: the tropa head is defined inside load_tropa (reference code)."""


def load_tropa(torch, device: str, allow_download: bool):
    """Customized class from the reference implementation (mean-pool + linear)."""
    from torch import nn
    from transformers import AutoConfig, AutoModel, AutoTokenizer, PreTrainedModel

    class TropaAIDetectionModel(PreTrainedModel):
        config_class = AutoConfig
        _tied_weights_keys = []

        @property
        def all_tied_weights_keys(self):
            return {}

        def __init__(self, config):
            super().__init__(config)
            self.model = AutoModel.from_config(config)
            self.classifier = nn.Linear(
                config.hidden_size, getattr(config, "detector_num_labels", 1)
            )

        def forward(self, input_ids, attention_mask=None, **kwargs):
            h = self.model(input_ids, attention_mask=attention_mask)[0]
            mask = attention_mask.unsqueeze(-1).float()
            pooled = (h * mask).sum(1) / mask.sum(1)
            return self.classifier(pooled)

    repo, subfolder, nmax = SPECS["tropa"]
    hub_cache = Path(os.environ.get("HF_HUB_CACHE", "")) if os.environ.get("HF_HUB_CACHE") else Path(
        os.environ.get("HF_HOME", ".")) / "hub"
    path, local = resolve_local_snapshot(repo, subfolder, hub_cache)
    if local is None and not allow_download:
        raise RuntimeError(
            f"{repo} not found in local cache {hub_cache}; pass --allow-download to fetch it"
        )
    tok = AutoTokenizer.from_pretrained(path, local_files_only=local is not None)
    model = TropaAIDetectionModel.from_pretrained(path, local_files_only=local is not None)
    model = model.to(device).eval()
    meta = {
        "hf_repo": repo,
        "subfolder": subfolder,
        "resolved_path": str(local) if local else repo,
        "local_snapshot": local is not None,
        "class": "TropaAIDetectionModel (reference AIDetectionModel, mean-pool + Linear)",
    }
    return tok, model, nmax, meta


def score_chunks(detector: str, tok, model, nmax: int, chunks: list[dict], device: str, torch, normalize):
    ntok, splitter = build_splitter(tok, nmax)
    rows: list[dict] = []
    split_parents: list[dict] = []

    for chunk in chunks:
        raw = chunk["text"]
        text = normalize(raw) if normalize else raw
        parts_with_granularity = splitter(text)
        parts = [p for _, p in parts_with_granularity]
        granularity = [g for g, _ in parts_with_granularity]
        raw_tokens = ntok(text)

        offsets, cursor = [], 0
        for piece in parts:
            start = text.find(piece, cursor)
            if start < 0:
                start = cursor
            offsets.append((start, start + len(piece)))
            cursor = start + len(piece)

        segments = []
        for idx, (piece, (c_start, c_end)) in enumerate(zip(parts, offsets)):
            n = ntok(piece)
            if n > nmax:  # should not happen; fail loudly instead of truncating
                raise RuntimeError(f"chunk {chunk['id']} segment {idx} has {n} tokens > {nmax}")
            enc = tok(piece, return_tensors="pt", truncation=False).to(device)
            with torch.inference_mode():
                logits = model(**enc)
                if hasattr(logits, "logits"):
                    logits = logits.logits
                probs = torch.softmax(logits, -1)[0].detach().float().cpu().tolist()
            segments.append(
                {
                    "index": idx,
                    "method": granularity[idx],
                    "tokens": n,
                    "char_start": c_start,
                    "char_end": c_end,
                    "text_sha256": sha256_text(piece),
                    "probs": probs,
                }
            )

        if detector == "tropa":
            for seg in segments:
                seg["ai_score"] = sum(seg["probs"][0:3])
                # reference aggregation p(human)+p(ai)+p(ai_edited) also counts
                # the human class; keep it for fidelity and expose the coherent
                # complement 1 - p(human) = p(ai)+p(ai_edited)+p(humanized).
                seg["ai_score_alt"] = 1.0 - seg["probs"][0]
        else:
            for seg in segments:
                seg["ai_score"] = seg["probs"][1]

        probs, _ = aggregate(segments)
        if detector == "tropa":
            ai = sum(probs[0:3])
            ai_alt = 1.0 - probs[0]
        else:
            ai = probs[1]
            ai_alt = None

        row = {
            "id": chunk["id"],
            "source": chunk.get("source"),
            "line": chunk.get("line"),
            "section": chunk.get("section"),
            "text_sha256": sha256_text(raw),
            "scored_text_sha256": sha256_text(text),
            "char_len": len(raw),
            "tokens": raw_tokens,
            "token_limit": nmax,
            "split": len(segments) > 1,
            "n_segments": len(segments),
            "probs": probs,
            "ai_score": ai,
            "ai_score_alt": ai_alt,
            "segments": segments,
        }
        rows.append(row)
        if len(segments) > 1:
            split_parents.append(
                {
                    "id": chunk["id"],
                    "tokens": raw_tokens,
                    "limit": nmax,
                    "n_segments": len(segments),
                    "methods": sorted({s["method"] for s in segments}),
                    "segment_tokens": [s["tokens"] for s in segments],
                }
            )

    return rows, split_parents


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--detector", choices=sorted(SPECS))
    ap.add_argument("--chunks", default=str(DEFAULT_CHUNKS))
    ap.add_argument("--out", required=True,
                    help="report file (*.json) or base directory; a directory gets "
                         "<detector>/<UTC timestamp>.json")
    ap.add_argument("--device", choices=["auto", "cuda", "cpu"], default="auto")
    ap.add_argument("--dtype", choices=["float32", "bfloat16", "float16"], default="float32")
    ap.add_argument("--limit", type=int, default=0, help="only the first N chunks (smoke test)")
    ap.add_argument("--allow-download", action="store_true",
                    help="allow hitting the HF hub if the local cache is incomplete")
    ap.add_argument("--summarize", action="store_true",
                    help="build resumo.json from existing reports instead of scoring")
    ap.add_argument("--relatorios", default=str(DEFAULT_RELATORIOS),
                    help="base directory of per-detector reports (used by --summarize)")
    args = ap.parse_args()

    if args.summarize:
        return summarize(Path(args.out), Path(args.relatorios))
    if not args.detector:
        ap.error("--detector is required unless --summarize is used")

    import torch
    from transformers import __version__ as tf_version

    # device selection
    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("--device cuda requested but torch.cuda.is_available() is False")
    device = "cuda" if (args.device == "auto" and torch.cuda.is_available()) else (
        "cuda" if args.device == "cuda" else "cpu")
    if device == "cuda":
        torch.cuda.set_device(0)
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats(0)

    chunks_path = Path(args.chunks).resolve()
    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    if args.limit:
        chunks = chunks[: args.limit]

    normalize = None
    norm_name = "none"
    if args.detector == "gpttrace":
        sys.path.insert(0, str(GPTTRACE_REPO / "eval" / "train" / "text"))
        from normalize import normalize_text  # type: ignore

        normalize = normalize_text
        norm_name = "gpttrace.eval.train.text.normalize.normalize_text"

    t0 = time.time()
    if args.detector == "tropa":
        tok, model, nmax, meta = load_tropa(torch, device, args.allow_download)
    else:
        tok, model, nmax, meta = load_hf_classifier(args.detector, torch, device, args.allow_download)

    if args.dtype != "float32":
        model = model.to(getattr(torch, args.dtype) if args.dtype != "float16" else torch.float16)

    all_on_device = all(p.device.type == device for p in model.parameters())
    if device == "cuda":
        assert all_on_device, "some parameters are not on CUDA"
    load_s = time.time() - t0

    t1 = time.time()
    rows, split_parents = score_chunks(
        args.detector, tok, model, nmax, chunks, device, torch, normalize
    )
    score_s = time.time() - t1

    peak = round(torch.cuda.max_memory_allocated(0) / 2 ** 20, 2) if device == "cuda" else None
    scores = [r["ai_score"] for r in rows]

    # source-map provenance, when available
    sm_path = chunks_path.parent / "source-map.json"
    sm_sha = None
    sm_version = None
    if sm_path.is_file():
        sm = json.loads(sm_path.read_text(encoding="utf-8"))
        sm_sha = sm.get("sha256")
        sm_version = sm.get("normalization_version")

    payload = {
        "detector": args.detector,
        "model_id": meta["hf_repo"],
        "model_path": meta["resolved_path"],
        "local_snapshot": meta["local_snapshot"],
        "token_limit": nmax,
        "device": device,
        "gpu": torch.cuda.get_device_name(0) if device == "cuda" else None,
        "gpu_verified": bool(device == "cuda" and all_on_device),
        "peak_vram_mb": peak,
        "dtype": args.dtype,
        "elapsed_s": round(score_s, 2),
        "load_s": round(load_s, 2),
        "torch_version": torch.__version__,
        "torch_cuda": torch.version.cuda,
        "transformers_version": tf_version,
        "python": platform.python_version(),
        "normalization": {"applied": normalize is not None, "name": norm_name},
        "label_order": (["human", "ai", "ai_edited", "humanized"] if args.detector == "tropa"
                        else ["human", "ai"]),
        "ai_score_definition": (
            "p(human)+p(ai)+p(ai_edited) from a 4-class head (reference definition). "
            "Because it includes p(human) it mostly mirrors 1 - p(humanized); "
            "ai_score_alt = p(ai)+p(ai_edited)+p(humanized) = 1 - p(human) is the "
            "coherent 'not human' score and is the one comparable with binary detectors."
            if args.detector == "tropa" else "softmax(logits)[1], the 'ai' class"
        ),
        "chunks_file": str(chunks_path),
        "chunks_file_sha256": sha256_file(chunks_path),
        "source_map_sha256": sm_sha,
        "source_map_normalization_version": sm_version,
        "counts": {
            "chunks": len(rows),
            "scored": len(rows),
            "split_parents": len(split_parents),
            "chunks_over_limit": sum(1 for r in rows if r["tokens"] > nmax),
            "max_tokens": max((r["tokens"] for r in rows), default=0),
            "segments": sum(r["n_segments"] for r in rows),
            "ai_score_ge_0_5": sum(1 for s in scores if s >= 0.5),
            "mean_ai_score": round(sum(scores) / len(scores), 6) if scores else None,
            "max_ai_score": round(max(scores), 6) if scores else None,
            "min_ai_score": round(min(scores), 6) if scores else None,
            "ai_score_alt_ge_0_5": (sum(1 for r in rows if r["ai_score_alt"] >= 0.5)
                                    if args.detector == "tropa" else None),
            "mean_ai_score_alt": (
                round(sum(r["ai_score_alt"] for r in rows) / len(rows), 6)
                if args.detector == "tropa" and rows else None),
        },
        "splits": split_parents,
        "chunks": rows,
        "warning": WARNING,
    }

    out = Path(args.out)
    if out.suffix.lower() == ".json" or out.is_file():
        report_path = out
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        report_path = out / args.detector / f"{stamp}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(
        {k: payload[k] for k in
         ("detector", "device", "gpu", "peak_vram_mb", "elapsed_s", "counts")},
        indent=2), flush=True)
    print(f"report: {report_path}", flush=True)
    return 0


def summarize(out_path: Path, reports_dir: Path = DEFAULT_RELATORIOS) -> int:
    """Collect every report under --relatorios and write resumo.json."""
    entries = []
    for det in sorted(SPECS):
        latest = None
        for p in sorted((reports_dir / det).glob("*.json")):
            latest = p
        if latest is None:
            entries.append({"detector": det, "status": "missing", "report": None})
            continue
        data = json.loads(latest.read_text(encoding="utf-8"))
        counts = data["counts"]
        entries.append(
            {
                "detector": det,
                "status": "ok",
                "report": str(latest),
                "model_id": data["model_id"],
                "device": data["device"],
                "gpu": data["gpu"],
                "gpu_verified": data["gpu_verified"],
                "peak_vram_mb": data["peak_vram_mb"],
                "elapsed_s": data["elapsed_s"],
                "token_limit": data["token_limit"],
                "chunks": counts["chunks"],
                "chunks_ge_0_5": counts["ai_score_ge_0_5"],
                "mean_ai_score": counts["mean_ai_score"],
                "chunks_ge_0_5_alt": counts.get("ai_score_alt_ge_0_5"),
                "mean_ai_score_alt": counts.get("mean_ai_score_alt"),
                "ai_score_definition": data["ai_score_definition"],
                "split_parents": counts["split_parents"],
                "dtype": data["dtype"],
                "transformers_version": data["transformers_version"],
                "torch_version": data["torch_version"],
            }
        )
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "chunk_source": str(DEFAULT_CHUNKS),
        "threshold": 0.5,
        "detectors": entries,
        "warning": WARNING,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
