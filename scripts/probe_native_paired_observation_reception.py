"""Native opposed observation reception: separate independent neutral histories."""
import argparse,gc,json
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_native_reception import head,install
from vibeweights.social_reception_replay import audit
from probe_native_private_observation_reception import Observer,pop,PARENT,WIDTH,setup,sha,dump,stimulus
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_actual_specialist_social_maturation import ReconstructedPhiPeer
from cohort_paired_observation_reception import cohort,context,refine,oracle,readout,summarize,WORLDS,OWNERS,BUDGET
CONTRACT='dev611-native-paired-observation-reception-v1'
class PairedObserver(Observer):
    def propose_text(self,question,limit):
        return ReconstructedPhiPeer.propose_text(self,context(question,self.observation(question)),limit)
    def refine_text(self,question,own,peers,limit):
        return ReconstructedPhiPeer.propose_text(self,refine(question,self.observation(question),own,peers),limit)
def session(pattern):return 'native-paired-observation-611-'+pattern
def cores(source,pattern):
    rows=[q for v in cohort(pattern).values() for q in v]
    return [PairedObserver(k,source,{q['question']:q['private_observations'][k] for q in rows}) for k in OWNERS]
def snapshot(c,pattern):
    install(c.db)
    return {k:dict(weights=w.tolist(),revision=rev,sha256=h) for k in OWNERS
        for w,rev,h in [head(c.db,session(pattern),k,2*(WIDTH+66))]}
def episode(p,pattern,q,learn):
    return p.run(session(pattern),q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id='fixed-paired-observation-611',
        all_active=True,learn=learn,text_budget=BUDGET)
def run(output):
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,source=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
    del m,t;gc.collect()
    tasks={k:cohort(k) for k in WORLDS}
    require(all([q['question'] for q in tasks[WORLDS[0]][s]]==[q['question'] for q in tasks[WORLDS[1]][s]] for s in ('practice','held')),'identical actual questions')
    r=dict(contract=CONTRACT,status='RUNNING',source=source,cohorts=tasks,cohort_sha256=pin(tasks),budget=BUDGET,worlds={},admission=False)
    for k in WORLDS:
        cs=cores(source,k);c=Cooperation(output/(k+'.sqlite'))
        try:
            p=pop(c,cs);v=dict(initial_heads=snapshot(c,k),private_input_pins={x.id:x.records_sha for x in cs},practice=[],held=[])
            r['worlds'][k]=v;c.db.commit()
            for split in ('practice','held'):
                if split=='held':v['heads_before_held']=snapshot(c,k);c.db.commit()
                for q in tasks[k][split]:
                    x=episode(p,k,q,split=='practice')
                    if split=='held':require(not x['updates'] and not x['native_text']['reception']['updates'],'frozen held')
                    v[split].append(dict(receipt=x,readout=readout(q,x)));dump(output/'report.json',r)
            require(snapshot(c,k)==v['heads_before_held'] and sum(x.calls for x in cs)==48,'exact frozen heads and actual native work')
            v['replay']=audit(c.db,session(k));require(v['replay']['final_heads']==v['heads_before_held'] and v['replay']['native_calls']==48,'exact chronological reception replay')
            dump(output/'report.json',r)
        finally:c.close()
    r.update(status='COMPLETED',totals={s:summarize(r['worlds'],s) for s in ('practice','held')},native_calls=96,
        native_core_training_steps=0,held_heads_frozen=True,automatic_selection=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)
def cold(output):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'));tasks={k:cohort(k) for k in WORLDS}
    require(r['status']=='COMPLETED' and r['cohorts']==tasks and r['cohort_sha256']==pin(tasks),'exact completed paired cohorts')
    for k in WORLDS:
        cs=cores(r['source'],k);v=r['worlds'][k];c=Cooperation(output/(k+'.sqlite'))
        try:
            p=pop(c,cs);require({x.id:x.records_sha for x in cs}==v['private_input_pins']
                and snapshot(c,k)==v['heads_before_held'] and audit(c.db,session(k))==v['replay'],'exact cold material and history')
            c.db.commit()
            for s in ('practice','held'):
                for q,x in zip(tasks[k][s],v[s],strict=True):
                    y=episode(p,k,q,s=='practice')
                    require(y=={**x['receipt'],'historical':True} and readout(q,y)==x['readout'],'exact archived response')
            require(sum(x.calls for x in cs)==0,'historical readback without regeneration')
        finally:c.close()
    require(r['totals']=={s:summarize(r['worlds'],s) for s in ('practice','held')},'exact paired aggregates')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),native_outputs_regenerated=False,admission=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
