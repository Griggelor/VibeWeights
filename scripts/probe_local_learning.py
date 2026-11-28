"""Real Qwen3 candidates independently discover learning opportunities."""
import argparse
import gc
import json
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write,_hash
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_social_ports import FragmentPortCore,OfflineMemo
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.local_learning import propose_usage,fit_requested_adapter
from probe_real_fragment_social import ARMS,Distractor,train,run,SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_usage_adapter import HOLDOUT as PREVIOUS_HOLDOUT

# Newly authored final acceptance set; never passed to the discovery function.
FINAL_SENT=[
 ('The hotel room was spotless and inviting.',1),
 ('The children adored the puppet show.',1),
 ('The repair exceeded my expectations.',1),
 ('The concert was an absolute joy.',1),
 ('The meal tasted wonderfully fresh.',1),
 ('The courier was courteous and prompt.',1),
 ('The novel kept me happily absorbed.',1),
 ('The team produced an outstanding result.',1),
 ('The hotel room was revolting and cramped.',0),
 ('The children loathed the puppet show.',0),
 ('The repair was a disastrous failure.',0),
 ('The concert was unbearable.',0),
 ('The meal tasted stale and foul.',0),
 ('The courier was rude and careless.',0),
 ('The novel bored me to tears.',0),
 ('The team produced a shameful result.',0),
]
FINAL_FORM=[
 ('Which shelf holds the dictionaries?',1),
 ('Did the oven stop heating?',1),
 ('What time does the ferry depart?',1),
 ('Could we take a different route?',1),
 ('Why are the curtains closed?',1),
 ('Has the parcel been delivered?',1),
 ('Where will they hold the exhibition?',1),
 ('Is anyone using this seat?',1),
 ('The dictionaries are on the top shelf.',0),
 ('The oven stopped heating.',0),
 ('The ferry departs at seven.',0),
 ('We took a different route.',0),
 ('The curtains are closed.',0),
 ('The parcel has been delivered.',0),
 ('They will hold the exhibition downtown.',0),
 ('Someone is using this seat.',0),
]


# New evaluation texts after the independent dev32 gate. No training on them.
GROWTH_SENT=[('The exhibit was delightful.',1),('The service was appalling.',0),
 ('The bread was exceptionally good.',1),('The delay ruined our evening.',0),
 ('The guide was thoughtful and kind.',1),('The flat was filthy.',0),
 ('The orchestra sounded magnificent.',1),('The repairs were useless.',0)]
GROWTH_FORM=[('Who found the missing ring?',1),('The ring lay beneath the sofa.',0),
 ('Where is the next crossing?',1),('The crossing is beyond the bridge.',0),
 ('Has the printer run out of paper?',1),('The printer ran out of paper.',0),
 ('Can you see the lighthouse?',1),('We saw the lighthouse.',0)]


# Fresh comparison holdouts for dev34; dev33 growth holdouts are not reused.
COORD_SENT=[('The new mattress is amazingly comfortable.',1),('The trip was a bitter disappointment.',0),
 ('The orchestra played beautifully.',1),('The software crashed repeatedly and lost my work.',0),
 ('The hosts were genuinely welcoming.',1),('The room smelled disgusting.',0),
 ('The festival was a wonderful experience.',1),('The customer service was atrocious.',0)]
COORD_FORM=[('Which train goes to the harbor?',1),('The train goes to the harbor.',0),
 ('Did you lock the garage?',1),('I locked the garage.',0),
 ('Where are the spare batteries?',1),('The spare batteries are in the cupboard.',0),
 ('Will the museum be open tomorrow?',1),('The museum opens tomorrow.',0)]


# Fresh comparison holdouts for dev35; neither dev33 nor dev34 sets reused.
DEFERENCE_SENT=[('The mechanic did a superb job.',1),('The meal was utterly inedible.',0),
 ('The apartment was bright and immaculate.',1),('The rude reception spoiled our visit.',0),
 ('The new headphones sound fantastic.',1),('The package was damaged beyond repair.',0),
 ('The play was thoroughly entertaining.',1),('The performance was painfully dull.',0)]
DEFERENCE_FORM=[('Who borrowed the red umbrella?',1),('I borrowed the red umbrella.',0),
 ('Where did you leave the receipt?',1),('I left the receipt on the counter.',0),
 ('Is the garden gate still open?',1),('The garden gate is still open.',0),
 ('When will the bakery reopen?',1),('The bakery reopens at dawn.',0)]


