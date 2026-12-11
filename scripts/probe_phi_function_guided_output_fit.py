"""dev382: bounded function-guided output fit, no language or Theta training."""
import argparse
from pathlib import Path
import probe_theta3b_phi_reconstruction as old
import probe_theta3b_phi_scale_normalization as norm
import probe_phi_normalized_native_confirmation as full
import probe_phi_hybrid_native_pilot as pilot
abi=old.abi
ref=old.ref
discovery=old.discovery
require=old.require
CONTRACT='dev382-phi-function-guided-output-fit-v1'
CALIBRATION_SEEDS=tuple(range(38201,38209))
HELD_SEEDS=(38221,38222)
LENGTHS=(1,8,32)
LAMBDA=.001
CANDIDATES=('normalized','true-fit','corrupt-fit','exact-output','zero')
OUTPUT='output.weight'

def data(seed,length):
    import torch
    g=torch.Generator().manual_seed(seed)
    return torch.randn(2,length,3072,generator=g),torch.randn(2,length,3072,generator=g)

def source_states(prior,history,arm):
    from safetensors.torch import load_file
    p=full.PINS[arm]
    require(set(x.name for x in history.iterdir())==set(p)
        and all(discovery.sha(history/n)==h for n,h in p.items()),'exact historical dev373 artifact')
    r,c=old.pinned_report(history,p)
    require(r['contract']==norm.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and not r['diagnostic_gates']['normalized_relative_l2_at_most_half']
        and not r['source_rule_gate_pass'] and not r['admission'],'preserve failed absolute functional gate')
    s=abi.read_prior(prior)[arm+'.safetensors']
    d=abi.canonical(load_file(str(history/'normalized-reconstructed.safetensors')))
    require(ref.state_digest(s)==r['source_state_sha256'] and
        ref.state_digest(d)==r['result']['normalized']['reconstructed_state_sha256'],'exact source and decoded state')
    return s,d

def features(model,x,y):
    import torch
    captured=[]
    def hook(_m,args):
        require(len(args)==1,'native output feature contract')
        captured.append(args[0].detach().clone())
    h=model.output.register_forward_pre_hook(hook)
    try:
        with torch.inference_mode():delta=model(x,y)
    finally:h.remove()
    require(len(captured)==1 and captured[0].shape==(*x.shape[:2],64) and
        bool(torch.isfinite(captured[0]).all()),'actual native output feature')
    return captured[0],delta

def calibration(source,decoded):
    import torch
    original=old.native_model(source);candidate=old.native_model(decoded)
    h=[];target=[];receipts=[]
    for seed in CALIBRATION_SEEDS:
        x,y=data(seed,16)
        with torch.inference_mode():truth=original(x,y)
        f,out=features(candidate,x,y)
        h.append(f.reshape(-1,64));target.append(truth.reshape(-1,3072))
        receipts.append(dict(seed=seed,length=16,x=ref.vector_digest(x),y=ref.vector_digest(y),
            features=ref.vector_digest(f),target=ref.vector_digest(truth),candidate=ref.vector_digest(out)))
    return torch.cat(h),torch.cat(target),receipts

def fit_output(h,y,initial,corrupt=False):
    import torch
    require(h.ndim==2 and y.ndim==2 and h.shape[0]==y.shape[0] and h.shape[0]>=h.shape[1]
        and initial.shape==(y.shape[1],h.shape[1]) and all(bool(torch.isfinite(t).all()) for t in (h,y,initial)),
        'bounded finite ridge fit ABI')
    h,y,w=h.double(),y.double(),initial.double().T
    if corrupt:y=y.roll(y.shape[0]//2,dims=0)
    # One fixed closed-form fit centered at the decoded output, not iterative held tuning.
    ridge=LAMBDA*h.shape[0]; gram=h.T@h+ridge*torch.eye(h.shape[1],dtype=torch.float64)
    update=torch.linalg.solve(gram,h.T@(y-h@w))
    result=(w+update).T.float().contiguous()
    require(bool(torch.isfinite(result).all()),'finite fitted output')
    return result,dict(rows=h.shape[0],ridge=ridge,corrupt=corrupt,
        assigned_target_sha256=ref.vector_digest(y.float()),
        before_mse=float((h@w-y).square().mean()),
        after_mse=float((h@result.double().T-y).square().mean()),
        update_norm=float(update.norm()),gram_condition=float(torch.linalg.cond(gram)))

def make_state(decoded,w):
    return pilot.hybrid(decoded,{OUTPUT:w})

def fit(prior,history,arm,out):
    import torch
    from safetensors.torch import save_file
    torch.set_num_threads(2);torch.manual_seed(382);torch.use_deterministic_algorithms(True)
    source,decoded=source_states(prior,history,arm)
    out.mkdir(parents=True,exist_ok=False)
    h,y,receipts=calibration(source,decoded)
    require(h.shape==(256,64) and y.shape==(256,3072),'fixed training cohort')
    result={}
    for name,corrupt in (('true-fit',False),('corrupt-fit',True)):
        w,log=fit_output(h,y,decoded[OUTPUT],corrupt)
        state=make_state(decoded,w)
        path=out/(name+'.safetensors')
        save_file({k:t.contiguous().clone() for k,t in state.items()},str(path))
        result[name]=dict(fit=log,file_sha256=discovery.sha(path),state_sha256=ref.state_digest(state))
    require(result['true-fit']['state_sha256']!=result['corrupt-fit']['state_sha256'],'distinct matched controls')
    discovery.dump(out/'preheld.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,
        source_state_sha256=ref.state_digest(source),normalized_state_sha256=ref.state_digest(decoded),
        historical_pins=full.PINS[arm],calibration_seeds=list(CALIBRATION_SEEDS),
        calibration_receipts=receipts,features_sha256=ref.vector_digest(h),target_sha256=ref.vector_digest(y),
        fit_results=result,fit_calls=2,held_model_read=False,source_rule_gate_pass=False,admission=False))

