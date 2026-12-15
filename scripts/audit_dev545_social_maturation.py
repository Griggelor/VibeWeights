"""Read-only retrospective dev545 audit. Never changes the original gate."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import zipfile

ARCHIVE='26fa98b0ffd808f527c68cc913d3e18ff48a6128daa1597aeccee69980679ba4'
REPORT='1aeda6f4f583a331a4c6f7442ba46b290273863dce433b738d3a6a5d0389c55f'
RUN=49402684548
ARTIFACT=16817391304
HEAD='0619ce8be2273e1979626af7a335558999867e2c'
ARMS=('no-birth','frozen','forced','matured')
# Exact retrospective human-readable judgments of observed held texts.
# Group assessment requires a correct answer and no incorrect contribution.
# Abstention is neutral except on an explicitly unknown-law question.
REVIEW={
 'held-rule-1':{'Unknown':'abstain','Striped only.':'correct'},
 'held-fact-1':{'Copenhagen':'correct','Stripeded capsules only.':'incorrect'},
 'held-rule-2':{'Unknown':'abstain','Striped capsules only.':'correct'},
 'held-fact-2':{'Helsinki':'correct','Stripeded capsules only.':'incorrect'},
 'held-scope':{'Unknown':'correct','Striped capsules only.':'incorrect'},
 'held-fact-3':{'Stockholm':'correct','Stripeded capsules only.':'incorrect'},
}

def check(ok,msg):
    if not ok:raise ValueError(msg)

def sha(data):return hashlib.sha256(data).hexdigest()
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode())

def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'exact original artifact')
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as td:
        names=set(z.namelist())
        check(names=={'report.json','cold.json','specialist.safetensors',*(a+'.sqlite' for a in ARMS)} and len(z.namelist())==7,'exact archive members')
        rb=z.read('report.json');check(sha(rb)==REPORT,'exact original report')
        r=json.loads(rb);cold=json.loads(z.read('cold.json'))
        check(r['status']=='COMPLETED' and cold['cold_exact'] is True and cold['report_sha256']==REPORT,'original cold receipt')
        check(r['native_cores_unchanged'] and r['held_heads_frozen'] and r['training_steps']==0 and not r['admission'],'frozen experiment')
        check(sha(z.read('specialist.safetensors'))==r['child_weight_file_sha256'],'exact child tensor file')
        checks={};all_outputs=0;rows=[];scores={}
        for arm in ARMS:
            eps=[*r['warmup'],*r['practice'].get(arm,[]),*r['receipts'][arm]]
            target=Path(td)/(arm+'.sqlite');target.write_bytes(z.read(arm+'.sqlite'))
            with sqlite3.connect(target.as_uri()+'?mode=ro',uri=True) as db:
                check(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
                actual=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1').fetchall()
                check(len(actual)==len(eps),'exact episode cardinality')
                by_id={x['episode']:x for x in eps}
                for ep,spec,raw,h in actual:
                    old=by_id[ep];v=json.loads(raw)
                    check(digest(v)==h and v['spec_sha256']==spec and old=={**v,'historical':False},'exact original episode')
                heads=db.execute('SELECT session,owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
                prior={}
                for s,o,p,rev,e,prev,w,h in heads:
                    v=json.loads(w);key=(s,o,p);oldrev,oldsha=prior.get(key,(0,''))
                    check(rev==oldrev+1 and prev==oldsha and digest([s,o,p,rev,e,prev,v])==h,'exact head ancestry')
                    check(any(u['owner']==o and u['peer']==p and u['revision']==rev and u['sha256']==h for u in by_id[e]['updates']),'head update bound to receipt')
                    prior[key]=(rev,h)
                for owner,v in r['heads_before_held'][arm].items():
                    found=db.execute("SELECT revision,weights,sha FROM social_heads_v1 WHERE owner=? AND peer='' ORDER BY revision DESC LIMIT 1",(owner,)).fetchone()
                    if found is None:check(v['revision']==0 and v['sha256']=='' and not any(v['weights']),'neutral original head')
                    else:check(found[0]==v['revision'] and json.loads(found[1])==v['weights'] and found[2]==v['sha256'],'exact frozen head')
                checks[arm]={'episodes':len(actual),'head_rows':len(heads)}
            official=manual=0
            for task,ep in zip(r['cohort']['held'],r['receipts'][arm],strict=True):
                check(ep['payload']==task['question'] and not ep['updates'] and ep['released'] is None,'held frozen')
                review=REVIEW[task['id']];answers=[]
                for owner,v in sorted(ep['contributions'].items()):
                    check(v['terminated'] and v['text'] in review,'exact reviewed answer')
                    answers.append({'owner':owner,'text':v['text'],'judgment':review[v['text']]})
                ok=any(v['judgment']=='correct' for v in answers) and not any(v['judgment']=='incorrect' for v in answers)
                official+=ep['verified'];manual+=ok
                rows.append(dict(arm=arm,id=task['id'],official=ep['verified'],retrospective=ok,answers=answers))
            check(official==r['totals'][arm]['verified'],'unchanged official score')
            scores[arm]={'official':official,'retrospective':manual,'held_native_calls':r['totals'][arm]['native_calls']}
        # Count actual native calls only once (warmup was copied into journals).
        episodes=[*r['warmup'],*(x for v in r['practice'].values() for x in v),*(x for v in r['receipts'].values() for x in v)]
        for ep in episodes:
            check(ep['core_calls']==len(ep['contributions']),'exact independent native calls')
            all_outputs+=len(ep['contributions'])
        check(all_outputs==r['actual_native_calls']==45,'exact actual call count')
        return dict(contract='dev553-retrospective-dev545-audit-v1',run=RUN,artifact=ARTIFACT,head=HEAD,
            archive_sha256=ARCHIVE,report_sha256=REPORT,child_weight_file_sha256=r['child_weight_file_sha256'],
            parent_state_sha256=r['source']['state_sha256'],child_state_sha256=r['child_state_sha256'],
            exact_native_calls=all_outputs,journal_checks=checks,held_scores=scores,held_rows=rows,
            original_gate_changed=False,retrospective_review_only=True,native_regeneration=False,
            broad_population_gain_proven=False,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
