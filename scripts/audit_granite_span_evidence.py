"""Offline audit of dev316 ZIP: no imports from the training implementation."""
import argparse
import hashlib
import itertools
import json
import math
import struct
import zipfile
from pathlib import Path

CONTRACT='dev316-contrastive-span-address-v1'
COHORT='1bb619d1feba5deaa6045c7e8c56011fd94ed2b87ce1ba646066046996e84937'
SOURCE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
THRESHOLDS=(-8.,-6.,-4.,-2.,0.,1.,2.,3.,4.,6.,8.,12.,16.)
MARGINS=(0.,.25,.5,1.,2.,3.,4.,6.)

def check(ok,msg):
    if not ok:raise ValueError(msg)

def sha(b):return hashlib.sha256(b).hexdigest()
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]

def state(b):
    n=struct.unpack('<Q',b[:8])[0];check(0<n<=len(b)-8,'tensor header')
    header=json.loads(b[8:8+n]);data=b[8+n:];h=hashlib.sha256();parts={};intervals=[]
    for name,v in sorted(header.items()):
        if name=='__metadata__':continue
        shape=tuple(v['shape']);l,u=v['data_offsets']
        check(v['dtype']=='F32' and all(type(d) is int and d>0 for d in shape)
              and 0<=l<=u<=len(data) and u-l==4*math.prod(shape),'tensor ABI')
        chunk=data[l:u];intervals.append((l,u));parts[name]=(shape,sha(chunk))
        for item in (name,str(shape),'torch.float32',sha(chunk)):h.update(item.encode())
    end=0
    for l,u in sorted(intervals):check(l==end,'tensor offsets');end=u
    check(end==len(data) and bool(parts),'tensor data extent')
    return h.hexdigest(),parts

def prediction(row,t,m):
    s=row['scores'];check(len(s)==8 and all(math.isfinite(x) for x in s),'scores')
    i,j=sorted(range(8),key=lambda k:(-s[k],k))[:2]
    return 8 if s[i]<f32(max(f32(t),f32(s[j]+m))+f32(1e-6)) else i

def address(rows,t,m):
    out={}
    for name,k,total in (('known',True,16),('unknown',False,8),('neutral',None,4)):
        group=[r for r in rows if r['known'] is k];check(len(group)==total,'address group size')
        out[name+'_correct']=sum(prediction(r,t,m)==r['slot'] for r in group)
        out[name+'_total']=total
    return out

def qualified(s):return s['known_correct']>=12 and s['unknown_correct']>=6 and s['neutral_correct']>=3

def parse(text):
    t=' '.join(text.strip().rstrip('.!?').strip().casefold().split())
    for p in ('answer: ','the answer is ','a ','an ','the '):
        if t.startswith(p):t=t[len(p):];break
    return t if t in ('copper','glass','unknown') else None

