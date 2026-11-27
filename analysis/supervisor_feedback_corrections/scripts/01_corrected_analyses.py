#!/usr/bin/env python3
"""Corrected post-review analyses on frozen records. No model/tool/test execution."""
import csv, json, math, random, hashlib, sqlite3
from collections import Counter, defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'analysis/supervisor_feedback_corrections'
TAB=OUT/'tables'; TAB.mkdir(parents=True,exist_ok=True)
CANON=ROOT/'analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv'
PAIRS=ROOT/'analysis/rq3_evidence_investigation/final_verification/tables/V01-pair-status.csv'
LABELS=('syntax','runtime','functional','correct')
SLM14=['gpt-oss:20b','gemma3:4b','qwen2.5-coder:7b','gemma4:31b','muse-glimmer:30b','qwen3.8:27b',
       'devstral-small-2:24b','qwen2.5-coder:32b','qwen3-coder:30b','glm-4.7-flash:latest','ornith-1.5:35b',
       'google/gemma-3-4b-it','google/gemma-4-E2B-it','google/gemma-4-E4B-it']
SPEC=['trained/gemma-4-e4b-best','trained/gemma-4-e4b-weighted-macro-f1-best',
      'trained/gemma-4-e4b-balanced-macro-f1-best','trained/gemma-4-e4b-balanced-accuracy-retrained']
BASE='google/gemma-4-E4B-it'
SEED=20261125; DRAWS=10000
def rng(seed=SEED): return random.Random(seed)
def alert_set(s): return bool(s & {'syntax','runtime','functional'})
def per_label(reps):
    sets=[frozenset(x['predicted_labels'].split('|')) for x in reps]
    u=set().union(*sets)
    return frozenset(l for l in u if sum(l in s for s in sets)>=2)
def binary_alert(reps):
    return sum(1 for x in reps if alert_set(frozenset(x['predicted_labels'].split('|'))))>=2
def whole_set(reps):
    c=Counter(tuple(sorted(x['predicted_labels'].split('|'))) for x in reps)
    t,n=c.most_common(1)[0]
    return None if n<2 else frozenset(t)
def pct(v,q=2.5):
    v=sorted(v); n=len(v)
    if not n: return (None,None,0)
    return (v[int(q/100*n)], v[int((100-q)/100*n)-1] if int((100-q)/100*n)-1>=0 else v[-1], n)
def load():
    g=defaultdict(list); ref={}; task={}; idx={}
    with CANON.open() as h:
        for r in csv.DictReader(h):
            k=(r['detector_model'],r['candidate_key']); g[k].append(r)
            ref[r['candidate_key']]=frozenset(x for x in r['expected_labels'].split('|') if x)
            task[r['candidate_key']]=r['task_id']
    return g,ref,task
def stats(g,ref,task,convention='set'):
    D=defaultdict(lambda: defaultdict(lambda: dict(n=0,ex=0,tp=0,fp=0,fn=0,tn=0,rtp=0,rfn=0,ftp=0,ffn=0,per=defaultdict(lambda:[0,0,0,0]))))
    for (det,key),reps in g.items():
        p=per_label(reps); a=alert_set(p) if convention=='set' else binary_alert(reps)
        y=ref[key]; t=task[key]; d=D[det][t]
        d['n']+=1; d['ex']+=(p==y); ya=alert_set(y)
        d['tp']+=(a and ya); d['fp']+=(a and not ya); d['fn']+=(not a and ya); d['tn']+=(not a and not ya)
        for lab in LABELS:
            pr=lab in p; yr=lab in y
            i=0 if (pr and yr) else 1 if (pr and not yr) else 2 if (not pr and yr) else 3
            d['per'][lab][i]+=1
        d['rtp']+=('runtime' in p and 'runtime' in y); d['rfn']+=('runtime' not in p and 'runtime' in y)
        d['ftp']+=('functional' in p and 'functional' in y); d['ffn']+=('functional' not in p and 'functional' in y)
    return D
def metric(d,name):
    n=d['n']
    if name=='exact': return d['ex']/n
    if name=='precision': return d['tp']/(d['tp']+d['fp']) if d['tp']+d['fp'] else None
    if name=='recall': return d['tp']/(d['tp']+d['fn']) if d['tp']+d['fn'] else None
    if name=='fpr': return d['fp']/(d['fp']+d['tn']) if d['fp']+d['tn'] else None
    if name=='runtime_recall': return d['rtp']/(d['rtp']+d['rfn']) if d['rtp']+d['rfn'] else None
    if name=='functional_recall': return d['ftp']/(d['ftp']+d['ffn']) if d['ftp']+d['ffn'] else None
    if name=='macro_f1':
        vals=[]
        for lab in LABELS:
            tp,fp,fn,tn=d['per'][lab]; vals.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0)
        return sum(vals)/4
    if name=='informedness':
        r=metric(d,'recall'); f=metric(d,'fpr'); return r-f if r is not None and f is not None else None
