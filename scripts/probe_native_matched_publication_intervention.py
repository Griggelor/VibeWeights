"""One original practice journal, two actual frozen public-exposure arms.

This is a new synthetic consent experiment, not retrospective disclosure.
Fixture execution first; no automatic native workflow here.
"""
import argparse,gc,json,sqlite3
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_all_active_replay import audit
from probe_native_structured_conflict import PairedObserver
from probe_native_private_observation_reception import pop,PARENT,setup,sha,dump,stimulus
from probe_native_joint_conflict_control import snapshot
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_native_matched_membership_control import fork,prefix,compare_heads
from cohort_matched_publication_intervention import ARMS,WORLDS,OWNERS,ORACLE_ID,oracle,cohort,consent_scope,BUDGETS,readout,summarize,compare

CONTRACT='dev646-matched-frozen-publication-intervention-v1'
def session(pattern):return 'native-publication-control-646-'+pattern

class ConsentingObserver(PairedObserver):
    def __init__(self,id,source,records,scope):
        super().__init__(id,source,records)
        self.scope=tuple(scope);self.scope_sha=pin(self.scope)
    def authorize_diagnostic_publication(self,question):
        return pin(self.scope)==self.scope_sha and question in self.scope and question in self.records

def cores(source,pattern):
    rows=[q for v in cohort(pattern).values() for q in v];scope=consent_scope(pattern)
    return [ConsentingObserver(k,source,{q['question']:q['private_observations'][k] for q in rows},scope) for k in OWNERS]

def verify_consent(cs,pattern):
    tasks=cohort(pattern)
    require(all(x.authorize_diagnostic_publication(q['question']) is (split=='held')
        for x in cs for split,rows in tasks.items() for q in rows),'exact new synthetic held consent scope')

def episode(p,pattern,q,learn,arm='local'):
    return p.run(session(pattern),q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id=ORACLE_ID,
        all_active=True,learn=learn,text_budget=BUDGETS['practice' if learn else arm])

def run_study(pattern,output,source,core_factory=cores):
    output.mkdir(parents=True,exist_ok=False);tasks=cohort(pattern);s=session(pattern)
    path=output/'practice.sqlite';cs=core_factory(source,pattern);verify_consent(cs,pattern);c=Cooperation(path)
    r=dict(contract=CONTRACT,status='RUNNING',pattern=pattern,source=source,cohort=tasks,cohort_sha256=pin(tasks),
        consent_scope_sha256=pin(consent_scope(pattern)),budgets=BUDGETS,practice=[],arms={},admission=False)
    try:
        p=pop(c,cs);r['private_input_pins']={x.id:x.records_sha for x in cs}
        r['initial_heads']=snapshot(p,s);c.db.commit()
        for q in tasks['practice']:
            x=episode(p,pattern,q,True)
            require(x['members']==sorted(OWNERS) and not x['shot_ids'],'same all-active practice')
            r['practice'].append(dict(receipt=x,readout=readout(q,x,'joint')));dump(output/'report.json',r)
        frozen=snapshot(p,s);c.db.commit();pr=audit(c.db,s);compare_heads(pr,frozen)
        require(pr['native_calls']==sum(x.calls for x in cs),'actual common practice work')
        r.update(heads_before_held=frozen,practice_replay=pr,practice_totals=summarize(r['practice']))
    finally:c.close()
    r['practice_sha256']=sha(path)
    r['branch_initial_sha256']={arm:fork(path,output/(arm+'.sqlite')) for arm in ARMS}
    require(set(r['branch_initial_sha256'].values())=={r['practice_sha256']},'common exact pre-held bytes')
    dump(output/'report.json',r)
    for arm in ARMS:
        cs=core_factory(source,pattern);verify_consent(cs,pattern);c=Cooperation(output/(arm+'.sqlite'))
        try:
            p=pop(c,cs);require(snapshot(p,s)==frozen and {x.id:x.records_sha for x in cs}==r['private_input_pins'],
                'same frozen heads and native inputs');c.db.commit()
            v=dict(held=[]);r['arms'][arm]=v
            for q in tasks['held']:
                x=episode(p,pattern,q,False,arm);nt=x['native_text']
                require(x['members']==sorted(OWNERS) and not x['shot_ids'] and not x['updates']
                    and not nt['reception']['updates'] and not nt['communication']['updates'],'frozen all-active held')
                if arm=='consented-public':
                    require(nt['communication']['published']==sorted(OWNERS),'actual explicitly consented control exposure')
                v['held'].append(dict(receipt=x,readout=readout(q,x,'joint')));dump(output/'report.json',r)
            require(snapshot(p,s)==frozen,'all four local heads frozen');c.db.commit()
            ar=audit(c.db,s);compare_heads(ar,frozen)
            v.update(replay=ar,totals=summarize(v['held']),native_held_calls=sum(x.calls for x in cs))
            require(v['native_held_calls']==v['totals']['native_calls']==ar['native_calls']-pr['native_calls'],'actual distinct held work')
        finally:c.close()
        prefix(path,output/(arm+'.sqlite'),s)
    require(sha(path)==r['practice_sha256'],'original practice unchanged')
    r.update(status='COMPLETED',paired_held=[compare(a,b) for a,b in zip(*(r['arms'][arm]['held'] for arm in ARMS),strict=True)],
        native_calls=pr['native_calls']+sum(v['native_held_calls'] for v in r['arms'].values()),native_core_training_steps=0,
        held_heads_frozen=True,shared_practice_not_double_counted=True,matched_preheld_material=True,
        matched_actual_compute=False,old_private_proposals_disclosed=False,automatic_selection=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r);return r