def audit(path,expected):
    payload=Path(path).read_bytes();check(sha(payload)==expected,'ZIP pin')
    with zipfile.ZipFile(path) as z:
        names=z.namelist();check(len(names)==len(set(names)) and all(i.file_size<=16*1024*1024 for i in z.infolist()),'ZIP members')
        check(z.testzip() is None,'ZIP CRC');files={n:z.read(n) for n in names}
    r=json.loads(files['report.json']);c=json.loads(files['cold.json'])
    check(r['contract']==CONTRACT and r['cohort']==COHORT and r['source_state_before']==SOURCE and r['status']=='COMPLETED','report binding')
    check(r['admission'] is False and r['source_unchanged'] is True,'report scope/source')
    check(c['cold_exact'] is True and c['training_steps']==0 and c['rows']==r['rows'] and c['held_address']==r['held_address'],'cold equality')
    for filename,field,keys in [('preheld.json','preheld_sha256',('cohort','materials','selected','address_qualification_sha256','value_training')),
            ('address-qualification.json','address_qualification_sha256',('cohort','calibration','validation','selected'))]:
        check(sha(files[filename])==r[field] and json.loads(files[filename])=={k:r[k] for k in keys},filename)
    check(set(names)=={'report.json','cold.json','preheld.json','address-qualification.json'}|{a+'.safetensors' for a in r['materials']},'unexpected ZIP member')
    tensors={}
    for a,pin in r['materials'].items():
        b=files[a+'.safetensors'];digest,tensors[a]=state(b)
        check(sha(b)==pin['file'] and digest==pin['state'],'material '+a)
    candidates=[];decisions=0
    for name in ('early','self'):
        cal=r['calibration'][name];t,m=cal['threshold'],cal['margin'];grid=[]
        for x,y in itertools.product(THRESHOLDS,MARGINS):
            s=address(cal['rows'],x,y);score=sum(s[k+'_correct']/s[k+'_total'] for k in ('known','unknown','neutral'))
            grid.append((score,s['unknown_correct'],s['neutral_correct'],s['known_correct'],x,y))
        check(max(grid)[-2:]==(t,m),'calibration choice '+name)
        for section in (cal,r['validation'][name],r['held_address'][name]):
            check(all(prediction(row,t,m)==row['predicted'] for row in section['rows']) and address(section['rows'],t,m)==section['summary'],'address metrics '+name)
            decisions+=len(section['rows'])
        val=r['validation'][name];s=val['summary'];check(val['qualified']==qualified(s),'validation gate')
        if qualified(s):candidates.append((sum(s[k+'_correct']/s[k+'_total'] for k in ('known','unknown','neutral')),name=='self',name))
    selected=max(candidates)[-1] if candidates else None
    check(selected==r['selected'],'selected source')
    expected_arms={'base'}|({'world-a','world-b','shuffle-a'} if selected else set())
    check(set(tensors)=={'keys-early','keys-self'}|({'world-a','world-b'} if selected else set()),'material arms')
    if selected:
        for a in ('world-a','world-b'):
            check({k:v for k,v in tensors[a].items() if k!='values'}=={k:v for k,v in tensors['keys-'+selected].items() if k!='values'},'frozen keys')
    rows=r['rows'];known=[x for x in rows if x['known'] is True];unknown=[x for x in rows if x['known'] is False];neutral=[x for x in rows if x['known'] is None]
    check((len(known),len(unknown),len(neutral))==(16,8,4),'generation group size')
    check(all(set(x['arms'])==expected_arms for x in rows),'generation arms')
    check(all(known[i]['slot']==known[i+1]['slot'] for i in range(0,16,2)),'paraphrase grouping')
    summary={}
    for a in expected_arms:
        check(all(parse(x['arms'][a]['text'])==x['arms'][a]['parsed'] for x in rows),'answer grammar')
        label='world-b' if a=='world-b' else 'world-a'
        summary[a]=dict(correct_a=sum(x['arms'][a]['parsed']==x['labels']['world-a'] for x in known),correct_b=sum(x['arms'][a]['parsed']==x['labels']['world-b'] for x in known),both_paraphrases=sum(all(x['arms'][a]['parsed']==x['labels'][label] for x in known[i:i+2]) for i in range(0,16,2)),unknown_correct=sum(x['arms'][a]['parsed']=='unknown' for x in unknown),neutral_exact=sum(x['arms'][a]['tokens']==x['arms']['base']['tokens'] for x in neutral))
    flips=sum(x['arms']['world-a']['parsed']==x['labels']['world-a'] and x['arms']['world-b']['parsed']==x['labels']['world-b'] for x in known) if selected else 0
    check(summary==r['summary'] and flips==r['correct_counterfactual_flips'],'generation metrics')
    ready=selected is not None;a=summary.get('world-a',{});b=summary.get('world-b',{})
    gates=dict(address_gate=ready and qualified(r['held_address'][selected]['summary']),forced_weight_knowledge_gate=ready and a['correct_a']>=12 and b['correct_b']>=12 and flips>=10 and min(a['both_paraphrases'],b['both_paraphrases'])>=5,neutral_retention_gate=ready and min(a['neutral_exact'],b['neutral_exact'])>=3,unknown_answer_gate=ready and min(a['unknown_correct'],b['unknown_correct'])>=6,shuffle_gate=ready and a['correct_a']>summary['shuffle-a']['correct_a'])
    gates['bounded_qualification_gate']=all(gates.values());check(all(r[k]==v for k,v in gates.items()),'scientific gates')
    return dict(zip_sha256=expected,material_count=len(tensors),address_decisions=decisions,generation_rows=len(rows)*len(expected_arms),selected=selected,summary=summary,correct_counterfactual_flips=flips,gates=gates,cold_exact=True,scope='archive integrity and recorded metrics only; no independent model execution')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');p.add_argument('--sha256',required=True);a=p.parse_args()
    print(json.dumps(audit(a.archive,a.sha256),indent=2,sort_keys=True))
