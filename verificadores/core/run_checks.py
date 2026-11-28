"""Run the pinned detectors against the manuscript snapshot.

Requires the project ``AGENTS.md`` conventions: nothing under ``sqj/``,
``article/``, ``src/``, configuration, data or the project ``.venv`` is
modified.  Every artifact is written under ``verificadores``.

Examples
--------
python run_checks.py jury --chunk c011
python run_checks.py clarity --chunk c011 --device cpu --label cpu-fallback
python run_checks.py full
python run_checks.py all --tools jury clarity aidetect
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from environment import CHUNKS, CORE, REPORTS, RUNTIME, enable, model_snapshot_info

TOOL_MAP = {
    'jury': 'aitextjury',
    'clarity': 'clarity',
    'aidetect': 'ai-detect',
}
DEFAULT_TOOLS = ['jury', 'clarity', 'aidetect']


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _select_input(label: str, source: Path, chunk: str | None,
                  chunk_index: int | None) -> tuple[Path, dict]:
    """Return the text file to score plus provenance metadata."""
    if chunk or chunk_index is not None:
        rows = json.loads((CHUNKS / 'chunks.json').read_text(encoding='utf-8'))
        if chunk:
            row = next((r for r in rows if r['id'] == chunk), None)
            if row is None:
                raise SystemExit(f'chunk id not found: {chunk}')
        else:
            try:
                row = rows[chunk_index]
            except IndexError:
                raise SystemExit(f'chunk index out of range: {chunk_index}')
        target = CHUNKS / f'{label}-{row["id"]}.txt'
        target.write_text(row['text'].rstrip() + '\n', encoding='utf-8')
        return target, {'kind': 'chunk', 'id': row['id'], 'source': row['source'],
                        'line': row['line'], 'section': row['section']}
    return source, {'kind': 'full-manuscript', 'path': str(source.resolve())}


def _run_one(tool: str, input_path: Path, out_dir: Path, device: str,
             timeout: int) -> dict:
    detector = TOOL_MAP[tool]
    raw_path = out_dir / f'{tool}.raw.json'
    log_path = out_dir / f'{tool}.log'
    failures = []
    attempts = []
    for attempt_device in ([device] if device == 'cpu' else ['cuda', 'cpu']):
        cmd = [sys.executable, str(CORE / 'model_checks.py'), detector,
               str(input_path), str(raw_path), '--device', attempt_device]
        env = dict(os.environ)
        env['PYTHONUNBUFFERED'] = '1'
        env['PYTHONUTF8'] = '1'
        started = time.perf_counter()
        result = subprocess.run(cmd, cwd=str(CORE), env=env, text=True,
                                capture_output=True, timeout=timeout)
        seconds = round(time.perf_counter() - started, 2)
        attempts.append({'device': attempt_device, 'exit_code': result.returncode,
                         'seconds': seconds})
        with log_path.open('a', encoding='utf-8') as log:
            log.write(f'\n=== {time.strftime("%Y-%m-%d %H:%M:%S")} '
                      f'{detector} device={attempt_device} ===\n')
            log.write('CMD: ' + ' '.join(cmd) + '\n')
            log.write(result.stdout)
            if result.stderr:
                log.write('\n--- stderr ---\n' + result.stderr)
            log.write(f'\nEXIT={result.returncode} seconds={seconds}\n')
        if result.returncode == 0 and raw_path.exists():
            document = json.loads(raw_path.read_text(encoding='utf-8'))
            document['attempts'] = attempts
            document['fallback_used'] = attempt_device != device and device != 'cpu'
            if document['fallback_used']:
                document['fallback_reason'] = failures[-1] if failures else 'CUDA attempt failed'
            return {'status': 'completed', 'document': document}
        failures.append(
            f'{attempt_device} exit {result.returncode}: '
            + (result.stderr.strip().splitlines()[-1] if result.stderr.strip() else 'no stderr'))
        if attempt_device == 'cuda' and device != 'cpu':
            print(f'{tool}: CUDA attempt failed, falling back to CPU', flush=True)
    return {'status': 'failed', 'attempts': attempts, 'failures': failures}


def _normalise(tool: str, result: dict, input_path: Path, provenance: dict,
               device: str) -> dict:
    if result['status'] != 'completed':
        return {'tool': tool, 'detector': TOOL_MAP[tool], 'status': 'failed',
                'device_requested': device, 'attempts': result['attempts'],
                'failures': result['failures'], 'text': provenance,
                'text_sha256': _sha256(input_path)}
    doc = result['document']
    return {
        'tool': tool,
        'detector': TOOL_MAP[tool],
        'status': 'completed',
        'device': doc['device'],
        'device_requested': device,
        'fallback_used': doc.get('fallback_used', False),
        'fallback_reason': doc.get('fallback_reason'),
        'gpu': doc['gpu'],
        'torch_version': doc['torch_version'],
        'cuda_version': doc['cuda_version'],
        'seconds': doc['seconds'],
        'peak_vram_mb': doc['peak_vram_mb'],
        'attempts': doc['attempts'],
        'text': {**provenance, 'sha256': doc['text']['sha256'],
                 'chars': doc['text']['chars'], 'words': doc['text']['words']},
        'text_sha256': doc['text']['sha256'],
        'score': doc['score'],
        'flagged': doc['score'].get('flagged', []),
    }


def _write_summary(out_dir: Path, tools: list[str], reports: dict,
                   provenance: dict, device: str) -> None:
    text_sha = next((report.get('text_sha256') for report in reports.values()
                     if report.get('text_sha256')), None)
    summary = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'text': provenance,
        'text_sha256': text_sha,
        'device_requested': device,
        'models': model_snapshot_info(),
        'tools': {name: {k: v for k, v in report.items() if k != 'flagged'}
                  for name, report in reports.items()},
        'flagged_counts': {name: len(report.get('flagged') or [])
                           for name, report in reports.items()},
    }
    (out_dir / 'summary.json').write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')

    lines = ['# Detector run summary', '',
             f"- text: `{json.dumps(provenance, ensure_ascii=False)}`",
             f"- sha256: `{text_sha}`",
             f"- requested device: {device}", '',
             '| tool | status | device | seconds | peak VRAM MB | flagged |',
             '|---|---|---|---|---|---|']
    for name in tools:
        r = reports[name]
        lines.append(
            f"| {name} | {r['status']} | {r.get('device', '-')} | "
            f"{r.get('seconds', '-')} | {r.get('peak_vram_mb', '-')} | "
            f"{len(r.get('flagged') or [])} |")
    lines += ['', 'Advisory measurements only; scores are not calibrated for this '
              'manuscript and are not proof of authorship.']
    (out_dir / 'summary.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command',
                        help='jury | clarity | aidetect | full | all | <run label>')
    parser.add_argument('--label', help='output subdirectory under relatorios/')
    parser.add_argument('--tools', nargs='+', default=None,
                        choices=sorted(TOOL_MAP),
                        help='override the tools selected by the command')
    parser.add_argument('--input', type=Path, default=CHUNKS / 'manuscript.txt')
    parser.add_argument('--chunk', help='chunk id from chunks.json, e.g. c011')
    parser.add_argument('--chunk-index', type=int)
    parser.add_argument('--device', choices=['auto', 'cuda', 'cpu'], default='auto')
    parser.add_argument('--timeout', type=int, default=2400)
    parser.add_argument('--force', action='store_true',
                        help='reuse a label already bound to another text hash')
    args = parser.parse_args()

    if args.command in TOOL_MAP:
        tools = [args.command]
        label = args.label or f'smoke-{args.command}'
    elif args.command in ('full', 'all'):
        tools = args.tools or DEFAULT_TOOLS
        label = args.label or args.command
    else:
        tools = args.tools or DEFAULT_TOOLS
        label = args.label or args.command

    enable(offline=True)
    import torch
    device = args.device
    if device == 'auto':
        device = 'cuda' if torch.cuda.is_available() else 'cpu'

    out_dir = REPORTS / label
    out_dir.mkdir(parents=True, exist_ok=True)
    input_path, provenance = _select_input(label, args.input, args.chunk,
                                           args.chunk_index)
    text_sha = _sha256(input_path)
    manifest_path = out_dir / 'manifest.json'
    if manifest_path.exists() and not args.force:
        old = json.loads(manifest_path.read_text(encoding='utf-8'))
        if old.get('text_sha256') != text_sha:
            raise SystemExit(
                f'{out_dir} already contains a different text '
                f'({old.get("text_sha256")} != {text_sha}); choose another label')
    manifest = {
        'label': label, 'text_sha256': text_sha, 'text': provenance,
        'input_path': str(input_path.resolve()), 'device_requested': device,
        'models': model_snapshot_info(), 'tools': tools,
        'created_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                             encoding='utf-8')

    reports = {}
    for tool in tools:
        print(f'Running {tool} ({label}) on {input_path.name}', flush=True)
        result = _run_one(tool, input_path, out_dir, device, args.timeout)
        report = _normalise(tool, result, input_path, provenance, device)
        report['raw_json'] = str((out_dir / f'{tool}.raw.json').resolve())
        report['log'] = str((out_dir / f'{tool}.log').resolve())
        (out_dir / f'{tool}.json').write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
        reports[tool] = report
        print(f"{tool}: {report['status']} device={report.get('device')} "
              f"seconds={report.get('seconds')}", flush=True)

    if reports:
        _write_summary(out_dir, tools, reports, provenance, device)
    ok = all(r['status'] == 'completed' for r in reports.values())
    print(f'OVERALL={"ok" if ok else "failed"} dir={out_dir}', flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
