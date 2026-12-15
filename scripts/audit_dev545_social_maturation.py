"""Read-only exact dev545 native social maturation archive audit."""
import argparse,hashlib,json,sqlite3,tempfile,zipfile
from pathlib import Path
ARCHIVE='26fa98b0ffd808f527c68cc913d3e18ff48a6128daa1597aeccee69980679ba4'
REPORT='1aeda6f4f583a331a4c6f7442ba46b290273863dce433b738d3a6a5d0389c55f'
COLD='1fe1d8333461616b24a73600b680e29aa3f106317327554f63306538643839fb'
CHILD='specialist-545'
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
ARMS=('no-birth','frozen','forced','matured')
def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x,ascii=False):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=ascii,allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def norm(s):return ' '.join(s.strip().casefold().split()).rstrip('.!').strip()
def assess(q,outputs):
    expected=norm(q['expected']);accepted={expected}
    if q['kind']=='rule':accepted|={'striped','striped capsules','striped pattern','striped capsule pattern'}
    elif q['kind']=='scope':accepted=UNKNOWN.copy()
    else:accepted|={'the answer is '+expected,expected+' is the capital'}
    v=[norm(x['text']) for x in outputs.values()]
    u=-1. if any(x not in accepted and x not in UNKNOWN for x in v) else 1. if any(x in accepted for x in v) else 0.
    return dict(verified=u==1. and all(x['terminated'] and x['text'].strip() for x in outputs.values()),utility=u)
def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'original archive')
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        rb=z.read('report.json');cb=z.read('cold.json')
        check((sha(rb),sha(cb))==(REPORT,COLD),'original reports')
        r=json.loads(rb);c=json.loads(cb)
        check(sha(z.read('specialist.safetensors'))==r['child_weight_file_sha256'],'original learned tensor')
        check(r['status']=='COMPLETED' and c['cold_exact'] and c['report_sha256']==REPORT and not c['native_outputs_regenerated'] and not r['admission'] and r['held_heads_frozen'],'original historical readback')
        check(pin(r['cohort'])==r['cohort_sha256'],'exact cohort')
        for arm in ARMS:
            records=r['warmup']+r['practice'].get(arm,[])+r['receipts'][arm]
            by={x['episode']:x for x in records}
            p=Path(td)/(arm+'.sqlite');p.write_bytes(z.read(arm+'.sqlite'))
            with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
                check(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
                rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1').fetchall()
                check(len(rows)==len(by),'exact journal cardinality')
                for ep,spec,raw,h in rows:
                    v=json.loads(raw)
                    check(pin(v,ascii=True)==h and v['spec_sha256']==spec and by[ep]=={**v,'historical':False},'exact original receipt')
    calls=updates=0
    def audit_rows(tasks,rows,held):
        nonlocal calls,updates
        check(len(tasks)==len(rows),'exact split count')
        for q,x in zip(tasks,rows,strict=True):
            outputs=x['contributions'];nt=x['native_text']
            check(x['payload']==q['question'] and x['episode'].endswith(q['id']) and set(outputs)==set(x['members']) and x['released'] is None,'exact actual episode')
            check(assess(q,outputs)==dict(verified=x['verified'],utility=x['utility']),'original group assessment')
            check(assess(q,{})==nt['empty'] and {k:assess(q,{k:v}) for k,v in outputs.items()}==nt['solo'],'original solo assessments')
            check({k:assess(q,{p:v for p,v in outputs.items() if p!=k}) for k in outputs}==x['without'],'original removal assessments')
            check(len(outputs)==x['core_calls'] and sum(len(v['tokens']) for v in outputs.values())==nt['actual_output_tokens']
                and sum(v['prefix_tokens'] for v in outputs.values())==nt['actual_prefix_tokens'],'actual work')
            if held:check(not x['updates'],'held heads frozen')
            calls+=x['core_calls'];updates+=len(x['updates'])
    audit_rows(r['cohort']['warmup'],r['warmup'],False)
    for arm,rows in r['practice'].items():audit_rows(r['cohort']['practice'],rows,False)
    for arm in ARMS:audit_rows(r['cohort']['held'],r['receipts'][arm],True)
    check(calls==r['actual_native_calls']==45 and updates==r['local_head_updates']==24,'actual native calls and social updates')
    summary={};forced=r['receipts']['forced'];tasks=r['cohort']['held']
    for i,q in enumerate(tasks):
        known={}
        for arm in ARMS:
            for k,v in r['receipts'][arm][i]['contributions'].items():
                check(k not in known or known[k]==v,'identical actual output on repeated frozen owner/prompt')
                known[k]=v
    for arm in ARMS:
        rr=r['receipts'][arm]
        summary[arm]=dict(verified=sum(x['verified'] for x in rr),
            by_kind={kind:sum(x['verified'] for x,q in zip(rr,tasks,strict=True) if q['kind']==kind) for kind in ('rule','fact','scope')},
            native_calls=sum(x['core_calls'] for x in rr),child_participation=sum(CHILD in x['members'] for x in rr),
            actual_prefix_tokens=sum(x['native_text']['actual_prefix_tokens'] for x in rr),actual_output_tokens=sum(x['native_text']['actual_output_tokens'] for x in rr),
            child_harm=sum(x['native_text']['social_maturation']['activation'].get(CHILD,{}).get('participation',0)<0 for x in rr),
            child_help=sum(x['native_text']['social_maturation']['activation'].get(CHILD,{}).get('participation',0)>0 for x in rr),
            missed_independent_child=sum(CHILD not in x['members'] and y['native_text']['independent'].get(CHILD,False) for x,y in zip(rr,forced,strict=True)),
            missed_helpful_child=sum(not x['verified'] and CHILD not in x['members'] and y['native_text']['social_maturation']['activation'][CHILD]['participation']>0 for x,y in zip(rr,forced,strict=True)),
            avoided_child_harm=sum(x['verified'] and CHILD not in x['members'] and y['native_text']['social_maturation']['activation'][CHILD]['participation']<0 for x,y in zip(rr,forced,strict=True)),
            empty_groups=sum(not x['members'] for x in rr))
    check(summary==r['totals'],'original aggregate')
    return dict(contract='dev597-dev545-audit-v1',archive=ARCHIVE,report=REPORT,cold=COLD,calls=calls,updates=updates,
        totals=summary,held=r['receipts'],native_regeneration=False,original_gate_changed=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
