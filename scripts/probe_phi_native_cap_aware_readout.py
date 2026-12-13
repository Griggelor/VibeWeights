"""Prospective paired native BF16 cap-aware readout of immutable dev448 fits.
No new fit, optimizer, held/validation inference, retained update or admission.
"""
import argparse,hashlib,json,os,tempfile
from pathlib import Path
import numpy as np
import probe_phi_joint_multiprompt_fit as original
from probe_phi_joint_multiprompt_fit import old,dense,suffix,core,train,require
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev453-native-cap-aware-readout.json'
CONTRACT='dev453-native-cap-aware-readout-v1'
PINS={'scripts/probe_phi_joint_multiprompt_fit.py':'5793a591c54595d8db13cea01831dee3bb24a1ce','scripts/audit_phi_bf16_cap_repair.py':'897dd5c641cf94b9f9e005eeaaba525ad1eff943'}
ITERATIONS=20
KINDS=('original','repaired')
def rounded(h,d):
    import torch
    return torch.where(d==0,h,(h.float()+d).to(torch.bfloat16)).contiguous()
def feasible(h,q):
    import torch
    return torch.isfinite(q).all(dim=-1)&((q.double()-h.double()).norm(dim=-1)<=.125*h.double().norm(dim=-1)+1e-12)
def repair(h,d):
    import torch
    require(h.shape==d.shape and h.dtype==torch.bfloat16 and d.dtype==torch.float32 and torch.isfinite(h).all() and torch.isfinite(d).all(),'exact native repair ABI')
    q=rounded(h,d);safe=feasible(h,q);out=d.clone();scales=torch.ones(h.shape[:-1],dtype=torch.float64,device=h.device)
    if bool((~safe).any()):
        H=h[~safe];D=d[~safe].double();lo=torch.zeros(len(H),dtype=torch.float64,device=h.device);hi=torch.ones_like(lo)
        for _ in range(ITERATIONS):
            mid=(lo+hi)*.5;candidate=(D*mid[:,None]).float();ok=feasible(H,rounded(H,candidate))
            lo=torch.where(ok,mid,lo);hi=torch.where(ok,hi,mid)
        scales[~safe]=lo;out[~safe]=(D*lo[:,None]).float()
    z=rounded(h,out)
    require(bool(feasible(h,z).all()) and torch.equal(out[safe],d[safe]) and torch.equal(z[safe],q[safe]),'same physical cap and unchanged feasible rows')
    return out.contiguous(),z,scales,safe
