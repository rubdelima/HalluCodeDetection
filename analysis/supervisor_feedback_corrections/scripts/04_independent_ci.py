#!/usr/bin/env python3
"""Independent bootstrap check of all new intervals (separate code path/seeds)."""
import csv, random, json
from collections import defaultdict, Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'analysis/supervisor_feedback_corrections/verification'; OUT.mkdir(parents=True,exist_ok=True)
TAB=ROOT/'analysis/supervisor_feedback_corrections/tables'
CANON=ROOT/'analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv'
PAIRS=ROOT/'analysis/rq3_evidence_investigation/final_verification/tables/V01-pair-status.csv'
L=('syntax','runtime','functional','correct')
def pl(reps):
    s=[frozenset(x['predicted_labels'].split('|')) for x in reps]; u=set().union(*s)
    return frozenset(l for l in u if sum(l in y for y in s)>=2)
def al(s): return bool(s & {'syntax','runtime','functional'})
def pct(v):
    v=sorted(v); n=len(v)
    return (v[int(.025*n)],v[int(.975*n)-1]) if n else (None,None)
def load():
    g=defaultdict(list); ref={}; task={}
    for r in csv.DictReader(open(CANON)):
        g[(r['detector_model'],r['candidate_key'])].append(r); ref[r['candidate_key']]=frozenset(r['expected_labels'].split('|')); task[r['candidate_key']]=r['task_id']
    return g,ref,task
def per_task(g,ref,task):
    D=defaultdict(lambda: defaultdict(lambda: dict(n=0,ex=0,tp=0,fp=0,fn=0,tn=0,per=defaultdict(lambda:[0,0,0,0]))))
    for (det,k),reps in g.items():
        p=pl(reps); a=al(p); y=ref[k]; t=task[k]; d=D[det][t]
        d['n']+=1; d['ex']+=(p==y); ya=al(y)
        d['tp']+=(a and ya); d['fp']+=(a and not ya); d['fn']+=(not a and ya); d['tn']+=(not a and not ya)
        for lab in L:
            pr=lab in p; yr=lab in y
            i=0 if pr and yr else 1 if pr and not yr else 2 if not pr and yr else 3
            d['per'][lab][i]+=1
    return D
def met(a,name):
    if name=='exact': return a['ex']/a['n']
    if name=='precision': return a['tp']/(a['tp']+a['fp']) if a['tp']+a['fp'] else None
    if name=='recall': return a['tp']/(a['tp']+a['fn']) if a['tp']+a['fn'] else None
    if name=='fpr': return a['fp']/(a['fp']+a['tn']) if a['fp']+a['tn'] else None
    if name=='j': return met(a,'recall')-met(a,'fpr')
def agg(by,ts):
    a=dict(n=0,ex=0,tp=0,fp=0,fn=0,tn=0,per=defaultdict(lambda:[0,0,0,0]))
    for t in ts:
        for k in ('n','ex','tp','fp','fn','tn'): a[k]+=by[t][k]
        for lab in L:
            for i in range(4): a['per'][lab][i]+=by[t]['per'][lab][i]
    return a
def boot(D,ts,name,seed,draws=10000):
    r=random.Random(seed); vals=[]; undef=0
    for _ in range(draws):
        pick=[ts[r.randrange(len(ts))] for _ in ts]
        v=met(agg(D,pick),name)
        if v is None: undef+=1
        else: vals.append(v)
    lo,hi=pct(vals); return lo,hi,undef
