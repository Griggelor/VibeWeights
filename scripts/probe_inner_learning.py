"""Real inner fragment independently requests a receipt-derived experience plan."""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore,OfflineMemo
from vibeweights.social_learning import SocialPopulation,SocialFragmentCore
from vibeweights.inner_span_task import InnerSpan,InnerSpanCompetence
from vibeweights.inner_learning import propose_inner_learning,fit_inner_request
from probe_real_fragment_social import ARMS,Distractor,train,run,task,SENT_USAGE,FORM_USAGE
from vibeweights.latent_impulse import LatentImpulse,fit_impulse
from latent_growth_trial import growth_trial, GROWTH_INSTRUCTIONS, GROWTH_TEXTS
from latent_peer_credit_trial import credit_trial, CREDIT_INSTRUCTIONS, CREDIT_TEXTS
from peer_credit_replication_fixtures import REPLICATION_INSTRUCTIONS, REPLICATION_TEXTS
from combined_growth_fixtures import COMBINED_INSTRUCTIONS, COMBINED_TEXTS
from generation_usage_fixtures import GEN2_ADMISSION, GEN2_INSTRUCTIONS, GEN2_FINAL
from shadow_growth_fixtures import SHADOW_INSTRUCTIONS, SHADOW_TEXTS
from paired_shadow_fixtures import PAIR_INSTRUCTIONS, PAIR_TEXTS
from probe_latent_global_impulse import INSTRUCTIONS,HELD_INSTRUCTIONS,DEPTH_HELD_INSTRUCTIONS,REPLAY_HELD_INSTRUCTIONS,HELD_SENT as LATENT_OLD_SENT,HELD_FORM as LATENT_OLD_FORM,DEPTH_HELD_SENT,DEPTH_HELD_FORM,REPLAY_HELD_SENT,REPLAY_HELD_FORM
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


LATENT_FINAL_SENT=[
 ('The tailor produced an impeccable suit.',1),('The tailor ruined the expensive fabric.',0),
 ('The mountain cabin was wonderfully cozy.',1),('The mountain cabin was damp and freezing.',0),
 ('The surprise celebration was delightful.',1),('The celebration was awkward and upsetting.',0),
 ('The new keyboard feels fantastic.',1),('The keyboard constantly malfunctions.',0),
 ('The coach encouraged us with great patience.',1),('The coach insulted us relentlessly.',0),
 ('The trip through the forest was exhilarating.',1),('The trip through the forest was exhausting and miserable.',0),
 ('The nurse cared for us with exceptional compassion.',1),('The nurse dismissed our concerns rudely.',0),
 ('The soup was exceptionally flavorful.',1),('The soup was unbearably salty.',0)]
LATENT_FINAL_FORM=[
 ('Who placed the vase on the piano?',1),('The vase is on the piano.',0),
 ('Did the storm damage the roof?',1),('The storm damaged the roof.',0),
 ('Where will the musicians perform?',1),('The musicians will perform outdoors.',0),
 ('Can you switch on the reading lamp?',1),('The reading lamp is switched on.',0),
 ('Which bag contains the apples?',1),('The apples are in the green bag.',0),
 ('Has the ferry departed?',1),('The ferry departed an hour ago.',0),
 ('Who disconnected the garden hose?',1),('The garden hose is disconnected.',0),
 ('Will the package arrive before lunch?',1),('The package will arrive before lunch.',0)]
