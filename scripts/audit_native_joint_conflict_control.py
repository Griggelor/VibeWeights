"""Predeclared read-only review of the two actual dev631 worlds.

The completed original artifact IDs and provider digests are not known at
authoring time. Both exact ZIP digests must be supplied by a later pinned
workflow; no partial-world or retrospective variant is a paired result.
"""
import argparse,hashlib,json,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import closing
from vibeweights.dialogue_learning import require,pin
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_all_active_replay import audit as full_replay
from vibeweights.social_joint_head_replay import audit as joint_replay
from vibeweights.social_reception_replay import audit as independent_replay
from probe_native_joint_conflict_control import CONTRACT as ORIGINAL,session
from probe_native_private_observation_reception import PARENT,WIDTH
from cohort_joint_conflict_control import ARMS,WORLDS,OWNERS,BUDGETS,ORACLE_ID,cohort,oracle,readout,summarize

CONTRACT='dev638-original-native-joint-conflict-review-v1'
LIMIT=128*1024**2
def sha(data):return hashlib.sha256(data).hexdigest()

def verify_annotations(q,rec,arm):
    """Only public actual generations can bind archived verifier annotations."""
    nt=rec['native_text'];ex=nt['exchange']
    actual=[*ex['initial'].values(),*(v for pair in ex['variants'].values() for v in pair.values()),
        *ex.get('singleton_reconsideration',{}).values()]
    texts={pin(x['text']):x['text'] for x in actual}
    annotations=nt['semantic_feedback']['annotations']
    for ann in annotations:
        require(all(h in texts for h in ann['text_sha256']),'annotation requires actual public response')
        raw=tuple(texts[h] for h in ann['text_sha256'])
        require(raw==tuple(sorted(raw)) and ann['feedback']==oracle(q)(raw)
            and pin(ann['feedback'])==ann['feedback_sha256'],'exact original bounded public annotation')
    if arm=='joint':
        private=list(ex['private_initial'].values())
    else:private=[]
    generations=actual+private
    require(len(generations)==rec['core_calls']
        and sum(len(x['tokens']) for x in generations)==nt['actual_output_tokens']
        and sum(x['prefix_tokens'] for x in generations)==nt['actual_prefix_tokens'],'exact archived native work')
    return dict(public_generations=len(actual),private_initial_calls=len(private),annotations=len(annotations))

def neutral(head,width):
    return head==dict(weights=[0.]*width,revision=0,sha256='')

def verify_heads(full,saved,arm):
    widths=dict(activation=WIDTH,invitation=WIDTH,publication=WIDTH+66,reception=2*(WIDTH+66))
    require(set(saved)==set(widths),'all four original head snapshots')
    for kind,width in widths.items():
        require(set(saved[kind])==set(OWNERS),'complete original owner snapshots')
        actual=full['final_heads'].get(kind,{})
        require(set(actual)<=set(OWNERS),'bounded reconstructed owners')
        for o,h in saved[kind].items():
            require(h==actual[o] if o in actual else neutral(h,width),'exact original frozen local material')
    require(arm=='joint' or 'publication' not in full['final_heads'],'independent publication absence')