def cold_study(pattern,output,core_factory=cores):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'));tasks=cohort(pattern);s=session(pattern)
    path=output/'practice.sqlite'
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['pattern']==pattern
        and r['cohort']==tasks and r['cohort_sha256']==pin(tasks) and r['budgets']==BUDGETS
        and r['consent_scope_sha256']==pin(consent_scope(pattern))
        and sha(path)==r['practice_sha256'] and set(r['branch_initial_sha256'].values())=={r['practice_sha256']},
        'exact common practice evidence')
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
        require(audit(db,s)==r['practice_replay'],'exact common practice replay')
    for arm in ARMS:
        branch=output/(arm+'.sqlite');prefix(path,branch,s);cs=core_factory(r['source'],pattern);verify_consent(cs,pattern)
        c=Cooperation(branch);v=r['arms'][arm]
        try:
            p=pop(c,cs);require(snapshot(p,s)==r['heads_before_held'] and {x.id:x.records_sha for x in cs}==r['private_input_pins']
                and audit(c.db,s)==v['replay'],'exact original branch replay');c.db.commit()
            for split,rows in [('practice',r['practice']),('held',v['held'])]:
                for q,x in zip(tasks[split],rows,strict=True):
                    y=episode(p,pattern,q,split=='practice',arm)
                    require(y=={**x['receipt'],'historical':True} and readout(q,y,'joint')==x['readout'],'exact archived response')
            require(sum(x.calls for x in cs)==0 and summarize(v['held'])==v['totals'],'cold historical no regeneration')
        finally:c.close()
    require(r['paired_held']==[compare(a,b) for a,b in zip(*(r['arms'][arm]['held'] for arm in ARMS),strict=True)],
        'exact paired exposure readout')
    result=dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),native_outputs_regenerated=False,admission=False)
    dump(output/'cold.json',result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--pattern',choices=WORLDS);p.add_argument('--output',type=Path);a=p.parse_args();setup()
    if a.phase=='download-model':load_candidate('phi')
    elif a.phase=='run':
        m,t,source=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
        del m,t;gc.collect();run_study(a.pattern,a.output,source)
    else:cold_study(a.pattern,a.output)
