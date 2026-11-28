"""Verify the audited text snapshot against its provenance record.

The snapshot ``.runtime/chunks/manuscript.txt`` was produced from
``sqj/main.tex`` and its ``\\input`` files before this run.  This script does
not re-extract prose (the upstream extractor expects ``\\begin{abstract}``
while the SQJ template uses ``\\abstract{...}``); it proves that the bytes we
scored are the bytes recorded in ``source-map.json`` and that every source
file still has the recorded hash.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from environment import CHUNKS, CORE


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chunks', type=Path, default=CHUNKS)
    parser.add_argument('--sqj', type=Path,
                        default=CORE.parent.parent / 'sqj')
    args = parser.parse_args()

    text_path = args.chunks / 'manuscript.txt'
    manifest = json.loads((args.chunks / 'source-map.json').read_text(encoding='utf-8'))
    text_sha = sha256(text_path)
    text = text_path.read_text(encoding='utf-8')
    sources = {}
    for relative, expected in manifest['sources'].items():
        path = args.sqj / relative
        actual = sha256(path) if path.exists() else None
        sources[relative] = {'expected': expected, 'actual': actual,
                             'match': actual == expected}
    report = {
        'manuscript': str(text_path.resolve()),
        'sha256': text_sha,
        'expected_sha256': manifest['sha256'],
        'match': text_sha == manifest['sha256'],
        'chars': len(text),
        'words': len(text.split()),
        'blocks': len(manifest['blocks']),
        'normalization_version': manifest['normalization_version'],
        'sources': sources,
        'sources_match': all(row['match'] for row in sources.values()),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report['match'] and report['sources_match'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
