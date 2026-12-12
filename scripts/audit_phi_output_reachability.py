"""Independent saved-array audit of dev432, no torch/model/scorer execution."""
import argparse,hashlib,json,math,os,struct,subprocess,tempfile
from pathlib import Path
import numpy as np
import audit_phi_fresh_matched_epoch as train
import audit_phi_representable_residual as lattice

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev433-output-reachability-audit.json'
RUN=49026120618
HEAD='7143fa3b50fb478bddb51906a56b21584d791b34'
REPO='Griggelor/VibeWeights'
CONTRACT='dev433-independent-output-reachability-audit-v1'
PINS={'scripts/probe_phi_output_reachability.py':'eeef60df2b884d481280c9d4fec13db513d8ff67',
      'evidence/v08-dev432-output-reachability.json':'4ead41d83ea3d297ce30fd7008788702955560a6',
      'scripts/audit_phi_representable_residual.py':'6a6498c630aacacfdadad8626c6c0fbca1937df1',
      'scripts/audit_phi_fresh_matched_epoch.py':'6c65f1a799f0ceb0d221aa416bbbc84a3d7a9869'}
NAMES=('phi-output-reachability-pre-cold','phi-output-reachability')
ARMS=('descent','ascent','permuted')
ULPS=(1,4,16)
DIRECT_ID=16635561894
DIRECT_SHA='bdc87f35771076243b0df4f4017f440f94066402aae8287d5f8795963f5aacc6'
SEGMENT_ID=16613518138
SEGMENT_SHA='d8a7fe95a50a595843eb30db3a5740b58659318f935c30487f1352c22ab08cb5'
STATE15='4d794bfa87a185ec97c2ca109244b28e736a4d4d53af001b0d9cb1c0765c23fe'
STATE15_FILE='095155674d118b61531fe83b9334e7f6ad7b8d0f835eaea2256f51a32088afd4'
K=256;DIM=3072;WIDTH=64;CAP=.125;RIDGE=.001
require=lattice.require
close=lattice.close
bf=lattice.bf
norm=lattice.norm

def sources():
    for path,pin in PINS.items():
        raw=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin,'exact original/auditor source '+path)

def index_records(idx):
    require(isinstance(idx,dict) and idx['run_id']==RUN and idx['head_sha']==HEAD and idx['conclusion']=='success','exact completed original run')
    a=idx['artifacts']
    require(len(a)==2 and {x['name'] for x in a}==set(NAMES) and len({x['id'] for x in a})==2,'exact pre/final pair')
    for x in a:
        require(set(x)=={'id','name','digest','expired'} and type(x['id']) is int and x['id']>0 and x['expired'] is False
            and x['digest'].startswith('sha256:') and train.digest(x['digest'][7:]),'original artifact pin')
    return {x['name']:x for x in a}

def gate(p):
    require(p['contract']==CONTRACT and p['run']==RUN and p['head']==HEAD and type(p['enabled']) is bool
        and p['model_reexecution'] is False and p['admission'] is False,'fixed audit scope')
    if not p['enabled']:
        require(p['index'] is None,'disabled without pins');return False
    index_records(p['index']);return True

def read_arrays(raw,expected,hashes=None):
    require(8<=len(raw)<=128*1024**2,'bounded raw file')
    n=struct.unpack('<Q',raw[:8])[0]
    require(0<n<=min(len(raw)-8,1024**2),'bounded tensor header')
    def unique(pairs):
        d=dict(pairs);require(len(d)==len(pairs),'duplicate tensor JSON key');return d
    hdr=json.loads(raw[8:8+n],object_pairs_hook=unique);data=memoryview(raw)[8+n:]
    require(set(hdr)==set(expected) and (hashes is None or set(hashes)==set(expected)),'exact tensor inventory')
    result={};ranges=[]
    for k,(dtype,shape) in expected.items():
        q=hdr[k];require(set(q)=={'dtype','shape','data_offsets'} and q['dtype']==dtype and q['shape']==shape,'exact tensor ABI '+k)
        a,b=q['data_offsets'];npdtype,torchname=lattice.DT[dtype]
        require(type(a) is type(b) is int and 0<=a<b<=len(data) and b-a==np.dtype(npdtype).itemsize*math.prod(shape),'tensor range')
        v=data[a:b]
        if hashes is not None:
            th=hashlib.sha256(torchname.encode()+json.dumps(shape).encode());th.update(v)
            require(th.hexdigest()==hashes[k],'exact raw tensor hash '+k)
        x=np.frombuffer(v,dtype=npdtype).reshape(shape)
        require(np.isfinite(bf(x) if dtype=='BF16' else x).all(),'finite tensor')
        result[k]=x;ranges.append((a,b))
    pos=0
    for a,b in sorted(ranges):
        require(a==pos,'no gaps or overlap');pos=b
    require(pos==len(data),'no unbound trailing bytes')
    return result

