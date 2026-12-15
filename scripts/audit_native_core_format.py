"""Read-only exact dev588 core/format review, original grammar independently replayed."""
import argparse,collections,hashlib,json,zipfile
from pathlib import Path
ARCHIVE='99cb39e7fbbc73060246a7c4979a26883cd3808c0660b641b35ecab67b61ec24'
REPORT='4bfd71b208d2b9e95150b8162e3bb07add099956f777b86f66376fff0f3ffedf'
COLD='5959d5a247d60e94d71f9d0f8f39ec03d632fa3d91e0ea1e56b1869f435e89ab'
SOURCES={'granite':'e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7','phi':'d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'}
FORMATS=('letter','entity')
def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def norm(s):return ' '.join(s.casefold().strip().split()).rstrip('.!').strip()
def assess(q,f,a):
    s=norm(a['text']);label=norm(q['label']);name=norm(q['name'])
    valid={label,name,label+': '+name,label+'. '+name,label+') '+name,label+' - '+name}
    return dict(strict=bool(a['terminated'] and s==(label if f=='letter' else name)),bounded_content=bool(a['terminated'] and s in valid),normalized=s)
def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'original archive')
    with zipfile.ZipFile(path) as z:
        rb=z.read('report.json');cb=z.read('cold.json')
    check((sha(rb),sha(cb))==(REPORT,COLD),'original reports')
    r=json.loads(rb);c=json.loads(cb);qs=r['cohort']
    check(r['status']=='COMPLETED' and c['cold_exact'] and c['report_sha256']==REPORT and r['native_generation_calls']==c['native_generation_calls']==64 and r['native_training_steps']==0 and not r['admission'],'original technical completion')
    check(pin(qs)==r['cohort_sha256'] and len(qs)==16 and set(r['models'])==set(SOURCES),'exact prospective cohort')
    for i in range(4):
        sub=[q for q in qs if q['pair']==i]
        check(len(sub)==4,'complete four-case pair')
        for s in (True,False):
            a,b=[q for q in sub if q['swap']==s]
            check(a['options']==b['options'] and a['label']!=b['label'],'opposed rules same options')
    out={}
    for k,v in sorted(r['models'].items()):
        check(v['source']['state_sha256']==SOURCES[k] and len(v['rows'])==16 and v['native_generation_calls']==32,'exact source and native work')
        rows=list(zip(qs,v['rows'],strict=True));totals={};detail={}
        for f in FORMATS:
            for q,x in rows:
                a=x['formats'][f]['answer']
                check(q['id']==x['id'] and q['pair']==x['pair'] and assess(q,f,a)==x['formats'][f]['assessment'] and 1<=len(a['tokens'])<=16,'exact original output and judgment')
            totals[f]=dict(cases=16,strict=sum(x['formats'][f]['assessment']['strict'] for q,x in rows),
                bounded_content=sum(x['formats'][f]['assessment']['bounded_content'] for q,x in rows),
                all_four_content_correct=sum(all(x['formats'][f]['assessment']['bounded_content'] for q,x in rows if q['pair']==i) for i in range(4)),
                terminated=sum(x['formats'][f]['answer']['terminated'] for q,x in rows))
            detail[f]=dict(by_language={lang:sum(x['formats'][f]['assessment']['bounded_content'] for q,x in rows if q['language']==lang) for lang in ('en','de')},
                correct_same_position_opposing_rule_pairs=sum(all(x['formats'][f]['assessment']['bounded_content'] for q,x in rows if q['pair']==i and q['swap']==s) for i in range(4) for s in (True,False)),
                normalized_answers=dict(collections.Counter(norm(x['formats'][f]['answer']['text']) for q,x in rows)))
        check(totals==v['totals'] and sum(len(x['formats'][f]['answer']['tokens']) for q,x in rows for f in FORMATS)==v['actual_output_tokens'],'original aggregates')
        out[k]=dict(totals=totals,detail=detail,rows=v['rows'])
    return dict(contract='dev594-core-format-audit-v1',archive=ARCHIVE,report=REPORT,cold=COLD,models=out,original_gate_changed=False,native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