def review_world(path,digest,pattern):
    require(pattern in WORLDS and path.stat().st_size<=LIMIT and sha(path.read_bytes())==digest,'exact bounded original world ZIP')
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        expected={'report.json','cold.json',*(a+'.sqlite' for a in ARMS)}
        require(len(z.namelist())==len(expected) and set(z.namelist())==expected
            and sum(v.file_size for v in z.infolist())<=LIMIT and z.testzip() is None,'exact intact world member set')
        rb=z.read('report.json');cb=z.read('cold.json');r=json.loads(rb);cold=json.loads(cb);tasks=cohort(pattern)
        require(r['contract']==cold['contract']==ORIGINAL and r['status']=='COMPLETED' and r['pattern']==pattern
            and r['source']['state_sha256']==PARENT and r['cohort']==tasks and r['cohort_sha256']==pin(tasks)
            and r['budgets']==BUDGETS and set(r['arms'])==set(ARMS)
            and r['native_core_training_steps']==0 and r['held_heads_frozen']
            and r['independent_actual_arm_histories'] and not r['matched_actual_compute']
            and not r['withheld_private_text_assessed'] and not r['automatic_selection']
            and not r['semantic_generalization_proven'] and not r['admission']
            and cold['cold_exact'] and cold['report_sha256']==sha(rb)
            and not cold['native_outputs_regenerated'] and not cold['admission'],'exact original completed native and historical cold contract')
        pins={o:pin({q['question']:q['private_observations'][o] for rows in tasks.values() for q in rows}) for o in OWNERS}
        result={}
        for arm in ARMS:
            v=r['arms'][arm];s=session(pattern,arm)
            require(v['private_input_pins']==pins,'exact original private exposure material')
            widths=dict(activation=WIDTH,invitation=WIDTH,publication=WIDTH+66,reception=2*(WIDTH+66))
            require(set(v['initial_heads'])==set(widths) and all(set(v['initial_heads'][k])==set(OWNERS)
                and all(neutral(h,widths[k]) for h in v['initial_heads'][k].values()) for k in widths),'neutral original four-head start')
            journal=z.read(arm+'.sqlite');p=Path(td)/(arm+'.sqlite');p.write_bytes(journal)
            detail=[];records=[]
            for split in ('practice','held'):
                for q,x in zip(tasks[split],v[split],strict=True):
                    y=x['receipt'];nt=y['native_text']
                    require(y['session']==s and y['episode']==q['id'] and y['payload']==q['question']
                        and y['oracle_id']==ORACLE_ID and nt['budget']==BUDGETS[arm]
                        and y['members']==y['self_activated']==sorted(OWNERS) and not y['shot_ids']
                        and y['released'] is None and readout(q,y,arm)==x['readout'],'exact original actual readout and scope')
                    guard=nt['public_learning_resolution' if arm=='joint' else 'learning_resolution']
                    require(guard['requested_learning']==(split=='practice'),'fixed original practice/held phase')
                    if split=='held':require(not y['updates'] and not nt['reception']['updates']
                        and not nt.get('communication',{}).get('updates',[]),'exact frozen held')
                    work=verify_annotations(q,y,arm)
                    detail.append(dict(split=split,episode=q['id'],kind=q['kind'],readout=x['readout'],**work))
                    records.append(y)
            with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)) as db:
                require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
                stored=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid').fetchall()
                require(len(stored)==len(records)==8,'complete original chronological history')
                for (ep,spec,raw,h),record in zip(stored,records,strict=True):
                    decoded=json.loads(raw)
                    require(_hash(decoded)==h and decoded['episode']==ep and decoded['spec_sha256']==spec
                        and record=={**decoded,'historical':False},'exact original journal receipt')
                original=(joint_replay if arm=='joint' else independent_replay)(db,s)
                require(original==v['replay'],'exact original strict material replay')
                full=full_replay(db,s);verify_heads(full,v['heads_before_held'],arm)
            require(p.read_bytes()==journal,'original journal bytes unchanged')
            totals={split:summarize(v[split]) for split in ('practice','held')}
            calls=sum(x['readout']['native_calls'] for x in detail)
            require(totals==v['totals'] and full['native_calls']==calls==original['native_calls']
                and (calls==48 if arm=='independent' else 16<=calls<=48),'exact original aggregate and actual calls')
            result[arm]=dict(journal_sha256=sha(journal),totals=totals,full_replay=full,
                episodes=detail,original_replay=original,native_calls=calls)
        require(sum(x['native_calls'] for x in result.values())==r['native_calls'],'exact original total native work')
    return dict(pattern=pattern,archive_sha256=digest,report_sha256=sha(rb),cold_sha256=sha(cb),
        source=r['source'],arms=result)

def pair_summary(worlds):
    require(set(worlds)==set(WORLDS),'both completed original worlds required')
    a,b=WORLDS
    qa,qb=cohort(a)['held'],cohort(b)['held']
    require(all(x['question']==y['question'] and x['expected']!=y['expected']
        for x,y in zip(qa,qb,strict=True)),'same questions opposite stipulated laws')
    require(worlds[a]['source']==worlds[b]['source'],'same frozen native source')
    totals={}
    for arm in ARMS:
        rows={p:[x['readout'] for x in worlds[p]['arms'][arm]['episodes'] if x['split']=='held'] for p in WORLDS}
        require(all(len(v)==4 for v in rows.values()),'complete paired held cohort')
        paired=list(zip(rows[a],rows[b],strict=True))
        totals[arm]=dict(
            group_pairs=sum(x['group_verified'] and y['group_verified'] for x,y in paired),
            receiver_pairs=sum(x['receiver_verified'] is True and y['receiver_verified'] is True for x,y in paired),
            group_correct=sum(x['group_verified'] for v in rows.values() for x in v),
            receiver_correct=sum(x['receiver_verified'] is True for v in rows.values() for x in v),
            receiver_unexposed=sum(x['receiver_verified'] is None for v in rows.values() for x in v),
            source_unexposed=sum(not x['source_public'] for v in rows.values() for x in v),
            native_calls=sum(x['native_calls'] for v in rows.values() for x in v),
            by_kind={k:dict(group_correct=sum(x['group_verified'] for v in rows.values() for x in v if x['kind']==k),
                receiver_correct=sum(x['receiver_verified'] is True for v in rows.values() for x in v if x['kind']==k),
                receiver_unexposed=sum(x['receiver_verified'] is None for v in rows.values() for x in v if x['kind']==k))
                for k in ('helpful','conflict')})
    return totals

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in WORLDS:
        p.add_argument('--'+k,type=Path,required=True);p.add_argument('--'+k+'-sha',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    worlds={k:review_world(getattr(a,k),getattr(a,k+'_sha'),k) for k in WORLDS}
    result=dict(contract=CONTRACT,worlds=worlds,paired_held=pair_summary(worlds),paired_complete=True,
        original_grammar_unchanged=True,private_withheld_text_assessed=False,native_regeneration=False,
        semantic_truth_independently_proven=False,learned_membership_tested=False,admission=False)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='worlds'},sort_keys=True))
