"""Preserve official software evidence supporting EvalPlus' two task families."""
import hashlib,json,subprocess
from datetime import datetime,timezone
from pathlib import Path

root=Path(__file__).resolve().parent/'evalplus_software'
root.mkdir(parents=True,exist_ok=True)
sources=[
 ('release-v0.2.0.html','https://github.com/evalplus/evalplus/releases/tag/v0.2.0'),
 ('release-v0.2.0.json','https://api.github.com/repos/evalplus/evalplus/releases/tags/v0.2.0'),
 ('README-v0.2.0.md','https://raw.githubusercontent.com/evalplus/evalplus/v0.2.0/README.md'),
 ('README-current.md','https://raw.githubusercontent.com/evalplus/evalplus/master/README.md'),
 ('official-site.html','https://evalplus.github.io/'),
]
records=[]
for name,url in sources:
 p=root/name;r=subprocess.run(['curl','-L','--max-time','35','--connect-timeout','10','-sS','-o',str(p),'-w','%{http_code}\n%{url_effective}\n%{content_type}',url],capture_output=True,text=True)
 log=dict(url=url,retrieved_utc=datetime.now(timezone.utc).isoformat(),exit_code=r.returncode,response_info=r.stdout,error=r.stderr or None)
 if p.exists():
  data=p.read_bytes();log.update(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
 records.append(log)
(root/'provenance.json').write_text(json.dumps(records,indent=2)+'\n')
print([(x['file'],x['response_info'].splitlines()[0]) for x in records if 'file' in x])
