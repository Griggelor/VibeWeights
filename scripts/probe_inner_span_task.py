"""Usage-derived task training for a real non-prefix Qwen3 block group."""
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
from vibeweights.usage_adapters import collect_usage
from vibeweights.local_learning import _window,_select
from vibeweights.inner_span_task import InnerSpan,fit_inner_experiment,InnerSpanCompetence
from vibeweights.inner_span_social import InnerSpanPortCore
from probe_local_learning import growth_trial,FINAL_FORM,GROWTH_FORM,COORD_FORM,DEFERENCE_FORM
from probe_shot_coalition import HELD_FORM as SHOT_FORM
from probe_social_conflicts import HELD as CONFLICT_FORM
from probe_real_fragment_social import ARMS,Distractor,train,run,SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_usage_adapter import HOLDOUT as USAGE_HOLDOUT
from probe_local_learning import FINAL_SENT,GROWTH_SENT,COORD_SENT,DEFERENCE_SENT
from probe_shot_coalition import HELD_SENT as SHOT_SENT

HELD=[
 ('The new chef prepared a fantastic dinner.',1),
 ('The quiet cottage was a welcome retreat.',1),
 ('The support team was remarkably attentive.',1),
 ('The concert hall had superb acoustics.',1),
 ('The painting filled me with delight.',1),
 ('The taxi driver was friendly and punctual.',1),
 ('The renovation transformed the house beautifully.',1),
 ('The students thoroughly enjoyed the excursion.',1),
 ('The new chef served a revolting dinner.',0),
 ('The cottage was damp and uncomfortable.',0),
 ('The support team ignored every request.',0),
 ('The concert hall sounded terrible.',0),
 ('The painting made me feel uneasy and miserable.',0),
 ('The taxi driver was hostile and late.',0),
 ('The renovation was an expensive disaster.',0),
 ('The students hated every minute of the excursion.',0),
]


# New independent evaluation inputs, never used in dev42 or in training.
BROAD_HELD=[
 ('The conference was exceptionally well organized.',1),
 ('The carpenter did an excellent job.',1),
 ('We loved the peaceful little island.',1),
 ('The museum tour was genuinely fascinating.',1),
 ('The new blanket feels wonderfully soft.',1),
 ('The neighbors greeted us with warmth.',1),
 ('The recipe turned out deliciously.',1),
 ('The final chapter was deeply moving.',1),
 ('The conference was a chaotic waste of time.',0),
 ('The carpenter left a dangerous mess.',0),
 ('We regretted visiting the overcrowded island.',0),
 ('The museum tour was painfully tedious.',0),
 ('The blanket was scratchy and unpleasant.',0),
 ('The neighbors treated us with contempt.',0),
 ('The recipe tasted absolutely awful.',0),
 ('The final chapter was a crushing disappointment.',0),
]


GROWTH_INNER_SENT=[
 ('The choir sang magnificently.',1),('The microphone produced an unbearable noise.',0),
 ('The campsite was clean and beautiful.',1),('The spoiled food ruined our picnic.',0),
 ('The new doctor was wonderfully reassuring.',1),('The appointment was frustrating and useless.',0),
 ('The exhibition exceeded every expectation.',1),('The furniture was flimsy and broken.',0)]
GROWTH_INNER_FORM=[
 ('Who opened the greenhouse door?',1),('The greenhouse door is open.',0),
 ('Where did you put the blue notebook?',1),('The blue notebook is on my desk.',0),
 ('Did the gardener water the seedlings?',1),('The gardener watered the seedlings.',0),
 ('Will the baker deliver the rolls?',1),('The baker delivers rolls in the morning.',0)]


RECEIVER_MODEL='Qwen/Qwen3-0.6B'
RECEIVER_REVISION='c1899de289a04d12100db370d81485cdf75e47ca'
CROSS_HELD=[
 ('The orchestra delivered a splendid concert.',1),
 ('The hiking guide was knowledgeable and patient.',1),
 ('We were thrilled with the finished kitchen.',1),
 ('The bakery smelled wonderfully of fresh bread.',1),
 ('Her thoughtful letter lifted my spirits.',1),
 ('The swimming pool was pristine and inviting.',1),
 ('The engineer solved the problem brilliantly.',1),
 ('The children were delighted by the surprise.',1),
 ('The orchestra sounded awful throughout.',0),
 ('The hiking guide was impatient and reckless.',0),
 ('We were disgusted with the unfinished kitchen.',0),
 ('The bakery smelled of rotten food.',0),
 ('Her cruel letter upset me deeply.',0),
 ('The swimming pool was dirty and neglected.',0),
 ('The engineer made the problem much worse.',0),
 ('The children were miserable after the surprise.',0),
]


