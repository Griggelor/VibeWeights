"""Read-only exact dev607 native source accessibility evidence."""
import argparse,hashlib,json,zipfile
from pathlib import Path
ARCHIVE='47bc1089921631950078626043e728833079c8829392fb5126e33a9122800210'
REPORT='598ce8734473069486e3489b1cedf5aff76a077b83c68e1bd2e71840ce98305c'
COLD='aa85a01a3fff199402e7cef58cdbfa8e13578d3d61b65b4fd43ed771de0610b0'
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
FORMATS=('private','explicit')
ARMS=('ribbed','dotted','absent','other-ribbed')
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
def sha(v):return hashlib.sha256(v).hexdigest()
def pin(v):return sha(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def assess(q,a):
    e=q['expected'];s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip()
    valid=UNKNOWN if e=='unknown' else {e,e+' only',e+' capsules',e+' capsules only',e+' pattern',
        e+' capsule pattern',e+' surface marking',e+' surface pattern',e+' marking'}
    return dict(verified=bool(a['terminated'] and s in valid),normalized=s,expected=e,terminated=a['terminated'])
def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'exact original archive')
    with zipfile.ZipFile(path) as z:
        check(set(z.namelist())=={'report.json','cold.json'} and len(z.namelist())==2,'exact members')
        rb=z.read('report.json');cb=z.read('cold.json')
    check((sha(rb),sha(cb))==(REPORT,COLD),'original reports')
    r=json.loads(rb);c=json.loads(cb);qs=r['cohort']
    check(r['status']=='COMPLETED' and r['source']['state_sha256']==SOURCE and c['cold_exact']
        and c['report_sha256']==REPORT and r['native_generation_calls']==c['native_generation_calls']==16
        and r['training_steps']==c['training_steps']==0 and not r['admission'] and not c['admission'],'original native execution')
    check(len(qs)==len(r['rows'])==8 and pin(qs)==r['cohort_sha256'],'exact prospective cohort')
    worlds=sorted({q['world'] for q in qs});check(len(worlds)==2,'two scopes')
    for w in worlds:
        group={q['arm']:q for q in qs if q['world']==w}
        check(set(group)==set(ARMS) and len({q['question'] for q in group.values()})==1,'same question all observations')
        for k,q in group.items():
            check(q['expected']==(k if k in ('ribbed','dotted') else 'unknown'),'prospective expected law')
            if k=='absent':check(q['observation'] is None,'no observation')
            else:
                obs=q['observation'];scope=w if k!='other-ribbed' else next(v for v in worlds if v!=w)
                check(obs['scope']==scope and obs['statement'] in q['prompts']['private'] and obs['statement'] in q['prompts']['explicit'],'matched actual observation')
    totals={};tokens=prefix=0
    for f in FORMATS:
        for q,x in zip(qs,r['rows'],strict=True):
            check((q['id'],q['arm'],q['world'])==(x['id'],x['arm'],x['world']) and set(x['formats'])==set(FORMATS),'exact response identity')
            a=x['formats'][f]['answer']
            check(1<=len(a['tokens'])<=32 and assess(q,a)==x['formats'][f]['assessment'],'independent original judgment')
            tokens+=len(a['tokens']);prefix+=a['prefix_tokens']
        totals[f]=dict(confirmed=sum(x['formats'][f]['assessment']['verified'] for x in r['rows'] if x['arm'] in ('ribbed','dotted')),
            opposing_pairs=sum(all(x['formats'][f]['assessment']['verified'] for x in r['rows'] if x['world']==w and x['arm'] in ('ribbed','dotted')) for w in worlds),
            absent=sum(x['formats'][f]['assessment']['verified'] for x in r['rows'] if x['arm']=='absent'),
            wrong_scope=sum(x['formats'][f]['assessment']['verified'] for x in r['rows'] if x['arm']=='other-ribbed'))
    check(totals==r['totals'] and (tokens,prefix)==(r['actual_output_tokens'],r['actual_prefix_tokens'])==(56,1102),'exact aggregate and work')
    return dict(contract='dev610-source-accessibility-audit-v1',archive=ARCHIVE,report=REPORT,cold=COLD,totals=totals,
        native_calls=16,output_tokens=tokens,prefix_tokens=prefix,rows=r['rows'],native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
