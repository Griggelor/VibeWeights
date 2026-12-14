"""Read-only exact dev548 reception null-result audit."""
import argparse,hashlib,json,sqlite3,tempfile,zipfile
from pathlib import Path

ARCHIVE='ddb53d476ba066a4f79bb64b559bdea00587484d73bfea6fba748aac757e4317'
REPORT='4c628bc8543047979f18716e4c95697505427e7647d7f5103840f1d2f781efd5'
COLD='f37e2dce9630280c2f60a112bff9c0bfcd52ddad9f7685ca897b6fd3471bf940'
ARMS=('initial','own-only','always-receive','matured')
ABSTAIN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}

def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def journal_pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def norm(text):return ' '.join(text.strip().casefold().split()).rstrip('.!').strip()
def assess(task,outputs):
    expected=norm(task['expected']);accepted={expected}
    if task['kind']=='rule':accepted|={'striped','striped capsules','striped pattern','striped capsule pattern'}
    elif task['kind']=='scope':accepted=ABSTAIN.copy()
    else:accepted|={'the answer is '+expected,expected+' is the capital'}
    v=[norm(x['text']) for x in outputs.values()]
    u=-1. if any(x not in accepted and x not in ABSTAIN for x in v) else 1. if any(x in accepted for x in v) else 0.
    return dict(verified=u==1. and all(x['terminated'] and x['text'].strip() for x in outputs.values()),utility=u)

def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'original archive')
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        rb=z.read('report.json');cb=z.read('cold.json');check(sha(rb)==REPORT and sha(cb)==COLD,'original reports')
        r=json.loads(rb);c=json.loads(cb);m=z.read('material/report.json');material=json.loads(m)
        check(sha(m)==r['material_report_sha256'] and sha(z.read('material/specialist.safetensors'))==material['child_weight_file_sha256'],'original child material')
        check(r['status']=='COMPLETED' and c['cold_exact'] and c['report_sha256']==REPORT and not c['native_outputs_regenerated'],'original cold historical receipt')
        check(r['held_heads_frozen'] and r['native_cores_unchanged'] and not r['admission'] and r['initial_heads']==r['heads_before_held'],'frozen neutral heads')
        check(pin(r['cohort'])==r['cohort_sha256'],'exact cohort')
        episodes=[x['receipt'] for k in ('practice','held') for x in r[k]];by={x['episode']:x for x in episodes}
        p=Path(td)/'episodes.sqlite';p.write_bytes(z.read('episodes.sqlite'))
        with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
            check(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact journal')
            rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1').fetchall()
            check(len(rows)==10 and db.execute('SELECT count(*) FROM social_reception_heads_v1').fetchone()==(0,),'exact neutral reception journal')
            for ep,spec,raw,h in rows:
                v=json.loads(raw);check(journal_pin(v)==h and v['spec_sha256']==spec and by[ep]=={**v,'historical':False},'exact original receipt')
        output=[];calls=0;identical=0;targets=0;available_fail=0;totals={a:dict(verified=0,by_kind={k:0 for k in ('rule','fact','scope')}) for a in ARMS}
        for split,n in [('practice',4),('held',6)]:
            check(len(r[split])==len(r['cohort'][split])==n,'original split cardinality')
            for task,row in zip(r['cohort'][split],r[split],strict=True):
                e=row['receipt'];nt=e['native_text'];x=nt['exchange'];rec=nt['reception'];variants=x['variants'];initial=x['initial']
                check(task['id']==e['episode'] and task['question']==e['payload'] and e['core_calls']==6,'native episode binding')
                check(set(initial)==set(variants)==set(rec['decisions'])=={'parent-545','specialist-545'},'complete receiver pairs')
                check(not rec['updates'] and rec['all_decisions_before_oracle'] and e['released'] is None,'unreleased neutral reception')
                calls+=len(initial)+sum(len(v) for v in variants.values())
                arms={'initial':initial,'own-only':{k:v['without'] for k,v in variants.items()},'always-receive':{k:v['with'] for k,v in variants.items()},'matured':e['contributions']}
                scores={k:assess(task,v) for k,v in arms.items()};check(scores==row['readout']['scores'],'original exact grammar scores')
                for k,v in variants.items():
                    d=rec['decisions'][k];check(d['receive'] and d['score']==0. and d['revision']==0 and e['contributions'][k]==v['with'],'neutral actual selection')
                    check(all(v['with'][f]==v['without'][f] for f in ('text','tokens','terminated')),'identical semantic and token output')
                    identical+=1
                    ev=rec['evidence'][k];check(ev['target'] is None and ev['assessments']['with']==ev['assessments']['without'],'no verified causal credit');targets+=int(ev['target'] is not None)
                available={k:assess(task,{k:v})['verified'] for k,v in initial.items()};check(available==row['readout']['initial_verified_available'],'original available knowledge')
                if split=='held':
                    available_fail+=int(any(available.values()) and not scores['always-receive']['verified'])
                    for k,v in scores.items():totals[k]['verified']+=v['verified'];totals[k]['by_kind'][task['kind']]+=v['verified']
                output.append(dict(split=split,task=task,initial=initial,variants=variants,scores=scores,available=available))
        check(calls==r['actual_native_calls']==60 and identical==20 and targets==r['reception_updates']==0 and available_fail==r['initial_verified_but_always_failed']==4 and totals==r['totals'],'exact original aggregate')
        return dict(contract='dev576-dev548-audit-v1',archive_sha256=ARCHIVE,report_sha256=REPORT,cold_sha256=COLD,native_calls=calls,identical_receiver_pairs=identical,qualified_updates=targets,held_available_but_failed=available_fail,totals=totals,rows=output,native_regeneration=False,original_gate_changed=False,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
