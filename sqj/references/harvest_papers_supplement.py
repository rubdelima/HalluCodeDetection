"""Fetch alternate PDFs and editable arXiv source archives, with bounded timeouts."""
import hashlib,json,subprocess,time
from datetime import datetime,timezone
from pathlib import Path
from harvest_papers import ROOT

def get(key,url,name):
 out=ROOT/key;out.mkdir(parents=True,exist_ok=True);target=out/name
 log={'requested_url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat()}
 r=subprocess.run(['curl','-L','--max-time','35','--connect-timeout','10','-sS','-o',str(target),'-w','%{http_code}\n%{url_effective}\n%{content_type}',url],capture_output=True,text=True)
 log.update(exit_code=r.returncode,response_info=r.stdout,error=r.stderr or None)
 if target.exists():
  b=target.read_bytes();log.update(file=target.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
  if name.endswith('.pdf') and b.startswith(b'%PDF'):
   subprocess.run(['pdftotext','-layout',str(target),str(target.with_suffix('.txt'))],check=True)
   p=target.with_suffix('.txt');target.with_name(target.stem+'.numbered.txt').write_text('\n'.join(f'{i:06d}\t{s}' for i,s in enumerate(p.read_text().splitlines(),1))+'\n')
  if name.endswith('.tar'):
   log['archive_check']=subprocess.run(['file','-b',str(target)],capture_output=True,text=True).stdout.strip()
 (out/(name+'.fetch.json')).write_text(json.dumps(log,indent=2)+'\n')
 print(key,name,r.returncode,len(target.read_bytes()) if target.exists() else 0,flush=True)

if __name__=='__main__':
 for k,u,n in [
  ('dolcetti2026feedback','https://arxiv.org/pdf/2412.14841','alternative.pdf'),
  ('huang2024effibench','https://arxiv.org/pdf/2402.02037','alternative.pdf'),
  ('zhan2026judge','https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.21/LIPIcs.ESEM.2026.21.pdf','alternative.pdf'),
  ('patcas2026codequality','https://link.springer.com/content/pdf/10.1007/s10664-026-10858-8.pdf?pdf=button','alternative.pdf'),
 ]:get(k,u,n)
 for key,aid in [
  ('liu2023evalplus','2305.01210'),('tian2025codehalu','2405.00253'),
  ('dou2026wrongcode','2407.06153'),('lee2025hallucination','2504.20799'),
  ('liu2024evalperf','2408.06450'),('kowalczuk2027codetrans','2609.20257'),
  ('jin2026reviewers','2603.00539'),('dolcetti2026feedback','2412.14841'),
  ('chen2024selfdebug','2304.05128'),('huang2024effibench','2402.02037'),
  ('giagnorio2026quantization','2503.07103')]:
  get(key,'https://arxiv.org/src/'+aid,'arxiv-source.tar');time.sleep(3)
