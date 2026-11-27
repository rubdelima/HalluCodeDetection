#!/usr/bin/env python3
"""Post-review existing-data analyses (no model/tool/benchmark execution)."""
import csv, json, math, random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'analysis/supervisor_feedback_existing_data'
TAB = OUT / 'tables'
CANON = ROOT / 'analysis/rq1_evidence_investigation/provenance/canonical_rq1_rows.csv'
PAIRS = ROOT / 'analysis/rq3_evidence_investigation/final_verification/tables/V01-pair-status.csv'
LABELS = ('syntax','runtime','functional','correct')
SEED = 20261125
DRAWS = 10000
SLM14 = ['gpt-oss:20b','gemma3:4b','qwen2.5-coder:7b','gemma4:31b','muse-glimmer:30b','qwen3.8:27b',
         'devstral-small-2:24b','qwen2.5-coder:32b','qwen3-coder:30b','glm-4.7-flash:latest','ornith-1.5:35b',
         'google/gemma-3-4b-it','google/gemma-4-E2B-it','google/gemma-4-E4B-it']
SPEC = ['trained/gemma-4-e4b-best','trained/gemma-4-e4b-weighted-macro-f1-best',
        'trained/gemma-4-e4b-balanced-macro-f1-best','trained/gemma-4-e4b-balanced-accuracy-retrained']
HOSTED = ['deepseek-v4.1-flash','mimo-v2.6-flash']
BASE = 'google/gemma-4-E4B-it'
rng = random.Random(SEED)

def plabels(sets):
    u = set().union(*sets)
    return frozenset(l for l in u if sum(l in s for s in sets) >= 2)
def alert_of(s): return bool(s & {'syntax','runtime','functional'})
def majority_bool(vals): return sum(vals) * 2 >= len(vals)

def load_candidates():
    g = defaultdict(list); ref = {}; task = {}
    with CANON.open(encoding='utf-8') as h:
        for r in csv.DictReader(h):
            key = (r['detector_model'], r['candidate_key'])
            g[key].append(r)
            ref[r['candidate_key']] = frozenset(x for x in r['expected_labels'].split('|') if x)
            task[r['candidate_key']] = r['task_id']
    return g, ref, task

def pct(vals, q=2.5):
    v = sorted(vals); n = len(v)
    if not n: return (None, None)
    return (v[int(q/100*n)], v[int((100-q)/100*n)-1] if int((100-q)/100*n)-1 >= 0 else v[-1])

def task_counts(g, ref, task_map, rule='per'):
    """detector -> task -> sufficient stats."""
    data = defaultdict(lambda: defaultdict(lambda: dict(n=0, ex=0, tp=0, fp=0, fn=0, tn=0,
        per=defaultdict(lambda: [0,0,0,0]), rtp=0, rfn=0, ftp=0, ffn=0, jtp=0, jfp=0, jfn=0, jtn=0)))
    for (det, key), reps in g.items():
        if rule == 'per':
            sets = [frozenset(x['predicted_labels'].split('|')) for x in reps]
            p = plabels(sets); a = alert_of(p)
        else:
            c = Counter(tuple(sorted(x['predicted_labels'].split('|'))) for x in reps)
            t, n = c.most_common(1)[0]
            if n < 2: continue
            p = frozenset(t); a = alert_of(p)
        y = ref[key]; t = task_map[key]; d = data[det][t]
        d['n'] += 1; d['ex'] += (p == y)
        ya = alert_of(y)
        d['tp'] += (a and ya); d['fp'] += (a and not ya); d['fn'] += (not a and ya); d['tn'] += (not a and not ya)
        d['jtp'] += (a and ya); d['jfp'] += (a and not ya); d['jfn'] += (not a and ya); d['jtn'] += (not a and not ya)
        for lab in LABELS:
            pr = lab in p; yr = lab in y
            idx = 0 if (pr and yr) else 1 if (pr and not yr) else 2 if (not pr and yr) else 3
            d['per'][lab][idx] += 1
        d['rtp'] += ('runtime' in p and 'runtime' in y); d['rfn'] += ('runtime' not in p and 'runtime' in y)
        d['ftp'] += ('functional' in p and 'functional' in y); d['ffn'] += ('functional' not in p and 'functional' in y)
    return data

