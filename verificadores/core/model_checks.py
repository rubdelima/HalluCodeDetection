"""Adapters to the pinned upstream detectors. Local inference only.

Adapted from ``scenarioshallucination/article/helpers/model_checks.py``.
Detector formulas, chunking rules and upstream code paths are preserved; the
only changes are (a) paths resolved by ``environment.py``, (b) the device is
CUDA when available, and (c) the result file carries run metadata.
"""
from __future__ import annotations

import argparse
import asyncio
import gc
import hashlib
import json
import os
import re
import time
from pathlib import Path

from environment import enable, model_path

DEVICE = 'cpu'


def gpu_info() -> dict | None:
    try:
        import torch
    except Exception:
        return None
    if not torch.cuda.is_available():
        return None
    index = torch.cuda.current_device()
    props = torch.cuda.get_device_properties(index)
    return {
        'name': props.name,
        'capability': f'{props.major}.{props.minor}',
        'total_memory_mb': round(props.total_memory / 1024 ** 2, 1),
        'device_index': index,
    }


def peak_vram_mb() -> float | None:
    import torch
    if not torch.cuda.is_available():
        return None
    try:
        return round(torch.cuda.max_memory_allocated() / 1024 ** 2, 1)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# AITextJury: stylometry + local GPT-2 perplexity
# ---------------------------------------------------------------------------

def run_jury(text: str) -> dict:
    from aitextjury.main import World
    from aitextjury.detectors.lm_common import HUB

    local_model = str(model_path('openai-community/gpt2'))
    # Initialize transformers on the main thread before AITextJury's worker.
    HUB.causal(local_model, DEVICE)
    HUB.tokenizer(local_model)
    world = World()
    world.settings['detect'].update(timeout_local=900, cache_enabled=False,
                                    max_text_chars=200000)
    world.settings['detectors']['lm_perplexity'] = {'model': local_model,
                                                    'device': DEVICE}
    # Preserve the upstream calculation but execute its synchronous method on
    # this CLI thread instead of asyncio.to_thread; no detector formula changes.
    detector = world.registry.get('lm_perplexity')

    async def on_main_thread(context):
        return detector._analyze_sync(context)

    detector.analyze = on_main_thread
    world.rebuild_engine()
    report = asyncio.run(world.engine.analyze(
        text, ['stylometry', 'lm_perplexity'], force_refresh=True))
    payload = json.loads(report.model_dump_json())
    errors = [r['error'] for r in payload['results'] if r.get('error')]
    if errors:
        raise RuntimeError(json.dumps(errors))
    return payload


# ---------------------------------------------------------------------------
# Clarity: Binoculars with the default Qwen2.5-1.5B base/instruct pair
# ---------------------------------------------------------------------------

def run_clarity(text: str) -> dict:
    from clarity import ModelPair, analyze

    pair = ModelPair(
        observer_name=str(model_path('Qwen/Qwen2.5-1.5B-Instruct')),
        performer_name=str(model_path('Qwen/Qwen2.5-1.5B')),
        device=DEVICE)
    # Bound logits memory and score every token, rather than silently truncating
    # a 6,000-word manuscript at the upstream 4,096-token window.
    reports = []
    words = list(re.finditer(r'\S+', text))
    for i in range(0, len(words), 160):
        start = words[i].start()
        end = words[min(i + 160, len(words)) - 1].end()
        chunk = text[start:end]
        report = analyze(chunk, pair).to_dict()
        report.update(char_start=start, char_end=end)
        if report['truncated']:
            raise RuntimeError('Unexpected truncation in bounded Clarity chunk')
        reports.append(report)
        print(f'Clarity: {i // 160 + 1} chunks; {end}/{len(text)} characters',
              flush=True)
    return {'mode': 'binoculars',
            'scope': 'all manuscript prose, nonoverlapping <=160-word chunks',
            'threshold_scope': ('Upstream provisional default-pair thresholds; '
                                'not calibrated for this manuscript or chunking scheme.'),
            'chunks': reports, 'scored_characters_through': len(text)}


# ---------------------------------------------------------------------------
# ai-detect: Desklib DeBERTa-v3-large, sentence-level
# ---------------------------------------------------------------------------

def run_detect(text: str) -> dict:
    from ai_detect import detector

    detector.MODELS['desklib']['repo'] = str(
        model_path('desklib/ai-text-detector-v1.01'))
    return detector.classify_text(text, model='desklib', device=DEVICE)


# ---------------------------------------------------------------------------
# Normalisation shared by the runners
# ---------------------------------------------------------------------------

def _text_stats(text: str) -> dict:
    return {'chars': len(text),
            'words': len(text.split()),
            'sentences_estimate': len(re.findall(r'[.!?](?:\s|$)', text))}


def _jury_summary(payload: dict) -> dict:
    detectors = []
    flagged = []
    for result in payload['results']:
        detectors.append({
            'detector_id': result['detector_id'],
            'name': result.get('name'),
            'score': result.get('score'),
            'raw_score': result.get('raw_score'),
            'raw_direction': result.get('raw_direction'),
            'verdict': result.get('verdict'),
            'confidence': result.get('confidence'),
            'threshold': result.get('threshold'),
            'signals': result.get('signals'),
            'model': result.get('model'),
            'calibration': result.get('calibration'),
        })
        if result['detector_id'] == 'stylometry':
            threshold = 0.5
            for seg in result.get('segment_scores') or []:
                if (seg.get('raw_score') or 0) >= threshold:
                    flagged.append({'detector': 'stylometry',
                                    'text': seg['text'].strip(),
                                    'score': seg.get('score'),
                                    'raw_score': seg.get('raw_score'),
                                    'start': seg.get('start'),
                                    'end': seg.get('end')})
        elif result['detector_id'] == 'lm_perplexity':
            # DEFAULT_BANDS mid point is 3.0 nats; 2.2 is the upstream warn line.
            for seg in result.get('segment_scores') or []:
                if (seg.get('raw_score') or 99) <= 2.2:
                    flagged.append({'detector': 'lm_perplexity',
                                    'text': seg['text'].strip(),
                                    'score': seg.get('score'),
                                    'raw_score': seg.get('raw_score'),
                                    'start': seg.get('start'),
                                    'end': seg.get('end'),
                                    'note': 'low surprisal (more predictable)'})
    flagged.sort(key=lambda row: (row['detector'], -(row.get('score') or 0)))
    return {'detectors': detectors,
            'consensus': payload.get('consensus'),
            'stats': payload.get('stats'),
            'duration_ms_internal': payload.get('duration_ms'),
            'flagged_count': len(flagged),
            'flagged': flagged[:40]}


