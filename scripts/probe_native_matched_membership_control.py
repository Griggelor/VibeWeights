"""One real practice history; exact byte fork before two distinct held interventions.

Native execution is deliberately not auto-scheduled by this change. The
existing dev631 actual joint-control evidence must be reviewed first.
"""
import argparse,gc,json,sqlite3
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin,require
from vibeweights.social_all_active_replay import audit
from probe_native_structured_conflict import PairedObserver
from probe_native_private_observation_reception import pop,PARENT,setup,sha,dump,stimulus
from probe_native_joint_conflict_control import snapshot
from probe_native_bootstrap_comparison import load_candidate,model_hash
from cohort_matched_membership_control import ARMS,WORLDS,OWNERS,ORACLE_ID,oracle,cohort,requests,membership_readout,totals,PRACTICE,HELD

CONTRACT='dev637-matched-frozen-membership-control-v1'
LIMIT=64*1024**2
def session(pattern):return 'native-membership-637-'+pattern
def cores(source,pattern):
    rows=[q for v in cohort(pattern).values() for q in v]
    return [PairedObserver(k,source,{q['question']:q['private_observations'][k] for q in rows}) for k in OWNERS]

def fork(source,target):
    require(not source.with_name(source.name+'-wal').exists() and not source.with_name(source.name+'-journal').exists()
        and source.stat().st_size<=LIMIT,'closed bounded practice journal')
    data=source.read_bytes()
    with target.open('xb') as f:f.write(data)
    require(source.read_bytes()==target.read_bytes()==data,'exact same practice bytes')
    return sha(target)

def episode(p,pattern,q,learn,arm='voluntary'):
    m=requests(cohort(pattern))[q['id']]
    return p.run(session(pattern),q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id=ORACLE_ID,
        all_active=(not learn and arm=='forced-held'),learn=learn,shots=m['shots'],seed=m['seed'],
        text_budget=PRACTICE if learn else HELD)

def compare_heads(result,frozen):
    require(set(result['final_heads'])==set(frozen),'all four reconstructed classes')
    for kind,actual in result['final_heads'].items():
        require(set(actual)<=set(OWNERS),'bounded reconstructed owners')
        for o,h in frozen[kind].items():
            require(actual[o]==h if o in actual else h['revision']==0 and not h['sha256'] and not any(h['weights']),
                'exact frozen material including neutral unexposed heads')

def prefix(practice,branch,s):
    def rows(path):
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
            require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
            return db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid',(s,)).fetchall()
    old=rows(practice);new=rows(branch)
    require(len(old)==4 and len(new)==8 and new[:len(old)]==old,'exact shared practice receipt prefix')