def held(prior,history,material,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    torch.set_num_threads(2);torch.manual_seed(382);torch.use_deterministic_algorithms(True)
    source,decoded=source_states(prior,history,arm)
    p=discovery.read(material/'preheld.json')
    require(p['contract']==CONTRACT and p['status']=='COMPLETED' and p['arm']==arm
        and p['source_state_sha256']==ref.state_digest(source)
        and p['normalized_state_sha256']==ref.state_digest(decoded)
        and p['historical_pins']==full.PINS[arm] and p['calibration_seeds']==list(CALIBRATION_SEEDS)
        and p['fit_calls']==2 and not p['held_model_read'] and not p['admission'],'exact frozen preheld material')
    states={'original':source,'normalized':decoded,'exact-output':make_state(decoded,source[OUTPUT])}
    for name in ('true-fit','corrupt-fit'):
        f=material/(name+'.safetensors');r=p['fit_results'][name]
        require(discovery.sha(f)==r['file_sha256'],'exact frozen fitted file')
        s=abi.canonical(load_file(str(f)))
        require(ref.state_digest(s)==r['state_sha256'] and
            all(torch.equal(s[k],decoded[k]) for k in abi.ORDER if k!=OUTPUT),'output-only update')
        states[name]=s
    models={k:old.native_model(s) for k,s in states.items()}
    hashes={k:ref.state_digest(m.state_dict()) for k,m in models.items()}
    rows=[];raw={}
    require(not set(CALIBRATION_SEEDS)&set(HELD_SEEDS),'disjoint calibration and held')
    with torch.inference_mode():
        for seed in HELD_SEEDS:
            for n in LENGTHS:
                x,y=data(seed,n);vals={k:m(x,y) for k,m in models.items()}
                o=vals['original'];vals['zero']=torch.zeros_like(o)
                key=f'{seed}-{n}'
                for k,v in vals.items():raw[key+'-'+k]=v.detach().cpu().contiguous().clone()
                rows.append(dict(seed=seed,length=n,x=ref.vector_digest(x),y=ref.vector_digest(y),
                    original_sha256=ref.vector_digest(o),
                    arms={k:dict(delta_sha256=ref.vector_digest(vals[k]),**old.error(o,vals[k])) for k in CANDIDATES}))
    require(hashes=={k:ref.state_digest(m.state_dict()) for k,m in models.items()},'frozen evaluation material')
    f=out/'held-output.safetensors'
    if cold:
        stored=load_file(str(f));require(set(stored)==set(raw) and all(torch.equal(stored[k],v) for k,v in raw.items()),'exact cold held output')
    else:save_file(raw,str(f))
    informative=all(r['arms']['true-fit']['relative_l2'] is not None for r in rows)
    def better(k):return informative and all(r['arms']['true-fit']['relative_l2']<r['arms'][k]['relative_l2'] for r in rows)
    gates=dict(informative=informative,true_better_than_normalized=better('normalized'),
        true_better_than_corrupt=better('corrupt-fit'),true_better_than_zero=better('zero'),
        true_relative_l2_at_most_half=informative and all(r['arms']['true-fit']['relative_l2']<=.5 for r in rows))
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,preheld_sha256=discovery.sha(material/'preheld.json'),
        state_sha256=hashes,held_seeds=list(HELD_SEEDS),rows=rows,gates=gates,
        held_output_sha256=discovery.sha(f),held_output_state_sha256=ref.state_digest(raw),
        fit_calls=0,source_and_material_unchanged=True,original_training_data_used=False,
        synthetic_teacher_function_used_for_fit=True,theta_executed=False,language_model_executed=False,
        source_rule_gate_pass=False,semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('fit','held','cold'))
    for k in ('prior','history','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--arm',required=True,choices=old.ARMS)
    a=p.parse_args()
    require(all(v is not None for v in (a.prior,a.history,a.output)),'explicit paths')
    if a.phase=='fit':fit(a.prior,a.history,a.arm,a.output);return
    require(a.material is not None,'frozen preheld material required')
    if a.phase=='held':a.output.mkdir(parents=True,exist_ok=False)
    r=held(a.prior,a.history,a.material,a.arm,a.output,a.phase=='cold')
    if a.phase=='held':discovery.dump(a.output/'report.json',r)
    else:
        exact=r==discovery.read(a.output/'report.json')
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,fit_calls=0,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=r))
        require(exact,'exact cold held function')
if __name__=='__main__':main()
