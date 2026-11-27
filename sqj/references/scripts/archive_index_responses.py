"""Preserve actual checker API responses; never synthesize index records."""
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT.parents[1]/'.cache/verify-citations'
DEST=ROOT/'index_responses'


def main():
    DEST.mkdir(exist_ok=True)
    records=[]
    for source in sorted(CACHE.glob('*.json')):
        value=json.loads(source.read_text())
        if not value.get('url'): continue
        target=DEST/source.name
        shutil.copyfile(source,target)
        records.append({'file':target.name,'url':value['url'],'status':value.get('status'),'fetched_at':value.get('fetched_at'),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
    manifest={'archived_utc':datetime.now(timezone.utc).isoformat(),'note':'Actual response cache produced by check_bibtex.py. Failed requests not cached by the checker remain in bibliography_online.log. Metadata/response bodies are preserved unchanged; some request URLs include the author-supplied contact email.','records':records}
    (DEST/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(f'{len(records)} actual API response records archived')


if __name__=='__main__':main()
