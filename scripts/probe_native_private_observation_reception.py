"""Two frozen Phi reconstructions with distinct private observation exposure.

The private observation is stipulated exercise input, not a learned fact.
No oracle, expected-answer field or peer's private record enters a receiver.
"""
import argparse,json
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_reception import head,install
from vibeweights.social_reception_replay import audit
from probe_actual_specialist_social_maturation import ReconstructedPhiPeer,PARENT,WIDTH,IMPULSE,STRATIFIED_POLICY,stimulus,setup,sha,dump
from probe_native_bootstrap_comparison import load_candidate,model_hash
from cohort_private_observation_reception import cohort,initial_prompt,refinement_prompt,oracle,readout,totals,OWNERS,BUDGET
CONTRACT='dev602-native-private-observation-reception-v1'
SESSION='native-private-observation-602'
class Observer(ReconstructedPhiPeer):
    def __init__(self,id,source,records):
        super().__init__(id,source,PARENT)
        self.records=records;self.records_sha=pin(records)
    def observation(self,question):
        require(pin(self.records)==self.records_sha and question in self.records,'exact private observation input')
        return self.records[question]
    def propose_text(self,question,limit):
        return super().propose_text(initial_prompt(question,self.observation(question)),limit)
    def refine_text(self,question,own,peers,limit):
        return super().propose_text(refinement_prompt(question,self.observation(question),own,peers),limit)
def cores(source):
    rows=[q for v in cohort().values() for q in v]
    return [Observer(k,source,{q['question']:q['private_observations'][k] for q in rows}) for k in OWNERS]
def pop(c,cs):
    return SocialPopulation(c,cs,width=WIDTH,credit_policy=POLICY,impulse_source_sha256=IMPULSE,head_policy=STRATIFIED_POLICY)
def snapshot(c):
    install(c.db)
    return {k:dict(weights=w.tolist(),revision=rev,sha256=h) for k in OWNERS
        for w,rev,h in [head(c.db,SESSION,k,2*(WIDTH+66))]}
def episode(p,q,learn):
    return p.run(SESSION,q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id='fixed-private-observation-602',
        all_active=True,learn=learn,text_budget=BUDGET)
def run(output):
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,source=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
    del m,t
    import gc;gc.collect()
    cs=cores(source);c=Cooperation(output/'episodes.sqlite')
    try:
        p=pop(c,cs)
        r=dict(contract=CONTRACT,status='RUNNING',source=source,cohort=cohort(),cohort_sha256=pin(cohort()),
            private_input_pins={x.id:x.records_sha for x in cs},budget=BUDGET,initial_heads=snapshot(c),practice=[],held=[],admission=False)
        c.db.commit()
        for split in ('practice','held'):
            if split=='held':r['heads_before_held']=snapshot(c);c.db.commit()
            for q in cohort()[split]:
                v=episode(p,q,split=='practice')
                if split=='held':require(not v['updates'] and not v['native_text']['reception']['updates'],'frozen held')
                r[split].append(dict(receipt=v,readout=readout(q,v)));dump(output/'report.json',r)
        require(snapshot(c)==r['heads_before_held'] and sum(x.calls for x in cs)==48,'exact frozen head and native cost')
        replay=audit(c.db,SESSION)
        require(replay['final_heads']==r['heads_before_held'] and replay['native_calls']==48,'exact chronological reception replay')
        r.update(status='COMPLETED',totals=totals(r['held']),practice_totals=totals(r['practice']),
            replay=replay,native_calls=48,native_core_training_steps=0,held_heads_frozen=True,
            same_actual_variants_for_fixed_readouts=True,independent_native_runs_per_arm=False,
            stipulated_private_observation_control=True,semantic_generalization_proven=False,admission=False)
        dump(output/'report.json',r)
    finally:c.close()
def cold(output):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact completed report')
    cs=cores(r['source']);require({x.id:x.records_sha for x in cs}==r['private_input_pins'],'exact private inputs')
    c=Cooperation(output/'episodes.sqlite')
    try:
        p=pop(c,cs)
        require(snapshot(c)==r['heads_before_held'] and audit(c.db,SESSION)==r['replay'],'exact cold receiver material and chronology')
        c.db.commit()
        for split in ('practice','held'):
            for q,x in zip(cohort()[split],r[split],strict=True):
                v=episode(p,q,split=='practice')
                require(v=={**x['receipt'],'historical':True} and readout(q,v)==x['readout'],'exact historical receipt')
        require(sum(x.calls for x in cs)==0 and totals(r['held'])==r['totals'],'cold historical no native regeneration')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
            native_outputs_regenerated=False,admission=False))
    finally:c.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