def main():
    g,ref,task=load(); ts=sorted(set(task.values())); D=per_task(g,ref,task)
    rows=[]
    def add(name,model,point,main_lo,main_hi,ind_lo,ind_hi,tol,note=''):
        ok=(main_lo is not None and ind_lo is not None and abs(main_lo-ind_lo)<=tol and abs(main_hi-ind_hi)<=tol)
        rows.append(dict(metric=name,model=model,point=round(point,6) if point is not None else '',
                         main_lo=main_lo,main_hi=main_hi,indep_lo=round(ind_lo,6) if ind_lo is not None else '',
                         indep_hi=round(ind_hi,6) if ind_hi is not None else '',tolerance=tol,
                         status='PASS' if ok else 'CHECK',note=note))
    # read corrected main outputs
    main1={r['model']:r for r in csv.DictReader(open(TAB/'rq1_metrics_ci.csv'))}
    main2={r['model']:r for r in csv.DictReader(open(TAB/'rq2_informedness.csv'))}
    main3={r['model']:r for r in csv.DictReader(open(TAB/'rq2_informedness_vs_base.csv'))}
    main4={r['model']:r for r in csv.DictReader(open(TAB/'rq1_exact_vs_always_correct.csv'))}
    base='google/gemma-4-E4B-it'
    for m in (base,'trained/gemma-4-e4b-best','trained/gemma-4-e4b-weighted-macro-f1-best'):
        for name,col,lo,hi in (('exact','exact','exact_lo','exact_hi'),('precision','precision','precision_lo','precision_hi')):
            if m not in main1 or main1[m][col]=='': continue
            point=met(agg(D[m],ts),name)
            il,ih,u=boot(D[m],ts,name,777)
            add(name,m,point,float(main1[m][lo]),float(main1[m][hi]),il,ih,0.02,f'undef={u}')
    # J
    base_by=D[base]
    for m in (base,'trained/gemma-4-e4b-best','trained/gemma-4-e4b-weighted-macro-f1-best','trained/gemma-4-e4b-balanced-accuracy-retrained'):
        point=met(agg(D[m],ts),'j'); il,ih,u=boot(D[m],ts,'j',777)
        add('informedness',m,point,float(main2[m]['lo']),float(main2[m]['hi']),il,ih,0.02,f'undef={u}')
        if m!=base:
            r=random.Random(777); vals=[]
            for _ in range(10000):
                pick=[ts[r.randrange(len(ts))] for _ in ts]
                vals.append(met(agg(D[m],pick),'j')-met(agg(base_by,pick),'j'))
            il,ih=pct(vals); point=met(agg(D[m],ts),'j')-met(agg(base_by,ts),'j')
            add('delta_j_vs_base',m,point,float(main3[m]['lo']),float(main3[m]['hi']),il,ih,0.03)
    # exact vs always-Correct
    rc=defaultdict(int); nt=defaultdict(int)
    for k,y in ref.items():
        t=task[k]; nt[t]+=1; rc[t]+=(y==frozenset({'correct'}))
    for m in (base,'trained/gemma-4-e4b-best','gemma4:31b','trained/gemma-4-e4b-balanced-accuracy-retrained'):
        r=random.Random(777); vals=[]
        for _ in range(10000):
            pick=[ts[r.randrange(len(ts))] for _ in ts]
            n=sum(nt[t] for t in pick); me=sum(D[m][t]['ex'] for t in pick); b=sum(rc[t] for t in pick)
            vals.append((me-b)/n)
        il,ih=pct(vals); point=(sum(D[m][t]['ex'] for t in ts)-sum(rc[t] for t in ts))/1243
        add('exact_vs_always_correct',m,point,float(main4[m]['lo']),float(main4[m]['hi']),il,ih,0.02)
    # feedback two-way cluster
    pairs=[r for r in csv.DictReader(open(PAIRS)) if r['primary_status']=='valid']
    bydt=defaultdict(lambda: dict(n=0,ex_b=0,ex_a=0,tp_b=0,fn_b=0,tp_a=0,fn_a=0,fp_b=0,tn_b=0,fp_a=0,tn_a=0))
    for r in pairs:
        t=r['candidate_key'].split(':')[0]; d=r['detector']; y=set(r['reference'].split('|')); b=set(r['before'].split('|')); a=set(r['after'].split('|'))
        ya=al(y); ba=al(b); aa=al(a); x=bydt[(d,t)]
        x['n']+=1; x['ex_b']+=(b==y); x['ex_a']+=(a==y)
        x['tp_b']+=(ba and ya); x['fn_b']+=(not ba and ya); x['tp_a']+=(aa and ya); x['fn_a']+=(not aa and ya)
        x['fp_b']+=(ba and not ya); x['tn_b']+=(not ba and not ya); x['fp_a']+=(aa and not ya); x['tn_a']+=(not aa and not ya)
    dets=sorted({k[0] for k in bydt})
    def ssums(pd,pt):
        s=Counter()
        for d in pd:
            for t in pt:
                x=bydt.get((d,t))
                if x:
                    for k in ('n','ex_b','ex_a','tp_b','fn_b','tp_a','fn_a','fp_b','tn_b','fp_a','tn_a'): s[k]+=x[k]
        return s
    def fm(s): return dict(exact=(s['ex_a']-s['ex_b'])/s['n'],recall=s['tp_a']/(s['tp_a']+s['fn_a'])-s['tp_b']/(s['tp_b']+s['fn_b']),
                           fpr=s['fp_a']/(s['fp_a']+s['tn_a'])-s['fp_b']/(s['fp_b']+s['tn_b']))
    point=fm(ssums(dets,ts)); r=random.Random(777); vals={k:[] for k in point}
    for _ in range(2000):
        pd=[dets[r.randrange(len(dets))] for _ in dets]; pt=[ts[r.randrange(len(ts))] for _ in ts]
        s=ssums(pd,pt); m=fm(s)
        for k in point: vals[k].append(m[k])
    main5={r['metric']:r for r in csv.DictReader(open(TAB/'rq3_feedback_ci.csv'))}
    kmap={'exact':'exact_delta','recall':'recall_delta','fpr':'fpr_delta'}
    for k in point:
        mk=kmap[k]; il,ih=pct(vals[k]); add(mk,'feedback',point[k],float(main5[mk]['lo']),float(main5[mk]['hi']),il,ih,0.02)
    with open(OUT/'ci_checks.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(json.dumps({'checks':len(rows),'check':sum(1 for r in rows if r['status']=='CHECK')},indent=1))
    for r in rows:
        if r['status']!='PASS': print(r)
if __name__=='__main__': main()
