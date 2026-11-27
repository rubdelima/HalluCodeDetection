"""Save actual primary documents, response provenance, and line-addressable text."""
import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parents[1] / 'sources'
SOURCES = {
    'hu2022lora': [('landing.html','https://openreview.net/forum?id=nZeVKeeFYf9'), ('arxiv-paper.pdf','https://arxiv.org/pdf/2106.09685'), ('arxiv.html','https://arxiv.org/abs/2106.09685'), ('source.tar','https://arxiv.org/src/2106.09685'), ('publication.html','https://www.microsoft.com/en-us/research/publication/lora-low-rank-adaptation-of-large-language-models/')],
    'dettmers2023qlora': [('landing.html','https://arxiv.org/abs/2305.14314'), ('paper.pdf','https://arxiv.org/pdf/2305.14314'), ('source.tar','https://arxiv.org/src/2305.14314'), ('publication.html','https://papers.neurips.cc/paper_files/paper/2023/hash/1feb87871436031bdc0f2beaa62a049b-Abstract-Conference.html'), ('published-paper.pdf','https://proceedings.neurips.cc/paper_files/paper/2023/file/1feb87871436031bdc0f2beaa62a049b-Paper-Conference.pdf')],
    'akiba2019optuna': [('metadata.json','https://api.crossref.org/works/10.1145/3292500.3330701'), ('landing.html','https://arxiv.org/abs/1907.10902'), ('paper.pdf','https://arxiv.org/pdf/1907.10902'), ('source.tar','https://arxiv.org/src/1907.10902'), ('reproducibility.html','https://optuna.readthedocs.io/en/stable/faq.html#how-can-i-obtain-reproducible-optimization-results')],
    'chen2021humaneval': [('landing.html','https://arxiv.org/abs/2107.03374'), ('paper.pdf','https://arxiv.org/pdf/2107.03374'), ('source.tar','https://arxiv.org/src/2107.03374')],
    'austin2021mbpp': [('landing.html','https://arxiv.org/abs/2108.07732'), ('paper.pdf','https://arxiv.org/pdf/2108.07732'), ('source.tar','https://arxiv.org/src/2108.07732')],
    'pythoncompile': [('landing.html','https://docs.python.org/3.13/library/functions.html#compile')],
    'microsoftpyright': [('README.md','https://raw.githubusercontent.com/microsoft/pyright/main/README.md'), ('type-concepts.md','https://raw.githubusercontent.com/microsoft/pyright/main/docs/type-concepts.md'), ('repository.json','https://api.github.com/repos/microsoft/pyright'), ('commit.json','https://api.github.com/repos/microsoft/pyright/commits/main')],
}


def main():
    for key, urls in SOURCES.items():
        folder = OUT / key
        folder.mkdir(parents=True, exist_ok=True)
        manifest = {'key':key,'retrieved_utc':datetime.now(timezone.utc).isoformat(),'files':[],'failures':[]}
        for filename, url in urls:
            path = folder / filename
            if path.exists() and (folder/'manifest.json').exists():
                old = json.loads((folder/'manifest.json').read_text())
                match = next((f for f in old.get('files',[]) if f['file']==filename),None)
                if match:
                    manifest['files'].append(match)
                    continue
            try:
                response = requests.get(url,timeout=50,headers={'User-Agent':'HalluCodeDetection-reference-audit/1.0'})
                response.raise_for_status()
                if filename.endswith('.pdf') and not response.content.startswith(b'%PDF'):
                    raise ValueError('Response is not PDF')
                if filename.endswith('.tar') and 'text/html' in response.headers.get('Content-Type',''):
                    raise ValueError('Response is HTML, not source archive')
                path.write_bytes(response.content)
                info={'file':filename,'requested_url':url,'final_url':response.url,'http_status':response.status_code,'content_type':response.headers.get('Content-Type'),'sha256':hashlib.sha256(response.content).hexdigest(),'bytes':len(response.content),'retrieved_utc':datetime.now(timezone.utc).isoformat()}
                manifest['files'].append(info)
                if filename.endswith('.pdf'):
                    target='paper.txt' if filename in ('paper.pdf','arxiv-paper.pdf') else path.stem+'.txt'
                    subprocess.run(['pdftotext','-layout',str(path),str(folder/target)],check=True)
                elif filename.endswith('.html'):
                    soup=BeautifulSoup(response.content,'html.parser')
                    for tag in soup(['script','style','nav','header','footer']): tag.decompose()
                    (folder/(filename+'.txt')).write_text(soup.get_text('\n',strip=True))
                print(key,filename,response.status_code,len(response.content),flush=True)
            except Exception as error:
                manifest['failures'].append({'file':filename,'url':url,'error':str(error),'retrieved_utc':datetime.now(timezone.utc).isoformat()})
                print(key,filename,'FAILED',str(error)[:120],flush=True)
            (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
            time.sleep(1)
        for path in folder.glob('*.txt'):
            if '.numbered.' in path.name: continue
            numbered=path.with_name(path.stem+'.numbered.txt')
            numbered.write_text('\n'.join(f'{n:05d} {line}' for n,line in enumerate(path.read_text().splitlines(),1))+'\n')
        (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__': main()
