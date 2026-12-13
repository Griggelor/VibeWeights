"""Post hoc saved-array diagnostic: strictly feasible BF16 residual scaling.
No model replay, no changed historical cap, no new greedy outcome.
"""
import argparse,hashlib,json,struct,zipfile
from pathlib import Path
import numpy as np

ID=16686209279
ZIP_SHA='4e4922af53dc2ae74cb63f52db6ea05beb511c19a60044a854ca3332cd371a2e'
REPORT_SHA='7887b020d554bc0307b6ceeb259a8de0b15e4883e6737dc01c293ff9b6cf7037'
RAW_SHA='213037a3c9ae826e8a3e8d0cf391c37acfa384099e8224859263efbea5dd3b10'
ITERATIONS=20
FRACTION=.125
TOL=1e-12

def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def bf(x):
    u=x.astype(np.float32).view(np.uint32)
    return ((u+np.uint32(0x7fff)+((u>>16)&1))&np.uint32(0xffff0000)).view(np.float32)
def rounded(h,d):return np.where(d==0,h,bf(h+d))
def lengths(x):return np.linalg.norm(x.astype(np.float64),axis=-1)
def feasible(h,q):return np.isfinite(q).all(axis=-1)&(lengths(q.astype(np.float64)-h.astype(np.float64))<=FRACTION*lengths(h)+TOL)
def repair(h,d):
    require(h.shape==d.shape and h.ndim>=2 and h.dtype==d.dtype==np.float32 and np.isfinite(h).all() and np.isfinite(d).all() and np.array_equal(bf(h),h),'finite BF16 native and FP32 residual ABI')
    original=rounded(h,d);safe=feasible(h,original)
    out=d.copy();scales=np.ones(h.shape[:-1],dtype=np.float64)
    bad=~safe
    if np.any(bad):
        H=h[bad];D=d[bad];lo=np.zeros(len(H),dtype=np.float64);hi=np.ones_like(lo)
        for _ in range(ITERATIONS):
            mid=(lo+hi)*.5;candidate=(D.astype(np.float64)*mid[:,None]).astype(np.float32);ok=feasible(H,rounded(H,candidate))
            lo=np.where(ok,mid,lo);hi=np.where(ok,hi,mid)
        scales[bad]=lo;out[bad]=(D.astype(np.float64)*lo[:,None]).astype(np.float32)
    q=rounded(h,out)
    require(np.all(feasible(h,q)) and np.array_equal(out[safe],d[safe]) and np.array_equal(q[safe],original[safe]),'strict unchanged-cap realization and exact already-safe rows')
    return out,q,scales,safe

def load(folder):
    p=folder/f'github-actions-artifact-{ID}.zip'
    with p.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==ZIP_SHA,'exact ZIP')
    with zipfile.ZipFile(p) as z:
        require(len(z.namelist())==2 and set(z.namelist())=={'report.json','raw.safetensors'} and z.testzip() is None,'exact pre-cold members/CRC');rb=z.read('report.json');raw=z.read('raw.safetensors')
    r=json.loads(rb);require(sha(rb)==REPORT_SHA and sha(raw)==RAW_SHA==r['raw_sha256'],'exact member hashes')
    n=struct.unpack_from('<Q',raw)[0];hdr=json.loads(raw[8:8+n]);body=memoryview(raw)[8+n:];a={};end=0
    for k,v in sorted(hdr.items(),key=lambda kv:kv[1]['data_offsets']):
        s,e=v['data_offsets'];typ=v['dtype'];dt,td={'BF16':('<u2','torch.bfloat16'),'F32':('<f4','torch.float32'),'I64':('<i8','torch.int64'),'F64':('<f8','torch.float64'),'I8':('i1','torch.int8')}[typ]
        require(s==end and e-s==int(np.prod(v['shape']))*np.dtype(dt).itemsize and e<=len(body),'exact tensor interval');end=e
        require(sha(td.encode()+json.dumps(v['shape']).encode()+body[s:e])==r['raw_tensor_hashes'][k],'exact tensor hash '+k)
        x=np.frombuffer(body[s:e],dtype=dt).reshape(v['shape']);a[k]=(x.astype(np.uint32)<<16).view(np.float32) if typ=='BF16' else x
    require(end==len(body) and set(a)==set(r['raw_tensor_hashes']) and len(a)==1339,'complete tensor coverage')
    return r,a