def inventory(cases):
    expected={}
    for c in cases:
        tag='step'+str(c['step']);n=len(c['prompt_tokens']);shape=[1,n+1,DIM]
        for k in ('positive','negative'):
            for part in ('native','delta','realized','gradient','source_input'):
                expected[f'{tag}.{k}.{part}']=('F32' if part in ('delta','source_input') else 'BF16',shape)
            expected[f'{tag}.{k}.features']=('F32',[1,n+1,WIDTH])
        expected[tag+'.coordinates']=('I64',[K]);expected[tag+'.descent_signs']=('I8',[K])
        expected[tag+'.original_output_weight']=('F32',[DIM,WIDTH])
        for r in c['rows']:
            prefix=f"{tag}.{r['arm']}.{r['ulps']}"
            for k in ('positive','negative'):
                expected[prefix+'.'+k+'.target']=('BF16',shape)
            if r['fit_performed']:
                expected[prefix+'.requested_goal']=('F32',[1,n,DIM])
                expected[prefix+'.weight_displacement']=expected[prefix+'.fitted_output_weight']=('F32',[DIM,WIDTH])
                for k in ('positive','negative'):
                    expected[prefix+'.'+k+'.delta']=('F32',shape)
                    expected[prefix+'.'+k+'.realized']=('BF16',shape)
    return expected

def fp32_projection(features,weight,h):
    # Independent high-precision reference, not a byte-exact PyTorch GEMM replay.
    d=(features.astype(np.float64)@weight.astype(np.float64).T).astype(np.float32)
    n=norm(d.astype(np.float64),-1)[...,None]
    cap=norm(h,-1)[...,None]*CAP
    return (d.astype(np.float64)*np.minimum(1.,cap/np.maximum(n,1e-12))).astype(np.float32)

def projection_check(actual,features,weight,h):
    expected=fp32_projection(features,weight,h)
    err=float(norm(actual.astype(np.float64)-expected.astype(np.float64)))
    rel=err/max(float(norm(expected.astype(np.float64))),1e-12)
    require(np.allclose(actual,expected,rtol=3e-5,atol=2e-7) and rel<=3e-5,'independent approximate capped output projection')
    return rel

def solve_ridge(h,g):
    h=h.astype(np.float64);g=g.astype(np.float64);gram=h@h.T
    ridge=RIDGE*float(np.diag(gram).mean())
    require(math.isfinite(ridge) and ridge>0,'nondegenerate fixed ridge')
    w=(h.T@np.linalg.solve(gram+ridge*np.eye(len(h)),g)).T.astype(np.float32)
    return w,ridge

def candidate(h,y,ix,signs,steps):
    q=y.copy();flat=q.reshape(-1);flat[ix]=lattice.next_bits(flat[ix],signs,steps)
    h64=bf(h).astype(np.float64);q64=bf(q).astype(np.float64)
    require(np.count_nonzero(q64-bf(y).astype(np.float64))==len(ix),'exact coordinate intervention')
    return q,bool((norm(q64-h64,-1)<=norm(h64,-1)*CAP+1e-12).all())

