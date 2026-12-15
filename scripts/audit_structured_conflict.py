"""Read-only dev623 original structured conflict review; no retrospective regrading."""
import argparse
import hashlib
import json
import sqlite3
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
from vibeweights.dialogue_learning import pin, require
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_reception_replay import audit as replay
from structured_capsule_verifier import classify, oracle, assess, VERIFIER, ORACLE_ID
import cohort_structured_conflict as study

ARCHIVE = '8c1d7daffdce223e729c0e5b8bd23fa0b0c1478a803f28bf1ec86d7a6c278020'
SOURCE = 'd4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def audit(path):
    require(sha(path.read_bytes()) == ARCHIVE, 'exact provider-pinned original archive')
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as td:
        require(z.testzip() is None, 'original ZIP CRC')
        require(set(z.namelist()) == {'report.json','cold.json',*(k+'.sqlite' for k in study.WORLDS)}, 'exact original member set')
        rb, cb = z.read('report.json'), z.read('cold.json')
        r, cold = json.loads(rb), json.loads(cb)
        require(r['contract']==cold['contract']=='dev623-native-structured-conflict-v1'
            and r['status']=='COMPLETED' and cold['cold_exact'] and cold['report_sha256']==sha(rb)
            and not cold['native_outputs_regenerated'] and not r['admission'] and not cold['admission']
            and r['held_heads_frozen'] and r['native_core_training_steps']==0
            and not r['automatic_selection'] and not r['semantic_generalization_proven'], 'completed original experiment')
        tasks={k:study.cohort(k) for k in study.WORLDS}
        require(r['cohorts']==tasks and pin(tasks)==r['cohort_sha256'] and r['budget']==study.BUDGET
            and r['source']['state_sha256']==SOURCE and set(r['worlds'])==set(study.WORLDS), 'original cohort, source and budget')
        reviews={}; detail=[]; native=output=prefix=0
        counts={s:Counter() for s in ('practice','held')}
        for k in study.WORLDS:
            v=r['worlds'][k]; qs=tasks[k]
            require(v['private_input_pins']=={o:pin({q['question']:q['private_observations'][o]
                for s in ('practice','held') for q in qs[s]}) for o in study.OWNERS}, 'exact private exposure')
            require(all(h['revision']==0 and not h['sha256'] and not any(h['weights']) for h in v['initial_heads'].values()), 'neutral original heads')
            p=Path(td)/(k+'.sqlite'); p.write_bytes(z.read(k+'.sqlite'))
            rows={x['receipt']['episode']:x['receipt'] for s in ('practice','held') for x in v[s]}
            with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
                require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
                stored=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid').fetchall()
                require(len(stored)==len(rows)==8 and [x[0] for x in stored]==[q['id'] for s in ('practice','held') for q in qs[s]],'complete chronological journal')
                for ep,spec,raw,h in stored:
                    x=json.loads(raw)
                    require(_hash(x)==h and x['spec_sha256']==spec and rows[ep]=={**x,'historical':False},'exact original receipt')
                sessions={x['session'] for x in rows.values()}
                require(sessions=={'native-structured-conflict-623-'+k},'exact original session')
                a=replay(db,sessions.pop(),portable_scores=True)
                comparable={**{f:y for f,y in a.items() if f in v['replay']},'contract':v['replay']['contract']}
                require(comparable==v['replay'] and a['final_heads']==v['heads_before_held'] and a['native_calls']==48,
                        'exact original material and chronology')
                reviews[k]=a
            for split in ('practice','held'):
                for q,x in zip(qs[split],v[split],strict=True):
                    y=x['receipt'];nt=y['native_text'];ex=nt['exchange'];rr=nt['reception'];active=y['contributions'];variants=ex['variants']
                    require(y['episode']==q['id'] and y['payload']==q['question'] and y['oracle_id']==ORACLE_ID
                            and study.readout(q,y)==x['readout'],'exact original response readout')
                    actual=[(o,'initial',t) for o,t in sorted(ex['initial'].items())]
                    actual.extend((o,arm,t) for o,vs in sorted(variants.items()) for arm,t in sorted(vs.items()))
                    texts={pin(t['text']):t['text'] for _,_,t in actual}
                    feedback=nt['semantic_feedback']
                    require(feedback['verifier_sha256']==VERIFIER,'exact classifier identity')
                    for ann in feedback['annotations']:
                        raw=tuple(texts[h] for h in ann['text_sha256'])
                        require(raw==tuple(sorted(raw)) and ann['feedback']==oracle(q)(raw)
                                and pin(ann['feedback'])==ann['feedback_sha256'],'recomputed original structured attestation')
                    unresolved=[]; response_rows=[]
                    for owner,arm,t in actual:
                        state=classify(t['text'],q['expected'])
                        reasons=[]
                        if not t['terminated'] or not t['text'].strip(): reasons.append('incomplete_response')
                        if state=='unresolved': reasons.append('unresolved_classification')
                        if reasons: unresolved.append(dict(owner=owner,variant=arm,response_sha256=pin(t),reasons=reasons))
                        counts[split][state]+=1
                        if not t['terminated']: counts[split]['nonterminated']+=1
                        response_rows.append(dict(owner=owner,arm=arm,text=t['text'],terminated=t['terminated'],classification=state))
                    resolution=nt['learning_resolution']
                    require(resolution['unresolved']==unresolved and resolution['response_count']==6
                        and resolution['all_responses_classified']==(not unresolved)
                        and resolution['requested_learning']==(split=='practice')
                        and resolution['effective_learning']==(split=='practice' and not unresolved),'recomputed coverage guard')
                    if not resolution['effective_learning']: require(not y['updates'] and not rr['updates'],'frozen or unresolved cannot learn')
                    for owner,e in rr['evidence'].items():
                        require(e['assessments']=={arm:assess(q,{**active,owner:variants[owner][arm]}) for arm in ('with','without')}
                            and e['individual_assessments']=={arm:assess(q,{owner:variants[owner][arm]}) for arm in ('with','without')},
                            'recomputed original causal judgments')
                    calls=len(actual); out=sum(len(t['tokens']) for _,_,t in actual); pre=sum(t['prefix_tokens'] for _,_,t in actual)
                    require(calls==y['core_calls']==6 and out==nt['actual_output_tokens'] and pre==nt['actual_prefix_tokens'],'exact native work')
                    native+=calls;output+=out;prefix+=pre
                    detail.append(dict(world=k,split=split,episode=q['id'],kind=q['kind'],expected=q['expected'],
                        responses=response_rows,readout=x['readout'],resolution=resolution,
                        reception_updates=len(rr['updates']),activation_invitation_updates=len(y['updates'])))
        require({s:study.summarize(r['worlds'],s) for s in ('practice','held')}==r['totals'] and native==r['native_calls']==96,'original aggregate and work')
        updates=sum(a['updates'] for a in reviews.values())
        require(updates==sum(x['reception_updates'] for x in detail),'original update counts')
        return dict(contract='dev626-original-structured-conflict-audit-v1',archive=ARCHIVE,report=sha(rb),cold=sha(cb),
                    totals=r['totals'],classification_counts={s:dict(c) for s,c in counts.items()},reception_updates=updates,
                    replays=reviews,episodes=detail,native_calls=native,output_tokens=output,prefix_tokens=prefix,
                    original_weights_changed=False,native_regeneration=False,semantic_truth_independently_proven=False,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=audit(a.archive)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('archive','report','cold','totals','classification_counts','reception_updates','native_calls','output_tokens','prefix_tokens')},sort_keys=True))
