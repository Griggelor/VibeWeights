"""Original archived operands, canonical candidate score; no counterfactual fit."""
import argparse,hashlib,json,math,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import closing
import torch
from vibeweights.dialogue_learning import require,pin
from vibeweights.canonical_local_score import CONTRACT,dot
from vibeweights.social_native_communication import feature
from vibeweights.social_native_reception import features
from vibeweights.social_reception_replay import audit as independent,check_score
from vibeweights.social_joint_head_replay import audit as joint
from diagnose_attested_publication_suppression import PINS,ATTESTATION
from audit_native_joint_conflict_control import sha

def audit_world(path,pattern,verified):
    require(path.stat().st_size<=128*1024**2 and sha(path.read_bytes())==PINS[pattern]==verified['archive_sha256'],'exact original world ZIP')
    result={}
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        require(z.testzip() is None and len(z.namelist())==4 and set(z.namelist())=={'report.json','cold.json','joint.sqlite','independent.sqlite'}
            and sha(z.read('report.json'))==verified['report_sha256'] and sha(z.read('cold.json'))==verified['cold_sha256'],'exact original members')
        for arm,replay in [('independent',independent),('joint',joint)]:
            raw=z.read(arm+'.sqlite');p=Path(td)/(arm+'.sqlite');p.write_bytes(raw)
            require(sha(raw)==verified['arms'][arm]['journal_sha256'],'exact original journal identity')
            rows=[]
            with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)) as db:
                session=db.execute('SELECT DISTINCT session FROM social_episodes_v1').fetchall()
                require(len(session)==1,'fixed original session')
                s=session[0][0]
                # Existing bounded portable proof still requires exact original
                # feature and weight transitions. This is not a new strict audit.
                prior=replay(db,s,portable_scores=True)
                kinds={'reception':'social_reception_heads_v1'}
                if arm=='joint':kinds['publication']='social_communication_heads_v1'
                heads={k:{(o,rev):(json.loads(w),h) for o,rev,w,h in db.execute(
                    'SELECT owner,revision,weights,sha FROM '+table+' WHERE session=?',(s,))}
                    for k,table in kinds.items()}
                for (raw_receipt,) in db.execute('SELECT receipt FROM social_episodes_v1 WHERE session=? ORDER BY rowid',(s,)):
                    rec=json.loads(raw_receipt);nt=rec['native_text'];ex=nt['exchange'];proposals={**ex['initial'],**ex.get('private_initial',{})}
                    for kind in sorted(kinds):
                        part=nt['communication' if kind=='publication' else 'reception']
                        for o,d in sorted(part['decisions'].items()):
                            x=feature(rec['impulse'],proposals[o]) if kind=='publication' else features(rec['impulse'],proposals[o],proposals[d['peer']])
                            require(pin(x.tolist())==d['feature_sha256'],'exact original feature')
                            w,h=heads[kind][o,d['revision']] if d['revision'] else ([0.]*len(x),'')
                            require(h==d['head_sha256'],'exact original predecision head')
                            def record(field,recorded,weights,digest):
                                v=torch.tensor(weights,dtype=torch.float32)
                                check_score(recorded,v,x)
                                canonical=dot(weights,x.tolist())
                                check_score(canonical,v,x)
                                rows.append(dict(episode=rec['episode'],kind=kind,owner=o,field=field,recorded=recorded,
                                    canonical=canonical,feature_sha256=pin(x.tolist()),head_sha256=digest,
                                    same_sign=(recorded>=0.)==(canonical>=0.),absolute_difference=abs(recorded-canonical)))
                            record('decision',d['score'],w,h)
                            for u in part['updates']:
                                if u['owner']!=o:continue
                                record('before',u['before'],w,h)
                                after,ah=heads[kind][o,u['revision']]
                                require(ah==u['sha256'],'exact original postupdate head')
                                record('after',u['after'],after,ah)
            require(p.read_bytes()==raw,'original journal unchanged')
            result[arm]=dict(journal_sha256=sha(raw),rows=rows,native_calls=prior['native_calls'])
    return result

def main():
    p=argparse.ArgumentParser()
    for k in ('ribbed','dotted','attestation','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    require(sha(a.attestation.read_bytes())==ATTESTATION,'exact previously completed paired audit')
    with zipfile.ZipFile(a.attestation) as z:
        require(z.namelist()==['review.json'] and z.testzip() is None,'exact audit member')
        verified=json.loads(z.read('review.json'))
    require(verified['paired_complete'] and not verified['admission'],'completed paired review')
    worlds={k:audit_world(getattr(a,k),k,verified['worlds'][k]) for k in PINS}
    rows=[x for w in worlds.values() for arm in w.values() for x in arm['rows']]
    require(bool(rows),'actual original local scalar operands')
    report=dict(contract=CONTRACT,worlds=worlds,scalar_count=len(rows),different_from_original=sum(x['absolute_difference']!=0. for x in rows),
        sign_differences=sum(not x['same_sign'] for x in rows if x['field']=='decision'),
        max_absolute_difference=max(x['absolute_difference'] for x in rows),
        original_weight_updates_preserved=True,private_text_classified=False,canonical_training_executed=False,
        historical_strict_gate_changed=False,admission=False)
    a.output.write_bytes((json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
    print(json.dumps({k:v for k,v in report.items() if k!='worlds'},sort_keys=True))
if __name__=='__main__':main()
