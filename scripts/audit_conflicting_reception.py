"""Original dev618 audit and separate retrospective surface-form sensitivity.

Never rewrite historical scores, weights, or journal. New assessment is not
prospective evidence or a counterfactual retraining.
"""
import argparse,hashlib,json,sqlite3,tempfile,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_reception_replay import audit as replay
from vibeweights.social_native_reception import combined_target
import cohort_conflicting_reception as original
from cohort_paired_observation_reception import accepted
from cohort_observation_source_control import UNKNOWN
ARCHIVE='e9f38d62e9d54766e9545eb4c7000f32085c9e9792496d2c5feb20cc23911849'
REPORT='6bb38c09cad95208afcf9a5d0b2c8bfac62b1537ebfdfe8c3e79901b98e1ab2c'
COLD='fefb66fdd0ae94d3e98cef2f9126d17bcb9441673f57a57b369b26e51dd51b85'
def sha(x):return hashlib.sha256(x).hexdigest()
def retrospective(q,outputs):
    valid=accepted(q)|{q['expected']+' surface markings',q['expected']+' markings'}
    vals=[' '.join(x['text'].casefold().strip().split()).rstrip('.!').strip() for x in outputs.values()]
    utility=-1. if any(v not in valid and v not in UNKNOWN for v in vals) else 1. if any(v in valid for v in vals) else 0.
    return dict(verified=bool(utility==1. and all(x['terminated'] and x['text'].strip() for x in outputs.values())),utility=utility)
def audit(path):
    require(sha(path.read_bytes())==ARCHIVE,'exact original archive')
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        rb=z.read('report.json');cb=z.read('cold.json')
        require((sha(rb),sha(cb))==(REPORT,COLD),'exact reports')
        r=json.loads(rb);cold=json.loads(cb)
        require(r['status']=='COMPLETED' and cold['cold_exact'] and cold['report_sha256']==REPORT
            and not cold['native_outputs_regenerated'] and not r['admission'] and r['held_heads_frozen']
            and r['native_core_training_steps']==0,'completed original experiment')
        tasks={k:original.cohort(k) for k in original.WORLDS}
        require(r['cohorts']==tasks and pin(tasks)==r['cohort_sha256']
            and r['source']['state_sha256']=='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2','exact original cohort and source')
        totals={s:{level:{a:0 for a in original.ARMS} for level in ('receiver','group')} for s in ('practice','held')}
        changes=[];reviews={};native=output=prefix=0
        for k in original.WORLDS:
            v=r['worlds'][k];qs=tasks[k]
            require(v['private_input_pins']=={o:pin({q['question']:q['private_observations'][o] for s in ('practice','held') for q in qs[s]}) for o in original.OWNERS},'exact original private exposure')
            p=Path(td)/(k+'.sqlite');p.write_bytes(z.read(k+'.sqlite'))
            rows={x['receipt']['episode']:x['receipt'] for s in ('practice','held') for x in v[s]}
            with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
                require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
                stored=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1').fetchall()
                require(len(stored)==len(rows)==8,'complete original journal')
                for ep,spec,raw,h in stored:
                    x=json.loads(raw);require(_hash(x)==h and x['spec_sha256']==spec and rows[ep]=={**x,'historical':False},'exact original receipt')
                sessions={x['session'] for x in rows.values()};require(len(sessions)==1,'one original session')
                a=replay(db,sessions.pop(),portable_scores=True)
                comparable={**{f:y for f,y in a.items() if f in v['replay']},'contract':v['replay']['contract']}
                require(comparable==v['replay'] and a['final_heads']==v['heads_before_held'],'exact original material and chronology')
                reviews[k]=a
            for split in ('practice','held'):
                for q,x in zip(qs[split],v[split],strict=True):
                    y=x['receipt'];nt=y['native_text'];ex=nt['exchange'];rr=nt['reception'];variants=ex['variants'];active=y['contributions']
                    require(y['episode']==q['id'] and y['payload']==q['question'] and original.readout(q,y)==x['readout'],'exact original readout')
                    if split=='held':require(not y['updates'] and not rr['updates'],'frozen held')
                    arms={'initial':ex['initial'],'own-only':{o:a['without'] for o,a in variants.items()},
                        'always-receive':{o:a['with'] for o,a in variants.items()},'local':active}
                    receiver=x['readout']['receiver']
                    for arm,vals in arms.items():
                        totals[split]['group'][arm]+=retrospective(q,vals)['verified']
                        totals[split]['receiver'][arm]+=retrospective(q,{receiver:vals[receiver]})['verified']
                    for owner,e in rr['evidence'].items():
                        group={arm:{**active,owner:variants[owner][arm]} for arm in ('with','without')}
                        single={arm:{owner:variants[owner][arm]} for arm in ('with','without')}
                        require(e['assessments']=={arm:original.assess(q,vals) for arm,vals in group.items()}
                            and e['individual_assessments']=={arm:original.assess(q,vals) for arm,vals in single.items()},'exact original causal judgments')
                        g={arm:retrospective(q,vals) for arm,vals in group.items()};i={arm:retrospective(q,vals) for arm,vals in single.items()}
                        new=combined_target(g,i)
                        if new['target']!=e['target']:
                            changes.append(dict(world=k,episode=q['id'],owner=owner,original_target=e['target'],review_target=new['target'],
                                original_group=e['assessments'],original_individual=e['individual_assessments'],review_group=g,review_individual=i,
                                texts={arm:variants[owner][arm]['text'] for arm in ('with','without')}))
                    actual=[*ex['initial'].values(),*(a for v in variants.values() for a in v.values())]
                    require(len(actual)==y['core_calls'] and sum(len(a['tokens']) for a in actual)==nt['actual_output_tokens']
                        and sum(a['prefix_tokens'] for a in actual)==nt['actual_prefix_tokens'],'exact native work')
                    native+=len(actual);output+=sum(len(a['tokens']) for a in actual);prefix+=sum(a['prefix_tokens'] for a in actual)
        require({s:original.summarize(r['worlds'],s) for s in ('practice','held')}==r['totals'] and native==r['native_calls']==96,'original aggregate and work')
        require(sum(a['updates'] for a in reviews.values())==4,'original updates')
        require(totals['held']['receiver']=={'initial':4,'own-only':4,'always-receive':8,'local':7}
            and totals['practice']['receiver']=={'initial':4,'own-only':4,'always-receive':8,'local':8}
            and len(changes)==3,'fixed retrospective sensitivity profile')
        return dict(contract='dev621-conflict-original-and-retrospective-v1',archive=ARCHIVE,report=REPORT,cold=COLD,
            original_totals=r['totals'],retrospective_totals=totals,changed_targets=changes,replays=reviews,
            native_calls=native,output_tokens=output,prefix_tokens=prefix,original_weights_changed=False,
            retrospective_only=True,counterfactual_learning_executed=False,native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
