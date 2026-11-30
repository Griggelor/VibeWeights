"""Resume the exact admitted dev80 population, without fitting any weights.

Immutable artifact members are pinned individually (ZIP transport metadata
may vary). Native source is reconstructed and must have the identical
manifest. Compare matched copies of an existing post-admission history.
"""
import argparse
import gc
import hashlib
import itertools
import json
import random
import zipfile
from pathlib import Path
from time import perf_counter
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.fragment_adapters import FrozenPrefix,FragmentCompetence
from vibeweights.fragment_multiport import MultiPortFragmentCore,MultiPortMemo,unpack_ports
from vibeweights.social_learning import SocialFragmentCore,SocialPopulation
from vibeweights.social_selection import _source
from vibeweights.blind_fragment import BlindFragmentCore,BlindNativePool
from vibeweights.latent_impulse import LatentImpulse
from vibeweights.consolidation_replacement import audit_replacement
from vibeweights.logical_workload import measure
from probe_blind_evolution import metric
from probe_real_fragment_social import ARMS,SENT_USAGE,FORM_USAGE
from probe_social_credit import NEW_SENT,NEW_FORM
from probe_broader_competence import datasets
from probe_native_readout import fresh
from probe_three_domain_population import TRAIN_INSTRUCTIONS,GOALS,task,Distractor
from blind_evolution_fixtures import FINAL_INSTRUCTIONS,FINAL_TEXTS
from three_domain_perception_fixtures import FINAL_INSTRUCTIONS as SELECT_INSTRUCTIONS
from multiport_acquisition_fixtures import ADMISSION as SELECT_TEXTS
from preserved_evolution_fixtures import TEXTS,INSTRUCTIONS

ARTIFACT_ID=15329653108
ORIGIN_POPULATION='59570cffe54f0370686ad2b683d835738d31a1bb881d18d8090f64eb92ce6805'
TAIL=['consolidation-95','700dc6381a016b32f1d8df4a84841bf69e61193ae4317e894bc01e0c84bbfff8']
PIN={
    "control.sqlite": "ad13b22976ab7d5273fe942b5cc6c62ff6aa40ec2ab782755c8ec0b1e35e14e4",
    "evolution.sqlite": "e98d6d89fed6b53103cc704fa28e6df2367794baa8297cee8efacdd0f4f73d4c",
    "form/adapter.safetensors": "1a33622d1e65a36deaf716492fa22cfaa8e0e344800829b07f308458b3ddf463",
    "form/manifest.json": "8169b07d52cc9e9090f41c9109223b317cd3b9b2e5784b91686a603f194ceab9",
    "fragments/manifest.json": "d9fb410bf0f8055f39881aa906db0dbb93573644c413a9c48800fe8475318bd9",
    "impulse/impulse.safetensors": "b4d0de107788c90d52dfa1c8261ced9fad9a54d8ead945c90635586ede67c7de",
    "impulse/manifest.json": "06bd37afd9006fd7ac807f44e94b21cb10f1fc6cb88d15a5fa47a4a086a188aa",
    "relation/adapter.safetensors": "dd48edfb6cb72d63d11477ab6d430b83a3e72a9143bf5cf7954e5ac71d358b4a",
    "relation/manifest.json": "90ed1a8c809d0923f2da91ae64ce61b5a472f4df894d7b7b38148c372209e01c",
    "report.json": "117a2f2499dbe36adcf12deff43b95fae577378fe45d84919b69794b9180215c",
    "sent/adapter.safetensors": "b7c5310343b1d30baf95128ccbf7e3c0bc9bf76138ba2e86304e163209f8af29",
    "sent/manifest.json": "c9264b5d7b2e875bca755f6989486f170edc2ce105f07acf2e7de33d2e9b6822",
    "u0/adapter.safetensors": "9410955ad6dde7b7ef82f5a500b65c8364089bc35156b216ab14a9d1e3cc8ad5",
    "u0/manifest.json": "676088930fef4940d595d5ff3a3413a6138bc7cf369534fdfd7c2c3b7f0e820d",
    "u1/adapter.safetensors": "1b8c09f164db19781f3c0be5d3b3c413da25666ff77bf5ac78fa87ac3a2fcc2f",
    "u1/manifest.json": "b7f7abc636f0b3abafab224ca4db46e53fb39302696bc8ec9f64ea4a0debbf99",
    "u2/adapter.safetensors": "6393c09a2db88f3415039574961c71d650631397a7c495bf5f28ea5e962fd71f",
    "u2/manifest.json": "245963f5c253b9fca7c7eac6410be48ef7a381bee127dd7682351ccfcd53e955",
    "u3/adapter.safetensors": "0be1722f99bf7a1e98f32477d10ba6a1ce21ecacfe103139b17dcd29b7c317f8",
    "u3/manifest.json": "0c52c4ae7408c2edde79c0d34fc236236bf7d24c646aa971db502f737581a374"
}
POLICIES={'baseline':'learned-deference-v2','composite':'composite-alternatives-v1'}

