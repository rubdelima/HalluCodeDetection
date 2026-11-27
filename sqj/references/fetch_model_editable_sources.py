"""Preserve editable arXiv source downloads without extracting untrusted archives."""
from pathlib import Path
import datetime, hashlib, json, time, urllib.request, tarfile

SOURCES = {
    'rastogi2025devstral': '2509.25193',
    'gemmateam2025gemma3': '2503.19786',
    'gemmateam2026gemma4': '2607.02770',
    'openai2025gptoss': '2508.10925',
    'hui2024qwen25coder': '2409.12186',
    'yang2025qwen3': '2505.09388',
}

def main():
    root = Path(__file__).resolve().parent / 'sources'
    for key, arxiv_id in SOURCES.items():
        target = root / key
        url = f'https://arxiv.org/src/{arxiv_id}'
        rec = {'requested_url': url, 'retrieved_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'extracted': False}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'SQJ-reference-audit/1.0'}), timeout=60) as response:
                content = response.read()
                rec.update(final_url=response.url, http_status=response.status, content_type=response.headers.get('Content-Type'))
            rec.update(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
            if content.startswith(b'%PDF') or content.lstrip().lower().startswith((b'<!doctype html', b'<html')):
                rec['status'] = 'NOT_EDITABLE_SOURCE'
                (target / 'source-download.response').write_bytes(content)
            else:
                dest = target / 'source.tar'
                dest.write_bytes(content)
                if tarfile.is_tarfile(dest):
                    with tarfile.open(dest) as archive:
                        names = archive.getnames()
                    rec.update(status='SOURCE_ARCHIVE', file='source.tar', archive_members=len(names), latex_members=[n for n in names if n.endswith('.tex')])
                else:
                    rec.update(status='RECEIVED_NON_TAR_REQUIRES_INSPECTION', file='source.tar')
        except Exception as exc:
            rec.update(status='UNAVAILABLE', error=str(exc))
        (target / 'source-download.json').write_text(json.dumps(rec, indent=2))
        print(key, rec['status'], rec.get('bytes'), flush=True)
        time.sleep(3)

if __name__ == '__main__':
    main()
