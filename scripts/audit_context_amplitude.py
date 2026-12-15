"""Read-only original dev590 native amplitude audit."""
import argparse,hashlib,json,zipfile
from pathlib import Path
ARCHIVE='cde8dbecb62d39741b8f8370eb6e53cbb69308c48b222163af31fdb9d7ebec60'
REPORT='3d6c62f6bb9fde5cbeacbd9d571d12c28a9852029f47bbffa1c89d8f2409ae34'
COLD='73c66b9b2f01f7ca27f9d705794f0242d04a1c3a82b2e25d3f6efc355c28aade'
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
SCALES={'parent':0.,'quarter':.25,'half':.5,'original':1.}
WORLD='fictional-arelon-525';OTHER='fictional-thermir-590'
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)
def assess(q,a):
    e=q['expected'];s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip()
    if e=='unknown':valid=UNKNOWN
    elif e=='lisbon':valid={'lisbon','lisboa','lisbon, portugal'}
    else:valid={e,e+' only',e+' capsules',e+' capsules only',e+' pattern',e+' capsule pattern'}
    return dict(verified=bool(a['terminated'] and s in valid),normalized=s,expected=e,terminated=a['terminated'])
def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'original archive')
    with zipfile.ZipFile(path) as z:
        rb=z.read('report.json');cb=z.read('cold.json');check((sha(rb),sha(cb))==(REPORT,COLD),'original reports')
        r=json.loads(rb);c=json.loads(cb)
        for k in ('quarter','half','original'):
            check(sha(z.read(k+'.safetensors'))==r['candidates'][k]['file_sha256'],'exact rounded candidate bytes')
    check(r['status']=='COMPLETED' and c['cold_exact'] and c['report_sha256']==REPORT and r['native_generation_calls']==c['native_generation_calls']==32
        and not r['admission'] and r['native_core_training_steps']==0 and r['all_candidates_frozen_before_held'],'original execution')
    check(r['source']['state_sha256']==r['candidates']['parent']['state_sha256']==SOURCE and set(r['arms'])==set(r['candidates'])==set(SCALES),'exact four native states')
    check(len({x['state_sha256'] for x in r['candidates'].values()})==4,'distinct complete material states')
    norms=[r['candidates'][k]['relative_change'] for k in SCALES];check(0==norms[0]<norms[1]<norms[2]<norms[3],'actual ordered rounded amplitudes')
    check(len(r['cohort'])==8 and pin(r['cohort'])==r['cohort_sha256'],'exact prospective cohort')
    totals={};tokens=0;prefix=0
    for k,a in SCALES.items():
        v=r['arms'][k];cand=r['candidates'][k]
        check(cand['scale']==a and v['state_sha256']==cand['state_sha256'] and len(v['rows'])==8,'exact candidate and rows')
        check([x['answer']['prefix_sha256'] for x in v['rows']]==[x['answer']['prefix_sha256'] for x in r['arms']['parent']['rows']],'matched actual prefixes')
        by={}
        for q,x in zip(r['cohort'],v['rows'],strict=True):
            check(q['id']==x['id'] and assess(q,x['answer'])==x['assessment'],'independent original grammar')
            by[q['id']]=x['assessment']['verified'];tokens+=len(x['answer']['tokens']);prefix+=x['answer']['prefix_tokens']
        s=dict(recall=by[WORLD+'-recall'],other_unknown=by[OTHER+'-recall'],wrong_scope=by['wrong-scope'],retention=by['retention'],
            confirmed_correct=sum(by[w+'-'+p] for w in (WORLD,OTHER) for p in ('striped','speckled')),
            opposing_pairs=sum(all(by[w+'-'+p] for p in ('striped','speckled')) for w in (WORLD,OTHER)),all_eight_correct=all(by.values()))
        check(s==v['totals'],'original aggregate')
        totals[k]=dict(relative_change=cand['relative_change'],metrics=s,rows=v['rows'])
    return dict(contract='dev599-context-amplitude-audit-v1',archive=ARCHIVE,report=REPORT,cold=COLD,arms=totals,
        native_calls=32,output_tokens=tokens,prefix_tokens=prefix,original_gate_changed=False,native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