def restore(zip_path,output,pin=PIN):
    """Bounded, exact member set, hashes checked before writing any file."""
    with zipfile.ZipFile(zip_path) as z:
        names=z.namelist()
        if len(names)!=len(pin) or set(names)!=set(pin) or sum(v.file_size for v in z.infolist())>32*1024**2:
            raise ContractError('replay artifact member contract')
        data={name:z.read(name) for name in sorted(pin)}
        if any(hashlib.sha256(raw).hexdigest()!=pin[name] for name,raw in data.items()):
            raise ContractError('replay artifact member hash')
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    for name,raw in data.items():
        p=output/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)

def schedule(data,blocked,seed,n):
    rng=random.Random(seed);seen=set(blocked);out=[]
    for _ in range(100000):
        g=rng.randrange(7);examples=[rng.choice(group) for group in data]
        payload,_=task(g,examples);key=_hash(list(payload))
        if key in seen:continue
        seen.add(key);out.append((g,examples,rng.randrange(2**63)))
        if len(out)==n:return out
    raise ContractError('replay practice budget exhausted')

def stats(rows,pop):
    out=metric(rows,['u0','u1','u2','u3'])
    out.update(child_evaluations=sum('u3' in r.get('evaluated_members',r['members']) for r in rows),
        child_positive=sum(r['verified'] and r['marginal'].get('u3',0)>0 for r in rows),
        child_positive_solo=sum(r['isolated_activation']['solo'].get('u3',{}).get('utility',-2)>r['isolated_activation']['empty']['utility'] for r in rows),
        composite_components=sum(len(r.get('composite_negotiation',{}).get('components',[])) for r in rows))
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifact',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();start=perf_counter();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    artifacts=root/'original';restore(args.artifact,artifacts)
    prior=json.loads((artifacts/'report.json').read_text())
    if (prior['population_sha256']!=ORIGIN_POPULATION or prior['seed']!=19
        or prior['consolidation']['status']!='STAGED_EXPERIMENTAL' or prior['replacement_audit']['reason']!='RETAIN_PARENTS'):
        raise ContractError('replay origin result')
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=['config.json','model.safetensors','LICENSE','tokenizer.json',
                        'tokenizer_config.json','vocab.json','merges.txt','special_tokens_map.json']))
    tok=AutoTokenizer.from_pretrained(str(snapshot),local_files_only=True,trust_remote_code=False)
    def tokens(t):return tuple(tok.encode(t,add_special_tokens=False))
    def cases(g):return [(tokens(t),y) for t,y in g]
    extract(snapshot,root/'fragments',model_id=MODEL_ID,revision=REVISION,origin='PRETRAINED',scales=[6,8,16])
    if json.loads((root/'fragments/manifest.json').read_text())!=json.loads((artifacts/'fragments/manifest.json').read_text()):
        raise ContractError('replay source manifest differs')
    store=FragmentStore(root/'fragments',device='cpu',max_tokens=63)
    cores=[]
    for i,name in enumerate(('sent','form','relation')):
        manifest=prior['parents'][name]['manifest'];ref=manifest['core']
        enc=FrozenPrefix(store,ref['stop'],pooling=manifest['pooling'])
        core=SocialFragmentCore(f'e{i}',FragmentCompetence(enc,artifacts/name))
        cores.append(MultiPortFragmentCore(core,port=i,count=3))
    source=FrozenPrefix(store,16,pooling='token-l2-mean-v1')
    impulse=LatentImpulse(source,artifacts/'impulse');sha=impulse.sha256
    tv=[[impulse.encode(tokens(v)) for v in g] for g in TRAIN_INSTRUCTIONS]
    hv=[[impulse.encode(tokens(v)) for v in g] for g in INSTRUCTIONS]
    old_hv=[[impulse.encode(tokens(v)) for v in g] for g in FINAL_INSTRUCTIONS]
    del impulse,source;gc.collect()
    pool=BlindNativePool(FragmentStore(root/'fragments',device='cpu',max_tokens=128),separator=tok.eos_token_id)
    def pop(db):
        extra=[BlindFragmentCore(pool,artifacts/f'u{i}',evidence_store=db if i>=2 else None) for i in range(4)]
        return SocialPopulation(db,[*[MultiPortMemo(c) for c in cores],Distractor(),*extra],
            width=17,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1',
            impulse_source_sha256=sha,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
    # Never open the pinned original SQLite as a writable runtime.
    import shutil
    shutil.copyfile(artifacts/'evolution.sqlite',root/'origin-copy.sqlite')
    origin=Cooperation(root/'origin-copy.sqlite')
    try:
        p=pop(origin);state=_source(p,'s')
        if state['population_sha256']!=ORIGIN_POPULATION or state['episode_count']!=1284 or state['episode_tail']!=TAIL or state['residency'] is not None:
            raise ContractError('replay exact population/history identity')
        history=set();seen_parts=[set() for _ in range(3)]
        for ep,sha0,raw,digest in origin.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=?',('s',)):
            r=json.loads(raw)
            if _hash(r)!=digest or r['episode']!=ep or r['session']!='s' or r['spec_sha256']!=sha0:raise ContractError('replay history integrity')
            history.add(_hash(r['payload']))
            for i,part in enumerate(unpack_ports(r['payload'],3)):seen_parts[i].add(part)
        old=datasets()['relation'];clean,shift=fresh()
        usage=[cases(SENT_USAGE+NEW_SENT),cases(FORM_USAGE+NEW_FORM),cases(old[2]+clean['relation']+shift['relation'])]
        fresh_cases=[cases(g) for g in TEXTS];old_cases=[cases(g) for g in FINAL_TEXTS]
        for i in range(3):
            previous=seen_parts[i]|{x for x,_ in old_cases[i]+cases(SELECT_TEXTS[i])}
            new={x for x,_ in fresh_cases[i]}
            if len(new)!=16 or sum(y for _,y in fresh_cases[i])!=8 or new&previous:
                raise ContractError('replay held text overlap')
        new_instructions={tokens(v) for g in INSTRUCTIONS for v in g}
        prior_instructions={tokens(v) for table in (TRAIN_INSTRUCTIONS,FINAL_INSTRUCTIONS,SELECT_INSTRUCTIONS) for g in table for v in g}
        if len(new_instructions)!=28 or new_instructions&prior_instructions:raise ContractError('replay held instruction overlap')
        # Each held family contains all eight binary combinations; full
        # payloads are distinct across the seven families as well.
        per=[[ [x for x in group if x[1]==y] for y in (0,1)] for group in fresh_cases]
        held=[]
        for g in range(7):
            for i in range(8):
                examples=[per[j][(i>>j)&1][(i+g*(j+1))%8] for j in range(3)]
                payload,oracle=task(g,examples)
                held.append({'family':f'g{g}','impulse':hv[g][i//2],'payload':payload,'oracle':oracle,
                    'oracle_id':'blind-replay-held-v1','seed':19100+8*g+i})
        held_hash={_hash(list(c['payload'])) for c in held}
        if len(held_hash)!=56 or held_hash&history:raise ContractError('replay held payload overlap')
        practice=schedule(usage,history|held_hash,19083,192)
        practice_hash={_hash(list(task(g,e)[0])) for g,e,_ in practice}
        if len(practice_hash)!=192 or practice_hash&(history|held_hash):raise ContractError('replay practice overlap')
        old_per=[[[x for x in group if x[1]==y] for y in (0,1)] for group in old_cases]
        old_pairs=[[old_per[j][(i>>j)&1][sum(((k>>j)&1)==((i>>j)&1) for k in range(i))] for j in range(3)] for i in range(8)]
        old_held=[]
        for g in range(7):
            for i,e in enumerate(old_pairs):
                payload,oracle=task(g,e);old_held.append({'family':f'g{g}','impulse':old_hv[g][i//2],'payload':payload,'oracle':oracle,
                    'oracle_id':'blind-final-v1','seed':19000+i})
        def frozen(db,suite,policy,label,recall=True):
            copy=Cooperation()
            try:
                db.db.backup(copy.db);q=pop(copy);before=_source(q,'s');rows=[]
                for i,c in enumerate(suite):
                    ep=f'final-{i//8}-{i%8}' if label=='original' else f'replay-held-{i}'
                    rows.append(q.run('s',ep,c['impulse'],c['payload'],c['oracle'],
                        oracle_id=c['oracle_id'],seed=c['seed'],learn=False,recall=recall,proposal_policy=policy))
                after=_source(q,'s')
                if before['heads_sha256']!=after['heads_sha256'] or any(r['updates'] for r in rows):
                    raise ContractError('replay frozen learning')
                return {'metrics':stats(rows,q),'rows':rows,
                    'workload':[measure(q,r) for r in rows]}
            finally:copy.close()
        report={'status':'COMPLETED','artifact_id':ARTIFACT_ID,'source':state,
            'source_member_hashes':PIN,'practice_cases':len(practice),'held_cases':len(held),
            'old_diagnostic':frozen(origin,old_held,POLICIES['baseline'],'original'),
            'arms':{}}
        report['old_diagnostic']['matches_historical_aggregate']=all(report['old_diagnostic']['metrics'][k]==v for k,v in prior['postselection'].items())
        if not report['old_diagnostic']['matches_historical_aggregate']:raise ContractError('replay old frozen parity')
        # Independently determine whether the fixed child can produce useful
        # native proposals on the fresh cases, even when it does not activate.
        # This is evaluator-only; no observations are persisted or learned.
        child=p.cores['u3'];solo=[]
        for c in held:
            v=child.contribute(c['payload']);ok,u=c['oracle'](v);empty=c['oracle']((0.,0.,0.))[1]
            solo.append({'family':c['family'],'payload':list(c['payload']),'value':list(v),'verified':ok,'utility':u,'delta':u-empty})
        report['child_solo_diagnostic']=solo
        for arm,policy in POLICIES.items():
            db=Cooperation(root/f'{arm}.sqlite')
            try:
                origin.db.backup(db.db);q=pop(db)
                if _source(q,'s')!=state:raise ContractError('replay arm origin')
                before=frozen(db,held,policy,'before')
                rows=[]
                for i,(g,e,seed) in enumerate(practice):
                    payload,oracle=task(g,e)
                    rows.append(q.run('s',f'replay-practice-{i}',tv[g][i%len(tv[g])],payload,oracle,oracle_id='blind-use-v1',
                        shots=int(i%2==0),empty_shots=int(i%2!=0),shot_recall=True,cold_shots=True,
                        seed=seed,proposal_policy=policy,peer_credit_policy='counterfactual-shot-v1'))
                after=frozen(db,held,policy,'after')
                no_recall=frozen(db,held,policy,'no-recall',recall=False)
                audit=audit_replacement(q,'s','u3',[x['owner'] for x in prior['candidates']['u3']['parents']],held,proposal_policy=policy)
                report['arms'][arm]={'before':before,'practice':stats(rows,q),'after':after,'no_recall':no_recall,
                    'replacement':audit,'source_after':_source(q,'s')}
            finally:db.close()
        if _source(p,'s')!=state:raise ContractError('replay original mutated')
        report['elapsed_seconds']=perf_counter()-start;_write(root/'report.json',report)
        summary={'status':report['status'],'artifact_id':ARTIFACT_ID,'source':state,'practice_cases':192,'held_cases':56,
            'old_diagnostic':report['old_diagnostic']['metrics'],'old_aggregate_match':report['old_diagnostic']['matches_historical_aggregate'],
            'child_solo':{'verified':sum(x['verified'] for x in solo),'positive':sum(x['delta']>0 for x in solo)},
            'arms':{k:{'before':v['before']['metrics'],'practice':v['practice'],'after':v['after']['metrics'],
                'no_recall':v['no_recall']['metrics'],'replacement':{a:v['replacement'][a] for a in ('reason','gates','families')}}
                for k,v in report['arms'].items()}}
        print(json.dumps(summary,indent=2));return 0
    finally:origin.close()

if __name__=='__main__':raise SystemExit(main())
