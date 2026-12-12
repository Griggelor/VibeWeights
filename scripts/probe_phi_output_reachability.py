"""dev432: local representable-target reachability, no fitted native suffix or retained updates."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
import probe_phi_representable_residual as direct
import probe_phi_native_loss_direction as fixed
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as train

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev432-output-reachability.json'
CONTRACT='dev432-output-reachability-v1'
PINS={'scripts/probe_phi_representable_residual.py':'9b8ff6863c265c20931b22a5a65f7a2cac16b0b7',
      'src/vibeweights/causal_instruction.py':'7681f1265fade4a15b8a610d1afaba1c083507b6',
      'src/vibeweights/native_cached_language.py':'165d3fc9dbffb680eb8f67cb076d82ab6172dfab'}
DIRECT_RUN=49013839473
DIRECT_HEAD='9dc0d90ca35e0f979365861196dcec21d02ef230'
RIDGE_REL=.001

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def gate(plan):
    require(plan['contract']==CONTRACT and plan['direct_run']==DIRECT_RUN and plan['direct_head']==DIRECT_HEAD
        and plan['ridge_relative']==RIDGE_REL and type(plan['qualified']) is bool
        and plan['retained_training_authorized'] is False and plan['admission'] is False,'fixed scope')
    if not plan['qualified']:
        require(plan['direct_final'] is None and plan['independent_audit'] is None,'disabled without evidence')
        return False
    for key in ('direct_final','independent_audit'):
        v=plan[key]
        require(set(v)=={'run','head','id','zip_sha256','name'} and type(v['run']) is int and v['run']>0
            and type(v['id']) is int and v['id']>0 and train.digest(v['zip_sha256'])
            and isinstance(v['head'],str) and len(v['head'])==40 and all(c in '0123456789abcdef' for c in v['head']),'exact artifact pin')
    d,a=plan['direct_final'],plan['independent_audit']
    require(d['run']==DIRECT_RUN and d['head']==DIRECT_HEAD and d['name']=='phi-representable-residual'
        and a['name']=='phi-independent-representable-residual-audit' and a['run']!=d['run'] and a['id']!=d['id'],'separate original and independent audit')
    return True

def check():
    for path,pin in PINS.items():
        raw=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin,'exact original source '+path)
    direct.check();p=core.read(PLAN)
    return p,gate(p)

def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: independent final dev431 audit required')
    direct.stage(folder)
    for k in ('direct_final','independent_audit'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json'
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            matches=[x for x in items if x['id']==v['id']]
            require(len(matches)==1 and matches[0]['name']==v['name'] and matches[0]['digest']=='sha256:'+v['zip_sha256'] and not matches[0]['expired'],'exact live API artifact')
        get_zip(v['id'],v['zip_sha256'],folder.parent/'reachability-evidence'/f"{k}.zip")

def dependencies(folder):
    p,enabled=check();require(enabled,'BLOCKED: exact independent dev431 qualification required')
    f=folder.parent/'reachability-evidence'
    require({x.name for x in f.iterdir()}=={'direct_final.zip','independent_audit.zip'},'exact staged evidence')
    with train.checked_zip(f/'direct_final.zip',p['direct_final']['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact original final members')
        report=z.read('report.json');raw=z.read('raw.safetensors');cold=z.read('cold.json');r=json.loads(report)
        require(json.loads(cold)==dict(cold_exact=True,report_sha256=train.sha(report),raw_sha256=train.sha(raw),actual=r,training_steps=0),'strict original cold')
    with train.checked_zip(f/'independent_audit.zip',p['independent_audit']['zip_sha256']) as z:
        require(set(z.namelist())=={'audit.json','index.json'},'exact independent audit members')
        a=train.j(z,'audit.json');idx=train.j(z,'index.json')
        require(a['contract']=='dev431-independent-representable-residual-audit-v1' and a['status']=='COMPLETED'
            and a['run']==DIRECT_RUN and a['head']==DIRECT_HEAD and a['report_sha256']==train.sha(report)
            and a['raw_sha256']==train.sha(raw) and a['cold_sha256']==train.sha(cold)
            and a['raw_tensors']==56 and a['grid_rows']==18 and a['strict_cold_exact']
            and a['saved_evidence_only'] and not a['model_reexecution'] and not a['admission'],'exact independent qualification')
        require(idx['run_id']==DIRECT_RUN and idx['head_sha']==DIRECT_HEAD and idx['conclusion']=='success'
            and any(v['id']==p['direct_final']['id'] and v['digest']=='sha256:'+p['direct_final']['zip_sha256'] and v['name']==p['direct_final']['name'] for v in idx['artifacts']),'audit binds original artifact')
    require(r['contract']==direct.CONTRACT and r['status']=='COMPLETED' and r['retained_training_updates']==0 and not r['admission'],'prior diagnostic scope')
    return p,r,raw

def fit_output(features,delta_goal):
    import torch
    require(features.ndim==2 and delta_goal.ndim==2 and features.shape[0]==delta_goal.shape[0]
        and features.dtype==delta_goal.dtype==torch.float32 and features.device==delta_goal.device
        and torch.isfinite(features).all() and torch.isfinite(delta_goal).all(),'fixed ridge ABI')
    h=features.double();g=delta_goal.double()
    gram=h@h.T
    ridge=RIDGE_REL*float(gram.diagonal().mean())
    require(math.isfinite(ridge) and ridge>0,'nondegenerate fixed ridge')
    w=(h.T@torch.linalg.solve(gram+ridge*torch.eye(len(h),dtype=torch.float64,device=h.device),g)).T.contiguous().float()
    require(torch.isfinite(w).all(),'finite projection displacement')
    return w,ridge

def capture(boundary,adapter,ids,target):
    import torch
    args=[];features=[]
    def inputs(_m,x):
        require(len(x)==2,'adapter input ABI')
        args.append(tuple(v.detach().contiguous().clone() for v in x))
    def feature(_m,x):
        require(len(x)==1,'projection input ABI')
        features.append(x[0].detach().contiguous().clone())
    a=adapter.register_forward_pre_hook(inputs);h=adapter.output.register_forward_pre_hook(feature)
    try: base=direct.capture(boundary,ids,target)
    finally:a.remove();h.remove()
    require(len(args)==len(features)==2 and all(torch.equal(x,y) for x,y in zip(*args))
        and torch.equal(*features) and torch.equal(args[0][1],base[0].float()),'exact gradient/no-grad adapter capture')
    with torch.no_grad(): replay=adapter(*args[0])
    require(torch.equal(replay,base[1]),'exact detached adapter replay')
    return base,args[0],features[0]

def relative(v,ref):
    require(float(ref.double().norm())>0,'nonzero intervention')
    return float((v.double()-ref.double()).norm()/ref.double().norm())

def evaluate_candidate(adapter,base,inputs,target,ix,prompt_len,raw,tag):
    import torch
    from vibeweights.native_cached_language import _native_residual
    h,d,y,g,f,loss=base
    with torch.no_grad(): delta=adapter(*inputs).contiguous()
    actual=torch.where(delta==0,h,(h.float()+delta).to(h.dtype))
    finite=bool(torch.isfinite(actual).all())
    cap=finite and bool(((actual.double()-h.double()).norm(dim=-1)<=h.double().norm(dim=-1)*f+1e-12).all())
    require(finite,'finite rounded adapter result')
    if cap:require(torch.equal(_native_residual(h,delta,f),actual),'native cast parity')
    raw[tag+'.delta']=delta;raw[tag+'.realized']=actual.contiguous()
    wanted=(target.double()-y.double()).reshape(-1);real=(actual.double()-y.double()).reshape(-1)
    require(int((wanted!=0).sum())==len(ix),'fixed target coordinates')
    selected=real[ix];wish=wanted[ix]
    return dict(cap_pass=cap,selected_exact=int((selected==wish).sum()),selected_direction=int((selected.sign()==wish.sign()).sum()),
        selected_changed=int((selected!=0).sum()),collateral_changed=int((real!=0).sum())-int((selected!=0).sum()),
        nonprompt_changed=int((actual[:,prompt_len:]!=y[:,prompt_len:]).sum()),
        relative_selected_error=relative(selected,wish),relative_full_error=relative(real,wanted),
        realized_displacement_l2=float(real.norm()),desired_displacement_l2=float(wanted.norm()),
        native_loss_measured=False)

def execute(a):
    plan,oldreport,oldraw=dependencies(a.materials)
    previous=direct.evidence(a.materials);review,_=direct.check()
    import torch
    from safetensors.torch import load_file,load,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1
        and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),'explicit same-host profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'] and info==previous['source']==oldreport['source'],'exact source and target ABI')
    args=old.model_args(model,info,logit_dtype(model,tok));historical_raw=load(oldraw)
    raw={};cases=[]
    for (step,row,pos,neg,material,history),oldcase in zip(fixed.case_inputs(a.materials,review,b,old),oldreport['cases']):
        adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==history['before']==oldcase['incoming_state'] and step==oldcase['step'] and row['id']==oldcase['row'],'exact fixed incoming state')
        ids=tuple(old.encode(tok,row['prompt']));require(list(ids)==b['practice_tokens'][row['id']]==oldcase['prompt_tokens'],'exact practice prompt')
        n=len(ids);tag=f'step{step}';boundary=NativeLocalTrainingBoundary(model,adapter,**args)
        cap={};comparisons={}
        for name,w in (('positive',pos),('negative',neg)):
            base,inputs,features=capture(boundary,adapter,ids,tuple(targets[w]))
            cap[name]=(base,inputs,features)
            for label,t in zip(('native','delta','realized','gradient'),base[:4]):
                key=f'{tag}.{name}.{label}';raw[key]=t
                comparisons[key]=torch.equal(t,historical_raw[key])
            raw[f'{tag}.{name}.source_input']=inputs[0];raw[f'{tag}.{name}.features']=features
        pbase,pinputs,ph=cap['positive'];nbase,ninputs,nh=cap['negative']
        shared=all(torch.equal(p[:,:n],q[:,:n]) for p,q in zip((*pbase[:3],*pinputs,ph),(*nbase[:3],*ninputs,nh)))
        # A distinct same-host diagnostic. No substitution into dev430 evidence.
        require(shared,'shared prompt prefix needed for one projection')
        ix,s=direct.coordinates(pbase[3],n);raw[tag+'.coordinates']=ix;raw[tag+'.descent_signs']=s
        historical_coordinates_exact=torch.equal(ix,historical_raw[tag+'.coordinates']) and torch.equal(s,historical_raw[tag+'.descent_signs'])
        w0=adapter.output.weight.detach().clone();raw[tag+'.original_output_weight']=w0
        with torch.no_grad(): unbounded=adapter.output(ph[:,:n])
        eligible=torch.equal(unbounded,pbase[1][:,:n]);rows=[]
        if eligible:
            for arm in direct.ARMS:
                signs=direct.signs_for(s,arm)
                for ulps in direct.ULPS:
                    dest={};feasible=True
                    for name,(base,inputs,features) in cap.items():
                        h,d,y,g,f,loss=base;q,stats=direct.perturb(h,y,ix,signs,ulps,f)
                        dest[name]=q;feasible &= stats['cap_pass'];raw[f'{tag}.{arm}.{ulps}.{name}.target']=q
                    rec=dict(arm=arm,ulps=ulps,direct_cap_pass=bool(feasible),fit_performed=False,targets={})
                    if feasible:
                        h,d,y,g,f,loss=pbase
                        goal=d[:,:n].clone().contiguous()
                        gf=goal.reshape(-1);target=dest['positive'][:,:n].float().reshape(-1);original=h[:,:n].float().reshape(-1)
                        gf[ix]=(target-original)[ix]
                        change=(goal-d[:,:n]).reshape(n,-1)
                        update,ridge=fit_output(ph[0,:n],change)
                        state=f'{tag}.{arm}.{ulps}'
                        raw[state+'.requested_goal']=goal;raw[state+'.weight_displacement']=update
                        try:
                            with torch.no_grad():adapter.output.weight.copy_(w0+update)
                            raw[state+'.fitted_output_weight']=adapter.output.weight.detach().clone()
                            rec.update(fit_performed=True,ridge=ridge,weight_change_l2=float((adapter.output.weight.detach().double()-w0.double()).norm()))
                            for name,(base,inputs,features) in cap.items():
                                rec['targets'][name]=evaluate_candidate(adapter,base,inputs,dest[name],ix,n,raw,state+'.'+name)
                        finally:
                            with torch.no_grad():adapter.output.weight.copy_(w0)
                        require(model_hash(adapter)==history['before'],'transient projection discarded')
                    rows.append(rec)
        require(model_hash(adapter)==history['before'],'original local state unchanged')
        cases.append(dict(step=step,row=row['id'],prompt_tokens=list(ids),incoming_state=history['before'],
            shared_prompt_exact=shared,original_unbounded_projection_exact=eligible,
            historical_raw_exact=comparisons,historical_coordinates_exact=historical_coordinates_exact,rows=rows))
        print('reachability case',step,'fit eligible',eligible,flush=True)
    require(model_hash(model)==info['state_sha256'],'original model unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors'
    save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,cases=cases,
        qualification_plan_sha256=core.sha(PLAN),ridge_relative=RIDGE_REL,raw_sha256=core.sha(f),
        raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},
        training_steps=0,retained_training_updates=0,all_projection_fits_discarded=True,fitted_native_suffix_measured=False,
        held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,historical_cause_proven=False))
def cold(a):
    f=a.output/'report.json';original=core.read(f)
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)/'cold';args=argparse.Namespace(**vars(a));args.output=dest
        execute(args);new=core.read(dest/'report.json');raw=core.sha(dest/'raw.safetensors')
        same=new==original and raw==core.sha(a.output/'raw.safetensors')
        core.dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=core.sha(f),raw_sha256=raw,actual=new,training_steps=0))
        require(same,'strict same-host exact cold')
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('check','stage','run','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':print('qualified='+str(check()[1]).lower())
    elif a.phase=='stage':stage(a.materials)
    elif a.phase=='run':execute(a)
    else:cold(a)
if __name__=='__main__':main()
