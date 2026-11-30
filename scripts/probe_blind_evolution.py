"""dev73: real unknown-competence candidates, additive evolution, separate selection."""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence,fit_experiment
from vibeweights.fragment_multiport import pack_ports,MultiPortFragmentCore,MultiPortMemo
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.latent_impulse import LatentImpulse,fit_impulse
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind,spawn_variant,observe
from vibeweights.social_selection import evaluate_selection
from vibeweights.blind_residency import apply_and_trim,trim_blind_residency
from probe_real_fragment_social import ARMS,SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_broader_competence import datasets
from probe_native_readout import fresh
from probe_readout_robustness import assess
from probe_three_domain_population import TRAIN_INSTRUCTIONS,GOALS,task,summaries,Distractor
from three_domain_perception_fixtures import FINAL_INSTRUCTIONS as SELECT_INSTRUCTIONS
from multiport_acquisition_fixtures import ADMISSION as SELECT_TEXTS
from blind_evolution_fixtures import FINAL_INSTRUCTIONS,FINAL_TEXTS

def metric(rows,ids):
    return {**summaries(rows),'unknown_evaluations':sum(k in r.get('evaluated_members',r['members']) for r in rows for k in ids),
        'unknown_retained':sum(k in r['members'] for r in rows for k in ids),
        'unknown_verified_positive':sum(r['verified'] and r['marginal'].get(k,0)>0 for r in rows for k in ids),
        'unknown_positive_solo':sum(r['isolated_activation']['solo'].get(k,{}).get('utility',-2)>r['isolated_activation']['empty']['utility'] for r in rows for k in ids)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download-pinned-qwen3',action='store_true',required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--seed',type=int,choices=(7,19,41),default=7)
    parser.add_argument('--cold-exposure',action='store_true')
    parser.add_argument('--consolidation',action='store_true')
    parser.add_argument('--consolidation-control',action='store_true')
    parser.add_argument('--segment-consolidation',action='store_true')
    parser.add_argument('--paired-calibration',action='store_true')
    parser.add_argument('--composite-negotiation',action='store_true');args=parser.parse_args()
    if args.composite_negotiation and not args.paired_calibration:parser.error('composite trial requires paired consolidation')
    if args.paired_calibration and not args.segment_consolidation:parser.error('paired calibration requires nominated segment candidate')
    if args.segment_consolidation and not args.consolidation:parser.error('segment consolidation requires consolidation')
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    start=perf_counter();seed=args.seed
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def tokens(t):return tuple(tok.encode(t,add_special_tokens=False))
    def cases(g):return [(tokens(t),y) for t,y in g]
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    old=datasets()['relation'];clean,shift=fresh()
    specs=[*ARMS,('relation',16,'last-l2-v1',old[0],old[1])]
    train=[];cores=[];report={'status':'PARENT_ADMISSION_FAILED','seed':seed,'cold_exposure':args.cold_exposure,'parents':{},'candidates':{}}
    final=[cases(g) for g in FINAL_TEXTS];selection=[cases(g) for g in SELECT_TEXTS]
    usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean['relation']+shift['relation'])]
    for i,(name,depth,pooling,t,a) in enumerate(specs):
        t,a=cases(t),cases(a);train.append(t)
        prior={x for x,_ in t+a+usage[i]};hold={x for x,_ in final[i]};sel={x for x,_ in selection[i]}
        if len(hold)!=8 or len(sel)!=16 or prior&hold or prior&sel or sel&hold:raise RuntimeError('evolution fixture overlap')
        enc=FrozenPrefix(store,depth,pooling=pooling)
        spec=fit_experiment(enc,t,a,topic=name,training_oracle='blind-parent-train-v1',
            holdout_oracle='blind-parent-admission-v1',output=root/name,conditioning='train-centered-radius-v1')
        row={'manifest':spec};report['parents'][name]=row;allowed=spec['report']['admitted']
        if name=='relation':
            for key,fixtures in [('clean',clean),('shift',shift)]:
                row[key]=assess(enc,root/name,cases(fixtures[name]),spec)
            allowed=allowed and all(row[k]['passed']==16 and row[k]['reload_verified'] for k in ('clean','shift'))
        if allowed:cores.append(MultiPortFragmentCore(SocialFragmentCore(f'e{i}',FragmentCompetence(enc,root/name)),port=i,count=3))
    if len(cores)==3:
        t=[[tokens(v) for v in g] for g in TRAIN_INSTRUCTIONS]
        h=[[tokens(v) for v in g] for g in FINAL_INSTRUCTIONS]
        sh=[[tokens(v) for v in g] for g in SELECT_INSTRUCTIONS]
        groups=[{x for g in v for x in g} for v in (t,h,sh)]
        if len(groups[0])!=42 or len(groups[1])!=28 or len(groups[2])!=28 or any(groups[i]&groups[j] for i in range(3) for j in range(i)):
            raise RuntimeError('evolution instruction overlap')
        source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
        report['projection']=fit_impulse(source,[x for g in t for x in g],output=root/'impulse',rank=16)
        impulse=LatentImpulse(source,root/'impulse');sha=impulse.sha256
        tv,hv,sv=[[[impulse.encode(v) for v in g] for g in group] for group in (t,h,sh)]
        del impulse,source;gc.collect()
        pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
        def options():
            return dict(width=17,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1',
                        impulse_source_sha256=sha,reference_abi='signed-binary-multiport-v1',
                        experimental_policy='blind-fragment-v1')
        def pop(db,extra=()):
            return SocialPopulation(db,[*[MultiPortMemo(c) for c in cores],Distractor(),*extra],**options())
        db=Cooperation(root/'evolution.sqlite');control=Cooperation(root/'control.sqlite')
        alternative=None;alternative_blind=[]
        active_policy='learned-deference-v2'
        try:
            p=pop(db);rng=random.Random(seed)
            def schedule(data,n):
                return [(rng.randrange(7),[rng.choice(v) for v in data],rng.randrange(2**63)) for _ in range(n)]
            def train_run(q,items,prefix,period,ids,policy='learned-deference-v2'):
                rows=[]
                for i,(g,examples,shotseed) in enumerate(items):
                    payload,oracle=task(g,examples)
                    rows.append(q.run('s',f'{prefix}-{i}',tv[g][i%len(tv[g])],payload,oracle,oracle_id='blind-use-v1',
                        shots=int(i%period==0),empty_shots=int(i%period!=0),shot_recall=True,seed=shotseed,
                        proposal_policy=policy,peer_credit_policy='counterfactual-shot-v1',
                        cold_shots=bool(args.cold_exposure and ids)))
                result={**metric(rows,ids),'cold_grants':sum(bool(r.get('cold_shots',{}).get('selected')) for r in rows)}
                if args.composite_negotiation and prefix=='consolidation':
                    result['composite_events']=sum(len(r.get('composite_negotiation',{}).get('components',[])) for r in rows)
                    result['child_positive']=sum(r['verified'] and r['marginal'].get('u3',0)>0 for r in rows)
                return result
            report['genesis_training']=train_run(p,schedule(train,900),'genesis',4,())
            db.db.backup(control.db);q=pop(control)
            blind=[]
            for j,plan in enumerate(([[0,3],[8,11]],[[4,7],[12,15]])):
                name=f'u{j}'
                report['candidates'][name]=stage_blind(pool,root/name,id=name,count=3,plan=plan,seed=seed*100+j)
                blind.append(BlindFragmentCore(pool,root/name))
            old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
            p=p.extend('s',blind,expected_sha=_hash(p.spec))
            if old_heads!=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall():
                raise RuntimeError('blind admission mutated old heads')
            ids=[v.id for v in blind];items=schedule(usage,192)
            report['practice']={'grown':train_run(p,items,'practice',2,ids),'control':train_run(q,items,'practice',2,())}
            parents=[v for v in blind if observe(db,'s',v.id,v.artifact_sha256) is not None]
            report['parent_observations']={v.id:observe(db,'s',v.id,v.artifact_sha256) for v in blind}
            if parents:
                spec=spawn_variant(db,'s',parents,root/'u2',id='u2',seed=seed*100+41)
                if spec is None:raise RuntimeError('eligible variant missing')
                report['candidates']['u2']=spec
                child=BlindFragmentCore(pool,root/'u2',evidence_store=db)
                old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                p=p.extend('s',[child],expected_sha=_hash(p.spec));blind.append(child);ids.append(child.id)
                if old_heads!=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall():
                    raise RuntimeError('blind variant mutated old heads')
            items=schedule(usage,96)
            report['adaptation']={'grown':train_run(p,items,'adapt',2,ids),'control':train_run(q,items,'adapt',2,())}
            if args.consolidation:
                from vibeweights.coalition_consolidation import request_group,stage_consolidation
                requests=[]
                for owner in sorted(p.cores):
                    proof=request_group(db,'s',owner,oracle_id='blind-use-v1',seed=seed)
                    if proof is not None:requests.append(proof)
                report['consolidation']={'status':'NO_ELIGIBLE_REQUEST','eligible_requests':len(requests)}
                if requests:
                    proof=random.Random(seed+903).choice(requests)
                    diagnostic=None
                    if args.paired_calibration:
                        diagnostic=stage_consolidation(db,pool,proof,root/'diagnostic-concat',id='diagnostic-concat',
                            plan=[[0,8],[8,16]],seed=seed,feature_mode='concat-mean-v1',diagnostic_only=True)
                        if diagnostic['manifest'] is not None or (root/'diagnostic-concat').exists():
                            raise RuntimeError('diagnostic staged an artifact')
                    result=stage_consolidation(db,pool,proof,root/'u3',id='u3',plan=[[0,8],[8,16]],seed=seed,
                        feature_mode='segment-mean-last-v1' if args.segment_consolidation else 'concat-mean-v1')
                    report['consolidation']={'status':result['status'],'eligible_requests':len(requests),'fit':result['report']}
                    if diagnostic is not None:
                        if diagnostic['report']['proof_sha256']!=result['report']['proof_sha256']:
                            raise RuntimeError('paired fit proof mismatch')
                        report['consolidation']['paired_fit']={'nominated':'segment-mean-last-v1',
                            'same_proof':True,'concat_status':diagnostic['status'],'concat_fit':diagnostic['report']}
                    if result['manifest'] is not None:
                        report['candidates']['u3']=result['manifest']
                        child=BlindFragmentCore(pool,root/'u3',evidence_store=db)
                        old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                        p=p.extend('s',[child],expected_sha=_hash(p.spec));blind.append(child);ids.append(child.id)
                        if old_heads!=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall():
                            raise RuntimeError('consolidation changed old heads')
            if args.consolidation or args.consolidation_control:
                items=schedule(usage,96)
                if args.composite_negotiation and 'u3' in ids:
                    alternative=Cooperation(root/'composite-control.sqlite');db.db.backup(alternative.db)
                    alternative_blind=[BlindFragmentCore(pool,root/name,evidence_store=alternative if name in ('u2','u3') else None) for name in ids]
                    old=pop(alternative,alternative_blind)
                    report['composite_comparison']={'status':'MATCHED_POST_ADMISSION','same_population_sha256':_hash(p.spec),
                        'baseline_practice':train_run(old,items,'consolidation',2,ids)}
                    active_policy='composite-alternatives-v1'
                elif args.composite_negotiation:report['composite_comparison']={'status':'NO_CONSOLIDATED_CANDIDATE'}
                report['consolidation_practice']={'grown':train_run(p,items,'consolidation',2,ids,active_policy),'control':train_run(q,items,'consolidation',2,())}
            # Seven mixture families, four cases each, unique full payloads.
            held=[]
            for g in range(7):
                for i in range(4):
                    examples=[selection[0][(4*g+i)%16],selection[1][(4*g+i+2*(g//4))%16],
                              selection[2][(3*g+3*i)%16]]
                    payload,oracle=task(g,examples)
                    held.append({'family':f'g{g}','impulse':sv[g][i],'payload':payload,'oracle':oracle,
                        'oracle_id':'blind-selection-v1','seed':seed*1000+i})
            if len({_hash(list(c['payload'])) for c in held})!=28:raise RuntimeError('selection pairing overlap')
            per_label=[[[x for x in group if x[1]==y] for y in (0,1)] for group in final]
            pairs=[]
            for i in range(8):
                pairs.append([per_label[j][(i>>j)&1][sum(((k>>j)&1)==((i>>j)&1) for k in range(i))] for j in range(3)])
            def eval_copy(original,extra,policy='learned-deference-v2'):
                d=Cooperation()
                try:
                    original.db.backup(d.db);z=pop(d,extra);rows=[]
                    for g in range(7):
                        for i,examples in enumerate(pairs):
                            payload,oracle=task(g,examples)
                            rows.append(z.run('s',f'final-{g}-{i}',hv[g][i//2],payload,oracle,
                                oracle_id='blind-final-v1',learn=False,seed=seed*1000+i,proposal_policy=policy))
                    result=metric(rows,[v.id for v in extra])
                    if args.composite_negotiation:
                        result['composite_events']=sum(len(r.get('composite_negotiation',{}).get('components',[])) for r in rows)
                        result['child_positive']=sum(r['verified'] and r['marginal'].get('u3',0)>0 for r in rows)
                    return result
                finally:d.close()
            report['preselection']=eval_copy(db,blind,active_policy);report['control_final']=eval_copy(control,())
            if alternative is not None:
                report['composite_comparison']['baseline_final']=eval_copy(alternative,alternative_blind)
                report['composite_comparison']['composite_final']=report['preselection']
            if args.consolidation and 'u3' in ids:
                from vibeweights.consolidation_replacement import audit_replacement
                audit=audit_replacement(p,'s','u3',[q['owner'] for q in report['candidates']['u3']['parents']],held,proposal_policy=active_policy)
                report['replacement_audit']=audit
            report['selection']={};revision=0
            for candidate in blind:
                res=evaluate_selection(p,'s',candidate.id,held,dependencies_clear=True,proposal_policy=active_policy)
                # Full receipts retained in SQLite and report; no blanket
                # removal by performance or age, no automatic deletion.
                if res['proposed']!=res['old']:
                    decision=apply_and_trim(p,'s',res['id'],expected_revision=revision)
                    state=decision['state'];revision=state['revision'];physical=decision['residency']
                else:
                    state=res['source']['residency'];physical=trim_blind_residency(p,'s')
                report['selection'][candidate.id]={'report':res,'state':state,'physical':physical}
            report['postselection']=eval_copy(db,blind,active_policy)
            report['resident_after_selection']=trim_blind_residency(p,'s')
            report['population_sha256']=_hash(p.spec)
            # Reopen actual immutable candidates and same database; compare
            # held result with previous independent frozen copy.
            db.close();db=Cooperation(root/'evolution.sqlite')
            blind=[BlindFragmentCore(pool,root/name,evidence_store=db if name in ('u2','u3') else None) for name in ids]
            p=pop(db,blind)
            if eval_copy(db,blind,active_policy)!=report['postselection']:raise RuntimeError('blind evolution restart parity')
            report['resident_after_restart']=trim_blind_residency(p,'s')
            report['restart_verified']=True;report['status']='COMPLETED'
        finally:
            if alternative is not None:alternative.close()
            db.close();control.close()
    report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
    summary={k:v for k,v in report.items() if k not in ('projection','parents','candidates','parent_observations','selection','replacement_audit')}
    summary['parents']={k:{'admitted':v['manifest']['report']['admitted'],'admission':v['manifest']['report']['holdout']['passed'],
        **{a:v[a]['passed'] for a in ('clean','shift') if a in v}} for k,v in report['parents'].items()}
    summary['candidates']={k:{'creation':v['creation'],'plan':v['plan'],'parents':[q['owner'] for q in v['parents']],
        'mutation_scale':v['mutation_scale']} for k,v in report['candidates'].items()}
    summary['parent_observations']={k:None if v is None else {a:v[a] for a in ('mean_solo_delta','positive_solo','released_positive')} | {'distinct':len(v['sources'])}
        for k,v in report.get('parent_observations',{}).items()}
    summary['selection']={k:{'proposed':v['report']['proposed'],'reason':v['report']['reason'],
        'metrics':v['report']['metrics'],'families':v['report']['families'],'state':v['state'],
        'retention_policy':v['report']['retention_policy'],'physical':v['physical']} for k,v in report.get('selection',{}).items()}
    if 'replacement_audit' in report:
        a=report['replacement_audit'];summary['replacement_audit']={k:a[k] for k in ('id','reason','gates','families','selection_authority')}
    print(json.dumps(summary,indent=2));return 0
if __name__=='__main__':raise SystemExit(main())
