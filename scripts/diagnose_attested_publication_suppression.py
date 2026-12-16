"""Original dev631 local publication suppression diagnosis.

No new semantic assessment of withheld text, no counterfactual generation
or regrading. Recompute the already verified public head chronology, and
decompose recorded local scores using exact prior stored weight deltas.
"""
import argparse,json,math,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import closing
import torch
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_native_communication import feature,LR
from audit_native_joint_conflict_control import sha
from vibeweights.abi import ContractError
from vibeweights.social_reception_replay import audit as independent_replay,check_score
from vibeweights.social_joint_head_replay import audit as joint_replay
import os,platform
from cohort_joint_conflict_control import WORLDS,OWNERS,cohort

CONTRACT='dev644-attested-publication-and-portable-score-diagnostic-v1'
ATTESTATION='ab847131a0c2b7666a87d9f0c81dd0fbe5c74c0022f81a8ec739d39e158f449a'

def attempts(db,session,run):
    out={}
    for key,portable in [('strict',False),('portable_scalar',True)]:
        try:
            result=run(db,session,portable_scores=portable)
            out[key]=dict(passed=True,score_differences=result.get('score_differences',[]),native_calls=result['native_calls'],updates=result['updates'])
        except ContractError as e:out[key]=dict(passed=False,error=str(e))
    return out

PINS={'ribbed':'d754f74fa464ed2e9940e760fc6b3fec5b75c4f3d582c41864422cd8646c80b2',
      'dotted':'04c1dd6dae771fc5af59af07614877b3996e55cfdec59205789f6d0e6767cf61'}

