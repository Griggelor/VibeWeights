"""Fixed direct representable BF16 residual diagnostic; no retained learning."""
import argparse, hashlib, json, math, os, tempfile
from pathlib import Path
from unittest.mock import patch
import probe_phi_native_loss_direction as prior
import audit_phi_fresh_matched_epoch as independent
import probe_phi_fresh_frozen_assessment as core

CONTRACT='dev430-representable-residual-v1'
ROOT=Path(__file__).resolve().parents[1]
PARENT='76927c1550b9332d75dd34fbf71b0e438da0cba7'
EVIDENCE={16632599104:'5cfdcb90aecbda92947eb07086be479039d6c0b038841f5bb3060d0883602cca',
          16628847861:'58d1adb8776089b13766af5606f5b460e83db12330d14fc971ef6af2c314c6c3',
          16627136669:'39bacec0783e4e346524316dfe7514cf7ec6b9319009f98a3852dbf8995607e7'}
ARMS=('descent','ascent','permuted')
ULPS=(1,4,16)
K=256

def require(ok,msg):
    if not ok: raise RuntimeError(msg)

def check():
    b=Path(prior.__file__).read_bytes()
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==PARENT,'immutable dev429')
    return prior.check()

def stage(folder):
    from stage_phi_frozen_assessment import get_zip
    prior.stage(folder)
    for i,digest in EVIDENCE.items():
        get_zip(i,digest,folder.parent/'diagnostic-evidence'/f'github-actions-artifact-{i}.zip')

def evidence(folder):
    p=folder.parent/'diagnostic-evidence'
    require({x.name for x in p.iterdir()}=={f'github-actions-artifact-{i}.zip' for i in EVIDENCE},'exact original diagnostic evidence')
    reports={}
    for i,digest in EVIDENCE.items():
        with independent.checked_zip(p/f'github-actions-artifact-{i}.zip',digest) as z:
            reports[i]=independent.j(z,'audit.json' if i==16632599104 else 'report.json')
            if i==16627136669:
                raw=z.read('report.json');r=reports[i];c=independent.j(z,'cold.json')
                require(c==dict(cold_exact=True,report_sha256=independent.sha(raw),raw_sha256=independent.sha(z.read('raw.safetensors')),retained_training_updates=0,actual=r),'strict exact dev429')
    a,p,d=(reports[i] for i in EVIDENCE)
    require(a['contract']=='dev427-independent-frozen-descriptive-audit-v1' and a['strict_cold_exact'] and not a['admission'],'exact prior independent assessment')
    require(p['contract']=='dev428-frozen-practice-diagnostic-v1' and p['cold_exact'] and p['complete_practice_rows']==16 and all(v['free_correct']==0 for v in p['results'].values()),'exact prior failed practice')
    require(d['contract']==prior.CONTRACT and [x['step'] for x in d['cases']]==[1,16] and d['all_transient_states_discarded'],'fixed original diagnostic cases')
    return d

def coordinates(gradient,prompt_len,k=K):
    import torch
    require(gradient.ndim==3 and gradient.shape[0]==1 and 0<prompt_len<=gradient.shape[1] and type(k) is int and k>0,'coordinate scope')
    flat=gradient[0,:prompt_len].float().reshape(-1)
    require(torch.isfinite(flat).all() and int((flat!=0).sum())>=k,'fixed nonzero coordinate budget')
    # Stable ties by ascending flattened coordinate. No targets/held outcomes
    # select the grid or coordinate count; only the current practice gradient.
    ix=torch.argsort(flat.abs(),descending=True,stable=True)[:k]
    signs=-flat[ix].sign().to(torch.int8)
    return ix,signs

