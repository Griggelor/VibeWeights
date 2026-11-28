"""Real inner fragment independently requests a receipt-derived experience plan."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore,OfflineMemo
from vibeweights.social_learning import SocialPopulation,SocialFragmentCore
from vibeweights.inner_span_task import InnerSpan,InnerSpanCompetence
from vibeweights.inner_learning import propose_inner_learning,fit_inner_request
from probe_real_fragment_social import ARMS,Distractor,train,run,SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_usage_adapter import HOLDOUT as USAGE_HOLDOUT
from probe_local_learning import FINAL_SENT,FINAL_FORM,GROWTH_SENT,GROWTH_FORM,COORD_SENT,COORD_FORM,DEFERENCE_SENT,DEFERENCE_FORM
from probe_shot_coalition import HELD_SENT as SHOT_SENT,HELD_FORM as SHOT_FORM
from probe_social_conflicts import HELD as CONFLICT_FORM
from probe_inner_span_task import HELD,BROAD_HELD,CROSS_HELD,GROWTH_INNER_SENT,GROWTH_INNER_FORM,ALL_GROWTH_SENT,ALL_GROWTH_FORM

FINAL_TASK_SENT=[
 ('The pianist gave an extraordinary recital.',1),('The pianist played a dreadful recital.',0),
 ('The afternoon by the lake was blissful.',1),('The afternoon was ruined by incessant noise.',0),
 ('The mechanic was impressively efficient.',1),('The mechanic was incompetent and dishonest.',0),
 ('The garden was filled with stunning flowers.',1),('The garden was neglected and littered.',0),
 ('The new chair is supremely comfortable.',1),('The new chair is terribly uncomfortable.',0),
 ('The reunion was an unforgettable joy.',1),('The reunion was a humiliating ordeal.',0),
 ('The helpful librarian found exactly what I needed.',1),('The librarian refused to help at all.',0),
 ('The sauce was rich and delicious.',1),('The sauce was bitter and disgusting.',0)]
FINAL_TASK_FORM=[
 ('Who moved the folding chairs?',1),('The folding chairs are in the basement.',0),
 ('Where did you find the silver necklace?',1),('I found the necklace beneath the pillow.',0),
 ('Has the carpenter finished the cupboard?',1),('The carpenter finished the cupboard.',0),
 ('Will the picnic happen on Sunday?',1),('The picnic will happen on Sunday.',0),
 ('Which path leads to the waterfall?',1),('The left path leads to the waterfall.',0),
 ('Can you hear the church bells?',1),('I can hear the church bells.',0),
 ('Why is the boiler making that noise?',1),('The boiler is making a strange noise.',0),
 ('Did the bus leave the depot?',1),('The bus left the depot.',0)]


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
    usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM)]
    final=[cases(FINAL_TASK_SENT),cases(FINAL_TASK_FORM)]
    older=[SENT_USAGE+NEW_SENT+USAGE_HOLDOUT+FINAL_SENT+GROWTH_SENT+COORD_SENT+DEFERENCE_SENT+SHOT_SENT+HELD+BROAD_HELD+CROSS_HELD+GROWTH_INNER_SENT+ALL_GROWTH_SENT,
           FORM_USAGE+NEW_FORM+FINAL_FORM+GROWTH_FORM+COORD_FORM+DEFERENCE_FORM+SHOT_FORM+CONFLICT_FORM+GROWTH_INNER_FORM+ALL_GROWTH_FORM]
    cores=[];parents={};trainsets=[]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        if {x for x,_ in final[i]}&{x for x,_ in t+a+cases(older[i])}:raise RuntimeError('inner request holdout overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'final_texts':[FINAL_TASK_SENT,FINAL_TASK_FORM],
            'requests':[],'candidates':{},'status':'PARENT_ADMISSION_FAILED',
            'scope':'local two-port experience-plan selection using receipt-only calibration; host-authorized core'}
    if len(cores)==2:
        path=root/'usage.sqlite';db=Cooperation(path)
        try:
            pop=SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=3,credit_policy='isolated-activation-v2')
            report['social_training']=train(pop,'source',7,trainsets)
            rows=[]
            for i,(a,b) in enumerate(zip(*usage)):
                receipt,_=run(pop,'source',f'usage-{i}',2,a,b,learn=False,seed=i)
                rows.append({'episode':receipt['episode'],'verified':receipt['verified']})
            report['usage']=rows
        finally:db.close()
        del pop,cores,enc;gc.collect()
        db=Cooperation(path)
        try:
            core=InnerSpan(FrozenPrefix(store,4),8,14)
            # No access to final evaluation data in local plan selection.
            requests=propose_inner_learning(db,core,'source',oracle_id='two-port-utility-v1')
            report['requests']=requests
            for req in requests:
                if req['status']!='REQUESTED':continue
                port=req['port'];out=root/f'candidate-p{port}'
                spec=fit_inner_request(db,core,req['id'],final[port],
                    holdout_oracle='inner-request-final-v1',output=out)
                row={'manifest':spec,'request_id':req['id'],'reloaded_passed':None}
                if spec['report']['admitted']:
                    e=InnerSpanCompetence(core,out,evidence_store=db)
                    row['reloaded_passed']=sum(e.predict(x)==y for x,y in final[port]);del e
                report['candidates'][str(port)]=row
            report['status']='COMPLETED'
        finally:db.close()
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'usage_verified':sum(v['verified'] for v in report.get('usage',[])),
        'requests':[{'port':q['port'],'status':q['status'],'selected':q['selected'],
            'plans':[{'name':v['name'],'cases':v['full_cases'],'status':v['status'],
                      'calibration':v.get('calibration',{}).get('passed')} for v in q['plans']]}
            for q in report['requests']],
        'candidates':{k:{'training':v['manifest']['report']['training']['passed'],
            'holdout':v['manifest']['report']['holdout']['passed'],'admitted':v['manifest']['report']['admitted'],
            'reloaded_passed':v['reloaded_passed']} for k,v in report['candidates'].items()}}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
