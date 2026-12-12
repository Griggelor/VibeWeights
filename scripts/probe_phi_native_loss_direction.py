"""dev429 fixed signed finite-displacement diagnostic, no continuation material."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
from unittest.mock import patch
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as independent
CONTRACT='dev429-native-loss-direction-v1'
ROOT=Path(__file__).resolve().parents[1]
PINS={'src/vibeweights/native_local_training.py':'888ffb83b82525eaa2f25b3bb21be159fb486029',
      'src/vibeweights/native_cached_language.py':'165d3fc9dbffb680eb8f67cb076d82ab6172dfab',
      'src/vibeweights/causal_instruction.py':'7681f1265fade4a15b8a610d1afaba1c083507b6',
      'scripts/probe_phi_profile_matched_learning.py':'11ca86790f51c35eabe2f2bf71d19062b02db741'}
FACTORS=(-2.,-1.,-.25,0.,.25,.5,1.,2.,4.)
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def check():
    for path,pin in PINS.items():
        raw=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==pin,'exact original training and native cast source')
    g=core.gate();require(g is not None,'complete independent training evidence')
    return g
def direction_summary(rows):
    require([x['factor'] for x in rows]==list(FACTORS),'complete fixed signed factor grid')
    before=rows[FACTORS.index(0.)]['positive']['loss']
    require(all(math.isfinite(x['positive']['loss']) for x in rows),'finite objective')
    return dict(reference_loss=before,positive_descent_factors=[x['factor'] for x in rows if x['factor']>0 and x['positive']['loss']<before],
        negative_descent_factors=[x['factor'] for x in rows if x['factor']<0 and x['positive']['loss']<before],
        unchanged_factors=[x['factor'] for x in rows if x['positive']['loss']==before],
        original_factor_delta=rows[FACTORS.index(1.)]['positive']['loss']-before)
def stage(folder):
    from stage_phi_frozen_assessment import get_zip,live_index
    review,records=check();live_index(records)
    p=review['arms']['ce-a']['segments'][1]
    require(not folder.exists(),'fresh exact original folder');folder.mkdir()
    get_zip(p['id'],p['zip_sha256'],folder/f"github-actions-artifact-{p['id']}.zip")
def case_inputs(folder,review,b,old):
    p=review['arms']['ce-a']['segments'][1]
    path=folder/f"github-actions-artifact-{p['id']}.zip"
    require({x.name for x in folder.iterdir()}=={path.name},'exact original CE a second segment')
    with independent.checked_zip(path,p['zip_sha256']) as z:
        done=independent.j(z,'done.json')
        require(independent.sha(z.read('done.json'))==p['done_sha256']
            and done['source']==b['source'] and done['method']=='ce' and done['arm']=='a'
            and independent.check_steps(done['steps'],b,'ce','a',16)==review['arms']['ce-a']['final_state'],'exact original receipt chain')
        raw=z.read('step-15/state.safetensors');q=independent.j(z,'step-15/receipt.json')
        pin=p['states'][6]
        require(pin['step']==15 and independent.sha(raw)==pin['file_sha256'] and independent.state_hash(raw)==pin['state_sha256']
            and q['state_sha256']==pin['state_sha256'] and q['file_sha256']==pin['file_sha256']
            and q['steps']==done['steps'][:15] and done['steps'][15]['before']==pin['state_sha256'],'exact step15 incoming material')
        cases=[(1,None,done['steps'][0]),(16,raw,done['steps'][15])]
    schedule=old.schedule(old.task.cohort('practice'))
    out=[]
    for step,raw,receipt in cases:
        ep,row=schedule[step-1];pos,neg=old.targets(row,'a')
        require(ep==0 and receipt['row']==row['id'] and receipt['positive']==pos and receipt['negative']==neg,'exact fixed practice case')
        out.append((step,row,pos,neg,raw,receipt))
    return out
def measure(boundary,ids,target,tag,raw):
    import torch
    import vibeweights.native_local_training as boundary_module
    from vibeweights.native_cached_language import _native_residual
    calls=[]
    def observer(h,d,f):
        y=_native_residual(h,d,f)
        calls.append((h.detach().clone(),d.detach().clone(),y.detach().clone(),f))
        return y
    x,y=boundary._sequence(ids,target)
    require(boundary._lock.acquire(blocking=False),'exact native lease')
    try:
        boundary._binding()
        with patch.object(boundary_module,'_native_residual',observer):
            loss,realized=boundary._loss(x,y,len(ids),gradient=False)
        boundary._binding()
    finally:boundary._lock.release()
    require(len(calls)==1,'one actual residual observation')
    h,d,y,f=calls[0]
    require(h.dtype==y.dtype==torch.bfloat16 and d.dtype==torch.float32 and h.shape==d.shape==y.shape,'actual native BF16 cast')
    actual=y.double()-h.double();request=d.double()
    require(float(actual.norm(dim=-1).max())==realized,'exact realized native residual')
    for k,v in (('native',h),('delta',d),('realized',y)):raw[tag+'.'+k]=v.contiguous().cpu()
    return dict(loss=float(loss),realized_max=realized,requested_max=float(request.norm(dim=-1).max()),
        rounding_error_max=float((actual-request).norm(dim=-1).max()),components=h.numel(),
        changed=int((actual!=0).sum()),requested_nonzero=int((request!=0).sum()),
        suppressed=int(((request!=0)&(actual==0)).sum()),max_fraction=f)
def execute(a):
    review,_=check()
    import torch
    from safetensors.torch import load_file,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline diagnostic')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2
        and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),'explicit actual profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==independent.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    args=old.model_args(model,info,logit_dtype(model,tok));targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'],'exact target ABI')
    raw={};results=[]
    for step,row,pos,neg,material,historical in case_inputs(a.materials,review,b,old):
        tag=f'step{step}';adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==historical['before'],'exact original incoming state')
        ids=tuple(old.encode(tok,row['prompt']));require(list(ids)==b['practice_tokens'][row['id']],'exact original practice tokens')
        named=dict(adapter.named_parameters());before={k:v.detach().clone() for k,v in named.items()}
        boundary=NativeLocalTrainingBoundary(model,adapter,**args)
        calls=[];original=torch.autograd.grad
        def observer(*x,**kw):
            g=original(*x,**kw);calls.append(tuple(v.detach().clone() for v in g));return g
        with patch.object(torch.autograd,'grad',observer):
            gradient=boundary.inspect_gradient(ids,tuple(targets[pos]))
        require(len(calls)==1 and len(calls[0])==len(named) and model_hash(adapter)==historical['before'],'actual read-only gradient')
        grads=dict(zip(named,calls[0]));norm=math.sqrt(sum(float(g.double().square().sum()) for g in grads.values()))
        require(norm==gradient['gradient_norm'],'exact original gradient norm')
        scale=min(1.,old.task.CLIP/norm)
        reference=boundary.step(ids,tuple(targets[pos]),learning_rate=old.task.LR,max_grad_norm=old.task.CLIP)
        require(reference['gradient_norm']==norm and reference['clip_scale']==scale and reference['loss_before']==gradient['loss']
            and reference['residual_before']==gradient['residual'] and reference['source_parameters_updated']==0,'unobserved original reference parity')
        refstate=model_hash(adapter)
        with torch.no_grad():
            require(all(torch.equal(before[k].clone().add_(grads[k],alpha=-old.task.LR*scale),v) for k,v in named.items()),'exact actual reference update')
        for label,ts in (('before',before),('gradient',grads),('reference',{k:v.detach().clone() for k,v in named.items()})):
            raw.update({tag+'.'+label+'.'+k:v.contiguous().cpu() for k,v in ts.items()})
        rows=[]
        for i,factor in enumerate(FACTORS):
            with torch.no_grad():
                for k,v in named.items():
                    v.copy_(before[k]);v.add_(grads[k],alpha=-old.task.LR*scale*factor) if factor!=0 else None
            state=model_hash(adapter)
            p=measure(boundary,ids,tuple(targets[pos]),f'{tag}.factor{i}.positive',raw)
            n=measure(boundary,ids,tuple(targets[neg]),f'{tag}.factor{i}.negative',raw)
            require(model_hash(adapter)==state,'no mutation during native measurement')
            if factor==0:require(state==historical['before'] and p['loss']==reference['loss_before'] and p['realized_max']==reference['residual_before'],'zero displacement parity')
            if factor==1:require(state==refstate and p['loss']==reference['loss_after'] and p['realized_max']==reference['residual_after'],'original factor exact unobserved parity')
            rows.append(dict(factor=factor,alpha=-old.task.LR*scale*factor,state_sha256=state,positive=p,negative=n,preference_margin=n['loss']-p['loss']))
        with torch.no_grad():
            for k,v in named.items():v.copy_(before[k])
        require(model_hash(adapter)==historical['before'],'all transient perturbations discarded')
        results.append(dict(step=step,row=row['id'],prompt_tokens=list(ids),positive=pos,negative=neg,incoming_state=historical['before'],
            historical_receipt=historical['receipt'],actual_gradient=gradient,actual_reference=reference,actual_reference_state=refstate,
            historical_reference_exact=reference==historical['receipt'] and refstate==historical['after'],
            rows=rows,summary=direction_summary(rows)))
        print('diagnostic case',step,flush=True)
    require(model_hash(model)==info['state_sha256'],'frozen source')
    env=dict(cpu_model=next(l.split(':',1)[1].strip()
        for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        profile=old.profile.PROFILE,capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),
        config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False)
    f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',environment=env,source=info,cases=results,
        audit_sha256=core.sha(core.AUDIT),index_sha256=core.sha(core.INDEX),raw_sha256=core.sha(f),
        raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},
        transient_reference_updates=2,transient_factor_states=18,retained_training_updates=0,
        all_transient_states_discarded=True,validation_model_read=False,held_model_read=False,
        historical_cause_proven=False,matched_causal_interpretation_authorized=False,semantic_gain_pass=False,admission=False))
def cold(a):
    f=a.output/'report.json';old=core.read(f)
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)/'cold';args=argparse.Namespace(**vars(a));args.output=dest
        execute(args);new=core.read(dest/'report.json')
        same=new==old and core.sha(dest/'raw.safetensors')==core.sha(a.output/'raw.safetensors')
        core.dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=core.sha(f),raw_sha256=core.sha(dest/'raw.safetensors'),retained_training_updates=0,actual=new))
        require(same,'strict same-host diagnostic cold')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','stage','run','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':check();print('qualified=true');return
    if a.phase=='stage':stage(a.materials);return
    if a.phase=='run':execute(a)
    else:cold(a)
if __name__=='__main__':main()
