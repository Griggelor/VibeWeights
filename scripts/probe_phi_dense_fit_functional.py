"""Fixed dense saved-target output projection fit, actual native and greedy evaluation."""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
import numpy as np
import probe_phi_complete_sequence_objective as seq
import probe_phi_saved_fit_functional as suffix
import probe_phi_representable_residual as direct
import probe_phi_native_loss_direction as fixed
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as train
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev442-dense-fit-functional.json'
CONTRACT='dev442-dense-fit-functional-v1'
RIDGE=.001
FEATURE=dict(run=49026120618,head='7143fa3b50fb478bddb51906a56b21584d791b34',id=16640259285,zip_sha256='4edd2bae81d02a440eaefc6ae509cf8c23c1ceecad36fc03ef20eb2d459b2e68',name='phi-output-reachability')
PINS={'scripts/probe_phi_complete_sequence_objective.py':'e06b45c3c76c61c2aa8bb2584255bf342a6c448d','evidence/v08-dev441-complete-sequence-objective.json':'1e36ac2785165265a0d7f3ee89fe8fdfd7657ae7'}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact helper and prior plan '+path)
    p=core.read(PLAN);_,enabled=seq.check()
    require(p==dict(contract=CONTRACT,feature=FEATURE,ridge_relative=RIDGE,qualified=True,retained_training_authorized=False,admission=False) and enabled,'fixed original qualification')
    return p,True
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    check();seq.stage(folder);v=FEATURE
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
        require(run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed original feature run')
        fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
        require(any(x['id']==v['id'] and x['name']==v['name'] and x['digest']=='sha256:'+v['zip_sha256'] and not x['expired'] for x in items),'exact feature artifact')
    get_zip(v['id'],v['zip_sha256'],folder.parent/'dense-evidence'/'feature.zip')
def dependencies(folder):
    check();r,raw=seq.dependencies(folder)
    with train.checked_zip(folder.parent/'dense-evidence'/'feature.zip',FEATURE['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact feature members')
        o=train.j(z,'report.json');b=z.read('raw.safetensors')
        require(train.j(z,'cold.json')==dict(cold_exact=True,report_sha256=train.sha(z.read('report.json')),raw_sha256=train.sha(b),actual=o,training_steps=0),'exact feature cold')
        require(o['contract']=='dev432-output-reachability-v1' and o['source']==r['source'] and o['training_steps']==o['retained_training_updates']==0 and not o['admission'],'exact frozen feature scope')
    return r,raw,o,b
def fit(features,w0,h,y,d,q):
    """FP64 ridge using all saved feature rows, unchanged goal on nonintervened coordinates."""
    require(features.ndim==2 and w0.shape==(h.shape[-1],features.shape[-1]) and h.shape==y.shape==d.shape==q.shape and h.shape==(len(features),w0.shape[0]),'dense ridge ABI')
    require(all(np.isfinite(v).all() for v in (features,w0,h,y,d,q)),'finite fit inputs')
    H=features.astype(np.float64);pred=H@w0.astype(np.float64).T
    goal=np.where(q!=y,q.astype(np.float64)-h.astype(np.float64),d.astype(np.float64))
    gram=H@H.T;ridge=RIDGE*float(np.diag(gram).mean())
    require(math.isfinite(ridge) and ridge>0,'nondegenerate fixed ridge')
    update=(H.T@np.linalg.solve(gram+ridge*np.eye(len(H)),goal-pred)).T.astype(np.float32)
    w=(w0+update).astype(np.float32);require(np.isfinite(w).all(),'finite fitted weights')
    return w,update,ridge,goal.astype(np.float32)
def observe_features(boundary,adapter,ids,target):
    f=[];hook=adapter.output.register_forward_pre_hook(lambda m,x:f.append(x[0].detach().contiguous().clone()))
    try:c=suffix.observe_loss(boundary,adapter,ids,target)
    finally:hook.remove()
    require(len(f)==1,'one actual output projection feature capture')
    return c,f[0]
def preflight(adapter,base):
    import torch
    with torch.no_grad():delta=adapter(base['source'],base['native'].float()).contiguous()
    q=torch.where(delta==0,base['native'],(base['native'].float()+delta).to(torch.bfloat16)).contiguous()
    return delta,q,suffix.cap(base['native'],q,base['fraction'])
def measure_fit(boundary,adapter,ids,target,base,d,q):
    import torch
    c=suffix.observe_loss(boundary,adapter,ids,target,expected=(base['native'],d,q))
    require(torch.equal(c['source'],base['source']) and torch.equal(c['actual'],q),'exact actual fit boundary')
    return c
def displacement_metrics(y,target,actual,n):
    import torch
    wanted=target.double()-y.double();real=actual.double()-y.double();m=wanted!=0
    wn=float(wanted.norm());rn=float(real.norm());require(wn>0,'nonzero fixed target')
    return dict(relative_full_error=float((real-wanted).norm())/wn,cosine=float((real*wanted).sum())/(wn*rn) if rn else None,
        selected_direction_fraction=float((real[m].sign()==wanted[m].sign()).double().mean()),selected_exact_fraction=float((real[m]==wanted[m]).double().mean()),
        nonprompt_changed=int((real[:,n:]!=0).sum()))
def execute(a):
    import torch
    from safetensors.torch import load_file,load,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    r,rb,o,ob=dependencies(a.materials);review,_=direct.check();previous=direct.evidence(a.materials)
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(np.__version__=='2.3.5' and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()) and os.environ.get('OPENBLAS_NUM_THREADS')=='1','explicit profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'] and info==previous['source']==r['source']==o['source'],'exact source and target ABI')
    args=old.model_args(model,info,logit_dtype(model,tok));saved=load(rb);features=load(ob);del rb,ob
    raw={};cases=[]
    for (step,row,pos,neg,material,history),oc,fc in zip(fixed.case_inputs(a.materials,review,b,old),r['cases'],o['cases']):
        adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==history['before']==oc['incoming_state']==fc['incoming_state'] and step==oc['step']==fc['step'] and row['id']==oc['row']==fc['row'],'exact fixed incoming state')
        ids=tuple(old.encode(tok,row['prompt']));target=tuple(targets[pos]);n=len(ids);tag=f'step{step}'
        require(list(ids)==b['practice_tokens'][row['id']]==oc['prompt_tokens']==fc['prompt_tokens'] and list(target)==oc['target_tokens'] and len(target)==2 and target[1] in info['eos'],'exact fixed prompt/target')
        boundary=NativeLocalTrainingBoundary(model,adapter,**args);base,H=observe_features(boundary,adapter,ids,target);prefix,pH=observe_features(boundary,adapter,ids,target[:1])
        suffix.save_capture(raw,tag+'.base',base);suffix.save_capture(raw,tag+'.prefix_base',prefix);raw[tag+'.features']=H;raw[tag+'.prefix_features']=pH
        w0=adapter.output.weight.detach().clone();raw[tag+'.original_output_weight']=w0
        comparisons={k:torch.equal(base[k],saved[tag+'.base.'+k]) for k in ('native','delta','actual','source','logits')}
        comparisons.update(feature_exact=torch.equal(H,features[tag+'.positive.features']),weight_exact=torch.equal(w0,features[tag+'.original_output_weight']))
        eligible=all(comparisons[k] for k in ('native','actual','source','logits','feature_exact','weight_exact')) and base['loss']==oc['baseline_loss']
        rival=oc['fixed_rival'];rows=[]
        if eligible:
            require([(v['objective'],v['arm'],v['fraction']) for v in oc['rows']]==[(ob,arm,f) for ob in ('first-token-ce','fixed-rival-gap') for arm in seq.ARMS for f in seq.FRACTIONS],'complete fixed original grid')
            for rec in oc['rows']:
                obj,arm,fr=rec['objective'],rec['arm'],rec['fraction'];key=f'{tag}.{obj}.{arm}.{int(100*fr)}';q=saved[key+'.candidate']
                require(rec['intervention']['cap_pass'] and suffix.cap(base['native'],q,base['fraction']),'exact original feasible target')
                w,update,ridge,goal=fit(H[0].numpy(),w0.numpy(),base['native'][0].float().numpy(),base['actual'][0].float().numpy(),base['delta'][0].numpy(),q[0].float().numpy())
                raw[key+'.weight_displacement']=torch.from_numpy(update.copy());raw[key+'.fitted_output_weight']=torch.from_numpy(w.copy());raw[key+'.requested_goal']=torch.from_numpy(goal.copy())
                try:
                    with torch.no_grad():adapter.output.weight.copy_(torch.from_numpy(w))
                    fit_hash=model_hash(adapter);d,z,cap=preflight(adapter,base);raw[key+'.fitted.delta']=d;raw[key+'.fitted.realized']=z
                    m=displacement_metrics(base['actual'],q,z,n);m.update(cap_pass=cap,ridge=ridge,weight_change_l2=float((adapter.output.weight.detach().double()-w0.double()).norm()))
                    measurement=None;greedy=dict(tokens=[],terminated=False,exact_target=False,blocked_reason=None)
                    if cap:
                        c=measure_fit(boundary,adapter,ids,target,base,d,z);raw[key+'.fitted.logits']=c['logits']
                        measurement=seq.sequence_metrics(c['logits'],target,rival);measurement.update(complete_continuation_loss=c['loss'],loss_delta=c['loss']-base['loss'])
                    pd,pz,pcap=preflight(adapter,prefix);raw[key+'.prefix.delta']=pd;raw[key+'.prefix.realized']=pz
                    if pcap:
                        first=measure_fit(boundary,adapter,ids,target[:1],prefix,pd,pz);raw[key+'.greedy.first.logits']=first['logits'];token=int(first['logits'][0].argmax());greedy['tokens']=[token];greedy['terminated']=token in info['eos']
                        if token!=target[0]:greedy['blocked_reason']='wrong-first-token'
                        elif not cap:greedy['blocked_reason']='second-cap'
                        else:
                            second=measure_fit(boundary,adapter,ids+(token,),target[1:],base,d,z);raw[key+'.greedy.second.logits']=second['logits']
                            require(torch.equal(second['logits'][0],c['logits'][1]),'exact actual second-prefix logit parity')
                            greedy['tokens'].append(int(second['logits'][0].argmax()));greedy['terminated']=greedy['tokens'][-1] in info['eos'];greedy['exact_target']=greedy['tokens']==list(target) and greedy['terminated']
                    else:greedy['blocked_reason']='first-cap'
                    require(model_hash(adapter)==fit_hash,'exact transient fitted state')
                finally:
                    with torch.no_grad():adapter.output.weight.copy_(w0)
                require(model_hash(adapter)==history['before'],'transient fit discarded')
                rows.append(dict(objective=obj,arm=arm,fraction=fr,fit_state_sha256=fit_hash,reachability=m,measurement=measurement,greedy=greedy,original_direct_measurement=rec['measurement']))
        require(model_hash(adapter)==history['before'],'original local state unchanged')
        cases.append(dict(step=step,row=row['id'],incoming_state=history['before'],prompt_tokens=list(ids),target_tokens=list(target),fixed_rival=rival,baseline=seq.sequence_metrics(base['logits'],target,rival),baseline_loss=base['loss'],historical_comparison=comparisons,eligible=eligible,rows=rows))
        print('dense fit case',step,'eligible',eligible,'rows',len(rows),flush=True)
    require(model_hash(model)==info['state_sha256'],'original model unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,numpy=np.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,cases=cases,qualification_plan_sha256=core.sha(PLAN),raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},ridge_relative=RIDGE,complete_fixed_grid=all(c['eligible'] and len(c['rows'])==18 for c in cases),transient_fit_count=sum(len(c['rows']) for c in cases),training_steps=0,retained_training_updates=0,all_transient_states_discarded=True,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,historical_cause_proven=False))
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