def growth_trial(db,cores,added,usage,held,*,proposal_policy='additive-v1',exploration_goals=(1,2)):
    from vibeweights.social_revisions import history
    from vibeweights.usage_adapters import validate_usage
    p=SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=3,
                       credit_policy='isolated-activation-v2')
    def assess(pop,prefix,data,*,shots=0,learn=False,goals=(0,1,2),policy='additive-v1'):
        rows=[]
        for goal in goals:
            for i,(a,b) in enumerate(zip(*data)):
                r,_=run(pop,'source',f'{prefix}-{goal}-{i}',goal,a,b,learn=learn,shots=shots,seed=i,proposal_policy=policy)
                rows.append({'goal':goal,'case':i,'verified':r['verified'],'members':r['members'],
                             'scores':r['scores'],'shot_ids':r['shot_ids'],'events':r['events'],
                             'core_calls':r['core_calls'],'candidate':r['candidate'],'released':r['released'],
                             'evaluated_members':r.get('evaluated_members',r['members']),
                             'coordination':r.get('proposal_coordination'),'deference':r.get('peer_deference')})
        return {'cases':len(rows),'passed':sum(v['verified'] for v in rows),
                'new_calls':sum(c.id in v['members'] for v in rows for c in added),
                'new_evaluations':sum(c.id in v['evaluated_members'] for v in rows for c in added),
                'total_core_calls':sum(v['core_calls'] for v in rows),
                'unresolved':sum(bool(v['coordination'] and v['coordination']['conflicts']) for v in rows),
                'yielded':sum(len(v['deference']['yielded']) if v['deference'] else 0 for v in rows),
                'saved_calls':sum(len(set(v['deference']['yielded'])-set(v['evaluated_members'])) if v['deference'] else 0 for v in rows),
                'rows':rows}
    before=assess(p,'growth-before',held)
    rows=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
    from vibeweights.inner_span_social import InnerSpanPortCore
    old_proofs=[(c._expert if isinstance(c,InnerSpanPortCore) else c._core._expert).m['usage_evidence'] for c in added]
    old=history(db.db,'source')[-1][1]
    grown=p.extend('source',added,expected_sha=old)
    assert rows==db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
    assert all(validate_usage(db,proof) for proof in old_proofs)
    after=assess(grown,'growth-neutral',held,policy=proposal_policy)
    # Explore redundant readouts on already observed data. Preserve any
    # interference as a negative result, never lower the verification gate.
    exploration=assess(grown,'growth-shots',usage,shots=1,learn=True,goals=exploration_goals,policy=proposal_policy)
    result=assess(grown,'growth-after-shots',held,policy=proposal_policy)
    assert all(validate_usage(db,proof) for proof in old_proofs)
    return {'genesis_sha':old,'revision_sha':history(db.db,'source')[-1][1],
            'added':[c.id for c in added],'old_head_rows_unchanged_at_admission':True,
            'before':before,'neutral_after':after,'exploration':exploration,'after_training':result}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--growth',action='store_true')
    p.add_argument('--compare-coordination',choices=('additive-v1','exact-alternatives-v1','learned-deference-v2'))
    p.add_argument('--efficiency-holdouts',action='store_true')
    args=p.parse_args()
    if args.compare_coordination and not args.growth:p.error('comparison requires --growth')
    if args.efficiency_holdouts and not args.compare_coordination:p.error('efficiency comparison requires a policy')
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
    cores=[];trainsets=[];parents={};final=[cases(FINAL_SENT),cases(FINAL_FORM)]
    usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM)]
    held_growth=[cases(GROWTH_SENT),cases(GROWTH_FORM)]
    if args.compare_coordination:held_growth=[cases(COORD_SENT),cases(COORD_FORM)]
    if args.efficiency_holdouts:held_growth=[cases(DEFERENCE_SENT),cases(DEFERENCE_FORM)]
    for i,(name,depth,pooling,train_text,admission_text) in enumerate(ARMS):
        t,a=cases(train_text),cases(admission_text);trainsets.append(t)
        prior=t+a+usage[i]+(cases(PREVIOUS_HOLDOUT) if i==0 else [])
        if {x for x,_ in final[i]}&{x for x,_ in prior}:raise RuntimeError('final overlap')
        older=(cases((GROWTH_SENT,GROWTH_FORM)[i]) if args.compare_coordination else [])
        if args.efficiency_holdouts:older+=cases((COORD_SENT,COORD_FORM)[i])
        if {x for x,_ in held_growth[i]}&{x for x,_ in prior+final[i]+older}:raise RuntimeError('growth holdout overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='readout-train-v1',
            holdout_oracle='readout-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        parents[name]=spec
        if spec['report']['admitted']:
            cores.append(FragmentPortCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),
                port=i,scale=(1.,.25)[i]))
    report={'source':store.manifest['source'],'parents':parents,'final_texts':[FINAL_SENT,FINAL_FORM],
            'source_usage_texts':[SENT_USAGE+NEW_SENT,FORM_USAGE+NEW_FORM],'arms':{},
            'scope':'local evidence scan and requests; fixed two-port ABI, host-authorized candidate set and independent oracle'}
    if len(cores)!=2:report['status']='PARENT_ADMISSION_FAILED'
    else:
        db=Cooperation(root/'usage.sqlite')
        try:
            pop=SocialPopulation(db,[*[OfflineMemo(c) for c in cores],Distractor()],width=3,
                credit_policy='isolated-activation-v2')
            report['social_training']=train(pop,'source',7,trainsets)
            receipts=[]
            for i,(a,b) in enumerate(zip(*usage)):
                receipt,_=run(pop,'source',f'usage-{i}',2,a,b,learn=False,seed=i)
                receipts.append({'episode':receipt['episode'],'verified':receipt['verified']})
            report['usage_episodes']=receipts
        finally:db.close()
        db=Cooperation(root/'usage.sqlite')
        try:
            added=[]
            # Candidate set is fixed before discovery. Each explores both ports.
            for mode in ('pretrained','random','embedding-only'):
                enc=FrozenPrefix(store,8,mode=mode,pooling='token-l2-mean-v1')
                requests=propose_usage(db,enc,'source',oracle_id='two-port-utility-v1',
                                       scan_limit=1024,case_budget=64)
                arms=[]
                for req in requests:
                    item={'request':req,'candidate':None}
                    if req['requested']:
                        path=root/f'candidate-{mode}-port{req["port"]}'
                        spec=fit_requested_adapter(db,enc,req['id'],final[req['port']],
                            holdout_oracle='local-learning-final-v1',output=path)
                        row={'report':spec['report'],'core':spec['core'],
                             'adapter_sha256':spec['adapter_sha256']}
                        if spec['report']['admitted']:
                            e=FragmentCompetence(enc,path,evidence_store=db)
                            row['reloaded_passed']=sum(e.predict('usage-candidate',x)==y for x,y in final[req['port']])
                            if args.growth:
                                port=req['port']
                                added.append(FragmentPortCore(SocialFragmentCore(f'new-p{port}',e),port=port,scale=(1.,.25)[port]))
                            del e
                        item['candidate']=row
                    arms.append(item)
                report['arms'][mode]=arms
                del enc;gc.collect()
            if args.growth:
                report['growth']=growth_trial(db,cores,added,usage,held_growth,proposal_policy=args.compare_coordination or 'additive-v1') if added else {'status':'NO_ADMITTED_CANDIDATE'}
            report['status']='COMPLETED'
        finally:db.close()
    report['elapsed_seconds']=perf_counter()-start
    _write(root/'report.json',report)
    summary={'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],
        'usage_verified':sum(v['verified'] for v in report.get('usage_episodes',[])),
        'usage_cases':len(report.get('usage_episodes',[])),
        'arms':{mode:[{'port':v['request']['port'],'status':v['request']['status'],
            'evidence_classes':v['request']['coverage']['class_counts'],
            'calibration':v['request'].get('probe',{}).get('calibration',{}).get('passed'),
            'holdout':None if v['candidate'] is None else v['candidate']['report']['holdout']['passed'],
            'admitted':False if v['candidate'] is None else v['candidate']['report']['admitted'],
            'reloaded_passed':None if v['candidate'] is None else v['candidate'].get('reloaded_passed')}
            for v in rows] for mode,rows in report['arms'].items()}}
    if args.growth:
        summary['proposal_policy']=args.compare_coordination or 'additive-v1'
        g=report.get('growth',{'status':'NO_GROWTH'})
        summary['growth']={k:({j:v[j] for j in ('cases','passed','new_calls','new_evaluations','total_core_calls','unresolved','yielded','saved_calls')} if isinstance(v,dict) and 'rows' in v else v) for k,v in g.items()}
    print(json.dumps(summary,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