def agg(bytask,tasks):
    a=dict(n=0,ex=0,tp=0,fp=0,fn=0,tn=0,rtp=0,rfn=0,ftp=0,ffn=0,per=defaultdict(lambda:[0,0,0,0]))
    for t in tasks:
        d=bytask[t]
        for k in ('n','ex','tp','fp','fn','tn','rtp','rfn','ftp','ffn'): a[k]+=d[k]
        for lab in LABELS:
            for i in range(4): a['per'][lab][i]+=d['per'][lab][i]
    return a
def boot(D,tasks,name,r=None):
    r = r or rng()
    pts=[]; undef=0
    for _ in range(DRAWS):
        pick=[tasks[r.randrange(len(tasks))] for _ in tasks]
        v=metric(agg(D,pick),name)
        if v is None: undef+=1
        else: pts.append(v)
    lo,hi,n=pct(pts); return lo,hi,undef
def main():
    g,ref,task=load(); tasks=sorted(set(task.values()))
    D=stats(g,ref,task,'set')       # historical Table 4 convention
    DB=stats(g,ref,task,'binary')   # reconciliation convention
    # --- RQ1 metrics with point estimate on full cohort
    rows=[]
    for det,by in sorted(D.items()):
        point=metric(agg(by,tasks),'exact'); lo,hi,u=boot(by,tasks,'exact')
        pr=metric(agg(by,tasks),'precision')
        if pr is None: plo=phi=None; pu=0
        else: plo,phi,pu=boot(by,tasks,'precision')
        rows.append(dict(model=det,exact=round(point,6),exact_lo=lo,exact_hi=hi,exact_undef=u,
                         precision=round(pr,6) if pr is not None else '',precision_lo=plo,precision_hi=phi,precision_undef=pu,
                         recall=round(metric(agg(by,tasks),'recall'),6),
                         fpr=round(metric(agg(by,tasks),'fpr'),6),
                         informedness=round(metric(agg(by,tasks),'informedness'),6)))
    with open(TAB/'rq1_metrics_ci.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # --- exact vs always-Correct, paired by task
    ref_correct=defaultdict(int); ntask=defaultdict(int)
    for k,y in ref.items():
        t=task[k]; ntask[t]+=1; ref_correct[t]+=(y==frozenset({'correct'}))
    rows=[]
    for det,by in sorted(D.items()):
        r=rng()
        point=(sum(by[t]['ex'] for t in tasks)-sum(ref_correct[t] for t in tasks))/sum(ntask[t] for t in tasks)
        vals=[]
        for _ in range(DRAWS):
            pick=[tasks[r.randrange(len(tasks))] for _ in tasks]
            n=sum(ntask[t] for t in pick); me=sum(by[t]['ex'] for t in pick); b=sum(ref_correct[t] for t in pick)
            vals.append((me-b)/n)
        lo,hi,_=pct(vals)
        rows.append(dict(model=det,n=sum(ntask.values()),delta=round(point,6),lo=round(lo,6),hi=round(hi,6)))
    with open(TAB/'rq1_exact_vs_always_correct.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # --- informedness point on full cohort + paired CI vs base
    rows=[]; base_by=D[BASE]
    for det,by in sorted(D.items()):
        point=metric(agg(by,tasks),'informedness'); lo,hi,u=boot(by,tasks,'informedness')
        rows.append(dict(model=det,informedness=round(point,6),lo=lo,hi=hi,undef=u))
    with open(TAB/'rq2_informedness.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    rows=[]
    for det,by in sorted(D.items()):
        if det==BASE: continue
        r=rng()
        point=metric(agg(by,tasks),'informedness')-metric(agg(base_by,tasks),'informedness')
        vals=[]
        for _ in range(DRAWS):
            pick=[tasks[r.randrange(len(tasks))] for _ in tasks]
            vals.append(metric(agg(by,pick),'informedness')-metric(agg(base_by,pick),'informedness'))
        lo,hi,_=pct(vals)
        rows.append(dict(model=det,delta_j=round(point,6),lo=round(lo,6),hi=round(hi,6)))
    with open(TAB/'rq2_informedness_vs_base.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # --- conventions reconciliation
    diff=Counter(); gpt_set=gpt_bin=None
    for (det,key),reps in g.items():
        p=per_label(reps); a=alert_set(p); b=binary_alert(reps)
        if a!=b: diff['cells']+=1; diff['set_no_binary_yes' if b else 'set_yes_binary_no']+=1
        if det=='gpt-oss:20b':
            if a!=b: diff['gpt_cells']+=1
    # empty per-label aggregate from non-empty individual sets
    empty_agg=0
    for (det,key),reps in g.items():
        if all(x['predicted_labels'] for x in reps) and not per_label(reps): empty_agg+=1
    # unanimity under both alert rules
    cand_sets=defaultdict(dict); cand_set_alerts=defaultdict(dict); cand_bin_alerts=defaultdict(dict)
    for (det,key),reps in g.items():
        if det not in SLM14: continue
        p=per_label(reps); cand_sets[key][det]=p
        cand_set_alerts[key][det]=alert_set(p); cand_bin_alerts[key][det]=binary_alert(reps)
    uni={}
    for name,alerts in (('set',cand_set_alerts),('binary',cand_bin_alerts)):
        all_a=all_s=0; a_ok=s_ok=0
        for key,d in alerts.items():
            if len(d)<14: continue
            y=alert_set(ref[key])
            if all(d.values()): all_a+=1; a_ok+=y
            elif not any(d.values()): all_s+=1; s_ok+=(not y)
        uni[name]=dict(all_alert=all_a,all_alert_correct=a_ok,all_silent=all_s,all_silent_correct=s_ok)
    # empty individual vs empty aggregate
    indiv_empty=sum(1 for reps in g.values() for x in reps if not x['predicted_labels'])
    # --- feedback pairs
    pairs=[r for r in csv.DictReader(open(PAIRS))]
    valid=[r for r in pairs if r['primary_status']=='valid']
    bydt=defaultdict(lambda: dict(n=0,ex_b=0,ex_a=0,tp_b=0,fn_b=0,tp_a=0,fn_a=0,fp_b=0,tn_b=0,fp_a=0,tn_a=0))
    for r in valid:
        t=r['candidate_key'].split(':')[0]; d=r['detector']
        y=set(r['reference'].split('|')) if r['reference'] else set()
        b=set(r['before'].split('|')) if r['before'] else set(); a=set(r['after'].split('|')) if r['after'] else set()
        ya=alert_set(y); ba=alert_set(b); aa=alert_set(a); x=bydt[(d,t)]
        x['n']+=1; x['ex_b']+=(b==y); x['ex_a']+=(a==y)
        x['tp_b']+=(ba and ya); x['fn_b']+=((not ba) and ya); x['tp_a']+=(aa and ya); x['fn_a']+=((not aa) and ya)
        x['fp_b']+=(ba and not ya); x['tn_b']+=((not ba) and not ya); x['fp_a']+=(aa and not ya); x['tn_a']+=((not aa) and not ya)
    dets=sorted({k[0] for k in bydt})
    def sums(pd,pt):
        s=Counter()
        for d in pd:
            for t in pt:
                x=bydt.get((d,t))
                if x:
                    for k in ('n','ex_b','ex_a','tp_b','fn_b','tp_a','fn_a','fp_b','tn_b','fp_a','tn_a'): s[k]+=x[k]
        return s
    def fmetrics(s):
        return dict(exact_delta=(s['ex_a']-s['ex_b'])/s['n'],
                    recall_delta=s['tp_a']/(s['tp_a']+s['fn_a'])-s['tp_b']/(s['tp_b']+s['fn_b']),
                    fpr_delta=s['fp_a']/(s['fp_a']+s['tn_a'])-s['fp_b']/(s['fp_b']+s['tn_b']))
    point=fmetrics(sums(dets,tasks)); r=rng(); vals={k:[] for k in point}; undef=0
    for _ in range(2000):
        pd=[dets[r.randrange(len(dets))] for _ in dets]; pt=[tasks[r.randrange(len(tasks))] for _ in tasks]
        s=sums(pd,pt)
        if min(s['tp_a']+s['fn_a'],s['tp_b']+s['fn_b'],s['fp_a']+s['tn_a'],s['fp_b']+s['tn_b'])==0: undef+=1; continue
        m=fmetrics(s)
        for k in point: vals[k].append(m[k])
    with open(TAB/'rq3_feedback_ci.csv','w',newline='') as h:
        w=csv.writer(h); w.writerow(['metric','estimate','lo','hi','undefined_draws','draws'])
        for k,v in point.items():
            lo,hi,n=pct(vals[k]); w.writerow([k,round(v,6),round(lo,6) if lo is not None else '',round(hi,6) if hi is not None else '',undef,2000])
    # --- one-response sensitivity, all indices, matched and all-pairs
    # canonical rows have rationale_index; first few digits are repetition index 0..2
    first={}
    for (det,key),reps in g.items():
        for i in range(3):
            r=[x for x in reps if int(x['rationale_index'])==i]
            if r: first[(det,key,i)]=frozenset(r[0]['predicted_labels'].split('|'))
    p7={}
    for r in valid:
        p7[(r['detector'],r['candidate_key'])]=r
    rows=[]
    for pop_name, pop in (('matched_valid',valid),('all_available',[r for r in pairs if r['primary_status']!='phase7_error'])):
        for i in range(3):
            s=Counter(); n=0
            for r in pop:
                b=first.get((r['detector'],r['candidate_key'],i));
                if b is None: continue
                a=set(r['after'].split('|')) if r['after'] else set(); y=set(r['reference'].split('|')) if r['reference'] else set()
                n+=1; s['ex_b']+=(b==y); s['ex_a']+=(a==y)
                ya=alert_set(y); ba=alert_set(b); aa=alert_set(a)
                s['tp_b']+=(ba and ya); s['fn_b']+=((not ba) and ya); s['tp_a']+=(aa and ya); s['fn_a']+=((not aa) and ya)
                s['fp_b']+=(ba and not ya); s['tn_b']+=((not ba) and not ya); s['fp_a']+=(aa and not ya); s['tn_a']+=((not aa) and not ya)
            rows.append(dict(population=pop_name,repetition=i,n=n,exact_delta=round((s['ex_a']-s['ex_b'])/n,6),
                             recall_delta=round(s['tp_a']/(s['tp_a']+s['fn_a'])-s['tp_b']/(s['tp_b']+s['fn_b']),6),
                             fpr_delta=round(s['fp_a']/(s['fp_a']+s['tn_a'])-s['fp_b']/(s['fp_b']+s['tn_b']),6)))
    with open(TAB/'rq3_one_response_all_indices.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # --- Table 6 transitions, both conventions
    tr=[]
    for det in SPEC:
        for conv,Dx in (('set_alert',D),('binary_alert',DB)):
            c=Counter()
            for key,y in ref.items():
                b=per_label(g[(BASE,key)]); p=per_label(g[(det,key)])
                ba=alert_set(b) if conv=='set_alert' else binary_alert(g[(BASE,key)])
                pa=alert_set(p) if conv=='set_alert' else binary_alert(g[(det,key)])
                ya=alert_set(y)
                c['both_right']+= (b==y and p==y); c['corrected']+=(b!=y and p==y); c['regressed']+=(b==y and p!=y); c['both_wrong']+=(b!=y and p!=y)
                if ya: c['new_alerts']+=((not ba) and pa); c['lost_alerts']+=(ba and not pa)
                else: c['fa_added']+=((not ba) and pa); c['fa_removed']+=(ba and not pa)
            tr.append(dict(checkpoint=det,convention=conv,**c))
    with open(TAB/'rq2_transitions_both_conventions.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(tr[0])); w.writeheader(); w.writerows(tr)
    # --- decision cost integer grid
    cost=[]
    ratios=[0.1,0.2,0.5,1,2,3,5,10,20,50,100]
    for det,by in sorted(D.items()):
        a=agg(by,tasks)
        for r in ratios:
            cost.append(dict(model=det,cost_ratio=r,fn=a['fn'],fp=a['fp'],n=a['n'],
                             expected_cost=round((r*a['fn']+a['fp'])/a['n'],6)))
    with open(TAB/'rq2_decision_cost.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(cost[0])); w.writeheader(); w.writerows(cost)
    # --- task-level sufficient statistics (anonymized task ids)
    suf=[]
    for det,by in sorted(D.items()):
        for t,d in sorted(by.items()):
            row=dict(detector=det,task=t,n=d['n'],exact=d['ex'],tp=d['tp'],fp=d['fp'],fn=d['fn'],tn=d['tn'],
                     rtp=d['rtp'],rfn=d['rfn'],ftp=d['ftp'],ffn=d['ffn'])
            for lab in LABELS:
                for j,name in enumerate(('tp','fp','fn','tn')): row[f'{lab}_{name}']=d['per'][lab][j]
            suf.append(row)
    with open(TAB/'task_sufficient_statistics.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(suf[0])); w.writeheader(); w.writerows(suf)
    # --- aggregate reconciliation
    rec=dict(individual_empty=indiv_empty,empty_perlabel_from_nonempty=empty_agg,
             set_vs_binary_diff_cells=diff['cells'],set_no_binary_yes=diff['set_no_binary_yes'],
             gpt_differing_cells=diff['gpt_cells'],
             unanimity_set=uni['set'],unanimity_binary=uni['binary'])
    (OUT/'tables/reconciliation.json').write_text(json.dumps(rec,indent=2))
    print(json.dumps(rec,indent=1))
    print('feedback pairs',len(valid))
if __name__=='__main__': main()
