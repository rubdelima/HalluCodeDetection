#!/usr/bin/env python3
import csv, json, hashlib
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TAB=ROOT/'analysis/supervisor_feedback_existing_data/tables'
db={}
for line in open(ROOT/'data/results/evalplus/dataset_base.json'):
    r=json.loads(line); db[(r['task_id'],r['model'])]=r
sha=lambda s: hashlib.sha1(s.encode()).hexdigest()
def key_for(sid):
    bench,bid,gen=sid.split(':',2)
    task=('HumanEval/' if bench.lower()=='humaneval' else 'Mbpp/')+bid
    base=db.get((task,gen))
    return None if base is None else f'{task}:{sha(base["code"])}:{gen}'
pairs={}
for r in csv.DictReader(open(ROOT/'analysis/rq3_evidence_investigation/final_verification/tables/V01-pair-status.csv')):
    pairs[(r['detector'],r['candidate_key'])]=r
def group(rule):
    if rule in ('reportUndefinedVariable','reportUnboundVariable','reportPossiblyUnboundVariable'): return 'name_binding'
    if rule in ('reportCallIssue','reportArgumentType'): return 'call_argument'
    if rule in ('reportAssignmentType','reportGeneralTypeIssues','reportReturnType','reportOperatorIssue','reportInvalidTypeArguments'): return 'type_consistency'
    if rule in ('reportAttributeAccessIssue','reportIndexIssue'): return 'attribute_index'
    if rule.startswith('reportOptional'): return 'optional_value'
    return 'other'
cells=[]
for path in [ROOT/'data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl',ROOT/'data/results/evalplus/phase7/classification_with_tools.jsonl']:
    for line in path.open():
        r=json.loads(line); tf=r.get('tool_feedback') or {}
        diags=tf.get('pyright_diagnostics') or []
        if not diags: continue
        key=key_for(r['sample_id'])
        if key is None: continue
        rules={group(str(d).split(':')[0].strip()) for d in diags}
        pr=pairs.get((r['model_id'],key))
        if pr is None: continue
        y=set(pr['reference'].split('|')); b=set(pr['before'].split('|')); a=set(pr['after'].split('|'))
        run='runtime' in y
        tr='corrected' if b!=y and a==y else 'regressed' if b==y and a!=y else 'both_wrong' if a!=y else 'both_right'
        cells.append(dict(detector=r['model_id'],key=key,rules=rules,matched=run,transition=tr,
                          list_undefined=any('List' in str(d) and 'not defined' in str(d) for d in diags)))
cnt=Counter(); byg=Counter()
for c in cells:
    cnt['cells_with_warning']+=1; cnt['matched' if c['matched'] else 'unsupported']+=1
    cnt['list_undefined']+=c['list_undefined']
    for g in c['rules']:
        byg[(g,'matched' if c['matched'] else 'unsupported')]+=1
        byg[(g,c['transition'])]+=1
    if len(c['rules'])==1: byg[(next(iter(c['rules'])),'unique_group')]+=1
with (TAB/'rq3_pyright_groups.csv').open('w',newline='') as h:
    w=csv.writer(h); w.writerow(['metric','value'])
    for k,v in sorted(cnt.items()): w.writerow([k,v])
    for (g,k),v in sorted(byg.items()): w.writerow([f'{g}:{k}',v])
print(json.dumps(dict(cnt),indent=1)); print(sorted(byg.items())[:20])