def audit(folder):
    r,a=load(folder);require(r['contract']=='dev448-joint-multiprompt-fit-v1' and r['transient_fit_count']==4 and r['training_steps']==r['retained_training_updates']==0 and not r['admission'],'original fixed scope')
    rows=[];seen=set()
    def readout(arm,k,g):
        key=f'baseline.{k}' if arm=='baseline' else f'fit.{arm}.{k}';tokens=[];reason=None
        for i,suf in enumerate(('first','second')):
            tag=key+'.'+suf;seen.add(tag+'.delta');base='readout.'+k+'.base' if i==0 else key+'.second.base';h=a[base+'.native'];d=a[tag+'.delta'];z=a[tag+'.realized'];p=a[tag+'.projected'];require(np.array_equal(rounded(h,d),z),'exact original BF16 realization')
            out,q,scale,safe=repair(h,d);cap=bool(safe.all());hn=FRACTION*lengths(h);require(np.all(hn>0),'positive native row norms')
            v=lengths(z.astype(np.float64)-h.astype(np.float64))/hn;w=lengths(q.astype(np.float64)-h.astype(np.float64))/hn;u=lengths(d)/hn;raw=lengths(p)/hn
            rows.append(dict(arm=arm,row=k,prefix=suf,original_cap=cap,repaired_cap=bool(feasible(h,q).all()),token_rows=int(safe.size),changed_rows=int((~safe).sum()),original_max_ratio=float(v.max()),pre_round_max_ratio=float(u.max()),unscaled_max_ratio=float(raw.max()),repaired_max_ratio=float(w.max()),minimum_scale=float(scale.min()),changed_elements=int(np.count_nonzero(q!=z)),relative_delta_change=float(np.linalg.norm((out.astype(np.float64)-d).ravel())/max(np.linalg.norm(d.astype(np.float64).ravel()),1e-30)),relative_realized_change=float(np.linalg.norm((q.astype(np.float64)-z).ravel())/max(np.linalg.norm((z.astype(np.float64)-h).ravel()),1e-30))))
            if not cap:
                reason=suf+'-cap';require(tag+'.logits' not in a,'original blocked prefix no logits');break
            tokens.append(int(a[tag+'.logits'][0].argmax()))
            if tokens[-1] in r['source']['eos']:break
        require(tokens==g['tokens'] and reason==g['blocked_reason'] and g['prefixes']==[r['prompt_tokens'][k]+tokens[:i] for i in range(len(g['prefixes']))],'exact original readout')
    for k,g in r['baseline'].items():readout('baseline',k,g)
    for arm in r['arms']:
        require(arm['eligible'] and len(arm['rows'])==16,'all fixed arm rows')
        for v in arm['rows']:readout(arm['arm'],v['row'],v['greedy'])
    require(seen=={k for k in a if k.startswith(('fit.','baseline.')) and k.endswith(('.first.delta','.second.delta'))},'all attempted original readout prefixes')
    blocked=[v for v in rows if not v['original_cap']];require(len(rows)==133 and len(blocked)==32 and all(v['repaired_cap'] for v in rows),'fixed evidence counts')
    return dict(contract='dev452-saved-bf16-cap-repair-v1',scope='post-hoc-pre-cold-saved-arrays-only',original_zip_sha256=ZIP_SHA,original_report_sha256=REPORT_SHA,raw_tensors=len(a),iterations=ITERATIONS,fraction=FRACTION,cap_tolerance=TOL,attempts=len(rows),original_blocked=len(blocked),repaired_pass=sum(v['repaired_cap'] for v in rows),changed_token_rows=sum(v['changed_rows'] for v in rows),minimum_scale=min(v['minimum_scale'] for v in blocked),maximum_relative_realized_change=max(v['relative_realized_change'] for v in blocked),maximum_relative_delta_change=max(v['relative_delta_change'] for v in blocked),rows=rows,native_model_reexecution=False,unobserved_prefixes_inferred=False,new_greedy_outcomes=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
