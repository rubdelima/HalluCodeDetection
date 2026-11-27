"""Inventory only the TeX inputs actually included by sqj/main.tex."""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'references'
spec = importlib.util.spec_from_file_location('citation_checker', '/home/rublima/.codex/skills/verify-citations/scripts/check_bibtex.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def uncomment(text):
    return re.sub(r'(?<!\\)%[^\n]*', lambda m: ' ' * len(m[0]), text)


def main():
    main_file = ROOT / 'main.tex'
    inputs = [main_file]
    main_text = uncomment(main_file.read_text())
    inputs += [ROOT / (name + '.tex') for name in re.findall(r'\\input\{([^}]+)\}', main_text)]
    entries = checker.parse_bibtex((ROOT / 'refs.bib').read_text())
    occurrences = []
    for file in inputs:
        raw = file.read_text()
        clean = uncomment(raw)
        for match in re.finditer(r'\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}', clean):
            start = clean.rfind('\n\n', 0, match.start()) + 2
            end = clean.find('\n\n', match.end())
            if end == -1:
                end = len(raw)
            occurrences.append({'id': f'C{len(occurrences)+1:03d}', 'file': str(file.relative_to(ROOT)),
                                'line': clean.count('\n', 0, match.start()) + 1,
                                'keys': [key.strip() for key in match[1].split(',')],
                                'context': raw[start:end].strip(), 'command': match[0]})
    used = {key for row in occurrences for key in row['keys']}
    keys = {entry['key'] for entry in entries}
    payload = {'inputs': [str(p.relative_to(ROOT)) for p in inputs], 'entries': entries,
               'occurrences': occurrences, 'cited_keys': sorted(used), 'missing': sorted(used-keys),
               'uncited': sorted(keys-used), 'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs + [ROOT/'refs.bib']}}
    (OUT / 'inventory.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n')
    lines = ['# Todas as ocorrências de citação no manuscrito', '',
             'Inventário automático dos arquivos efetivamente incluídos por `sqj/main.tex`. '
             '`shortcites` apenas configura a apresentação dos nomes; não é uma citação. '
             'Comentários e seções não incluídas foram excluídos.', '',
             f'{len(entries)} entradas; {len(used)} chaves citadas; {len(occurrences)} comandos; '
             f'{sum(len(o["keys"]) for o in occurrences)} associações ocorrência–fonte.', '',
             f'Chaves ausentes: {payload["missing"]}. Entradas não citadas: {payload["uncited"]}.', '']
    for row in occurrences:
        lines += [f'## {row["id"]} — {row["file"]}:{row["line"]}', '',
                  'Fontes: '+', '.join(f'`{k}`' for k in row['keys'])+'.', '',
                  'Trecho literal do manuscrito:', '', '```latex', row['context'], '```', '']
    (OUT / 'OCORRENCIAS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({key: payload[key] for key in ('missing', 'uncited')}))
    print(f'{len(entries)} entries, {len(occurrences)} occurrences, {sum(len(o["keys"]) for o in occurrences)} pairs')


if __name__ == '__main__':
    main()