def diagnosis(path,pattern,verified):
    require(path.stat().st_size<=128*1024**2 and sha(path.read_bytes())==PINS[pattern]==verified['archive_sha256'],'exact original world ZIP')
    rows=[];replays={};score_differences=[]
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        require(set(z.namelist())=={'report.json','cold.json','joint.sqlite','independent.sqlite'}
            and len(z.namelist())==4 and z.testzip() is None
            and sha(z.read('report.json'))==verified['report_sha256']
            and sha(z.read('cold.json'))==verified['cold_sha256'],'exact previously audited original members')
        r=json.loads(z.read('report.json'));data=z.read('joint.sqlite')
        for arm,run in [('independent',independent_replay),('joint',joint_replay)]:
            raw=z.read(arm+'.sqlite');q=Path(td)/(arm+'-replay.sqlite');q.write_bytes(raw)
            require(sha(raw)==verified['arms'][arm]['journal_sha256'],'exact previously audited journal')
            with closing(sqlite3.connect(q.resolve().as_uri()+'?mode=ro',uri=True)) as db:
                replays[arm]=attempts(db,r['arms'][arm]['practice'][0]['receipt']['session'],run)
            require(q.read_bytes()==raw,'unchanged original replay journal')
        p=Path(td)/'joint.sqlite';p.write_bytes(data)
        with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)) as db:
            session=r['arms']['joint']['practice'][0]['receipt']['session']
            stored={(o,rev):(ep,torch.tensor(json.loads(w),dtype=torch.float32),h)
                for o,rev,ep,w,h in db.execute('SELECT owner,revision,episode,weights,sha FROM social_communication_heads_v1 WHERE session=?',(session,))}
            states={};past={o:[] for o in OWNERS};seen=set()
            for split in ('practice','held'):
                for q,v,i in zip(cohort(pattern)[split],r['arms']['joint'][split],r['arms']['independent'][split],strict=True):
                    rec=v['receipt'];nt=rec['native_text'];comm=nt['communication'];ex=nt['exchange'];items=[]
                    for o,d in sorted(comm['decisions'].items()):
                        # The private proposal is used ONLY to reconstruct its
                        # owner-local numerical feature; no classifier sees it.
                        proposal=ex['initial'][o] if o in comm['published'] else ex['private_initial'][o]
                        x=feature(rec['impulse'],proposal)
                        w,rev,h=states.get(o,(torch.zeros_like(x),0,''))
                        require(pin(x.tolist())==d['feature_sha256'] and pin(proposal)==d['proposal_sha256']
                            and rev==d['revision'] and h==d['head_sha256'],
                            'exact original local score')
                        err=check_score(d['score'],w,x)
                        require((d['score']>=0.)==(float(w@x)>=0.),'unchanged local decision sign')
                        if err:score_differences.append(dict(episode=rec['episode'],owner=o,recorded=d['score'],recomputed=float(w@x),absolute_error=err))
                        width=len(rec['impulse'])
                        parts=[float(w[:width].double()@x[:width].double()),
                            float(w[width:-2].double()@x[width:-2].double()),
                            float(w[-2:].double()@x[-2:].double())]
                        transfers=[dict(from_episode=a['episode'],from_kind=a['kind'],target=a['target'],
                            reason=a['reason'],feature_cosine=float(torch.nn.functional.cosine_similarity(a['feature'],x,dim=0)),
                            score_contribution=float(a['delta']@x)) for a in past[o]]
                        require(math.isclose(sum(parts),d['score'],abs_tol=1e-6)
                            and math.isclose(sum(a['score_contribution'] for a in transfers),d['score'],abs_tol=1e-6),
                            'descriptive score decomposition closes within FP32 rounding')
                        evidence=comm['evidence'][o];update=next((u for u in comm['updates'] if u['owner']==o),None)
                        items.append(dict(owner=o,role='source' if o==q['observer'] else 'receiver',
                            published=d['publish'],publication_shot=d['publication_shot'],score=d['score'],
                            revision=rev,score_parts=dict(question=parts[0],text_sketch=parts[1],bias_termination=parts[2]),
                            prior_transfers=transfers,target=evidence['target'],reason=evidence['reason'],
                            group_marginal=evidence['group_marginal'],receiver_effect=evidence['receiver_effect'],
                            update=update is not None,private_text_assessed=False))
                        if update is not None:
                            ep,new,digest=stored[o,rev+1]
                            require(ep==rec['episode'] and digest==update['sha256']
                                and torch.equal(new,w+LR*(update['target']-d['score'])*x),
                                'exact original publication weight step')
                            past[o].append(dict(episode=ep,kind=q['kind'],target=update['target'],
                                reason=evidence['reason'],feature=x,delta=new-w))
                            states[o]=(new,rev+1,digest);seen.add((o,rev+1))
                    rows.append(dict(split=split,episode=q['id'],kind=q['kind'],group_verified=rec['verified'],
                        joint_public=v['readout']['public'],joint_receiver_verified=v['readout']['receiver_verified'],
                        independent_group_verified=i['readout']['group_verified'],
                        independent_receiver_verified=i['readout']['receiver_verified'],
                        independent_source_initial_verified=i['readout']['source_initial_verified'],
                        independent_actual_variant_controls=i['readout']['fixed_actual_variant_controls'],
                        decisions=items))
            require(seen==set(stored),'all original publication steps included')
        require(p.read_bytes()==data,'unchanged original journal')
    held=[v for v in rows if v['split']=='held']
    lost=[dict(episode=v['episode'],kind=v['kind'],group_verified=v['group_verified'],**x)
        for v in held for x in v['decisions'] if not x['published']]
    return dict(pattern=pattern,rows=rows,held_withheld=lost,local_score_differences=score_differences,replay_attempts=replays,
        practice_publication_updates=sum(x['update'] for v in rows if v['split']=='practice' for x in v['decisions']),
        held_negative_scores=sum(x['score']<0 for v in held for x in v['decisions']),
        helpful_receiver_failures=[v for v in held if v['kind']=='helpful' and v['joint_receiver_verified'] is not True])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--attestation',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    require(sha(a.attestation.read_bytes())==ATTESTATION,'exact dev640 passed audit artifact')
    with zipfile.ZipFile(a.attestation) as z:
        require(z.namelist()==['review.json'] and z.testzip() is None,'exact audit member')
        review=json.loads(z.read('review.json'))
    require(review['contract']=='dev638-original-native-joint-conflict-review-v1' and review['paired_complete']
        and not review['private_withheld_text_assessed'] and not review['admission'],'exact original paired review')
    worlds={k:diagnosis(getattr(a,k),k,review['worlds'][k]) for k in WORLDS}
    out=dict(contract=CONTRACT,worlds=worlds,paired_original=review['paired_held'],
        environment=dict(cpu=next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),None),
            platform=platform.platform(),torch=torch.__version__,aten=os.environ.get('ATEN_CPU_CAPABILITY')),
        previous_strict_failure_preserved=True,previous_full_audit_reused=True,
        exact_publication_material_steps=True,score_decomposition_descriptive=True,withheld_private_text_assessed=False,
        alternate_history_measured=False,causal_publication_intervention_proven=False,
        native_regeneration=False,admission=False)
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({**out,'worlds':{k:{f:v for f,v in x.items() if f!='rows'} for k,x in worlds.items()}},sort_keys=True))