def metric(d, name):
    n = d['n']
    if name == 'exact': return d['ex'] / n if n else None
    if name == 'precision': return d['tp']/(d['tp']+d['fp']) if d['tp']+d['fp'] else None
    if name == 'recall': return d['tp']/(d['tp']+d['fn']) if d['tp']+d['fn'] else None
    if name == 'fpr': return d['fp']/(d['fp']+d['tn']) if d['fp']+d['tn'] else None
    if name == 'runtime_recall': return d['rtp']/(d['rtp']+d['rfn']) if d['rtp']+d['rfn'] else None
    if name == 'functional_recall': return d['ftp']/(d['ftp']+d['ffn']) if d['ftp']+d['ffn'] else None
    if name == 'macro_f1':
        vals = []
        for lab in LABELS:
            tp,fp,fn,tn = d['per'][lab]
            vals.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0)
        return sum(vals)/4
    if name == 'informedness': return (metric(d,'recall') - metric(d,'fpr')) if metric(d,'recall') is not None and metric(d,'fpr') is not None else None
    raise ValueError(name)

def boot_ci(tasks, data, name, draws=DRAWS, paired=None):
    tasks = list(tasks); ts = tasks
    pts = []; undef = 0
    for _ in range(draws):
        pick = [ts[rng.randrange(len(ts))] for _ in ts]
        agg = dict(n=0, ex=0, tp=0, fp=0, fn=0, tn=0, rtp=0, rfn=0, ftp=0, ffn=0,
                   per=defaultdict(lambda: [0,0,0,0]))
        for t in pick:
            for k in ('n','ex','tp','fp','fn','tn','rtp','rfn','ftp','ffn'): agg[k] += data[t][k]
            for lab in LABELS:
                for i in range(4): agg['per'][lab][i] += data[t]['per'][lab][i]
        v = metric(agg, name)
        if v is None: undef += 1
        else: pts.append(v)
    return pct(pts), undef

def boot_paired(tasks, d1, d2, name, draws=DRAWS):
    vals = []
    for _ in range(draws):
        pick = [tasks[rng.randrange(len(tasks))] for _ in tasks]
        a = dict(n=0, ex=0, tp=0, fp=0, fn=0, tn=0, rtp=0, rfn=0, ftp=0, ffn=0, per=defaultdict(lambda:[0,0,0,0]))
        b = dict(n=0, ex=0, tp=0, fp=0, fn=0, tn=0, rtp=0, rfn=0, ftp=0, ffn=0, per=defaultdict(lambda:[0,0,0,0]))
        for t in pick:
            for k in ('n','ex','tp','fp','fn','tn','rtp','rfn','ftp','ffn'):
                a[k]+=d1[t][k]; b[k]+=d2[t][k]
            for lab in LABELS:
                for i in range(4): a['per'][lab][i]+=d1[t]['per'][lab][i]; b['per'][lab][i]+=d2[t]['per'][lab][i]
        va, vb = metric(a,name), metric(b,name)
        if va is not None and vb is not None: vals.append(va-vb)
    return pct(vals)