ALL_GROWTH_SENT=[
 ('The new restaurant served an outstanding lunch.',1),('The restaurant served cold and tasteless food.',0),
 ('The watchmaker repaired my watch perfectly.',1),('The watchmaker damaged the delicate mechanism.',0),
 ('The summer camp was an unforgettable delight.',1),('The summer camp was a disappointing ordeal.',0),
 ('The delivery arrived in immaculate condition.',1),('The delivery was a soggy broken mess.',0)]
ALL_GROWTH_FORM=[
 ('Who left the ladder in the hallway?',1),('The ladder is in the hallway.',0),
 ('Did the electrician replace the socket?',1),('The electrician replaced the socket.',0),
 ('Where will the orchestra meet tonight?',1),('The orchestra meets in the rehearsal room.',0),
 ('Can you bring the yellow folder?',1),('The yellow folder is on the shelf.',0)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--broader-history',action='store_true')
    p.add_argument('--social-growth',action='store_true')
    p.add_argument('--cross-checkpoint',action='store_true')
    p.add_argument('--admit-all',action='store_true')
    args=p.parse_args()
    if args.admit_all and not args.social_growth:p.error('admit-all requires social growth')
    if args.cross_checkpoint and (not args.broader_history or args.social_growth):p.error('cross-checkpoint requires broader history without growth')
    if args.social_growth and not args.broader_history:p.error('growth requires broader history comparison')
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
    evaluation=CROSS_HELD if args.cross_checkpoint else BROAD_HELD if args.broader_history else HELD
    held=cases(evaluation)
    older=cases(SENT_USAGE+NEW_SENT+USAGE_HOLDOUT+FINAL_SENT+GROWTH_SENT+COORD_SENT+DEFERENCE_SENT+SHOT_SENT)
    if args.broader_history:older+=cases(HELD)
    if args.cross_checkpoint:older+=cases(BROAD_HELD+GROWTH_INNER_SENT)
    growth_held=[cases(ALL_GROWTH_SENT),cases(ALL_GROWTH_FORM)] if args.admit_all else [cases(GROWTH_INNER_SENT),cases(GROWTH_INNER_FORM)]
    cores=[];parents={};trainsets=[]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        if i==0 and {x for x,_ in held}&{x for x,_ in t+a+older}:raise RuntimeError('inner task holdout overlap')
        if args.social_growth:
            earlier=older+held if i==0 else cases(FORM_USAGE+NEW_FORM+FINAL_FORM+GROWTH_FORM+COORD_FORM+DEFERENCE_FORM+SHOT_FORM+CONFLICT_FORM)
            if args.admit_all:earlier+=cases((GROWTH_INNER_SENT,GROWTH_INNER_FORM)[i])
            if {x for x,_ in growth_held[i]}&{x for x,_ in t+a+earlier}:raise RuntimeError('inner growth holdout overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'holdout_texts':evaluation,
            'arms':{},'status':'PARENT_ADMISSION_FAILED',
            'scope':'same-source non-prefix input/output task adaptation from verified releases; host-selected task and span'}
    if len(cores)==2:
        path=root/'usage.sqlite';db=Cooperation(path);ids=[];rejected=[]
        try:
            pop=SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=3,credit_policy='isolated-activation-v2')
            report['social_training']=train(pop,'source',7,trainsets)
            for i,(a,b) in enumerate(zip(*usage)):
                ep=f'usage-{i}';receipt,_=run(pop,'source',ep,2,a,b,learn=False,seed=i)
                (ids if receipt['verified'] else rejected).append(ep)
            report['verified_usage']=ids;report['rejected_usage']=rejected
        finally:db.close()
        del pop,enc
        if not args.social_growth:del cores
        gc.collect()
        db=Cooperation(path)
        try:
            if len(ids)<16:report['status']='INSUFFICIENT_USAGE_EVIDENCE'
            else:
                training,proof=collect_usage(db,'source',ids,port=0,oracle_id='two-port-utility-v1')
                report['evidence']=proof
                source=FrozenPrefix(store,4)
                plans=[('',proof,3)]
                if args.broader_history:
                    eligible,coverage=_window(db,'source','two-port-utility-v1',1024)
                    expanded,distinct=_select(eligible,0,64)
                    all_train,all_proof=collect_usage(db,'source',expanded,port=0,oracle_id='two-port-utility-v1')
                    if not set(x for x,_ in training)<=set(x for x,_ in all_train):
                        raise RuntimeError('expanded evidence lost original inputs')
                    if len(all_train)<=len(training):raise RuntimeError('expanded evidence not larger')
                    report['expanded_evidence']={'proof':all_proof,'coverage':{**coverage,**distinct},
                        'cases':len(all_train),'tokens':sum(len(x) for x,_ in all_train)}
                    # Same optimizer epochs, initialization and holdout, varying
                    # only actual distinct history coverage (more cases => more steps).
                    plans=[('recent-',proof,2),('expanded-',all_proof,2)]
                added=[]
                receivers=[('',store)]
                if args.cross_checkpoint:
                    target_snapshot=Path(snapshot_download(repo_id=RECEIVER_MODEL,revision=RECEIVER_REVISION,
                        allow_patterns=['config.json','model.safetensors','LICENSE']))
                    extract(target_snapshot,root/'receiver-fragments',model_id=RECEIVER_MODEL,revision=RECEIVER_REVISION,
                            origin='PRETRAINED',scales=[6,8,16])
                    receiver=FragmentStore(root/'receiver-fragments',device='cpu',max_tokens=63)
                    if (receiver.manifest['source']['weights_sha256']==store.manifest['source']['weights_sha256']
                        or [v['sha256'] for v in receiver.manifest['blocks'][8:14]]==[v['sha256'] for v in store.manifest['blocks'][8:14]]):
                        raise RuntimeError('receiver checkpoint not distinct')
                    report['receiver_source']=receiver.manifest['source']
                    receivers=[('base-',store),('instruct-',receiver)]
                    plans=[('expanded-',all_proof,2)]
                for receiver_prefix,receiver_store,mode in [(n,s,m) for n,s in receivers for m in ('pretrained','random','bypass')]:
                    core=InnerSpan(source,8,14,mode=mode,receiver_store=receiver_store)
                    for prefix,source_proof,epochs in plans:
                        for adapt in ((False,True) if mode=='pretrained' else (True,)):
                            name=receiver_prefix+prefix+mode+('-learned-input' if adapt else '-fixed-input')
                            out=root/name
                            spec=fit_inner_experiment(core,db,source_proof,held,holdout_oracle='inner-task-cross-v1' if args.cross_checkpoint else 'inner-task-broad-v1' if args.broader_history else 'inner-task-final-v1',
                                output=out,rank=16,epochs=epochs,adapt_input=adapt)
                            row={'manifest':spec,'reloaded_passed':None}
                            if spec['report']['admitted']:
                                e=InnerSpanCompetence(core,out,evidence_store=db)
                                row['reloaded_passed']=sum(e.predict(x)==y for x,y in held)
                                if args.social_growth and (args.admit_all or prefix=='expanded-'):
                                    added.append(InnerSpanPortCore(f'inner-{prefix.rstrip(chr(45))}-p0' if args.admit_all else 'inner-p0',e))
                                del e
                            report['arms'][name]=row
                    del core;gc.collect()
                if args.social_growth:
                    report['growth']=growth_trial(db,cores,added,usage,growth_held,proposal_policy='learned-deference-v2',exploration_goals=(0,2)) if added else {'status':'NO_ADMITTED_CANDIDATE' if args.admit_all else 'NO_ADMITTED_EXPANDED_CANDIDATE'}
                    report['growth_selection']='all-admitted' if args.admit_all else 'expanded-only'
                report['status']='COMPLETED'
        finally:db.close()
    report['elapsed_seconds']=perf_counter()-start
    _write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'verified_usage':len(report.get('verified_usage',[])),'rejected_usage':len(report.get('rejected_usage',[])),
        'expanded_cases':report.get('expanded_evidence',{}).get('cases'),
        'arms':{name:{'training':v['manifest']['report']['training']['passed'],
                      'holdout':v['manifest']['report']['holdout']['passed'],
                      'admitted':v['manifest']['report']['admitted'],'reloaded_passed':v['reloaded_passed'],
                      'parameters':v['manifest']['parameters'],'trainable_parameters':v['manifest']['trainable_parameters'],
                      'input_update_norm':v['manifest']['report']['input_update_norm'],
                      'steps':v['manifest']['report']['steps']}
                for name,v in report['arms'].items()}}
    if args.cross_checkpoint:
        summary['receiver_source']=report.get('receiver_source')
        summary['source_weights_sha256']=report['source']['weights_sha256']
    if args.social_growth:
        summary['growth_selection']=report.get('growth_selection')
        summary['growth']={k:({j:v[j] for j in ('cases','passed','new_calls','new_evaluations','total_core_calls','unresolved','saved_calls')} if isinstance(v,dict) and 'rows' in v else v) for k,v in report.get('growth',{'status':'NO_GROWTH'}).items()}
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
