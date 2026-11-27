#!/usr/bin/env python3
import csv, json, hashlib
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TAB=ROOT/'analysis/supervisor_feedback_corrections/tables'
db={}
for line in open(ROOT/'data/results/evalplus/dataset_base.json'):
    r=json.loads(line); db[(r['task_id'],r['model'])]=r
sha=lambda s: hashlib.sha1(s.encode()).hexdigest()
def key_for(sid):
    b,bid,gen=sid.split(':',2)
    task=('HumanEval/' if b.lower()=='humaneval' else 'Mbpp/')+bid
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
        rec=dict(detector=r['model_id'],candidate=key,rules=rules,n_diags=len(diags),
                 list_undefined=any('List' in str(d) and 'not defined' in str(d) for d in diags),
                 missing_pair=pr is None, matched=None, transition=None)
        if pr is not None:
            y=set(pr['reference'].split('|')); b=set(pr['before'].split('|')); a=set(pr['after'].split('|'))
            rec['matched']=('runtime' in y)
            if pr['primary_status']!='valid': rec['transition']='not_evaluable'
            else: rec['transition']='corrected' if b!=y and a==y else 'regressed' if b==y and a!=y else 'both_wrong' if a!=y else 'both_right'
        cells.append(rec)
# long rows
rows=[]
for g in ('name_binding','call_argument','type_consistency','attribute_index','optional_value','other'):
    sel=[c for c in cells if g in c['rules']]
    cand=len({c['candidate'] for c in sel})
    matched=sum(1 for c in sel if c['matched'] is True); unsup=sum(1 for c in sel if c['matched'] is False)
    tr=Counter(c['transition'] for c in sel)
    rows.append(dict(group=g,distinct_candidates=cand,cells=len(sel),matched=matched,unsupported=unsup,
                     corrected=tr['corrected'],regressed=tr['regressed'],both_right=tr['both_right'],
                     both_wrong=tr['both_wrong'],not_evaluable=tr['not_evaluable']+sum(1 for c in sel if c['missing_pair']),
                     list_undefined_cells=sum(1 for c in sel if c['list_undefined'])))
with open(TAB/'rq3_pyright_group_summary.csv','w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# totals
tot=dict(cells_with_warning=len(cells),distinct_candidates=len({c['candidate'] for c in cells}),
         matched=sum(1 for c in cells if c['matched'] is True),unsupported=sum(1 for c in cells if c['matched'] is False),
         missing_pairs=sum(1 for c in cells if c['missing_pair']),diagnostics=sum(c['n_diags'] for c in cells),
         list_undefined_cells=sum(1 for c in cells if c['list_undefined']))
with open(TAB/'rq3_pyright_totals.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['metric','value']); w.writerows(tot.items())
# per-cell ledger (anonymized candidate index)
idx={c:i+1 for i,c in enumerate(sorted({c['candidate'] for c in cells}))}
with open(TAB/'rq3_pyright_cells.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['candidate_index','detector_count','groups','matched','transition','list_undefined'])
    agg=defaultdict(lambda: dict(det=0,groups=set(),matched=None,trans=Counter(),lu=False))
    for c in cells:
        a=agg[c['candidate']]; a['det']+=1; a['groups']|=c['rules']; a['matched']=c['matched']; a['trans'][c['transition']]+=1; a['lu']|=c['list_undefined']
    for cand,a in sorted(agg.items(),key=lambda x:idx[x[0]]):
        w.writerow([idx[cand],a['det'],'|'.join(sorted(a['groups'])),a['matched'],
                    '|'.join(f'{k}:{v}' for k,v in sorted(a['trans'].items())),a['lu']])
print(json.dumps(tot,indent=1)); print(rows)
