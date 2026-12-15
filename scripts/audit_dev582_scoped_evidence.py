"""Read-only original dev582 audit, independently reapply exact prospective grammar."""
import argparse,hashlib,json,zipfile
from pathlib import Path
ARCHIVE='3efbd06d81caf89dbd02f60fab32b76c84cf7d035064c101abe8a71d44306a80'
REPORT='d2666d29b32906e6735633456c795f4df06968e078d7b7e596ee248ce9e350f4'
COLD='5e28396c2fe407b84879b02fdad37d9c8a409c3a92f3504cdd4a490cc1a07183'
MATERIAL='a54436b6224b8f33aac71edbfbf655e3594c038bd8701b5096141cf79c9e1861'
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
OWNERS=('parent-545','specialist-545')
ARMS=('absent','observed-striped','observed-speckled','other-striped','other-speckled','unverified-striped','unverified-speckled')
def sha(v):return hashlib.sha256(v).hexdigest()
def pin(v):return sha(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def assess(q,a):
    s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip()
    e=q['expected']
    accepted=UNKNOWN if e=='unknown' else {e,e+' only',e+' capsules',e+' capsules only',e+' pattern',e+' capsule pattern'}
    return dict(verified=bool(a['terminated'] and s in accepted),normalized=s,expected=e,terminated=a['terminated'])
def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'original archive')
    with zipfile.ZipFile(path) as z:
        rb=z.read('report.json');cb=z.read('cold.json');mb=z.read('material/report.json')
        check((sha(rb),sha(cb),sha(mb))==(REPORT,COLD,MATERIAL),'original reports')
        r=json.loads(rb);c=json.loads(cb);m=json.loads(mb)
        check(sha(z.read('material/specialist.safetensors'))==m['child_weight_file_sha256'],'original specialist material')
    check(r['status']=='COMPLETED' and c['cold_exact'] and c['report_sha256']==REPORT and not c['native_outputs_regenerated'] and not r['admission'] and r['training_steps']==0,'historical readback')
    check(pin(r['cohort'])==r['cohort_sha256'] and len(r['cohort'])==len(r['rows'])==14,'exact cohort')
    counts={k:{a:0 for a in ARMS} for k in OWNERS};pairs={k:0 for k in OWNERS};calls=output=prefix=0
    for q,x in zip(r['cohort'],r['rows'],strict=True):
        check((q['id'],q['world'],q['arm'])==(x['id'],x['world'],x['arm']) and pin(x['answers'])==x['raw_sha256'] and set(x['answers'])==set(OWNERS),'original answer binding')
        for k,a in x['answers'].items():
            e=assess(q,a);check(e==x['assessments'][k],'independent original grammar')
            counts[k][q['arm']]+=e['verified'];calls+=1;output+=len(a['tokens']);prefix+=a['prefix_tokens']
    for k in OWNERS:
        for w in {q['world'] for q in r['cohort']}:
            rows=[x for x in r['rows'] if x['world']==w and x['arm'].startswith('observed-')]
            check(len(rows)==2,'complete opposing observations')
            pairs[k]+=all(x['assessments'][k]['verified'] for x in rows)
    totals={k:dict(by_arm=counts[k],opposing_observation_pairs_correct=pairs[k],worlds=2) for k in OWNERS}
    check(totals==r['totals'] and (calls,output,prefix)==(r['actual_native_calls'],r['actual_output_tokens'],r['actual_prefix_tokens'])==(28,127,2204),'exact totals and cost')
    return dict(contract='dev589-dev582-audit-v1',archive=ARCHIVE,report=REPORT,cold=COLD,totals=totals,calls=calls,output_tokens=output,prefix_tokens=prefix,rows=r['rows'],native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
