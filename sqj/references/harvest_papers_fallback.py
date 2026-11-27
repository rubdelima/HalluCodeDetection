import concurrent.futures
import json
from harvest_papers import ROOT, download

ALTERNATIVES = {
 'liu2023evalplus':'https://arxiv.org/pdf/2305.01210',
 'tian2025codehalu':'https://arxiv.org/pdf/2405.00253',
 'liu2024evalperf':'https://arxiv.org/pdf/2408.06450',
 'kowalczuk2027codetrans':'https://arxiv.org/pdf/2609.20257',
 'jin2026reviewers':'https://arxiv.org/pdf/2603.00539',
 'zhan2026judge':'https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21',
 'dolcetti2026feedback':'https://iris.unive.it/bitstream/10278/5116190/1/s44163-026-01009-5.pdf',
}
def run(item):
 key,url=item
 target=ROOT/key/('alternative.html' if key=='zhan2026judge' else 'alternative.pdf')
 result=download(url,target)
 (ROOT/key/'fallback-provenance.json').write_text(json.dumps(result,indent=2)+'\n')
 print(key,result.get('status'),result.get('error'),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  list(pool.map(run,ALTERNATIVES.items()))
