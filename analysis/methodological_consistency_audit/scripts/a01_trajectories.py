#!/usr/bin/env python3
import json, hashlib, difflib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
A=ROOT/'analysis/methodological_consistency_audit'/'A01'
FILES={'direct':ROOT/'data/results/evalplus/phase6_local_tools_legacy_direct/generation_with_tools.jsonl',
'agentic':ROOT/'data/results/evalplus/phase6_local_agentic/generation_with_tools.jsonl',
'hosted':ROOT/'data/results/evalplus/phase6/generation_with_tools.jsonl'}
sha=lambda s: hashlib.sha1(s.encode()).hexdigest()[:12]
sel={('direct','gemma3:4b','Mbpp/141'):'cap',('direct','gpt-oss:20b','HumanEval/118'):'early',
('agentic','gpt-oss:20b','HumanEval/132'):'cap',('agentic','gpt-oss:20b','HumanEval/153'):'early',
('hosted','mimo-v2.5','Mbpp/440'):'cap',('hosted','mimo-v2.5','HumanEval/132'):'early'}
out={}
for proto,path in FILES.items():
    for line in path.open():
        r=json.loads(line)
        k=(proto,r['model'],r['task_id'])
        if k not in sel: continue
        rounds=[]
        prev=None
        for x in r.get('rounds') or []:
            code=x.get('code') or ''
            diff=''
            if prev is not None:
                diff='\n'.join(list(difflib.unified_diff(prev.splitlines(), code.splitlines(), lineterm='', n=1))[:12])
            rounds.append(dict(n=x['round_number'], code_sha=sha(code), code_len=len(code),
                               decision=x.get('decision'), assessment=(x.get('assessment') or '')[:240],
                               compile_ok=bool((x.get('tool_feedback') or {}).get('compile_ok')),
                               pyright_ok=bool((x.get('tool_feedback') or {}).get('pyright_ok')),
                               compile_diag=str((x.get('tool_feedback') or {}).get('compile_diagnostics'))[:200],
                               diff_from_prev=diff))
            prev=code
        out[f'{proto}|{r["model"]}|{r["task_id"]}']=dict(kind=sel[k], rounds=rounds,
            final_sha=sha(r.get('final_code') or ''), final_len=len(r.get('final_code') or ''),
            levels=r.get('levels'), exception=r.get('exception_type'))
(A/'trajectory-excerpts.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:{'kind':v['kind'],'rounds':[x['n'] for x in v['rounds']],'dec':[x['decision'] for x in v['rounds']],'final':v['final_sha']} for k,v in out.items()},indent=1))
