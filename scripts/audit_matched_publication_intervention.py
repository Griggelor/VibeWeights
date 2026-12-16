"""Read-only predeclared paired audit of original dev647 artifacts."""
import argparse,json,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import closing
from vibeweights.dialogue_learning import require,pin
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_all_active_replay import audit
from probe_native_matched_publication_intervention import CONTRACT as ORIGINAL,session
from probe_native_private_observation_reception import PARENT,WIDTH
from probe_native_matched_membership_control import compare_heads
from cohort_matched_publication_intervention import ARMS,WORLDS,OWNERS,ORACLE_ID,cohort,consent_scope,BUDGETS,readout,summarize,compare
from audit_native_joint_conflict_control import sha,verify_annotations,neutral

CONTRACT='dev648-original-matched-publication-review-v1'
LIMIT=128*1024**2

def inspect_journal(raw,path,records,s,saved,frozen,*,portable=False):
    path.write_bytes(raw)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
        rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid').fetchall()
        require(len(rows)==len(records),'exact original episode count')
        for (ep,spec,raw_row,h),x in zip(rows,records,strict=True):
            y=json.loads(raw_row)
            require(_hash(y)==h and y['episode']==ep and y['spec_sha256']==spec
                and x['receipt']=={**y,'historical':False},'exact original journal receipt')
        result=audit(db,s,portable_scores=portable)
        if portable:
            projection={k:result[k] for k in saved}
            projection['contract']=saved['contract']
            require(projection==saved,'exact original full four-head material projection')
        else:require(result==saved,'exact original full four-head replay')
        compare_heads(result,frozen)
    require(path.read_bytes()==raw,'original journal unchanged')
    return rows,result

def review_world(path,digest,pattern,*,portable=False):
    require(pattern in WORLDS and path.stat().st_size<=LIMIT and sha(path.read_bytes())==digest,'exact original ZIP digest')
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        expected={'report.json','cold.json','practice.sqlite',*(k+'.sqlite' for k in ARMS)}
        require(len(z.namelist())==len(expected) and set(z.namelist())==expected
            and sum(v.file_size for v in z.infolist())<=LIMIT and z.testzip() is None,'exact intact original members')
        rb=z.read('report.json');cb=z.read('cold.json');r=json.loads(rb);cold=json.loads(cb);tasks=cohort(pattern);s=session(pattern)
        require(r['contract']==cold['contract']==ORIGINAL and r['status']=='COMPLETED' and r['pattern']==pattern
            and r['source']['state_sha256']==PARENT and r['cohort']==tasks and r['cohort_sha256']==pin(tasks)
            and r['consent_scope_sha256']==pin(consent_scope(pattern)) and r['budgets']==BUDGETS
            and set(r['arms'])==set(ARMS) and r['native_core_training_steps']==0
            and r['held_heads_frozen'] and r['shared_practice_not_double_counted'] and r['matched_preheld_material']
            and not r['matched_actual_compute'] and not r['old_private_proposals_disclosed']
            and not r['automatic_selection'] and not r['semantic_generalization_proven'] and not r['admission']
            and cold['cold_exact'] and cold['report_sha256']==sha(rb)
            and not cold['native_outputs_regenerated'] and not cold['admission'],'exact original completed and cold contract')
        pins={o:pin({q['question']:q['private_observations'][o] for rows in tasks.values() for q in rows}) for o in OWNERS}
        require(r['private_input_pins']==pins,'exact original private inputs')
        widths=dict(activation=WIDTH,invitation=WIDTH,publication=WIDTH+66,reception=2*(WIDTH+66))
        require(set(r['initial_heads'])==set(widths) and all(set(r['initial_heads'][k])==set(OWNERS)
            and all(neutral(h,widths[k]) for h in r['initial_heads'][k].values()) for k in widths),'neutral original heads')
        def check(split,arm,rows):
            result=[]
            for q,x in zip(tasks[split],rows,strict=True):
                y=x['receipt'];nt=y['native_text'];budget=BUDGETS['practice' if split=='practice' else arm]
                require(y['session']==s and y['episode']==q['id'] and y['payload']==q['question']
                    and y['oracle_id']==ORACLE_ID and nt['budget']==budget
                    and y['members']==y['self_activated']==sorted(OWNERS) and not y['shot_ids']
                    and y['released'] is None and readout(q,y,'joint')==x['readout']
                    and nt['public_learning_resolution']['requested_learning']==(split=='practice'),
                    'exact original actual scope and readout')
                if split=='held':
                    require(not y['updates'] and not nt['reception']['updates'] and not nt['communication']['updates'],
                        'frozen held local material')
                    if arm=='consented-public':
                        require(q['question'] in consent_scope(pattern)
                            and nt['communication']['published']==sorted(OWNERS)
                            and all(d.get('consented_publication_control') is True for d in nt['communication']['decisions'].values()),
                            'explicit bounded original control exposure')
                result.append(dict(episode=q['id'],kind=q['kind'],readout=x['readout'],**verify_annotations(q,y,'joint')))
            return result
        practice=z.read('practice.sqlite')
        require(sha(practice)==r['practice_sha256'] and set(r['branch_initial_sha256'])==set(ARMS)
            and set(r['branch_initial_sha256'].values())=={r['practice_sha256']},'exact original fork material')
        pdetail=check('practice','local',r['practice'])
        old,pr=inspect_journal(practice,Path(td)/'practice.sqlite',r['practice'],s,r['practice_replay'],r['heads_before_held'],portable=portable)
        require(summarize(r['practice'])==r['practice_totals'] and pr['native_calls']==sum(x['readout']['native_calls'] for x in pdetail),
            'exact shared practice work')
        arms={}
        for arm in ARMS:
            v=r['arms'][arm];detail=check('held',arm,v['held']);raw=z.read(arm+'.sqlite')
            rows,result=inspect_journal(raw,Path(td)/(arm+'.sqlite'),r['practice']+v['held'],s,v['replay'],r['heads_before_held'],portable=portable)
            require(len(old)==4 and len(rows)==8 and rows[:4]==old,'exact common practice prefix')
            calls=sum(x['readout']['native_calls'] for x in detail)
            require(calls==v['native_held_calls']==result['native_calls']-pr['native_calls']
                and summarize(v['held'])==v['totals'],'exact original held work')
            arms[arm]=dict(journal_sha256=sha(raw),native_calls=calls,totals=v['totals'],episodes=detail,full_replay=result)
        paired=[compare(a,b) for a,b in zip(*(r['arms'][k]['held'] for k in ARMS),strict=True)]
        require(paired==r['paired_held'] and r['native_calls']==pr['native_calls']+sum(x['native_calls'] for x in arms.values()),
            'exact original matched comparison and no doubled practice')
    return dict(pattern=pattern,archive_sha256=digest,report_sha256=sha(rb),cold_sha256=sha(cb),
        source=r['source'],practice_sha256=sha(practice),practice_calls=pr['native_calls'],arms=arms,paired_held=paired,**({'practice_replay':pr} if portable else {}))