LATENT_USAGE_INSTRUCTIONS=[
 'Determine the emotional stance of the opening passage as well as whether the second text asks something.',
 'Assess the opinion conveyed first and distinguish inquiry from assertion in the latter passage.',
 'Identify the first writer’s approval or disapproval alongside the second writer’s sentence category.',
 'Judge the first message’s emotional polarity and the question status of the closing sentence.']


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--latent-history',action='store_true')
    p.add_argument('--latent-growth',action='store_true')
    p.add_argument('--peer-credit-growth',action='store_true')
    p.add_argument('--replicate-peer-credit',action='store_true')
    p.add_argument('--combined-growth',action='store_true')
    p.add_argument('--multigeneration',action='store_true')
    p.add_argument('--crossed-generations',action='store_true')
    p.add_argument('--shadow-growth',action='store_true')
    p.add_argument('--paired-shadow',action='store_true')
    p.add_argument('--history-seed',type=int,choices=(7,19,41),default=7)
    args=p.parse_args()
    if args.paired_shadow and not args.shadow_growth:p.error('paired shadow requires shadow growth')
    if args.crossed_generations and not args.multigeneration:p.error('crossed generations requires multigeneration')
    if sum((args.peer_credit_growth,args.latent_growth,args.replicate_peer_credit,args.combined_growth,args.multigeneration,args.shadow_growth))>1:p.error('separate growth experiments')
    if args.history_seed!=7 and not (args.replicate_peer_credit or args.combined_growth or args.multigeneration or args.shadow_growth):p.error('history seed requires replication')
    growth_enabled=args.latent_growth or args.peer_credit_growth or args.replicate_peer_credit or args.combined_growth or args.multigeneration or args.shadow_growth
    if growth_enabled and not args.latent_history:p.error('latent growth requires latent history')
    growth_texts=PAIR_TEXTS if args.paired_shadow else SHADOW_TEXTS if args.shadow_growth else GEN2_FINAL if args.multigeneration else COMBINED_TEXTS if args.combined_growth else REPLICATION_TEXTS if args.replicate_peer_credit else CREDIT_TEXTS if args.peer_credit_growth else GROWTH_TEXTS
    growth_instructions=PAIR_INSTRUCTIONS if args.paired_shadow else SHADOW_INSTRUCTIONS if args.shadow_growth else GEN2_INSTRUCTIONS if args.multigeneration else COMBINED_INSTRUCTIONS if args.combined_growth else REPLICATION_INSTRUCTIONS if args.replicate_peer_credit else CREDIT_INSTRUCTIONS if args.peer_credit_growth else GROWTH_INSTRUCTIONS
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
    final_texts=[LATENT_FINAL_SENT,LATENT_FINAL_FORM] if args.latent_history else [FINAL_TASK_SENT,FINAL_TASK_FORM]
    final=[cases(v) for v in final_texts]
    older=[SENT_USAGE+NEW_SENT+USAGE_HOLDOUT+FINAL_SENT+GROWTH_SENT+COORD_SENT+DEFERENCE_SENT+SHOT_SENT+HELD+BROAD_HELD+CROSS_HELD+GROWTH_INNER_SENT+ALL_GROWTH_SENT,
           FORM_USAGE+NEW_FORM+FINAL_FORM+GROWTH_FORM+COORD_FORM+DEFERENCE_FORM+SHOT_FORM+CONFLICT_FORM+GROWTH_INNER_FORM+ALL_GROWTH_FORM]
    if args.latent_history:
        older[0]+=FINAL_TASK_SENT;older[1]+=FINAL_TASK_FORM
    growth_held=[cases(v) for v in growth_texts] if growth_enabled else None
    if growth_enabled:
        previous=[[LATENT_OLD_SENT,DEPTH_HELD_SENT,REPLAY_HELD_SENT],
                  [LATENT_OLD_FORM,DEPTH_HELD_FORM,REPLAY_HELD_FORM]]
        if args.peer_credit_growth or args.replicate_peer_credit or args.combined_growth or args.multigeneration or args.shadow_growth:
            from probe_latent_rank import FINAL_TEXTS as RANK_TEXTS
            previous[0]+=[GROWTH_TEXTS[0],RANK_TEXTS[0]]
            previous[1]+=[GROWTH_TEXTS[1],RANK_TEXTS[1]]
        if args.replicate_peer_credit or args.combined_growth or args.multigeneration or args.shadow_growth:
            from probe_nonlinear_heads import FINAL_TEXTS as NONLINEAR_TEXTS
            for i in range(2):previous[i]+=[CREDIT_TEXTS[i],NONLINEAR_TEXTS[i]]
        if args.combined_growth or args.multigeneration or args.shadow_growth:
            from probe_empty_workspace import FINAL_TEXTS as EMPTY_TEXTS
            from probe_empty_learning import FINAL_TEXTS as LEARN_TEXTS
            from probe_readout_robustness import ORDINARY,DIVERSE,CLEAN,CHALLENGE
            for i in range(2):previous[i]+=[REPLICATION_TEXTS[i],EMPTY_TEXTS[i],LEARN_TEXTS[i],ORDINARY[i],DIVERSE[i],CLEAN[i],CHALLENGE[i]]
        if args.multigeneration:
            for i in range(2):previous[i]+=[COMBINED_TEXTS[i],GEN2_ADMISSION[i]]
        if args.shadow_growth:
            for i in range(2):previous[i]+=[COMBINED_TEXTS[i],GEN2_ADMISSION[i],GEN2_FINAL[i]]
        if args.paired_shadow:
            for i in range(2):previous[i]+=[SHADOW_TEXTS[i]]
        for i in range(2):
            prior=older[i]+final_texts[i]+[row for group in previous[i] for row in group]
            if {x for x,_ in growth_held[i]}&{x for x,_ in cases(prior)}:raise RuntimeError('latent growth holdout overlap')
    if args.multigeneration:
        from probe_readout_robustness import ORDINARY,DIVERSE,CLEAN,CHALLENGE
        from probe_empty_learning import FINAL_TEXTS as LEARN_TEXTS
        experience=[cases(ORDINARY[i]+DIVERSE[i]+CLEAN[i]+CHALLENGE[i]+LEARN_TEXTS[i]) for i in range(2)]
        second_admission=[cases(v) for v in GEN2_ADMISSION]
        for i in range(2):
            t,a=cases(ARMS[i][3]),cases(ARMS[i][4])
            seen={x for x,_ in t+a+final[i]+cases(older[i])}
            for group in (experience[i],second_admission[i],growth_held[i]):
                tokens={x for x,_ in group}
                if len(tokens)!=len(group) or tokens&seen:raise RuntimeError('generation fixture overlap')
                seen.update(tokens)
            if {x for x,_ in second_admission[i]}&{x for x,_ in cases([row for group in previous[i][:-1] for row in group])}:
                raise RuntimeError('generation second admission overlaps previous fixture')
    cores=[];parents={};trainsets=[]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        if {x for x,_ in final[i]}&{x for x,_ in t+a+cases(older[i])}:raise RuntimeError('inner request holdout overlap')
        if growth_enabled and {x for x,_ in growth_held[i]}&{x for x,_ in t+a}:raise RuntimeError('growth overlaps parent data')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'final_texts':final_texts,
            'requests':[],'candidates':{},'status':'PARENT_ADMISSION_FAILED',
            'scope':'local two-port experience-plan selection using receipt-only calibration; host-authorized core'}
    oracle_id='instruction-utility-v1' if args.latent_history else 'two-port-utility-v1'
    if len(cores)==2:
        path=root/'usage.sqlite';db=Cooperation(path)
        try:
            if args.latent_history:
                def tokens(t):return tuple(tokenizer.encode(t,add_special_tokens=False))
                it=[[tokens(t) for t in group] for group in INSTRUCTIONS]
                new=[tokens(t) for t in LATENT_USAGE_INSTRUCTIONS]
                old={tokens(t) for g in INSTRUCTIONS+HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS+REPLAY_HELD_INSTRUCTIONS for t in g}
                if old&set(new):raise RuntimeError('latent usage instruction overlap')
                source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
                report['impulse']=fit_impulse(source,[x for g in it for x in g],output=root/'impulse',rank=16)
                impulse=LatentImpulse(source,root/'impulse')
                vectors=[[impulse.encode(x) for x in g] for g in it]
                pop=SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=impulse.width,
                    credit_policy='isolated-activation-v2',impulse_source_sha256=impulse.sha256)
                rng=random.Random(args.history_seed);training=[]
                for i in range(600):
                    goal=rng.randrange(3);a,b=[rng.choice(v) for v in trainsets]
                    _,payload,oracle,_=task(goal,a,b)
                    receipt=pop.run('source',f'train-{i}',vectors[goal][i%8],payload,oracle,oracle_id=oracle_id,
                        shots=i%3,seed=rng.randrange(2**63))
                    training.append(receipt['verified'])
                report['social_training']={'cases':len(training),'verified':sum(training)}
                new_vectors=[impulse.encode(x) for x in new]
                rows=[]
                # Frozen social assessment first, then bounded exploratory
                # shots on the same usage examples. Both remain genuine
                # verified releases or rejected evidence, never assigned labels.
                for phase in ('natural','exploration'):
                    for i,(a,b) in enumerate(zip(*usage)):
                        _,payload,oracle,_=task(2,a,b)
                        receipt=pop.run('source',f'{phase}-{i}',new_vectors[i%4],payload,oracle,oracle_id=oracle_id,
                            learn=phase=='exploration',shots=1 if phase=='exploration' else 0,
                            shot_recall=phase=='exploration',seed=i)
                        rows.append({'episode':receipt['episode'],'verified':receipt['verified'],'phase':phase})
                report['usage']=rows
                del source,impulse;gc.collect()
            else:
                pop=SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=3,credit_policy='isolated-activation-v2')
                report['social_training']=train(pop,'source',7,trainsets)
                rows=[]
                for i,(a,b) in enumerate(zip(*usage)):
                    receipt,_=run(pop,'source',f'usage-{i}',2,a,b,learn=False,seed=i)
                    rows.append({'episode':receipt['episode'],'verified':receipt['verified']})
                report['usage']=rows
        finally:db.close()
        del pop,enc
        if not growth_enabled:del cores
        gc.collect()
        db=Cooperation(path)
        try:
            core=InnerSpan(FrozenPrefix(store,4),8,14)
            # No access to final evaluation data in local plan selection.
            requests=propose_inner_learning(db,core,'source',oracle_id=oracle_id)
            report['requests']=requests
            for req in requests:
                if req['status']!='REQUESTED':continue
                port=req['port'];out=root/f'candidate-p{port}'
                spec=fit_inner_request(db,core,req['id'],final[port],
                    holdout_oracle='inner-latent-final-v1' if args.latent_history else 'inner-request-final-v1',output=out)
                row={'manifest':spec,'request_id':req['id'],'reloaded_passed':None}
                if spec['report']['admitted']:
                    e=InnerSpanCompetence(core,out,evidence_store=db)
                    row['reloaded_passed']=sum(e.predict(x)==y for x,y in final[port]);del e
                report['candidates'][str(port)]=row
            if growth_enabled:
                admitted=[(int(port),root/f'candidate-p{port}') for port,row in report['candidates'].items()
                          if row['manifest']['report']['admitted'] and row['reloaded_passed']==len(final[int(port)])]
                if admitted:
                    source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
                    impulse=LatentImpulse(source,root/'impulse')
                    tokens=lambda text:tuple(tokenizer.encode(text,add_special_tokens=False))
                    old={tokens(t) for g in INSTRUCTIONS+HELD_INSTRUCTIONS+DEPTH_HELD_INSTRUCTIONS+REPLAY_HELD_INSTRUCTIONS for t in g}
                    old.update(tokens(t) for t in LATENT_USAGE_INSTRUCTIONS)
                    if args.peer_credit_growth or args.replicate_peer_credit or args.combined_growth or args.multigeneration or args.shadow_growth:
                        from probe_latent_rank import FINAL_INSTRUCTIONS as RANK_INSTRUCTIONS, EXTRA_TRAIN
                        old.update(tokens(t) for g in GROWTH_INSTRUCTIONS+RANK_INSTRUCTIONS+EXTRA_TRAIN for t in g)
                    if args.replicate_peer_credit or args.combined_growth or args.multigeneration or args.shadow_growth:
                        from probe_nonlinear_heads import FINAL_INSTRUCTIONS as NONLINEAR_INSTRUCTIONS
                        old.update(tokens(t) for g in CREDIT_INSTRUCTIONS+NONLINEAR_INSTRUCTIONS for t in g)
                    if args.combined_growth or args.multigeneration or args.shadow_growth:
                        from probe_empty_workspace import FINAL_INSTRUCTIONS as EMPTY_INSTRUCTIONS
                        from probe_empty_learning import FINAL_INSTRUCTIONS as LEARN_INSTRUCTIONS
                        old.update(tokens(t) for g in REPLICATION_INSTRUCTIONS+EMPTY_INSTRUCTIONS+LEARN_INSTRUCTIONS for t in g)
                    if args.multigeneration:
                        old.update(tokens(t) for g in COMBINED_INSTRUCTIONS for t in g)
                    if args.shadow_growth:
                        old.update(tokens(t) for g in COMBINED_INSTRUCTIONS+GEN2_INSTRUCTIONS for t in g)
                    if args.paired_shadow:
                        old.update(tokens(t) for g in SHADOW_INSTRUCTIONS for t in g)
                    held_tokens=[[tokens(t) for t in group] for group in growth_instructions]
                    flat=[v for group in held_tokens for v in group]
                    if len(set(flat))!=len(flat) or old&set(flat):raise RuntimeError('growth instruction overlap')
                    held_vectors=[[impulse.encode(v) for v in g] for g in held_tokens]
                    explore_vectors=[[impulse.encode(tokens(t)) for t in g] for g in INSTRUCTIONS]
                    trial=credit_trial if args.peer_credit_growth or args.replicate_peer_credit or args.combined_growth else growth_trial
                    options={'replication_seed':args.history_seed,'combined':True} if args.combined_growth else {'replication_seed':args.history_seed} if args.replicate_peer_credit else {}
                    if args.shadow_growth:
                        trial=credit_trial
                        options={'replication_seed':args.history_seed,'combined':True,'shadow':True,'pair_shadow':args.paired_shadow}
                    if args.multigeneration:
                        from multigeneration_trial import multigeneration_trial
                        trial=multigeneration_trial
                        options={'experience':experience,'second_admission':second_admission,'history_seed':args.history_seed,'crossed':args.crossed_generations}
                    report['growth']=trial(db,root,cores,core,admitted,impulse.sha256,
                        held_vectors,explore_vectors,growth_held,usage,oracle_id=oracle_id,**options)
                else:report['growth']={'status':'NO_ADMITTED_CANDIDATE'}
            report['status']='COMPLETED'
        finally:db.close()
    report['history_seed']=args.history_seed
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={'status':report['status'],'history_seed':args.history_seed,'elapsed_seconds':report['elapsed_seconds'],
        'usage_verified':sum(v['verified'] for v in report.get('usage',[])),
        'usage_by_phase':{phase:sum(v['verified'] for v in report.get('usage',[]) if v.get('phase')==phase) for phase in ('natural','exploration')} if args.latent_history else None,
        'requests':[{'port':q['port'],'status':q['status'],'selected':q['selected'],
            'plans':[{'name':v['name'],'cases':v['full_cases'],'status':v['status'],
                      'calibration':v.get('calibration',{}).get('passed')} for v in q['plans']]}
            for q in report['requests']],
        'candidates':{k:{'training':v['manifest']['report']['training']['passed'],
            'holdout':v['manifest']['report']['holdout']['passed'],'admitted':v['manifest']['report']['admitted'],
            'reloaded_passed':v['reloaded_passed']} for k,v in report['candidates'].items()}}
    if growth_enabled:
        growth=report.get('growth',{'status':'NOT_RUN'})
        def compact(value):
            return {k:compact(v) for k,v in value.items() if k!='rows'} if isinstance(value,dict) else value
        if args.multigeneration:
            summary['growth']={k:compact(v) for k,v in growth.items() if k not in ('experience','second_requests','second_candidates')}
            summary['growth']['experience_summary']={phase:{'cases':sum(r['phase']==phase for r in growth.get('experience',[])),
                'verified':sum(r['phase']==phase and r['verified'] for r in growth.get('experience',[])),
                'verified_first_generation':sum(r['phase']==phase and r['verified'] and bool(r['helpful_first_generation']) for r in growth.get('experience',[]))} for phase in ('natural','hybrid')}
            summary['growth']['second_requests']=[{'port':q['port'],'status':q['status'],'selected':q['selected'],
                'coverage':q['coverage'],'plans':[{'name':v['name'],'cases':v['full_cases'],'status':v['status'],
                    'calibration':v.get('calibration',{}).get('passed')} for v in q['plans']]} for q in growth.get('second_requests',[])]
            summary['growth']['second_candidates']={k:{'training':v['manifest']['report']['training']['passed'],
                'holdout':v['manifest']['report']['holdout']['passed'],'admitted':v['manifest']['report']['admitted'],
                'reloaded_passed':v['reloaded_passed']} for k,v in growth.get('second_candidates',{}).items()}
        else:summary['growth']=compact(growth)
    print(json.dumps(summary,indent=2));return 0


if __name__=='__main__':raise SystemExit(main())
