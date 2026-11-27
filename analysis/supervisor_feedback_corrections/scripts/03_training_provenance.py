#!/usr/bin/env python3
import sqlite3, json, csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TAB=ROOT/'analysis/supervisor_feedback_corrections/tables'
DBS=[('main','data/results/evalplus/optuna_trials.db'),
     ('balanced','results/phase3_balanced_no_syntax/optuna_trials.db'),
     ('accuracy_retrain','results/phase3_accuracy_retrain/optuna_trials.db')]
rows=[]
for label,path in DBS:
    db=sqlite3.connect(ROOT/path); c=db.cursor()
    c.execute('select study_id,study_name from studies')
    for sid,name in c.fetchall():
        c.execute('select state,count(*) from trials where study_id=? group by state',(sid,))
        st=dict(c.fetchall()); n=sum(st.values())
        vals=dict(c.execute('select trial_id,value from trial_values where trial_id in (select trial_id from trials where study_id=?)',(sid,)).fetchall())
        best=max(vals.items(),key=lambda x:x[1]) if vals else (None,None)
        rows.append(dict(database=label,study_id=sid,study_name=name,trials=n,complete=st.get('COMPLETE',0),
                         pruned=st.get('PRUNED',0),failed=st.get('FAIL',0),running=st.get('RUNNING',0),
                         best_trial_id=best[0],best_value=round(best[1],6) if best[1] is not None else ''))
with open(TAB/'training_provenance.csv','w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
tot={'databases':3,'studies':sum(1 for _ in rows),'trials':sum(r['trials'] for r in rows),
     'complete':sum(r['complete'] for r in rows),'pruned':sum(r['pruned'] for r in rows),
     'failed':sum(r['failed'] for r in rows),'running':sum(r['running'] for r in rows)}
json.dump(tot,open(TAB/'training_totals.json','w'),indent=2)
print(json.dumps({'rows':rows,'totals':tot},indent=1))