def signs_for(signs,arm):
    require(arm in ARMS,'fixed arm')
    return signs if arm=='descent' else -signs if arm=='ascent' else signs.roll(shifts=len(signs)//2+1)

def perturb(h,y,ix,signs,steps,fraction):
    import torch
    require(h.shape==y.shape and h.dtype==y.dtype==torch.bfloat16 and h.is_contiguous() and y.is_contiguous()
            and ix.dtype==torch.int64 and ix.ndim==1 and len(ix)>0 and signs.shape==ix.shape
            and torch.unique(ix).numel()==len(ix) and int(ix.min())>=0 and int(ix.max())<y.numel()
            and bool(((signs==1)|(signs==-1)).all()) and steps in ULPS and 0<fraction<=.125,'representable intervention contract')
    q=y.clone();flat=q.reshape(-1);old=flat[ix].clone();new=old.clone()
    destination=torch.where(signs>0,torch.full_like(old,float('inf')),torch.full_like(old,float('-inf')))
    for _ in range(steps):new=torch.nextafter(new,destination)
    require(torch.isfinite(new).all() and bool((new!=old).all()),'representable finite nonzero changes')
    flat[ix]=new
    displacement=q.double()-y.double();residual=q.double()-h.double()
    cap=h.double().norm(dim=-1)*fraction
    require(int((displacement!=0).sum())==len(ix),'only explicit coordinates changed')
    allowed=bool((residual.norm(dim=-1)<=cap+1e-12).all())
    return q,dict(cap_pass=allowed,changed=len(ix),displacement_l2=float(displacement.norm()),realized_max=float(residual.norm(dim=-1).max()))

def capture(boundary,ids,target):
    import torch
    import vibeweights.native_local_training as m
    calls=[];original=m._NativeCastResidual.apply
    def observe(h,d,f):
        y=original(h,d,f);calls.append((h.detach().contiguous().clone(),d.detach().contiguous().clone(),y,f));return y
    x,t=boundary._sequence(ids,target)
    require(boundary._lock.acquire(blocking=False),'exact native lease')
    try:
        boundary._binding()
        with patch.object(m._NativeCastResidual,'apply',side_effect=observe):
            loss,realized=boundary._loss(x,t,len(ids),gradient=True)
        require(len(calls)==1,'exact observed native write')
        h,d,y,f=calls[0]
        g,=torch.autograd.grad(loss,(y,))
        require(g.shape==y.shape and g.dtype==y.dtype==h.dtype==torch.bfloat16 and d.dtype==torch.float32 and torch.isfinite(g).all(),'actual native downstream gradient')
        score=float(loss.detach());v=y.detach().contiguous().clone()
        with torch.no_grad(): ref,rr=boundary._loss(x,t,len(ids),gradient=False)
        require(score==float(ref) and realized==rr,'unmodified native forward parity')
        boundary._binding()
    finally:boundary._lock.release()
    return h,d,v,g.detach().contiguous().clone(),f,score

def measure(boundary,ids,target,base,candidate):
    import torch
    import vibeweights.native_local_training as m
    from vibeweights.native_cached_language import _native_residual
    h0,d0,y0,_,f0,_=base;calls=[]
    def intervention(h,d,f):
        y=_native_residual(h,d,f)
        require(f==f0 and torch.equal(h,h0) and torch.equal(d,d0) and torch.equal(y,y0),'exact same unmodified native boundary')
        calls.append(True)
        return candidate
    x,t=boundary._sequence(ids,target)
    require(boundary._lock.acquire(blocking=False),'exact native lease')
    try:
        boundary._binding()
        with patch.object(m,'_native_residual',side_effect=intervention):
            loss,realized=boundary._loss(x,t,len(ids),gradient=False)
        require(len(calls)==1 and math.isfinite(float(loss)),'one finite native intervention')
        boundary._binding()
    finally:boundary._lock.release()
    return float(loss),realized

def execute(a):
    review,_=check();previous=evidence(a.materials)
    import torch
    from safetensors.torch import load_file,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline diagnostic')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),'explicit same-host profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==independent.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    args=old.model_args(model,info,logit_dtype(model,tok));targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'] and previous['source']==info,'exact frozen source and target ABI')
    raw={};cases=[]
    for (step,row,pos,neg,material,historical),oldcase in zip(prior.case_inputs(a.materials,review,b,old),previous['cases']):
        adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==historical['before']==oldcase['incoming_state'] and step==oldcase['step'] and row['id']==oldcase['row'],'exact fixed incoming state')
        ids=tuple(old.encode(tok,row['prompt']));require(list(ids)==b['practice_tokens'][row['id']],'exact practice prompt')
        boundary=NativeLocalTrainingBoundary(model,adapter,**args)
        tag=f'step{step}';base={}
        for name,w in (('positive',pos),('negative',neg)):
            base[name]=capture(boundary,ids,tuple(targets[w]))
            for label,t in zip(('native','delta','realized','gradient'),base[name][:4]):raw[f'{tag}.{name}.{label}']=t
        ix,s=coordinates(base['positive'][3],len(ids));raw[tag+'.coordinates']=ix;raw[tag+'.descent_signs']=s
        rows=[]
        for arm in ARMS:
            signs=signs_for(s,arm)
            for steps in ULPS:
                record=dict(arm=arm,ulps=steps,sign_agreement=float((signs==s).float().mean()),targets={})
                for name,w in (('positive',pos),('negative',neg)):
                    h,d,y,g,f,loss0=base[name];candidate,stats=perturb(h,y,ix,signs,steps,f)
                    raw[f'{tag}.{arm}.{steps}.{name}']=candidate
                    dot=float((g.double()*(candidate.double()-y.double())).sum())
                    record['targets'][name]=dict(**stats,linear_prediction=dot,loss_before=loss0,loss_after=None,loss_delta=None)
                    if stats['cap_pass']:
                        loss,realized=measure(boundary,ids,tuple(targets[w]),base[name],candidate)
                        require(realized==stats['realized_max'],'actual cap-bound residual')
                        record['targets'][name].update(loss_after=loss,loss_delta=loss-loss0)
                rows.append(record)
        require(model_hash(adapter)==historical['before'],'no local update retained')
        cases.append(dict(step=step,row=row['id'],incoming_state=historical['before'],prompt_tokens=list(ids),positive=pos,negative=neg,
            shared_prompt_native_exact=all(torch.equal(base['positive'][i][:,:len(ids)],base['negative'][i][:,:len(ids)]) for i in (0,1,2)),
            rows=rows))
        print('fixed direct residual case',step,flush=True)
    require(model_hash(model)==info['state_sha256'],'frozen source')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors'
    save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,cases=cases,k=K,ulps=list(ULPS),arms=list(ARMS),
        original_evidence={str(k):v for k,v in EVIDENCE.items()},raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},
        training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,
        historical_cause_proven=False,matched_causal_interpretation_authorized=False))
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
    if a.phase=='check':check();print('qualified=true')
    elif a.phase=='stage':stage(a.materials)
    elif a.phase=='run':execute(a)
    else:cold(a)
if __name__=='__main__':main()