def _clarity_summary(payload: dict) -> dict:
    chunks = payload['chunks']
    labels = {'ai': 0, 'uncertain': 0, 'human': 0}
    flagged = []
    scores = []
    for chunk in chunks:
        labels[chunk['doc_label']] = labels.get(chunk['doc_label'], 0) + 1
        scores.append(chunk['doc_score'])
        chunk_base = chunk['char_start']
        if chunk['doc_label'] == 'ai':
            flagged.append({'detector': 'clarity',
                            'scope': 'chunk',
                            'text': None,
                            'char_start': chunk_base,
                            'char_end': chunk['char_end'],
                            'score': chunk['doc_score'],
                            'label': chunk['doc_label']})
        for sentence in chunk.get('sentences', []):
            if sentence['label'] == 'ai':
                flagged.append({'detector': 'clarity',
                                'scope': 'sentence',
                                'text': sentence['text'].strip(),
                                'char_start': chunk_base + sentence['char_start'],
                                'char_end': chunk_base + sentence['char_end'],
                                'score': sentence['score'],
                                'label': sentence['label'],
                                'blended': sentence.get('blended')})
    flagged.sort(key=lambda row: row.get('score') or 9)
    return {'chunk_count': len(chunks),
            'chunk_labels': labels,
            'doc_score': {'min': min(scores) if scores else None,
                          'max': max(scores) if scores else None,
                          'mean': round(sum(scores) / len(scores), 4) if scores else None},
            'thresholds': chunks[0]['thresholds'] if chunks else None,
            'scored_characters_through': payload['scored_characters_through'],
            'flagged_count': len(flagged),
            'flagged': flagged[:60]}


def _detect_summary(payload: dict) -> dict:
    flagged = []
    for sentence in payload.get('sentences', []):
        if sentence and sentence.get('label') == 'AI':
            flagged.append({'detector': 'ai-detect',
                            'text': sentence['sentence'].strip(),
                            'score': sentence.get('ai_prob'),
                            'confidence': sentence.get('confidence'),
                            'label': sentence.get('label'),
                            'diagnostics': [d.get('pattern') if isinstance(d, dict) else d
                                            for d in sentence.get('diagnostics', [])]})
    flagged.sort(key=lambda row: -(row.get('score') or 0))
    return {'model': payload.get('model'),
            'model_ai_pct': payload.get('model_ai_pct'),
            'ai_count': payload.get('ai_count'),
            'human_count': payload.get('human_count'),
            'skipped_count': payload.get('skipped_count'),
            'total_sentences': payload.get('total'),
            'text_metrics': payload.get('text_metrics'),
            'pattern_totals': payload.get('pattern_totals'),
            'flagged_count': len(flagged),
            'flagged': flagged[:60]}


RUNNERS = {
    'aitextjury': (run_jury, _jury_summary),
    'clarity': (run_clarity, _clarity_summary),
    'ai-detect': (run_detect, _detect_summary),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('detector', choices=sorted(RUNNERS))
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--device', choices=['auto', 'cuda', 'cpu'], default='auto')
    args = parser.parse_args()

    enable(offline=True)
    import torch

    requested = args.device
    if requested == 'auto':
        requested = 'cuda' if torch.cuda.is_available() else 'cpu'
    if requested == 'cuda' and not torch.cuda.is_available():
        print('CUDA requested but unavailable; using CPU', flush=True)
        requested = 'cpu'
    global DEVICE
    DEVICE = requested
    if DEVICE == 'cpu':
        torch.set_num_threads(4)
        try:
            torch.set_num_interop_threads(2)
        except RuntimeError:
            pass

    text = args.input.read_text(encoding='utf-8')
    digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
    runner, summarizer = RUNNERS[args.detector]

    if DEVICE == 'cuda':
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
    started = time.perf_counter()
    payload = runner(text)
    if DEVICE == 'cuda':
        torch.cuda.synchronize()
    seconds = round(time.perf_counter() - started, 3)

    document = {
        'tool': args.detector,
        'device': DEVICE,
        'device_requested': args.device,
        'gpu': gpu_info() if DEVICE == 'cuda' else None,
        'torch_version': torch.__version__,
        'cuda_version': torch.version.cuda,
        'seconds': seconds,
        'peak_vram_mb': peak_vram_mb() if DEVICE == 'cuda' else None,
        'text': {
            'path': str(args.input.resolve()),
            'sha256': digest,
            'chars': len(text),
            'words': len(text.split()),
        },
        'score': summarizer(payload),
        'raw': payload,
        'interpretation': ('Advisory measurements, not proof of authorship or '
                           'a percentage of AI-written words.'),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2, ensure_ascii=False),
                           encoding='utf-8')
    print(f'done: {args.detector} device={DEVICE} seconds={seconds} '
          f'peak_vram_mb={document["peak_vram_mb"]}', flush=True)
    gc.collect()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