def main():
    TAB.mkdir(parents=True, exist_ok=True)
    g, ref, task = load_candidates()
    tasks = sorted(set(task.values()))
    data = task_counts(g, ref, task, 'per')
    summary = []
    for det, bytask in sorted(data.items()):
        row = dict(model=det)
        agg = {k: sum(bytask[t][k] for t in tasks) for k in ('n','ex','tp','fp','fn','tn','rtp','rfn','ftp','ffn')}
        agg['per'] = {lab: [sum(bytask[t]['per'][lab][i] for t in tasks) for i in range(4)] for lab in LABELS}
        for name in ('exact','macro_f1','precision','recall','fpr','runtime_recall','functional_recall','informedness'):
            (lo,hi), undef = boot_ci(tasks, bytask, name)
            row[name] = round(metric(agg, name), 6)
            row[name+'_lo'], row[name+'_hi'] = (None if lo is None else round(lo,6)), (None if hi is None else round(hi,6))
            row[name+'_undef'] = undef
        summary.append(row)
    with (TAB/'rq1_metrics_ci.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)

    # paired difference vs always-Correct baseline (exact)
    base = data[BASE]
    base_exact = {t: base[t]['ex'] for t in tasks}
    paired_rows=[]
    for det, bytask in sorted(data.items()):
        # delta = model exact - baseline exact on same resample (baseline per task = count of ref-correct)
        vals=[]
        for _ in range(DRAWS):
            pick=[tasks[rng.randrange(len(tasks))] for _ in tasks]
            n=sum(bytask[t]['n'] for t in pick); me=sum(bytask[t]['ex'] for t in pick); be=sum(base_exact[t] for t in pick)
            vals.append((me-be)/n)
        lo,hi=pct(vals)
        paired_rows.append(dict(model=det, exact_delta=round(sum(bytask[t]['ex'] for t in tasks)-sum(base_exact[t] for t in tasks),6),
                                n=sum(bytask[t]['n'] for t in tasks), lo=round(lo,6), hi=round(hi,6)))
    with (TAB/'rq1_exact_vs_baseline_ci.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(paired_rows[0])); w.writeheader(); w.writerows(paired_rows)

    # unanimity across 14 SLMs
    cand_sets = defaultdict(dict); cand_alerts = defaultdict(dict)
    for (det,key), reps in g.items():
        if det not in SLM14: continue
        sets=[frozenset(x['predicted_labels'].split('|')) for x in reps]
        cand_sets[key][det]=plabels(sets); cand_alerts[key][det]=majority_bool([alert_of(s) for s in sets])
    uni=Counter(); uni_correct=Counter(); only_correct=Counter(); only_correct_right=Counter(); full=Counter(); full_right=Counter()
    for key, d in cand_sets.items():
        sets=list(d.values()); alerts=[cand_alerts[key][x] for x in d]
        y=ref[key]; ya=alert_of(y)
        if len(sets)<14: continue
        if all(alerts): uni['all_alert']+=1; uni_correct['all_alert']+=ya
        elif not any(alerts): uni['all_silent']+=1; uni_correct['all_silent']+=(not ya)
        else: uni['mixed_alert']+=1
        if all(s==frozenset({'correct'}) for s in sets):
            only_correct['n']+=1; only_correct_right['n']+=(y==frozenset({'correct'}))
        if len(set(sets))==1:
            full['n']+=1; full_right['n']+=(sets[0]==y)
    with (TAB/'rq1_unanimity.csv').open('w',newline='') as h:
        w=csv.writer(h); w.writerow(['state','candidates','correct','rate'])
        for k,v in uni.items(): w.writerow([k,v,uni_correct[k],round(uni_correct[k]/v,6)])
        w.writerow(['unanimous_only_correct',only_correct['n'],only_correct_right['n'],round(only_correct_right['n']/only_correct['n'],6)])
        w.writerow(['unanimous_full_set',full['n'],full_right['n'],round(full_right['n']/full['n'],6)])
        w.writerow(['candidates_scored',len(cand_sets),len(tasks),''])

    # 756 judgments on 54 runtime-only candidates
    rt_only=[k for k in ref if ref[k]==frozenset({'runtime'})]
    cats=Counter()
    for key in rt_only:
        for det in SLM14:
            reps=g.get((det,key))
            if not reps: continue
            p=plabels([frozenset(x['predicted_labels'].split('|')) for x in reps])
            if 'runtime' in p: cats['runtime_named']+=1
            elif 'functional' in p: cats['functional_without_runtime']+=1
            elif p==frozenset({'correct'}): cats['only_correct']+=1
            elif not p: cats['empty']+=1
            else: cats['other']+=1
    with (TAB/'rq1_runtime756.csv').open('w',newline='') as h:
        w=csv.writer(h); w.writerow(['category','judgments']); w.writerows(cats.items()); w.writerow(['total',sum(cats.values())]); w.writerow(['candidates',len(rt_only)])

    # parse/error/within-cell
    parse=[]
    for det in sorted({k[0] for k in g}):
        reps=[r for (d,k),rs in g.items() if d==det for r in rs]
        n=len(reps); invalid=sum(1 for r in reps if r['invalid_output']=='True'); empty=sum(1 for r in reps if not r['predicted_labels'])
        groups=[rs for (d,k),rs in g.items() if d==det]
        same_set=sum(1 for rs in groups if len({tuple(sorted(x['predicted_labels'].split('|'))) for x in rs})==1)
        same_alert=sum(1 for rs in groups if len({alert_of(frozenset(x['predicted_labels'].split('|'))) for x in rs})==1)
        parse.append(dict(model=det,rows=n,invalid=invalid,empty=empty,groups=len(groups),
                          same_set=same_set,same_set_rate=round(same_set/len(groups),6),
                          same_alert=same_alert,same_alert_rate=round(same_alert/len(groups),6)))
    with (TAB/'rq1_parse_repeat.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(parse[0])); w.writeheader(); w.writerows(parse)

    # RQ2 informedness + checks
    checks={'base':BASE,'best':SPEC[0],'weighted':SPEC[1],'muse':'muse-glimmer:30b','gpt':'gpt-oss:20b'}
    inf=[]
    for det, bytask in sorted(data.items()):
        agg={k:sum(bytask[t][k] for t in tasks) for k in ('n','ex','tp','fp','fn','tn','rtp','rfn','ftp','ffn')}
        rec=agg['tp']/(agg['tp']+agg['fn']); fpr=agg['fp']/(agg['fp']+agg['tn'])
        (lo,hi),undef=boot_ci(tasks,bytask,'informedness')
        inf.append(dict(model=det,role=('base' if det==BASE else 'specialized' if det in SPEC else 'hosted' if det in HOSTED else 'general'),
                        exact=round(agg['ex']/agg['n'],6), alert_recall=round(rec,6), fpr=round(fpr,6),
                        informedness=round(rec-fpr,6), lo=round(lo,6) if lo is not None else None,
                        hi=round(hi,6) if hi is not None else None, undef=undef))
    with (TAB/'rq2_informedness.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(inf[0])); w.writeheader(); w.writerows(inf)
    # paired informedness vs base
    diffs=[]
    base_by=data[BASE]
    for det, bytask in sorted(data.items()):
        if det==BASE: continue
        vals=[]
        for _ in range(DRAWS):
            pick=[tasks[rng.randrange(len(tasks))] for _ in tasks]
            def J(bt):
                tp=sum(bt[t]['tp'] for t in pick); fp=sum(bt[t]['fp'] for t in pick)
                fn=sum(bt[t]['fn'] for t in pick); tn=sum(bt[t]['tn'] for t in pick)
                return tp/(tp+fn) - fp/(fp+tn)
            vals.append(J(bytask)-J(base_by))
        lo,hi=pct(vals)
        point=J(bytask) - J(base_by)
        diffs.append(dict(model=det, delta_j=round(point,6), lo=round(lo,6), hi=round(hi,6)))
    with (TAB/'rq2_informedness_vs_base.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(diffs[0])); w.writeheader(); w.writerows(diffs)

    # false alarm decomposition among 900 correct
    decomp=[]
    for det in [BASE]+SPEC+['muse-glimmer:30b','gpt-oss:20b','deepseek-v4.1-flash','mimo-v2.6-flash']:
        c=Counter()
        for (d,key),reps in g.items():
            if d!=det or ref[key]!=frozenset({'correct'}): continue
            sets=[frozenset(x['predicted_labels'].split('|')) for x in reps]
            p=plabels(sets)
            if p==frozenset({'correct'}): c['no_alert']+=1
            elif p==frozenset({'syntax'}): c['syntax_only']+=1
            elif p==frozenset({'functional'}): c['functional_only']+=1
            elif p==frozenset({'runtime'}): c['runtime_only']+=1
            elif len(p)>1: c['multiple']+=1
            else: c['other']+=1
        decomp.append(dict(model=det, no_alert=c['no_alert'], syntax_only=c['syntax_only'], functional_only=c['functional_only'],
                           runtime_only=c['runtime_only'], multiple=c['multiple'], other=c['other']))
    with (TAB/'rq2_false_alarm_decomp.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(decomp[0])); w.writeheader(); w.writerows(decomp)

    # decision cost curves: aggregate FN/FP per condition
    cost=[]
    ratios=[0.1,0.2,0.5,1,2,3,5,10,20,50,100]
    for det,bytask in sorted(data.items()):
        agg={k:sum(bytask[t][k] for t in tasks) for k in ('n','tp','fp','fn','tn')}
        for r in ratios:
            cost.append(dict(model=det,cost_ratio=r, expected_cost=round((r*agg['fn']+agg['fp'])/agg['n'],6),
                             fn=agg['fn'],fp=agg['fp']))
    with (TAB/'rq2_decision_cost.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(cost[0])); w.writeheader(); w.writerows(cost)

    # RQ3 feedback CIs from pair-status (two-way cluster: task x detector)
    pairs=list(csv.DictReader(open(PAIRS)))
    valid=[r for r in pairs if r['primary_status']=='valid']
    bydt=defaultdict(lambda: dict(n=0, ex_b=0, ex_a=0, tp_b=0, fn_b=0, tp_a=0, fn_a=0, fp_b=0, tn_b=0, fp_a=0, tn_a=0))
    for r in valid:
        t=r['candidate_key'].split(':')[0]; d=r['detector']
        y=set(r['reference'].split('|')) if r['reference'] else set()
        b=set(r['before'].split('|')) if r['before'] else set(); a=set(r['after'].split('|')) if r['after'] else set()
        ya=alert_of(y); ba=alert_of(b); aa=alert_of(a); x=bydt[(d,t)]
        x['n']+=1; x['ex_b']+= (b==y); x['ex_a']+= (a==y)
        x['tp_b']+= ba and ya; x['fn_b']+= (not ba) and ya; x['tp_a']+= aa and ya; x['fn_a']+= (not aa) and ya
        x['fp_b']+= ba and not ya; x['tn_b']+= (not ba) and not ya; x['fp_a']+= aa and not ya; x['tn_a']+= (not aa) and not ya
    dets=sorted({k[0] for k in bydt}); tasklist=tasks
    def agg_over(pick_d, pick_t, keys):
        s=Counter()
        for d in pick_d:
            for t in pick_t:
                x=bydt.get((d,t))
                if x:
                    for k in keys: s[k]+=x[k]
        return s
    keys=list(next(iter(bydt.values())).keys())
    point=agg_over(dets,tasklist,keys)
    def metrics(s):
        return dict(exact_delta=(s['ex_a']-s['ex_b'])/s['n'],
                    alert_recall_delta=(s['tp_a']/(s['tp_a']+s['fn_a'])-s['tp_b']/(s['tp_b']+s['fn_b'])),
                    fpr_delta=(s['fp_a']/(s['fp_a']+s['tn_a'])-s['fp_b']/(s['fp_b']+s['tn_b'])))
    p=metrics(point); draws={k:[] for k in p}; undef=0
    for _ in range(2000):
        pd=[dets[rng.randrange(len(dets))] for _ in dets]; pt=[tasklist[rng.randrange(len(tasklist))] for _ in tasklist]
        s=agg_over(pd,pt,keys)
        if s['tp_a']+s['fn_a']==0 or s['tp_b']+s['fn_b']==0 or s['fp_a']+s['tn_a']==0 or s['fp_b']+s['tn_b']==0:
            undef+=1; continue
        m=metrics(s)
        for k in p: draws[k].append(m[k])
    ci={k:pct(v) for k,v in draws.items()}
    with (TAB/'rq3_feedback_ci.csv').open('w',newline='') as h:
        w=csv.writer(h); w.writerow(['metric','estimate','lo','hi','undefined_draws','draws'])
        for k in p:
            lo,hi=ci[k]; w.writerow([k,round(p[k],6),round(lo,6) if lo is not None else '',round(hi,6) if hi is not None else '',undef,2000])

    # one-response sensitivity: first replica as before arm
    first={}
    for (det,key),reps in g.items():
        r=sorted(reps,key=lambda x:int(x['rationale_index']))[0]
        first[(det,key)]=frozenset(r['predicted_labels'].split('|'))
    st=Counter(); n=0
    for r in valid:
        d=r['detector']; key=r['candidate_key']; b=first.get((d,key)); a=set(r['after'].split('|')) if r['after'] else set()
        y=set(r['reference'].split('|')) if r['reference'] else set()
        if b is None: continue
        n+=1; st['ex_b']+= (b==y); st['ex_a']+= (a==y)
        ya=alert_of(y); ba=alert_of(b); aa=alert_of(a)
        st['tp_b']+=ba and ya; st['fn_b']+=(not ba) and ya; st['tp_a']+=aa and ya; st['fn_a']+=(not aa) and ya
        st['fp_b']+=ba and not ya; st['tn_b']+=(not ba) and not ya; st['fp_a']+=aa and not ya; st['tn_a']+=(not aa) and not ya
    row=dict(n=n, exact_delta=(st['ex_a']-st['ex_b'])/n,
             alert_recall_delta=st['tp_a']/(st['tp_a']+st['fn_a'])-st['tp_b']/(st['tp_b']+st['fn_b']),
             fpr_delta=st['fp_a']/(st['fp_a']+st['tn_a'])-st['fp_b']/(st['fp_b']+st['tn_b']),
             exact_before=st['ex_b']/n, exact_after=st['ex_a']/n)
    with (TAB/'rq3_one_response_sensitivity.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(row)); w.writeheader(); w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})

    # Pyright groups
    def group(rule):
        if rule in ('reportUndefinedVariable','reportUnboundVariable','reportPossiblyUnboundVariable'): return 'name_binding'
        if rule in ('reportCallIssue','reportArgumentType'): return 'call_argument'
        if rule in ('reportAssignmentType','reportGeneralTypeIssues','reportReturnType','reportOperatorIssue','reportInvalidTypeArguments'): return 'type_consistency'
        if rule in ('reportAttributeAccessIssue','reportIndexIssue'): return 'attribute_index'
        if rule.startswith('reportOptional'): return 'optional_value'
        return 'other'
    p7={}
    for path in [ROOT/'data/results/evalplus/phase7_local_tools/classification_with_tools.jsonl',
                 ROOT/'data/results/evalplus/phase7/classification_with_tools.jsonl']:
        for line in path.open():
            r=json.loads(line); tf=r.get('tool_feedback') or {}
            task,_,gen=r['sample_id'].split(':',2)
            p7[(r['model_id'],r['sample_id'])]=dict(task=task,gen=gen,pyright=bool(tf.get('pyright_ok')),
                                                     diags=tf.get('pyright_diagnostics') or [], compile_ok=tf.get('compile_ok'))
    # reference runtime lookup by sample id from canonical task/gen
    ref_by_sid={}
    for (det,key),reps in g.items():
        t=reps[0]['task_id']; gen=key.split(':',2)[2]; ref_by_sid[(t,gen)]=ref[key]
    gc=Counter(); gcell=Counter()
    for (det,sid),v in p7.items():
        y=ref_by_sid.get((v['task'],v['gen'])); 
        if y is None: continue
        groups={group(str(d).split(':')[0]) for d in v['diags']}
        if not groups: continue
        matched='runtime' in y
        gcell['cells_with_warning']+=1; gcell['matched' if matched else 'unsupported']+=1
        for gr in groups: gc[gr+('_matched' if matched else '_unsupported')]+=1
    with (TAB/'rq3_pyright_groups.csv').open('w',newline='') as h:
        w=csv.writer(h); w.writerow(['metric','value']); w.writerows(gc.items()); w.writerows(gcell.items())

    print(json.dumps({'rq1_rows':len(summary),'unanimity':dict(uni),'runtime756':dict(cats),
                      'informedness_checks':{k:round(next(x['informedness'] for x in inf if x['model']==v),4) for k,v in checks.items()},
                      'feedback':{k:round(v,6) for k,v in p.items()},'one_response':{k:round(v,6) for k,v in row.items()}},indent=1))

if __name__=='__main__': main()