def metrics(h,y,desired,actual,ix,n):
    y64=bf(y).astype(np.float64);a=bf(actual).astype(np.float64);h=bf(h).astype(np.float64)
    wanted=(bf(desired).astype(np.float64)-y64).reshape(-1);real=(a-y64).reshape(-1)
    w=wanted[ix];s=real[ix];require(np.count_nonzero(wanted)==len(ix),'exact desired coordinates')
    return dict(cap_pass=bool((norm(a-h,-1)<=norm(h,-1)*CAP+1e-12).all()),
        selected_exact=int(np.count_nonzero(s==w)),selected_direction=int(np.count_nonzero(np.sign(s)==np.sign(w))),
        selected_changed=int(np.count_nonzero(s)),collateral_changed=int(np.count_nonzero(real)-np.count_nonzero(s)),
        nonprompt_changed=int(np.count_nonzero(a[:,n:]-y64[:,n:])),
        relative_selected_error=float(norm(s-w)/norm(w)),relative_full_error=float(norm(real-wanted)/norm(wanted)),
        realized_displacement_l2=float(norm(real)),desired_displacement_l2=float(norm(wanted)),native_loss_measured=False)

def audit_case(c,t,old,w_original):
    tag='step'+str(c['step']);n=len(c['prompt_tokens']);base={}
    require(np.array_equal(w_original,t[tag+'.original_output_weight']),'exact original output weight')
    hist={};base_errors={}
    for k in ('positive','negative'):
        h,d,y,g,s,f=(t[f'{tag}.{k}.{p}'] for p in ('native','delta','realized','gradient','source_input','features'))
        require(np.array_equal(y,np.where(d==0,h,lattice.round_bf(bf(h)+d))),'exact native BF16 cast')
        h64=bf(h).astype(np.float64);require((norm(bf(y).astype(np.float64)-h64,-1)<=norm(h64,-1)*CAP+1e-12).all(),'original physical cap')
        base_errors[k]=projection_check(d,f,w_original,h64)
        for part,v in zip(('native','delta','realized','gradient'),(h,d,y,g)):
            key=f'{tag}.{k}.{part}';hist[key]=bool(np.array_equal(v,old[key]))
        base[k]=(h,d,y,g,s,f)
    shared=all(np.array_equal(base['positive'][i][:,:n],base['negative'][i][:,:n]) for i in (0,1,2,4,5))
    require(shared and c['shared_prompt_exact'] is True and hist==c['historical_raw_exact'],'exact shared prompt and original raw comparison')
    h,d,y,g,s,f=base['positive'];grad=bf(g)[0,:n].reshape(-1)
    require(np.count_nonzero(grad)>=K,'nonzero coordinate budget')
    ix=np.argsort(-np.abs(grad),kind='stable')[:K];signs=-np.sign(grad[ix]).astype(np.int8)
    require(np.array_equal(ix,t[tag+'.coordinates']) and np.array_equal(signs,t[tag+'.descent_signs']),'exact coordinate selection')
    historic=bool(np.array_equal(ix,old[tag+'.coordinates']) and np.array_equal(signs,old[tag+'.descent_signs']))
    require(historic==c['historical_coordinates_exact'],'historical coordinate comparison')
    eligible=c['original_unbounded_projection_exact'];require(type(eligible) is bool,'eligibility receipt')
    require([(r['arm'],r['ulps']) for r in c['rows']]==([(a,u) for a in ARMS for u in ULPS] if eligible else []),'complete grid or explicitly ineligible')
    rows=[]
    for r in c['rows']:
        a,u=r['arm'],r['ulps'];sg=signs if a=='descent' else -signs if a=='ascent' else np.roll(signs,K//2+1)
        key=f'{tag}.{a}.{u}';dest={};feasible=True
        for k,(hn,dn,yn,gn,sn,fn) in base.items():
            dest[k],ok=candidate(hn,yn,ix,sg,u);feasible &= ok
            require(np.array_equal(dest[k],t[key+'.'+k+'.target']),'exact direct target')
        require(r['direct_cap_pass'] is feasible and r['fit_performed'] is feasible,'fixed no-fit on cap violation')
        summary=dict(arm=a,ulps=u,direct_cap_pass=feasible,fit_performed=feasible,targets={})
        if feasible:
            goal=d[:,:n].copy();flat=goal.reshape(-1)
            flat[ix]=(bf(dest['positive'][:,:n]).reshape(-1)-bf(h[:,:n]).reshape(-1))[ix]
            require(np.array_equal(goal,t[key+'.requested_goal']),'exact sparse requested goal')
            expected,ridge=solve_ridge(f[0,:n],(goal-d[:,:n]).reshape(n,DIM))
            update=t[key+'.weight_displacement'];w=t[key+'.fitted_output_weight']
            rel=float(norm((update-expected).astype(np.float64)))/max(float(norm(expected.astype(np.float64))),1e-12)
            require(close(r['ridge'],ridge) and rel<=3e-5 and np.allclose(update,expected,atol=2e-7,rtol=3e-5),'independent ridge solve')
            require(np.array_equal(w,(w_original+update).astype(np.float32)) and close(r['weight_change_l2'],float(norm(w.astype(np.float64)-w_original.astype(np.float64)))),'exact transient weight update')
            require(set(r['targets'])=={'positive','negative'},'both fitted target measurements')
            summary['ridge_relative_error']=rel
            for k,(hn,dn,yn,gn,sn,fn) in base.items():
                delta=t[key+'.'+k+'.delta'];actual=t[key+'.'+k+'.realized']
                err=projection_check(delta,fn,w,bf(hn).astype(np.float64))
                require(np.array_equal(actual,np.where(delta==0,hn,lattice.round_bf(bf(hn)+delta))),'exact fitted native BF16 cast')
                calc=metrics(hn,yn,dest[k],actual,ix,n);rec=r['targets'][k]
                require(set(calc)==set(rec) and all(close(rec[v],x) if type(x) is float else rec[v]==x for v,x in calc.items()),'independent reachability metrics')
                summary['targets'][k]=dict(**calc,approximate_projection_relative_error=err)
        else:require(not r['targets'],'no fitted measurements when cap blocked')
        rows.append(summary)
    return dict(step=c['step'],row=c['row'],original_unbounded_projection_exact_reported=eligible,
        historical_raw_exact=hist,historical_coordinates_exact=historic,baseline_projection_relative_errors=base_errors,rows=rows)

def audit(folder,idx):
    sources();records=index_records(idx)
    def members(name,expected):
        a=records[name]
        with train.checked_zip(folder/f"github-actions-artifact-{a['id']}.zip",a['digest'][7:]) as z:
            require(set(z.namelist())==set(expected),'exact diagnostic ZIP members')
            return {k:z.read(k) for k in expected}
    pre=members(NAMES[0],('report.json','raw.safetensors'));fin=members(NAMES[1],('report.json','raw.safetensors','cold.json'))
    require(all(pre[k]==fin[k] for k in pre),'byte-exact pre/final')
    r=json.loads(fin['report.json']);raw=fin['raw.safetensors']
    require(json.loads(fin['cold.json'])==dict(cold_exact=True,report_sha256=train.sha(fin['report.json']),raw_sha256=train.sha(raw),actual=r,training_steps=0),'strict same-host cold')
    with train.checked_zip(folder/f'github-actions-artifact-{DIRECT_ID}.zip',DIRECT_SHA) as z:
        old=train.j(z,'report.json');oldraw=z.read('raw.safetensors')
        require(train.j(z,'cold.json')==dict(cold_exact=True,report_sha256=train.sha(z.read('report.json')),raw_sha256=train.sha(oldraw),actual=old,training_steps=0),'exact prior cold')
    baseline=train.baseline(folder/'github-actions-artifact-16522982341.zip')
    with train.checked_zip(folder/f'github-actions-artifact-{SEGMENT_ID}.zip',SEGMENT_SHA) as z:
        material=z.read('step-15/state.safetensors')
        require(train.sha(material)==STATE15_FILE and train.state_hash(material)==STATE15,'exact original step15 state')
    weight15=read_arrays(material,{k:('F32',v) for k,v in train.LAYOUT.items()})['output.weight']
    plan=ROOT/'evidence/v08-dev432-output-reachability.json'
    require(r['contract']=='dev432-output-reachability-v1' and r['status']=='COMPLETED' and r['source']==old['source']==baseline['source']
        and r['qualification_plan_sha256']==train.file_sha(plan) and r['ridge_relative']==RIDGE and r['raw_sha256']==train.sha(raw)
        and r['training_steps']==r['retained_training_updates']==0 and r['all_projection_fits_discarded']
        and all(r[k] is False for k in ('fitted_native_suffix_measured','held_model_read','validation_model_read','semantic_gain_pass','admission','historical_cause_proven')),'exact bounded diagnostic scope')
    env=r['environment'];require(env['capability']=='AVX2' and env['threads']==2 and env['interop_threads']==1 and env['profile']==train.ENV
        and env['torch']==baseline['source']['torch'] and env['runner'] and env['cpu_model'] and train.digest(env['config_sha256']),'actual CPU profile')
    cases=r['cases'];require([c['step'] for c in cases]==[1,16] and [c['step'] for c in old['cases']]==[1,16],'exact fixed cases')
    for c,o in zip(cases,old['cases']):
        row,_=train.schedule()[c['step']-1];state=baseline['initial_adapter_sha256'] if c['step']==1 else STATE15
        require(c['row']==o['row']==row and c['incoming_state']==o['incoming_state']==state
            and c['prompt_tokens']==o['prompt_tokens']==baseline['practice_tokens'][row],'exact practice inputs and incoming state')
    t=read_arrays(raw,inventory(cases),r['raw_tensor_hashes'])
    ot=lattice.parse(oldraw,lattice.inventory(old['cases']),old['raw_tensor_hashes'])
    summaries=[audit_case(c,t,ot,np.zeros((DIM,WIDTH),dtype=np.float32) if c['step']==1 else weight15) for c in cases]
    return dict(contract=CONTRACT,status='COMPLETED',run=RUN,head=HEAD,report_sha256=train.sha(fin['report.json']),
        raw_sha256=train.sha(raw),cold_sha256=train.sha(fin['cold.json']),raw_tensors=len(t),
        fit_count=sum(row['fit_performed'] for c in summaries for row in c['rows']),cases=summaries,strict_cold_exact=True,
        saved_evidence_only=True,approximate_output_projection_replay=True,unbounded_eligibility_exact_recomputed=False,
        model_reexecution=False,fitted_native_suffix_measured=False,historical_cause_proven=False,semantic_gain_pass=False,admission=False)

def api(path):
    require(os.environ.get('GITHUB_REPOSITORY')==REPO and path.startswith('repos/'+REPO+'/'),'exact API scope')
    return subprocess.check_output(['gh','api',path])

def run(plan):
    require(gate(plan),'explicit activation required');idx=plan['index'];records=index_records(idx)
    live=json.loads(api(f'repos/{REPO}/actions/runs/{RUN}'))
    require(live['id']==RUN and live['head_sha']==HEAD and live['status']=='completed' and live['conclusion']=='success','exact live original run')
    a=json.loads(api(f'repos/{REPO}/actions/runs/{RUN}/artifacts?per_page=100'))
    require(a['total_count']==len(a['artifacts'])==2,'complete live artifact set')
    found=index_records(dict(run_id=RUN,head_sha=HEAD,conclusion='success',artifacts=[{k:v[k] for k in ('id','name','digest','expired')} for v in a['artifacts']]))
    require(records==found,'exact reviewed live index')
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        for id,digest in [(v['id'],v['digest'][7:]) for v in records.values()]+[(16522982341,train.BASE_ZIP),(DIRECT_ID,DIRECT_SHA),(SEGMENT_ID,SEGMENT_SHA)]:
            p=folder/f'github-actions-artifact-{id}.zip'
            p.write_bytes(api(f'repos/{REPO}/actions/artifacts/{id}/zip'))
            with train.checked_zip(p,digest):pass
        result=audit(folder,idx)
        out=Path('independent-output-reachability-audit');out.mkdir()
        (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        (out/'index.json').write_text(json.dumps(idx,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        print(json.dumps(result,sort_keys=True,allow_nan=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    sources();m=json.loads(PLAN.read_text())
    if a.check:print('enabled='+str(gate(m)).lower())
    else:run(m)
if __name__=='__main__':main()
