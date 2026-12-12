"""Independent dev430 saved-array audit, without model, scorer or torch imports."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import numpy as np
import audit_phi_fresh_matched_epoch as train

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev431-representable-audit.json'
RUN=49013839473
HEAD='9dc0d90ca35e0f979365861196dcec21d02ef230'
REPO='Griggelor/VibeWeights'
CONTRACT='dev431-independent-representable-residual-audit-v1'
PINS={'scripts/probe_phi_representable_residual.py':'9b8ff6863c265c20931b22a5a65f7a2cac16b0b7',
      'scripts/audit_phi_fresh_matched_epoch.py':'6c65f1a799f0ceb0d221aa416bbbc84a3d7a9869'}
PRIOR={16632599104:'5cfdcb90aecbda92947eb07086be479039d6c0b038841f5bb3060d0883602cca',
       16628847861:'58d1adb8776089b13766af5606f5b460e83db12330d14fc971ef6af2c314c6c3',
       16627136669:'39bacec0783e4e346524316dfe7514cf7ec6b9319009f98a3852dbf8995607e7'}
ARMS=('descent','ascent','permuted')
ULPS=(1,4,16)
NAMES=('phi-representable-residual-pre-cold','phi-representable-residual')
K=256
DT={'BF16':('<u2','torch.bfloat16'),'F32':('<f4','torch.float32'),
    'I64':('<i8','torch.int64'),'I8':('i1','torch.int8')}

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def check_sources():
    for path,sha in PINS.items():
        b=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha,'exact reviewed source '+path)

def validate_index(index):
    require(index['run_id']==RUN and index['head_sha']==HEAD and index['conclusion']=='success','exact completed original run')
    a=index['artifacts']
    require(len(a)==2 and {x['name'] for x in a}==set(NAMES) and len({x['id'] for x in a})==2,'exact pre/final pair')
    for x in a:
        require(set(x)=={'id','name','digest','expired'} and type(x['id']) is int and x['id']>0 and x['expired'] is False
            and x['digest'].startswith('sha256:') and train.digest(x['digest'][7:]),'original artifact pin')
    return {x['name']:x for x in a}

def gate(plan):
    require(plan['contract']==CONTRACT and plan['run']==RUN and plan['head']==HEAD and type(plan['enabled']) is bool
            and plan['model_reexecution'] is False and plan['admission'] is False,'fixed independent audit scope')
    if not plan['enabled']:
        require(plan['index'] is None,'disabled without pins')
        return False
    validate_index(plan['index'])
    return True

def bf(x):
    return (x.astype('<u4')<<16).view('<f4')

def round_bf(x):
    v=np.ascontiguousarray(x,dtype='<f4').view('<u4')
    return ((v+np.uint32(0x7fff)+((v>>16)&1))>>16).astype('<u2')

def next_bits(x,direction,steps):
    # IEEE BF16 lattice step, independent integer-bit implementation.
    x=np.array(x,dtype='<u2',copy=True)
    require(np.isfinite(bf(x)).all() and np.isin(direction,(-1,1)).all(),'finite lattice input')
    for _ in range(steps):
        zero=(x&0x7fff)==0
        negative=(x&0x8000)!=0
        increment=negative==(direction<0)
        q=(x.astype(np.int64)+np.where(increment,1,-1)).astype('<u2')
        x=np.where(zero,np.where(direction>0,1,0x8001),q).astype('<u2')
    require(np.isfinite(bf(x)).all(),'finite lattice output')
    return x

def parse(raw,expected,hashes):
    require(8<=len(raw)<=64*1024**2,'bounded raw file')
    n=struct.unpack('<Q',raw[:8])[0]
    require(0<n<=min(len(raw)-8,1024**2),'bounded tensor header')
    def unique(pairs):
        d=dict(pairs);require(len(d)==len(pairs),'duplicate tensor JSON key');return d
    h=json.loads(raw[8:8+n],object_pairs_hook=unique);data=memoryview(raw)[8+n:]
    require(set(h)==set(expected)==set(hashes),'exact raw tensor inventory')
    result={};ranges=[]
    for k,(dtype,shape) in expected.items():
        q=h[k];require(set(q)=={'dtype','shape','data_offsets'} and q['dtype']==dtype and q['shape']==shape,'exact tensor ABI '+k)
        a,b=q['data_offsets'];npdtype,torchname=DT[dtype]
        require(type(a) is type(b) is int and 0<=a<b<=len(data) and b-a==np.dtype(npdtype).itemsize*math.prod(shape),'tensor range')
        v=data[a:b];th=hashlib.sha256(torchname.encode()+json.dumps(shape).encode());th.update(v)
        require(th.hexdigest()==hashes[k],'exact raw tensor hash '+k)
        x=np.frombuffer(v,dtype=npdtype).reshape(shape)
        require(np.isfinite(bf(x) if dtype=='BF16' else x).all(),'finite raw tensor')
        result[k]=x;ranges.append((a,b))
    pos=0
    for a,b in sorted(ranges):
        require(a==pos,'no gaps or overlap');pos=b
    require(pos==len(data),'no unbound trailing bytes')
    return result

def close(x,y):
    return type(x) in (float,int) and math.isfinite(x) and math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-12)

def norm(x,axis=None):
    return np.sqrt(np.sum(x*x,axis=axis,dtype=np.float64))

def inventory(cases):
    expected={}
    for c in cases:
        tag='step'+str(c['step']);shape=[1,len(c['prompt_tokens'])+1,3072]
        for target in ('positive','negative'):
            for part in ('native','delta','realized','gradient'):
                expected[f'{tag}.{target}.{part}']=('F32' if part=='delta' else 'BF16',shape)
            for arm in ARMS:
                for ulps in ULPS:expected[f'{tag}.{arm}.{ulps}.{target}']=('BF16',shape)
        expected[tag+'.coordinates']=('I64',[K]);expected[tag+'.descent_signs']=('I8',[K])
    return expected

def audit_case(c,t):
    tag='step'+str(c['step']);n=len(c['prompt_tokens']);base={}
    for target in ('positive','negative'):
        h,d,y,g=(t[f'{tag}.{target}.{p}'] for p in ('native','delta','realized','gradient'))
        calculated=np.where(d==0,h,round_bf(bf(h)+d))
        require(np.array_equal(calculated,y),'original BF16 native cast')
        h64,y64,g64=map(lambda z:bf(z).astype(np.float64),(h,y,g))
        require((norm(y64-h64,-1)<=norm(h64,-1)*.125+1e-12).all(),'original cap')
        base[target]=(h64,d,y,y64,g64)
    shared=all(np.array_equal(base['positive'][i][:,:n],base['negative'][i][:,:n]) for i in (0,1,3))
    require(type(c['shared_prompt_native_exact']) is bool and c['shared_prompt_native_exact']==shared,'shared prompt state flag')
    grad=base['positive'][4][0,:n].reshape(-1)
    require(np.count_nonzero(grad)>=K,'nonzero coordinate budget')
    ix=np.argsort(-np.abs(grad),kind='stable')[:K];signs=-np.sign(grad[ix]).astype(np.int8)
    require(np.array_equal(ix,t[tag+'.coordinates']) and np.array_equal(signs,t[tag+'.descent_signs']),'exact stable gradient coordinates')
    require([(r['arm'],r['ulps']) for r in c['rows']]==[(a,u) for a in ARMS for u in ULPS],'complete fixed grid')
    before={};rows=[]
    for r in c['rows']:
        a,u=r['arm'],r['ulps'];s=signs if a=='descent' else -signs if a=='ascent' else np.roll(signs,K//2+1)
        require(r['sign_agreement']==float(np.mean(s==signs)) and set(r['targets'])=={'positive','negative'},'fixed sign control')
        info={}
        for k in ('positive','negative'):
            h,d,y,y64,g=base[k];expected=y.copy();flat=expected.reshape(-1)
            flat[ix]=next_bits(flat[ix],s,u)
            q=t[f'{tag}.{a}.{u}.{k}']
            require(np.array_equal(q,expected),'exact representable coordinate candidate')
            q64=bf(q).astype(np.float64);disp=q64-y64;res=q64-h
            feasible=bool((norm(res,-1)<=norm(h,-1)*.125+1e-12).all())
            rec=r['targets'][k]
            require(set(rec)=={'cap_pass','changed','displacement_l2','realized_max','linear_prediction','loss_before','loss_after','loss_delta'}
                and rec['changed']==int(np.count_nonzero(disp))==K and rec['cap_pass'] is feasible
                and close(rec['displacement_l2'],float(norm(disp))) and close(rec['realized_max'],float(norm(res,-1).max()))
                and close(rec['linear_prediction'],float(np.sum(g*disp,dtype=np.float64))),'independent displacement/cap/dot arithmetic')
            v=rec['loss_before'];require(type(v) in (float,int) and math.isfinite(v) and v>=0,'finite native loss')
            require(before.setdefault(k,v)==v,'identical before loss in every arm')
            if feasible:
                w=rec['loss_after'];require(type(w) in (float,int) and math.isfinite(w) and w>=0 and rec['loss_delta']==w-v,'recorded loss arithmetic')
            else:require(rec['loss_after'] is None and rec['loss_delta'] is None,'cap blocked, no measured loss')
            info[k]={k2:rec[k2] for k2 in ('cap_pass','displacement_l2','linear_prediction','loss_delta')}
        delta=None if any(info[k]['loss_delta'] is None for k in info) else info['negative']['loss_delta']-info['positive']['loss_delta']
        rows.append(dict(arm=a,ulps=u,sign_agreement=r['sign_agreement'],targets=info,preference_margin_delta=delta))
    return dict(step=c['step'],row=c['row'],shared_prompt_native_exact=shared,baseline_loss=before,rows=rows)

def audit(folder,index,baseline,prior):
    check_sources();records=validate_index(index)
    def members(name,expected):
        a=records[name]
        with train.checked_zip(folder/f"github-actions-artifact-{a['id']}.zip",a['digest'][7:]) as z:
            require(set(z.namelist())==set(expected),'exact diagnostic ZIP members')
            return {k:z.read(k) for k in expected}
    pre=members(NAMES[0],('report.json','raw.safetensors'));fin=members(NAMES[1],('report.json','raw.safetensors','cold.json'))
    require(all(pre[k]==fin[k] for k in pre),'byte-exact pre/final')
    r=json.loads(fin['report.json']);raw=fin['raw.safetensors'];cold=json.loads(fin['cold.json'])
    require(cold==dict(cold_exact=True,report_sha256=train.sha(fin['report.json']),raw_sha256=train.sha(raw),actual=r,training_steps=0),'strict same-host cold receipt')
    with train.checked_zip(prior,PRIOR[16627136669]) as z:
        old=train.j(z,'report.json');c=train.j(z,'cold.json')
        require(c==dict(cold_exact=True,report_sha256=train.sha(z.read('report.json')),raw_sha256=train.sha(z.read('raw.safetensors')),retained_training_updates=0,actual=old),'pinned dev429 cold')
    b=train.baseline(baseline)
    require(r['contract']=='dev430-representable-residual-v1' and r['status']=='COMPLETED' and r['source']==old['source']==b['source']
        and r['k']==K and r['ulps']==list(ULPS) and r['arms']==list(ARMS) and r['original_evidence']=={str(k):v for k,v in PRIOR.items()}
        and r['raw_sha256']==train.sha(raw) and r['training_steps']==r['retained_training_updates']==0
        and all(r[k] is False for k in ('held_model_read','validation_model_read','semantic_gain_pass','admission','historical_cause_proven','matched_causal_interpretation_authorized')),'exact bounded diagnostic scope')
    env=r['environment'];require(env['capability']=='AVX2' and env['threads']==2 and env['interop_threads']==1 and env['profile']==train.ENV
        and env['torch']==b['source']['torch'] and env['runner'] and env['cpu_model'] and train.digest(env['config_sha256']),'actual CPU profile')
    cases=r['cases'];require([c['step'] for c in cases]==[1,16] and [c['step'] for c in old['cases']]==[1,16],'exact two fixed cases')
    for c,o in zip(cases,old['cases']):
        row,i=train.schedule()[c['step']-1];p,q=train.target(i,'a')
        require(c['row']==o['row']==row and c['positive']==o['positive']==p and c['negative']==o['negative']==q
            and c['incoming_state']==o['incoming_state'] and c['prompt_tokens']==o['prompt_tokens']==b['practice_tokens'][row],'exact practice inputs and incoming state')
    t=parse(raw,inventory(cases),r['raw_tensor_hashes'])
    summaries=[audit_case(c,t) for c in cases]
    return dict(contract=CONTRACT,status='COMPLETED',run=RUN,head=HEAD,report_sha256=train.sha(fin['report.json']),
        raw_sha256=train.sha(raw),cold_sha256=train.sha(fin['cold.json']),raw_tensors=len(t),grid_rows=18,
        measured_targets=sum(v['cap_pass'] for c in summaries for row in c['rows'] for v in row['targets'].values()),
        cases=summaries,strict_cold_exact=True,saved_evidence_only=True,model_reexecution=False,
        historical_cause_proven=False,semantic_gain_pass=False,admission=False)

def api(path):
    require(os.environ.get('GITHUB_REPOSITORY')==REPO and path.startswith('repos/'+REPO+'/'),'exact API scope')
    return subprocess.check_output(['gh','api',path])

def run(plan):
    require(gate(plan),'explicit activation required')
    idx=plan['index'];records=validate_index(idx)
    live=json.loads(api(f'repos/{REPO}/actions/runs/{RUN}'))
    require(live['id']==RUN and live['head_sha']==HEAD and live['status']=='completed' and live['conclusion']=='success','live original run')
    a=json.loads(api(f'repos/{REPO}/actions/runs/{RUN}/artifacts?per_page=100'))
    require(a['total_count']==len(a['artifacts'])==2,'complete live artifact set')
    found=validate_index(dict(run_id=RUN,head_sha=HEAD,conclusion='success',artifacts=[{k:v[k] for k in ('id','name','digest','expired')} for v in a['artifacts']]))
    require(records==found,'exact reviewed live index')
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        for id,digest in [(v['id'],v['digest'][7:]) for v in records.values()]+[(16522982341,train.BASE_ZIP),(16627136669,PRIOR[16627136669])]:
            p=folder/f'github-actions-artifact-{id}.zip'
            p.write_bytes(api(f'repos/{REPO}/actions/artifacts/{id}/zip'))
            with train.checked_zip(p,digest):pass
        result=audit(folder,idx,folder/'github-actions-artifact-16522982341.zip',folder/'github-actions-artifact-16627136669.zip')
        out=Path('independent-representable-audit');out.mkdir()
        (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        (out/'index.json').write_text(json.dumps(idx,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        print(json.dumps(result,sort_keys=True,allow_nan=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    check_sources();m=json.loads(PLAN.read_text())
    if a.check:print('enabled='+str(gate(m)).lower())
    else:run(m)
if __name__=='__main__':main()