def run_study(pattern,output,source,core_factory=cores):
    output.mkdir(parents=True,exist_ok=False);tasks=cohort(pattern);s=session(pattern);schedule=requests(tasks)
    path=output/'practice.sqlite';cs=core_factory(source,pattern);c=Cooperation(path)
    r=dict(contract=CONTRACT,status='RUNNING',pattern=pattern,source=source,cohort=tasks,cohort_sha256=pin(tasks),
        request_schedule=schedule,budgets=dict(practice=PRACTICE,held=HELD),practice=[],arms={},admission=False)
    try:
        p=pop(c,cs);r['private_input_pins']={x.id:x.records_sha for x in cs}
        r['initial_heads']=snapshot(p,s);c.db.commit()
        for q in tasks['practice']:
            x=episode(p,pattern,q,True)
            require(x['members']==sorted(OWNERS),'bounded equal-exposure practice shots')
            r['practice'].append(dict(receipt=x,readout=membership_readout(q,x)));dump(output/'report.json',r)
        frozen=snapshot(p,s);c.db.commit()
        pr=audit(c.db,s,membership_requests={q['id']:schedule[q['id']] for q in tasks['practice']})
        compare_heads(pr,frozen)
        require(pr['native_calls']==sum(x.calls for x in cs),'actual practice work')
        r.update(heads_before_held=frozen,practice_replay=pr,practice_totals=totals(r['practice']))
    finally:c.close()
    r['practice_sha256']=sha(path)
    # Both branches must be created from the closed exact practice DB before
    # either held arm is evaluated. These are control copies, not new experts.
    r['branch_initial_sha256']={arm:fork(path,output/(arm+'.sqlite')) for arm in ARMS}
    require(set(r['branch_initial_sha256'].values())=={r['practice_sha256']},'common exact pre-held bytes')
    dump(output/'report.json',r)
    for arm in ARMS:
        cs=core_factory(source,pattern);c=Cooperation(output/(arm+'.sqlite'))
        try:
            p=pop(c,cs);require(snapshot(p,s)==frozen and {x.id:x.records_sha for x in cs}==r['private_input_pins'],
                'same frozen heads and native inputs at branch start');c.db.commit()
            v=dict(held=[]);r['arms'][arm]=v
            for q in tasks['held']:
                x=episode(p,pattern,q,False,arm);nt=x['native_text']
                require(not x['shot_ids'] and not x['updates'] and not nt['reception']['updates']
                    and not nt['communication']['updates'],'frozen held, no exploration')
                if arm=='forced-held':require(x['members']==sorted(OWNERS),'explicit all-active held control')
                v['held'].append(dict(receipt=x,readout=membership_readout(q,x)));dump(output/'report.json',r)
            require(snapshot(p,s)==frozen,'all four local head classes remain frozen');c.db.commit()
            ar=audit(c.db,s,membership_requests=schedule,forced_held_control=arm=='forced-held');compare_heads(ar,frozen)
            v.update(replay=ar,totals=totals(v['held']),native_held_calls=sum(x.calls for x in cs))
            require(v['native_held_calls']==v['totals']['native_calls']==ar['native_calls']-pr['native_calls'],'actual distinct held work')
        finally:c.close()
        prefix(path,output/(arm+'.sqlite'),s)
    require(sha(path)==r['practice_sha256'],'original practice bytes unchanged')
    r.update(status='COMPLETED',native_calls=pr['native_calls']+sum(v['native_held_calls'] for v in r['arms'].values()),
        native_core_training_steps=0,held_heads_frozen=True,shared_practice_not_double_counted=True,
        matched_preheld_material=True,matched_actual_compute=False,automatic_selection=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r);return r

def cold_study(pattern,output,core_factory=cores):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'));tasks=cohort(pattern);s=session(pattern);schedule=requests(tasks)
    path=output/'practice.sqlite'
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['pattern']==pattern
        and r['cohort']==tasks and r['cohort_sha256']==pin(tasks) and r['request_schedule']==schedule
        and r['budgets']==dict(practice=PRACTICE,held=HELD)
        and sha(path)==r['practice_sha256'] and set(r['branch_initial_sha256'].values())=={r['practice_sha256']},
        'exact common practice evidence')
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
        pr=audit(db,s,membership_requests={q['id']:schedule[q['id']] for q in tasks['practice']})
        require(pr==r['practice_replay'],'exact shared practice material replay')
    for arm in ARMS:
        branch=output/(arm+'.sqlite');prefix(path,branch,s)
        cs=core_factory(r['source'],pattern);c=Cooperation(branch);v=r['arms'][arm]
        try:
            p=pop(c,cs);require(snapshot(p,s)==r['heads_before_held'] and {x.id:x.records_sha for x in cs}==r['private_input_pins']
                and audit(c.db,s,membership_requests=schedule,forced_held_control=arm=='forced-held')==v['replay'],
                'exact original branch replay')
            c.db.commit()
            for split,rows in [('practice',r['practice']),('held',v['held'])]:
                for q,x in zip(tasks[split],rows,strict=True):
                    y=episode(p,pattern,q,split=='practice',arm)
                    require(y=={**x['receipt'],'historical':True} and membership_readout(q,y)==x['readout'],'exact archived response')
            require(sum(x.calls for x in cs)==0 and totals(v['held'])==v['totals'],'cold historical no regeneration')
        finally:c.close()
    result=dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
        native_outputs_regenerated=False,admission=False)
    dump(output/'cold.json',result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--pattern',choices=WORLDS);p.add_argument('--output',type=Path);a=p.parse_args();setup()
    if a.phase=='download-model':load_candidate('phi')
    elif a.phase=='run':
        m,t,source=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
        del m,t;gc.collect();run_study(a.pattern,a.output,source)
    else:cold_study(a.pattern,a.output)