def check_plan(p):
    require(set(p)=={'contract','qualified','original','audit','geometry','iterations','fraction','admission'} and p['contract']==CONTRACT and p['iterations']==ITERATIONS and p['fraction']==.125 and p['admission'] is False and type(p['qualified']) is bool,'fixed prospective plan')
    if not p['qualified']:
        require(p['original'] is p['audit'] is p['geometry'] is None,'disabled without evidence');return False
    for k,n in (('original','phi-joint-multiprompt-fit'),('audit','phi-independent-multiprompt-audit'),('geometry','phi-saved-bf16-cap-repair')):
        v=p[k];require(isinstance(v,dict) and set(v)=={'run','head','id','name','zip_sha256'} and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and isinstance(v['head'],str) and len(v['head'])==40 and all(c in '0123456789abcdef' for c in v['head']) and train.digest(v['zip_sha256']) and v['name']==n,'exact final original pin')
    require(p['original']['run']==49133968556 and p['original']['head']=='e806376cc95fc0fc0f37a27e7f7794d2a33b70f8' and p['geometry']['run']==49143235402 and p['geometry']['id']==16687918054 and p['geometry']['head']=='d811f05f75c56cdae374952db74fb7d2ea9274e7' and p['geometry']['zip_sha256']=='ec9359c2e28412e2d6d14822373f06979ba2d52f13747f7f9b000848d774dd89','fixed original and geometry runs')
    return True
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact helper '+path)
    original.split_rows();p=core.read(PLAN);return p,check_plan(p)
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: exact dev448/dev449 final evidence required')
    for k in ('original','audit','geometry'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            require(sum(x['id']==v['id'] and x['name']==v['name'] and x['digest']=='sha256:'+v['zip_sha256'] and not x['expired'] for x in items)==1,'exact original API artifact')
        get_zip(v['id'],v['zip_sha256'],folder/f'{k}.zip')
def dependencies(folder):
    from safetensors.torch import load
    from probe_native_bootstrap_comparison import tensor_hash
    p,enabled=check();require(enabled,'BLOCKED: exact final evidence')
    require({x.name for x in folder.iterdir()}=={'original.zip','audit.zip','geometry.zip'},'exact staged originals')
    with train.checked_zip(folder/'original.zip',p['original']['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact final original members')
        rb=z.read('report.json');raw=z.read('raw.safetensors');cb=z.read('cold.json');r=json.loads(rb)
        receipt=dict(report_sha256=train.sha(rb),raw_sha256=train.sha(raw),cold_sha256=train.sha(cb),tensor_count=len(r['raw_tensor_hashes']))
        require(r['raw_sha256']==receipt['raw_sha256'] and json.loads(cb)==dict(cold_exact=True,report_sha256=receipt['report_sha256'],raw_sha256=receipt['raw_sha256'],actual=r,training_steps=0),'strict original cold')
        arrays=load(raw);del raw
    require(r['contract']=='dev448-joint-multiprompt-fit-v1' and r['status']=='COMPLETED' and r['transient_fit_count']==4 and r['training_steps']==r['retained_training_updates']==0 and not r['admission'] and r['all_transient_states_discarded'] and set(arrays)==set(r['raw_tensor_hashes']) and len(arrays)==1339 and all(tensor_hash(v)==r['raw_tensor_hashes'][k] for k,v in arrays.items()),'exact complete original arrays')
    with train.checked_zip(folder/'audit.zip',p['audit']['zip_sha256']) as z:
        require(set(z.namelist())=={'audit.json'},'exact final audit members');a=train.j(z,'audit.json')
        require(a['contract']=='dev449-independent-multiprompt-audit-v1' and a['scope']=='final' and a['final']==receipt and a['raw_tensors']==1339 and a['full_adapter_state_reconstruction'] and a['counts']==dict(ce=16,construction_casts=8,full_state_hashes=5,projection_cap_pass=101,projection_checks=133,readouts=80,repeated_arrays=168,requested_exact=8,ridge=4,scale_exact=133) and not a['admission'],'exact independent final audit')
    with train.checked_zip(folder/'geometry.zip',p['geometry']['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json'},'geometry member');g=train.j(z,'report.json')
        require(g['contract']=='dev452-saved-bf16-cap-repair-v1' and g['original_report_sha256']==receipt['report_sha256'] and g['attempts']==g['repaired_pass']==133 and g['original_blocked']==32 and g['iterations']==ITERATIONS and g['fraction']==.125 and not g['native_model_reexecution'] and not g['admission'],'exact geometry readback')
    return r,arrays,receipt
def repair_hook(captured):
    def hook(_m,inputs,d):
        import torch
        require(len(inputs)==2 and inputs[1].dtype==torch.float32,'actual adapter target ABI')
        h=inputs[1].to(torch.bfloat16);require(torch.equal(h.float(),inputs[1]),'exact BF16 target')
        out,q,scales,safe=repair(h,d)
        captured.append((d.detach().clone(),out.detach().clone(),q.detach().clone(),scales.detach().clone(),safe.detach().clone()))
        return out
    return hook
def readout(zero,zb,adapter,boundary,ids,prefix,eos,raw,key,kind):
    import torch
    tokens=[];prefixes=[];reason=None;repairs=[]
    for i in range(2):
        base=prefix if i==0 else suffix.observe_loss(zb,zero,ids+tuple(tokens),(eos[0],))
        if i==1:suffix.save_capture(raw,key+'.second.base',base)
        tag=key+('.first' if i==0 else '.second');prefixes.append(list(ids+tuple(tokens)));calls=[]
        handle=adapter.register_forward_hook(repair_hook(calls)) if kind=='repaired' else None
        try:
            d,z,ok,H,p=original.observed_preflight(adapter,base)
            raw[tag+'.features']=H;raw[tag+'.projected']=p;raw[tag+'.delta']=d;raw[tag+'.realized']=z
            if kind=='repaired':
                require(len(calls)==1 and torch.equal(calls[0][1],d) and torch.equal(calls[0][2],z) and ok,'actual repaired preflight')
                incoming,out,q,scale,safe=calls[0];raw[tag+'.unrepaired_delta']=incoming;raw[tag+'.scale']=scale;raw[tag+'.safe']=safe.to(torch.int8)
                repairs.append(dict(rows=int(safe.numel()),changed=int((~safe).sum()),minimum_scale=float(scale.min())))
            if not ok:
                reason='first-cap' if i==0 else 'second-cap';break
            c=dense.measure_fit(boundary,adapter,ids+tuple(tokens),(eos[0],),base,d,z)
            if kind=='repaired':require(len(calls)==2 and all(torch.equal(x,y) for x,y in zip(calls[0],calls[1],strict=True)),'exact actual repeated repair')
            raw[tag+'.logits']=c['logits'];tokens.append(int(c['logits'][0].argmax()))
            if tokens[-1] in eos:break
        finally:
            if handle is not None:handle.remove()
    return dict(tokens=tokens,terminated=bool(tokens and tokens[-1] in eos),blocked_reason=reason,prefixes=prefixes,repairs=repairs)
def execute(a):
    import torch
    from safetensors.torch import save_file
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_same_host_sequence_fit import capture_repeat_exact
    old_report,arrays,receipt=dependencies(a.materials);source=old_report['source']
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(np.__version__=='2.3.5' and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()) and os.environ.get('OPENBLAS_NUM_THREADS')=='1','explicit profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE and b['source']==source,'exact source dependencies')
    m,t,info=load_candidate('phi',offline=True,expected=source);require(info==source,'exact frozen source')
    targets=old.task.target_tokens(t,info);require(targets==b['target_tokens']==old_report['targets'],'fixed label ABI')
    args=old.model_args(m,info,logit_dtype(m,t));zero=old.task.adapter(info['hidden_size']);initial=model_hash(zero);require(initial==b['initial_adapter_sha256']==old_report['initial_state'],'exact initial adapter')
    require(all(torch.equal(v,arrays['initial.'+k]) for k,v in zero.state_dict().items()),'all seven original initial tensors')
    zb=NativeLocalTrainingBoundary(m,zero,**args);fit,transfer=original.split_rows();rows=fit+transfer;ids={r['id']:tuple(old.encode(t,r['prompt'])) for r in rows}
    require({k:list(v) for k,v in ids.items()}==b['practice_tokens']==old_report['prompt_tokens'],'exact original practice tokens')
    raw={};pre={};comparisons={};w0=zero.output.weight.detach().clone()
    for k,v in zero.state_dict().items():raw['initial.'+k]=v.detach().contiguous().clone()
    for r in rows:
        k=r['id'];p=ids[k];base,H=dense.observe_features(zb,zero,p,(info['eos'][0],));again,G=dense.observe_features(zb,zero,p,(info['eos'][0],));require(capture_repeat_exact(base,H,again,G),'exact local repeated features')
        suffix.save_capture(raw,'readout.'+k+'.base',base);suffix.save_capture(raw,'readout.'+k+'.repeat',again);raw['readout.'+k+'.features']=H;raw['readout.'+k+'.features_repeat']=G;pre[k]=base
        comparisons[k]={v:torch.equal(base[v],arrays['readout.'+k+'.base.'+v]) for v in ('native','delta','original','actual','source','logits')};comparisons[k]['features']=torch.equal(H,arrays['readout.'+k+'.features'])
    baselines={r['id']:readout(zero,zb,zero,zb,ids[r['id']],pre[r['id']],info['eos'],raw,'baseline.'+r['id'],'original') for r in rows}
    results=[]
    for arm,prior_arm in zip(original.ARMS,old_report['arms'],strict=True):
        require(prior_arm['arm']==arm and prior_arm['eligible'],'exact eligible historical arm')
        key='fit.'+arm;adapter=old.task.adapter(info['hidden_size']);require(model_hash(adapter)==initial,'matched initial state')
        w=arrays[key+'.fitted_output_weight'];raw[key+'.fitted_output_weight']=w
        with torch.no_grad():adapter.output.weight.copy_(w)
        state=model_hash(adapter);require(state==prior_arm['fit_state_sha256'],'exact original fitted state');boundary=NativeLocalTrainingBoundary(m,adapter,**args)
        result=dict(arm=arm,fit_state_sha256=state,rows=[])
        for r,v in zip(rows,prior_arm['rows'],strict=True):
            k=r['id'];require(v['row']==k,'fixed original row order')
            controls={kind:readout(zero,zb,adapter,boundary,ids[k],pre[k],info['eos'],raw,key+'.'+kind+'.'+k,kind) for kind in KINDS}
            # For a common actual prefix, an already feasible original call must be exactly unchanged.
            same=0
            for i,suf in enumerate(('first','second')):
                c,u=controls['original'],controls['repaired'];prefix=i<len(c['prefixes']) and i<len(u['prefixes']) and c['prefixes'][i]==u['prefixes'][i]
                if not prefix:continue
                o=key+'.original.'+k+'.'+suf;q=key+'.repaired.'+k+'.'+suf
                require(torch.equal(raw[o+'.delta'],raw[q+'.unrepaired_delta']),'matched same-host unrepaired delta')
                if u['repairs'][i]['changed']==0:
                    require(o+'.logits' in raw and q+'.logits' in raw and all(torch.equal(raw[o+'.'+s],raw[q+'.'+s]) for s in ('delta','realized','logits','features','projected')),'exact unchanged feasible paired prefix')
                    same+=1
            sem=v['semantic_target'];assigned=v['assigned_fit_target'];result['rows'].append(dict(row=k,scope=v['scope'],semantic_target=sem,assigned_fit_target=assigned,controls=controls,semantic_exact={kind:original.classify(x['tokens'],sem,info['eos'],x['blocked_reason']) for kind,x in controls.items()},assigned_fit_exact={kind:None if assigned is None else original.classify(x['tokens'],assigned,info['eos'],x['blocked_reason']) for kind,x in controls.items()},historical_original_exact={k2:controls['original'][k2]==v['greedy'][k2] for k2 in v['greedy']},unchanged_common_prefixes=same))
        require(model_hash(adapter)==state,'exact immutable fitted state')
        with torch.no_grad():adapter.output.weight.copy_(w0)
        require(model_hash(adapter)==initial and model_hash(zero)==initial,'exact rollback');results.append(result);del adapter,boundary
    require(model_hash(m)==source['state_sha256'],'frozen source unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),torch=torch.__version__,numpy=np.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=source,environment=env,qualification_plan_sha256=core.sha(PLAN),original_receipt=receipt,raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},initial_state=initial,fit_ids=old_report['fit_ids'],readout_ids=old_report['readout_ids'],prompt_tokens=old_report['prompt_tokens'],targets=targets,historical_prompt_capture=comparisons,baseline=baselines,arms=results,fraction=.125,iterations=ITERATIONS,transient_fit_count=0,all_transient_states_discarded=True,training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False))
def cold(a):
    original_report=core.read(a.output/'report.json')
    with tempfile.TemporaryDirectory() as d:
        args=argparse.Namespace(**vars(a));args.output=Path(d)/'cold';execute(args);new=core.read(args.output/'report.json');raw=core.sha(args.output/'raw.safetensors')
        same=new==original_report and raw==core.sha(a.output/'raw.safetensors');core.dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=core.sha(a.output/'report.json'),raw_sha256=raw,actual=new,training_steps=0));require(same,'strict same-host exact cold')
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('check','stage','run','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':print('qualified='+str(check()[1]).lower())
    elif a.phase=='stage':stage(a.materials)
    elif a.phase=='run':execute(a)
    else:cold(a)
if __name__=='__main__':main()
