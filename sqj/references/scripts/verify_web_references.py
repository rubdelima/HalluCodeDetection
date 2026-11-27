"""Validate all current Web references against their actual official documents."""
import hashlib
import importlib.util
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('checker','/home/rublima/.codex/skills/verify-citations/scripts/check_bibtex.py')
CHECKER=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(CHECKER)
EXPECT={
 'mistralai2025devstral2':['Devstral Small 2','24B'],
 'zai2026glm47flash':['GLM-4.7-Flash','30B'],
 'meta2026museglimmer':['Muse Glimmer','29.6B'],
 'ornithteam2026ornith15':['Ornith-1.5','35B'],
 'qwenteam2026qwen38':['Qwen3.8-27B','27B'],
 'qwenteam2025qwen3coder30b':['Qwen3-Coder-30B-A3B-Instruct','30.5B'],
 'deepseekai2026deepseekv41flash':['DeepSeek-V4.1-Flash','552B'],
 'xiaomimimo2026mimov26flash':['MiMo-V2.6-Flash-RL','309B'],
 'pythoncompile':['Compile the','code or AST object'],
 'microsoftpyright':['static type checker for Python','Pyright']
}


def normalize(value):return re.sub(r'\s+',' ',value).lower()


def main():
    output=ROOT/'revision_sources/live_web_recheck';output.mkdir(exist_ok=True)
    results=[]
    for entry in CHECKER.parse_bibtex((ROOT.parent/'refs.bib').read_text()):
        if entry['key'] not in EXPECT:continue
        key=entry['key'];url=re.sub(r'\\url\{([^}]+)\}',r'\1',entry['fields']['url'])
        record={'key':key,'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat()}
        try:
            response=requests.get(url,timeout=45,headers={'User-Agent':'HalluCodeDetection citation verification (mailto:rnl2@cin.ufpe.br)'})
            response.raise_for_status();soup=BeautifulSoup(response.content,'html.parser')
            for tag in soup(['script','style']):tag.decompose()
            text=soup.get_text('\n',strip=True);checks={token:normalize(token) in normalize(text) for token in EXPECT[key]}
            html_path=output/(key+'.html');text_path=output/(key+'.txt');html_path.write_bytes(response.content);text_path.write_text(text)
            record.update(status=response.status_code,final_url=response.url,html_file=str(html_path.relative_to(ROOT)),text_file=str(text_path.relative_to(ROOT)),sha256=hashlib.sha256(response.content).hexdigest(),identity_checks=checks,verdict='VERIFIED_OFFICIAL_WEB' if all(checks.values()) else 'NEEDS_REVIEW')
        except Exception as error:record.update(verdict='BLOCKED',error=str(error))
        results.append(record);print(key,record['verdict'],flush=True)
        (ROOT/'web_recheck.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n');time.sleep(1)
    assert len(results)==10,len(results)


if __name__=='__main__':main()