def summarize_pair(worlds):
    require(set(worlds)==set(WORLDS),'both completed original worlds required')
    a,b=WORLDS
    require(worlds[a]['source']==worlds[b]['source']
        and all(x['question']==y['question'] and x['expected']!=y['expected']
        for x,y in zip(cohort(a)['held'],cohort(b)['held'],strict=True)),'matched opposed worlds')
    rows=[x for w in WORLDS for x in worlds[w]['paired_held']]
    require(len(rows)==8,'complete matched held results')
    def aggregate(rs):
        return dict(episodes=len(rs),exposure_changed=sum(x['local_public']!=x['control_public'] for x in rs),
            group_repaired=sum(not x['group_local'] and x['group_control'] for x in rs),
            group_harmed=sum(x['group_local'] and not x['group_control'] for x in rs),
            receiver_repaired=sum(x['receiver_local'] is not True and x['receiver_control'] is True for x in rs),
            receiver_harmed=sum(x['receiver_local'] is True and x['receiver_control'] is not True for x in rs),
            receiver_unexposed_local=sum(x['receiver_local'] is None for x in rs),
            receiver_unexposed_control=sum(x['receiver_control'] is None for x in rs),
            group_correct_local=sum(x['group_local'] for x in rs),group_correct_control=sum(x['group_control'] for x in rs),
            receiver_correct_local=sum(x['receiver_local'] is True for x in rs),
            receiver_correct_control=sum(x['receiver_control'] is True for x in rs),
            native_calls_local=sum(x['native_calls_local'] for x in rs),native_calls_control=sum(x['native_calls_control'] for x in rs))
    return dict(all=aggregate(rows),by_kind={k:aggregate([x for x in rows if x['kind']==k]) for k in ('helpful','conflict')},
        shared_practice_calls=sum(w['practice_calls'] for w in worlds.values()))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in WORLDS:
        p.add_argument('--'+k,type=Path,required=True);p.add_argument('--'+k+'-sha',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    worlds={k:review_world(getattr(a,k),getattr(a,k+'_sha'),k) for k in WORLDS}
    out=dict(contract=CONTRACT,worlds=worlds,paired=summarize_pair(worlds),complete=True,
        historical_cold_not_regeneration=True,old_private_proposals_disclosed=False,
        general_semantic_efficacy_proven=False,learned_membership_tested=False,admission=False)
    a.output.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='worlds'},sort_keys=True))
