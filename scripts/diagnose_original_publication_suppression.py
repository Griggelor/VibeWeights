"""Original dev631 local publication suppression diagnosis.

No new semantic assessment of withheld text, no counterfactual generation
or regrading. Recompute the already verified public head chronology, and
decompose recorded local scores using exact prior stored weight deltas.
"""
import argparse,json,math,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_native_communication import feature,LR
from audit_native_joint_conflict_control import review_world,pair_summary,sha
from cohort_joint_conflict_control import WORLDS,OWNERS,cohort

CONTRACT='dev642-original-publication-suppression-localization-v1'
PINS={'ribbed':'d754f74fa464ed2e9940e760fc6b3fec5b75c4f3d582c41864422cd8646c80b2',
      'dotted':'04c1dd6dae771fc5af59af07614877b3996e55cfdec59205789f6d0e6767cf61'}

def diagnosis(path,pattern):
    verified=review_world(path,PINS[pattern],pattern)
    rows=[]
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        r=json.loads(z.read('report.json'));data=z.read('joint.sqlite')
        p=Path(td)/'joint.sqlite';p.write_bytes(data)
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) as db:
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
                            and rev==d['revision'] and h==d['head_sha256'] and float(w@x)==d['score'],
                            'exact original local score')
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
    return verified,dict(pattern=pattern,rows=rows,held_withheld=lost,
        practice_publication_updates=sum(x['update'] for v in rows if v['split']=='practice' for x in v['decisions']),
        held_negative_scores=sum(x['score']<0 for v in held for x in v['decisions']),
        helpful_receiver_failures=[v for v in held if v['kind']=='helpful' and v['joint_receiver_verified'] is not True])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    worlds={};reviews={}
    for k in WORLDS:reviews[k],worlds[k]=diagnosis(getattr(a,k),k)
    out=dict(contract=CONTRACT,worlds=worlds,paired_original=pair_summary(reviews),
        exact_head_replay=True,score_decomposition_descriptive=True,withheld_private_text_assessed=False,
        alternate_history_measured=False,causal_publication_intervention_proven=False,
        native_regeneration=False,admission=False)
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({**out,'worlds':{k:{f:v for f,v in x.items() if f!='rows'} for k,x in worlds.items()}},sort_keys=True))
