"""Real admitted fragments: can one shot summon a complete dormant coalition?"""
import argparse
import json
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore,pack_tokens
from vibeweights.social_learning import SocialPopulation,SocialFragmentCore
from probe_real_fragment_social import ARMS,SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_local_learning import FINAL_SENT,FINAL_FORM,GROWTH_SENT,GROWTH_FORM,COORD_SENT,COORD_FORM,DEFERENCE_SENT,DEFERENCE_FORM
from probe_usage_adapter import HOLDOUT as USAGE_HOLDOUT
from probe_social_conflicts import HELD as CONFLICT_HOLDOUT

HELD_SENT=[
 ('The new bakery serves exquisite pastries.',1),('The reservation was a total disaster.',0),
 ('The landscape was breathtakingly beautiful.',1),('The broken elevator made our stay miserable.',0),
 ('The designer created a remarkable collection.',1),('The muddy trail was a dreadful experience.',0),
 ('The volunteers were exceptionally helpful.',1),('The delivery was an infuriating mess.',0)]
HELD_FORM=[
 ('Which cupboard contains the plates?',1),('The plates are inside the cupboard.',0),
 ('Have you checked the weather report?',1),('I checked the weather report.',0),
 ('Where will the orchestra perform?',1),('The orchestra performs at the town hall.',0),
 ('Can you repair the broken clock?',1),('The clock stopped at midnight.',0)]


def run(pop,ep,pair,**kw):
    (a,ay),(b,by)=pair;target=(float(2*ay-1),.25*(2*by-1))
    # Both isolated gains < .35, positive partner credit on exact success.
    def oracle(v):return v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/8.)
    return pop.run('source',ep,[1.],pack_tokens(a,b),oracle,oracle_id='dormant-coalition-v1',**kw)


def stats(rows):
    return {'cases':len(rows),'passed':sum(v['verified'] for v in rows),
            'core_calls':sum(v['core_calls'] for v in rows),
            'self_activations':sum(len(v['self_activated']) for v in rows),
            'shots':sum(len(v['shot_ids']) for v in rows),
            'invitations':sum(sum(e['kind']=='INVITE' for e in v['events']) for v in rows),
            'recruited':sum(len(v.get('shot_recall',{}).get('recruited',[])) for v in rows),'rows':rows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter()
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tokenizer=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def cases(rows):return [(tuple(tokenizer.encode(t,add_special_tokens=False)),y) for t,y in rows]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    cores=[];parents={};trainsets=[];held=[cases(HELD_SENT),cases(HELD_FORM)]
    older=[SENT_USAGE+NEW_SENT+FINAL_SENT+GROWTH_SENT+COORD_SENT+DEFERENCE_SENT+USAGE_HOLDOUT,
           FORM_USAGE+NEW_FORM+FINAL_FORM+GROWTH_FORM+COORD_FORM+DEFERENCE_FORM+CONFLICT_HOLDOUT]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        if {x for x,_ in held[i]}&{x for x,_ in t+a+cases(older[i])}:raise RuntimeError('shot holdout overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'holdout_texts':[HELD_SENT,HELD_FORM],
            'arms':{},'status':'READOUT_ADMISSION_FAILED',
            'scope':'real admitted two-port dormant coalition, deliberately low utility scale; not universal routing'}
    if len(cores)==2:
        path=root/'social.sqlite';db=Cooperation(path)
        try:
            pop=SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
            report['training']=stats([run(pop,f'train-{i}',pair,shots=2,seed=i,recall=False)
                for i,pair in enumerate(zip(*trainsets))])
        finally:db.close()
        db=Cooperation(path)
        try:
            pop=SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
            for name,options in [('none',{'shots':0}),('legacy-one',{'shots':1}),
                ('recursive-one',{'shots':1,'shot_recall':True}),
                ('recursive-no-recall',{'shots':1,'shot_recall':True,'recall':False}),
                ('two-shots',{'shots':2})]:
                report['arms'][name]=stats([run(pop,f'{name}-{i}',pair,seed=i,learn=False,**options)
                    for i,pair in enumerate(zip(*held))])
        finally:db.close()
        report['status']='COMPLETED'
    report['elapsed_seconds']=perf_counter()-start
    _write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'admissions':{k:v['report']['admitted'] for k,v in parents.items()},
        'training':{k:v for k,v in report.get('training',{}).items() if k!='rows'},
        'arms':{name:{k:v for k,v in row.items() if k!='rows'} for name,row in report['arms'].items()}}
    print(json.dumps(summary,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
