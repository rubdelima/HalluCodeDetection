"""Capture official model references; fetched bytes are preserved, never synthesized."""
from pathlib import Path
import datetime, hashlib, json, urllib.request, urllib.error, subprocess, re, time
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent / 'sources'
SOURCES = {
 'rastogi2025devstral': [('arxiv.html','https://arxiv.org/abs/2509.25193'),('paper.pdf','https://arxiv.org/pdf/2509.25193')],
 'mistralai2025devstral2':[('release.html','https://mistral.ai/news/devstral-2-vibe-cli/'),('checkpoint.md','https://huggingface.co/mistralai/Devstral-Small-2-24B-Instruct-2512/raw/main/README.md')],
 'zai2025glm47flash':[('card.html','https://huggingface.co/zai-org/GLM-4.7-Flash'),('card.md','https://huggingface.co/zai-org/GLM-4.7-Flash/raw/main/README.md'),('metadata.json','https://huggingface.co/api/models/zai-org/GLM-4.7-Flash')],
 'gemmateam2025gemma3':[('arxiv.html','https://arxiv.org/abs/2503.19786'),('paper.pdf','https://arxiv.org/pdf/2503.19786')],
 'gemmateam2026gemma4':[('arxiv.html','https://arxiv.org/abs/2607.02770'),('paper.pdf','https://arxiv.org/pdf/2607.02770')],
 'openai2025gptoss':[('arxiv.html','https://arxiv.org/abs/2508.10925'),('paper.pdf','https://arxiv.org/pdf/2508.10925'),('card.md','https://huggingface.co/openai/gpt-oss-20b/raw/main/README.md')],
 'meta2026museglimmer':[('card.html','https://huggingface.co/meta-models/Muse-Glimmer-30B'),('card.md','https://huggingface.co/meta-models/Muse-Glimmer-30B/raw/main/README.md'),('metadata.json','https://huggingface.co/api/models/meta-models/Muse-Glimmer-30B')],
 'ornithteam2026ornith15':[('release.html','https://ornith.ai/ornith_1_5.html')],
 'hui2024qwen25coder':[('arxiv.html','https://arxiv.org/abs/2409.12186'),('paper.pdf','https://arxiv.org/pdf/2409.12186')],
 'yang2025qwen3':[('arxiv.html','https://arxiv.org/abs/2505.09388'),('paper.pdf','https://arxiv.org/pdf/2505.09388')],
 'qwenteam2025qwen3coder':[('release.html','https://qwenlm.github.io/blog/qwen3-coder/'),('checkpoint.md','https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct/raw/main/README.md')],
 'deepseekai2026deepseekv41flash':[('card.html','https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash'),('card.md','https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/raw/main/README.md'),('metadata.json','https://huggingface.co/api/models/deepseek-ai/DeepSeek-V4.1-Flash')],
 'xiaomimimo2026mimov26flash':[('card.html','https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL'),('card.md','https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/raw/main/README.md'),('metadata.json','https://huggingface.co/api/models/XiaomiMiMo/MiMo-V2.6-Flash-RL')],
 'qwen38_27b_supplement':[('card.html','https://huggingface.co/Qwen/Qwen3.8-27B'),('card.md','https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/README.md'),('metadata.json','https://huggingface.co/api/models/Qwen/Qwen3.8-27B')],
}

class Text(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]; self.hide=0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.hide += 1
        if tag in ('p','div','h1','h2','h3','li','tr','br'): self.parts.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script','style') and self.hide: self.hide -= 1
        if tag in ('p','div','h1','h2','h3','li','tr'): self.parts.append('\n')
    def handle_data(self, s):
        if not self.hide: self.parts.append(s)

def main():
    for key, sources in SOURCES.items():
        dest=ROOT/key; dest.mkdir(parents=True,exist_ok=True); records=[]
        for name,url in sources:
            rec={'requested_url':url,'file':name,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
            try:
                with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SQJ-reference-audit/1.0'}),timeout=60) as response:
                    data=response.read(); rec.update(final_url=response.url,http_status=response.status,content_type=response.headers.get('Content-Type'))
                (dest/name).write_bytes(data); rec.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
                if name.endswith('.pdf') and data.startswith(b'%PDF'):
                    subprocess.run(['pdftotext','-layout',str(dest/name),str(dest/'paper.txt')],check=True)
                elif name.endswith('.html'):
                    p=Text();p.feed(data.decode('utf-8',errors='replace')); text='\n'.join(' '.join(s.split()) for s in ''.join(p.parts).splitlines() if s.strip()); (dest/(name+'.txt')).write_text(text)
            except Exception as e: rec['error']=str(e)
            records.append(rec)
            print(key,name,rec.get('http_status',rec.get('error')),flush=True)
            if 'arxiv.org' in url: time.sleep(3)
        for file in list(dest.glob('*.txt'))+list(dest.glob('*.md')):
            (dest/(file.name+'.numbered')).write_text(''.join(f'{i:05d}\t{line}\n' for i,line in enumerate(file.read_text().splitlines(),1)))
        (dest/'manifest.json').write_text(json.dumps({'key':key,'captures':records},indent=2))

if __name__=='__main__': main()
