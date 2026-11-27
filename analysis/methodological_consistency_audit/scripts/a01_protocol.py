#!/usr/bin/env python3
"""A01 audit-only: Phase 6 cohort flow, cycle semantics and stop logic from stored records."""
import json, sys, hashlib, csv
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'analysis/methodological_consistency_audit'/'A01'
FILES={
 'direct_legacy': ROOT/'data/results/evalplus/phase6_local_tools_legacy_direct/generation_with_tools.jsonl',
 'agentic_local': ROOT/'data/results/evalplus/phase6_local_agentic/generation_with_tools.jsonl',
 'hosted_phase6': ROOT/'data/results/evalplus/phase6/generation_with_tools.jsonl',
}
CACHE=Path.home()/'.cache/evalplus'
def available_tasks():
    ids=set()
    for name in ('HumanEvalPlus-v0.1.10.jsonl','MbppPlus-v0.2.0.jsonl'):
        p=CACHE/name
        if not p.exists(): return None
        for line in p.open():
            try: ids.add(json.loads(line)['task_id'])
            except Exception: pass
    return ids
ex_by=available_tasks()
sha=lambda s: hashlib.sha1(s.encode()).hexdigest()

def main():
    flow=[]; cycles=[]; coverage=[]; traj={}
    for name,path in FILES.items():
        rows=[json.loads(l) for l in path.open()]
        models=Counter(r['model'] for r in rows)
        tasks=len({r['task_id'] for r in rows})
        keys=Counter((r['model'],r['task_id']) for r in rows)
        dup=sum(1 for v in keys.values() if v>1)
        miss_task=miss_final=both=evaluable=0
        ch=[]
        for r in rows:
            t_ok=r['task_id'] in ex_by
            f_ok=bool((r.get('final_code') or '').strip())
            if not t_ok: miss_task+=1
            if not f_ok: miss_final+=1
            if not t_ok and not f_ok: both+=1
            if t_ok and f_ok: evaluable+=1
            ch.append(len(r.get('rounds') or []))
        flow.append(dict(cohort=name, rows=len(rows), models=len(models), tasks=tasks, duplicates=dup,
                         missing_task=miss_task, missing_final=miss_final, both_missing=both,
                         evaluable=evaluable, sum_identity=(len(rows)-miss_task-miss_final+both==evaluable)))
        for k in range(1,6): cycles.append(dict(cohort=name, cycles=k, runs=ch.count(k)))
        cycles.append(dict(cohort=name, cycles='mean', runs=round(sum(ch)/len(ch),6)))
        cycles.append(dict(cohort=name, cycles='cap5', runs=sum(1 for x in ch if x>=5)))
        for m,n in sorted(models.items()):
            sel=[r for r in rows if r['model']==m]
            ev=sum(1 for r in sel if r['task_id'] in ex_by and (r.get('final_code') or '').strip())
            coverage.append(dict(cohort=name, model=m, rows=n, evaluable=ev))
        # structural checks
        final_eq_last=sum(1 for r in rows if r.get('rounds') and (r.get('final_code') or '')==r['rounds'][-1]['code'])
        final_eq_first=sum(1 for r in rows if r.get('rounds') and (r.get('final_code') or '')==r['rounds'][0]['code'])
        versions=Counter(len({sha(x['code']) for x in r.get('rounds') or []}) for r in rows)
        last_dec=Counter((r.get('rounds') or [{}])[-1].get('decision') for r in rows)
        traj[name]=dict(final_eq_last_round=final_eq_last, final_eq_first_round=final_eq_first,
                        versions=dict(sorted(versions.items())),
                        last_decision=dict(last_dec))
        # sample: first cap and first early stop with >=2 rounds
        cap=next((r for r in rows if len(r.get('rounds') or [])>=5), None)
        early=next((r for r in rows if len(r.get('rounds') or [])==2), None)
        traj[name+'_sample']={}
        for label,r in (('cap',cap),('early',early)):
            if not r: continue
            traj[name+'_sample'][label]=dict(model=r['model'], task=r['task_id'],
                rounds=[dict(n=x['round_number'], code_sha=sha(x['code'])[:12], decision=x.get('decision'),
                             compile_ok=bool((x.get('tool_feedback') or {}).get('compile_ok')),
                             pyright_ok=bool((x.get('tool_feedback') or {}).get('pyright_ok'))) for x in r.get('rounds') or []],
                final_sha=sha(r.get('final_code') or '')[:12], levels=r.get('levels'), exception=str(r.get('exception_type')))
    for fn,data in (('cohort-flow.csv',flow),('cycle-stats.csv',cycles),('model-coverage.csv',coverage)):
        with (OUT/fn).open('w',newline='') as h:
            w=csv.DictWriter(h,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    (OUT/'trajectory-structure.json').write_text(json.dumps(traj,indent=2))
    print(json.dumps({'flow':flow,'structure':{k:v for k,v in traj.items() if 'sample' not in k}},indent=1))

if __name__=='__main__': main()
