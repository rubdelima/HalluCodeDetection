"""Archive primary records supporting the authorized model-reference corrections."""
from pathlib import Path
import urllib.request, json, datetime, hashlib, subprocess
ROOT=Path(__file__).resolve().parent
URLS={
 'qwen30_metadata.json':'https://huggingface.co/api/models/Qwen/Qwen3-Coder-30B-A3B-Instruct',
 'qwen38_metadata.json':'https://huggingface.co/api/models/Qwen/Qwen3.8-27B',
 'glm_release_summary.pdf':'https://cdn.bigmodel.cn/static/platform/files/docs/GLM-4%20family%20Training%20Data%20Summary.pdf',
 'opencode_go.html':'https://opencode.ai/docs/console/go/',
 'opencode_models.json':'https://opencode.ai/inference/go/v1/models',
 'xiaomi_opencode_integration.html':'https://mimo.mi.com/docs/en-US/tokenplan/integration/opencode',
 'xiaomi_release.html':'https://mimo.mi.com/docs/en-US/news/latest',
}
def get(name,url):
 rec={'requested_url':url,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SQJ-reference-audit/1.0'}),timeout=60) as r:
   b=r.read();rec.update(final_url=r.url,http_status=r.status,content_type=r.headers.get('Content-Type'))
  (ROOT/name).write_bytes(b);rec.update(file=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
  if name.endswith('.pdf') and b.startswith(b'%PDF'):subprocess.run(['pdftotext','-layout',str(ROOT/name),str(ROOT/(name+'.txt'))],check=True)
 except Exception as e:rec['error']=str(e)
 (ROOT/(name+'.fetch.json')).write_text(json.dumps(rec,indent=2))
 print(name,rec.get('http_status',rec.get('error')),flush=True)
 return rec
def main():
 for name,url in URLS.items():get(name,url)
 for model,name in [('Qwen/Qwen3-Coder-30B-A3B-Instruct','qwen30'),('Qwen/Qwen3.8-27B','qwen38')]:
  p=ROOT/(name+'_metadata.json')
  if p.exists():
   d=json.loads(p.read_text());sha=d['sha'];get(name+'_pinned_card.md',f'https://huggingface.co/{model}/raw/{sha}/README.md')
if __name__=='__main__':main()
