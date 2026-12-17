"""Two actual fresh social histories per world; matched budget cap, not actual compute."""
import argparse,gc,json
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin,require
from vibeweights.social_native_reception import head as reception_head,install as reception_install
from vibeweights.social_native_communication import head as publication_head,install as publication_install
from vibeweights.social_all_active_replay import audit as full_replay
from probe_native_matched_membership_control import compare_heads
from probe_native_structured_conflict import PairedObserver
from probe_native_private_observation_reception import pop,PARENT,WIDTH,setup,sha,dump,stimulus
from probe_native_bootstrap_comparison import load_candidate,model_hash
from cohort_canonical_publication_runtime import ARMS,WORLDS,OWNERS,BUDGETS,ORACLE_ID,cohort,full_cohort,oracle,readout,summarize,observation_counts

CONTRACT='dev674-canonical-publication-runtime-v1'
def session(pattern,arm):return 'native-canonical-publication-674-'+pattern
def cores(source,pattern):
    rows=[q for v in full_cohort(pattern).values() for q in v]
    return [PairedObserver(k,source,{q['question']:q['private_observations'][k] for q in rows}) for k in OWNERS]

def snapshot(p,s):
    db=p.db;reception_install(db);publication_install(db)
    def row(v):
        w,rev,h=v;return dict(weights=w.tolist(),revision=rev,sha256=h)
    return dict(publication={o:row(publication_head(db,s,o,WIDTH+66)) for o in OWNERS},
        reception={o:row(reception_head(db,s,o,2*(WIDTH+66))) for o in OWNERS},
        activation={o:row(p._head(s,o,'')) for o in OWNERS},
        invitation={o:row(p._head(s,o,next(k for k in OWNERS if k!=o))) for o in OWNERS})

def check_replay(p,s,arm,frozen):
    result=full_replay(p.db,s);compare_heads(result,frozen)
    return result

def episode(p,pattern,arm,q,learn):
    return p.run(session(pattern,arm),q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id=ORACLE_ID,
        all_active=True,learn=learn,text_budget=BUDGETS[arm])

def run_study(pattern,output,source,core_factory=cores):
    output.mkdir(parents=True,exist_ok=False)
    tasks=full_cohort(pattern);r=dict(contract=CONTRACT,status='RUNNING',pattern=pattern,source=source,
        cohort=tasks,cohort_sha256=pin(tasks),budgets=BUDGETS,arms={},admission=False)
    for arm in ARMS:
        selected=cohort(pattern,arm)
        cs=core_factory(source,pattern);c=Cooperation(output/(arm+'.sqlite'));s=session(pattern,arm)
        try:
            p=pop(c,cs);v=dict(initial_heads=snapshot(p,s),private_input_pins={x.id:x.records_sha for x in cs},practice=[],held=[])
            r['arms'][arm]=v;c.db.commit()
            for split in ('practice','held'):
                if split=='held':v['heads_before_held']=snapshot(p,s);c.db.commit()
                for q in selected[split]:
                    x=episode(p,pattern,arm,q,split=='practice');nt=x['native_text']
                    if split=='held':require(not x['updates'] and not nt['reception']['updates']
                        and not nt.get('communication',{}).get('updates',[]),'frozen held')
                    v[split].append(dict(receipt=x,readout=readout(q,x,arm)));dump(output/'report.json',r)
            require(snapshot(p,s)==v['heads_before_held'],'all four local head classes frozen held')
            v['replay']=check_replay(p,s,arm,v['heads_before_held'])
            v['totals']={split:summarize(v[split]) for split in ('practice','held')}
            v['practice_observations']=observation_counts(selected['practice'],v['practice'])
            v['practice_order']=[q['id'] for q in selected['practice']]
            calls=sum(x.calls for x in cs)
            require(calls==v['replay']['native_calls']==sum(t['native_calls'] for t in v['totals'].values())
                and 2*sum(map(len,selected.values()))<=calls<=6*sum(map(len,selected.values())),'actual native work')
            dump(output/'report.json',r)
        finally:c.close()
    require(all(r['arms'][a]['private_input_pins']==r['arms']['legacy-ridge']['private_input_pins']
        and r['arms'][a]['initial_heads']==r['arms']['legacy-ridge']['initial_heads'] for a in ARMS),'same neutral material and private inputs')
    r.update(status='COMPLETED',native_calls=sum(v['replay']['native_calls'] for v in r['arms'].values()),
        native_core_training_steps=0,held_heads_frozen=True,matched_actual_compute=False,
        independent_actual_arm_histories=True,withheld_private_text_assessed=False,automatic_selection=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r);return r

def cold(pattern,output,core_factory=cores):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'));tasks=full_cohort(pattern)
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['pattern']==pattern and r['cohort']==tasks
        and r['cohort_sha256']==pin(tasks) and r['budgets']==BUDGETS,'exact completed original contract')
    for arm in ARMS:
        selected=cohort(pattern,arm)
        cs=core_factory(r['source'],pattern);v=r['arms'][arm];c=Cooperation(output/(arm+'.sqlite'));s=session(pattern,arm)
        try:
            p=pop(c,cs);require({x.id:x.records_sha for x in cs}==v['private_input_pins']
                and snapshot(p,s)==v['heads_before_held'] and check_replay(p,s,arm,v['heads_before_held'])==v['replay'],
                'exact historical local material')
            c.db.commit()
            for split in ('practice','held'):
                for q,x in zip(selected[split],v[split],strict=True):
                    y=episode(p,pattern,arm,q,split=='practice')
                    require(y=={**x['receipt'],'historical':True} and readout(q,y,arm)==x['readout'],'exact archived response')
            require(v['practice_order']==[q['id'] for q in selected['practice']] and v['practice_observations']==observation_counts(selected['practice'],v['practice']),'exact original practice coverage')
            require(sum(x.calls for x in cs)==0 and v['totals']=={split:summarize(v[split]) for split in ('practice','held')},
                'historical readback without regeneration')
        finally:c.close()
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
        native_outputs_regenerated=False,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--pattern',choices=WORLDS);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':
        m,t,source=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
        del m,t;gc.collect();run_study(a.pattern,a.output,source)
    else:cold(a.pattern,a.output)
