"""dev357: local weight-only refinement through frozen, pinned Theta-3B.
A new same-execution baseline; never substitutes historical dev352 parity.
"""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_trained_reference_retention as trained
import probe_theta_latent_competence_refinement as prior
import probe_theta_size_reconstruction as size

CONTRACT='dev357-theta3b-weight-only-refinement-v1'
STEPS=10
LR=.05
SEEDS={'validation':35701,'held':35702}
COUNTS=20
require=ref.require


def cohort(split):
    import torch
    require(split in SEEDS,'fresh split')
    rng=torch.Generator().manual_seed(SEEDS[split])
    y=torch.arange(10).repeat_interleave(COUNTS)
    x=torch.tensor(trained.PALETTE,dtype=torch.float32)[y,:,None,None].expand(-1,-1,16,16).clone()
    x+=torch.rand((len(y),1,1,1),generator=rng)*.12-.06
    x+=torch.randn(x.shape,generator=rng)*.08
    for i in range(len(y)):
        a,b=torch.randint(0,12,(2,),generator=rng).tolist()
        x[i,:,a:a+5,b:b+5]=torch.rand((3,1,1),generator=rng)
    order=torch.randperm(len(y),generator=rng)
    return x.clamp(0,1)[order],y[order]


def objective(raw,target,mask):
    import torch
    require(raw.shape==target.shape==mask.shape and mask.dtype==torch.bool
        and bool(mask.any()) and bool(torch.isfinite(raw).all()) and bool(torch.isfinite(target).all()),'weight objective ABI')
    a=raw.float()[mask];b=target.float()[mask]
    denom=b.square().sum()
    require(bool(torch.isfinite(denom)) and float(denom)>0,'nonzero original weight norm')
    return (a-b).square().sum()/denom


def decoder(pipe,state,signals):
    import torch
    from theta.windowing import Window,to_state_dict
    windows=pipe.prepare_state(state,signals)
    require(len(windows)==1,'fixed one-window source')
    w=windows[0]
    active=w.mask.any(-1).unsqueeze(-1).expand(2048,128).clone()
    require(0<int(active[:,0].sum())<2048,'active latent coordinates')
    def raw(z):
        require(z.shape==(2048,128) and z.dtype==torch.float32,'FP32 latent master')
        return pipe.model.decode(torch.stack([z]),torch.stack([w.pos]),
            signals={k:torch.stack([v]) for k,v in w.signals.items()},batch_size=1)[0]
    def material(z):
        return to_state_dict([Window(raw(z),w.mask,w.pos)],state,pipe.tokenizer)
    return raw,material,w.tokens,w.mask,active


def refine(raw,z0,target,mask,active):
    import torch
    require(z0.dtype==torch.float32 and active.shape==z0.shape,'latent optimizer ABI')
    z=z0.detach().clone().requires_grad_(True)
    optimizer=torch.optim.Adam([z],lr=LR)
    records=[]
    for i in range(STEPS):
        optimizer.zero_grad(set_to_none=True)
        loss=objective(raw(z),target,mask)
        grad,=torch.autograd.grad(loss,z)
        grad=torch.where(active,grad,0.)
        norm=float(grad.double().norm())
        require(bool(torch.isfinite(grad).all()) and norm>0,'finite nonzero weight gradient')
        before=z.detach().clone()
        z.grad=grad
        optimizer.step()
        with torch.no_grad():z[~active]=z0[~active]
        require(bool(torch.isfinite(z).all()) and torch.equal(z[~active],z0[~active]),'finite active-only latent')
        update=float((z.detach().double()-before.double()).norm())
        require(update>0,'nonzero realized update')
        records.append(dict(step=i+1,pre_loss=float(loss.detach()),gradient_norm=norm,
            update_norm=update,before_sha256=ref.vector_digest(before),after_sha256=ref.vector_digest(z)))
        print('step',i+1,records[-1]['pre_loss'],flush=True)
    return z.detach().clone(),records


def assess(model,split):
    import torch
    import torch.nn.functional as F
    x,y=cohort(split)
    with torch.no_grad():logits=model(x)
    require(logits.shape==(len(y),10) and bool(torch.isfinite(logits).all()),'native readout ABI')
    pred=logits.argmax(-1)
    return dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),
        output_sha256=ref.vector_digest(logits),predicted=pred.tolist(),labels=y.tolist(),
        correct=int((pred==y).sum()),rows=len(y),accuracy=int((pred==y).sum())/len(y),
        loss=float(F.cross_entropy(logits,y)))


def gates(results,initial_loss,refined_loss):
    def retained(row):
        o=row['original']['accuracy'];r=row['refined']['accuracy']
        return o>=.95 and r>=.90 and o-r<=.05+1e-12
    return dict(weight_improved=refined_loss<initial_loss,
        bounded_retention=all(retained(v) for v in results.values()),
        no_accuracy_regression=all(v['refined']['accuracy']>=v['initial']['accuracy'] for v in results.values()))


def setup(path,prior_dir,device,precision):
    import torch
    from theta.pipeline_weight_space import EncodedModel
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(357);torch.use_deterministic_algorithms(True)
    r,source,_,_,stored_lape=prior.dependency(prior_dir)
    spec=size.specification('3B');pipe=size.load(path,spec,device,precision)
    source_hash=ref.state_digest(source.state_dict());before=ref.state_digest(pipe.model.state_dict())
    require(source_hash==r['original_state_sha256'],'exact frozen trained original')
    signals,lape=trained.authentic_vectors(path)
    require(set(signals)==set(stored_lape) and all(torch.equal(v,stored_lape[k]) for k,v in signals.items()),'same authentic LAPE rows')
    enc=pipe.encode(source,lape=signals,batch_size=1)
    require(len(enc.latents)==1 and enc.latents[0].shape==(2048,128),'single latent')
    z0=enc.latents[0].detach().cpu().float().contiguous().clone()
    state=source.state_dict()
    raw,material,target,mask,active=decoder(pipe,state,signals)
    with torch.no_grad():
        public=pipe.decode(EncodedModel(latents=[z0],state_dict=state),lape=signals,batch_size=1).state_dict
        initial=material(z0)
    require(ref.state_digest(public)==ref.state_digest(initial),'exact same-execution public/differentiable parity')
    require(ref.state_digest(pipe.model.state_dict())==before,'frozen decoder')
    return pipe,before,source,source_hash,z0,initial,raw,material,target,mask,active,lape


def finish(pipe,before,source,source_hash,z0,initial,raw,material,target,mask,active,lape,z,out,device,precision):
    import torch
    require(torch.equal(z[~active],z0[~active]),'inactive coordinates unchanged')
    with torch.no_grad():
        decoded=material(z)
        a=float(objective(raw(z0),target,mask));b=float(objective(raw(z),target,mask))
    initial_model=trained.load_material(initial);refined_model=trained.load_material(decoded)
    results={s:{k:assess(m,s) for k,m in (('original',source),('initial',initial_model),('refined',refined_model))} for s in SEEDS}
    require(len({v['original']['input_sha256'] for v in results.values()})==2,'distinct fresh readout')
    require(ref.state_digest(source.state_dict())==source_hash and ref.state_digest(pipe.model.state_dict())==before
        and all(p.grad is None and not p.requires_grad for p in pipe.model.parameters()),'source and Theta immutable')
    files={n:discovery.sha(out/n) for n in ('initial.safetensors','initial-latent.safetensors','refined.safetensors','refined-latent.safetensors')}
    report=dict(contract=CONTRACT,status='COMPLETED',revision=size.specification('3B')['revision'],
        device=device,precision=precision,torch=torch.__version__,hip=torch.version.hip,cuda=torch.version.cuda,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),theta_parameters=sum(p.numel() for p in pipe.model.parameters()),
        theta_state_sha256=before,original_state_sha256=source_hash,initial_state_sha256=ref.state_digest(initial),
        refined_state_sha256=ref.state_digest(decoded),initial_latent_sha256=ref.vector_digest(z0),
        refined_latent_sha256=ref.vector_digest(z),active_latent_elements=int(active.sum()),lape=lape,
        initial_weight_objective=a,refined_weight_objective=b,results=results,gates=gates(results,a,b),
        material_sha256=files,source_and_theta_unchanged=True,original_training_data_used=False,
        historical_exact_parity_waived=False,synthetic_reference_only=True,admission=False,
        assimilation_pass=False,semantic_gain_pass=False)
    return report,decoded


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--device',required=True,choices=('cpu','cuda'))
    p.add_argument('--precision',required=True,choices=('bf16','fp32'))
    a=p.parse_args()
    import torch
    from safetensors.torch import save_file,load_file
    snap=discovery.read(a.snapshot_file)
    require(snap['variant']=='3B' and snap['revision']==size.specification('3B')['revision'],'prepared 3B source binding')
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    args=setup(Path(snap['path']),a.prior,a.device,a.precision)
    pipe,before,source,source_hash,z0,initial,raw,material,target,mask,active,lape=args
    if a.phase=='run':
        # No sample data is constructed or passed to the optimizer.
        z,steps=refine(raw,z0,target,mask,active)
        with torch.no_grad():decoded=material(z)
        for n,state in (('initial.safetensors',initial),('initial-latent.safetensors',{'z':z0}),
                       ('refined.safetensors',decoded),('refined-latent.safetensors',{'z':z})):
            save_file({k:v.detach().cpu().contiguous().clone() for k,v in state.items()},str(a.output/n))
        receipt=dict(contract=CONTRACT,training_steps=STEPS,lr=LR,steps=steps,
            weight_target_sha256=ref.vector_digest(target),weight_mask_sha256=ref.vector_digest(mask),
            material_sha256={n:discovery.sha(a.output/n) for n in ('initial.safetensors','initial-latent.safetensors','refined.safetensors','refined-latent.safetensors')},
            original_training_data_used=False)
        discovery.dump(a.output/'preheld.json',receipt)
        report,_=finish(*args,z,a.output,a.device,a.precision)
        report['preheld_sha256']=discovery.sha(a.output/'preheld.json');report['training_steps']=STEPS
        discovery.dump(a.output/'report.json',report)
    else:
        saved=discovery.read(a.output/'report.json');pre=discovery.read(a.output/'preheld.json')
        require(saved['contract']==CONTRACT and saved['preheld_sha256']==discovery.sha(a.output/'preheld.json'),'preheld pin')
        for n,h in pre['material_sha256'].items():require(discovery.sha(a.output/n)==h,'exact material file pin '+n)
        require(torch.equal(load_file(str(a.output/'initial-latent.safetensors'))['z'],z0)
            and ref.state_digest(load_file(str(a.output/'initial.safetensors')))==ref.state_digest(initial),'exact new cold initial baseline')
        z=load_file(str(a.output/'refined-latent.safetensors'))['z']
        actual,decoded=finish(*args,z,a.output,a.device,a.precision)
        require(ref.state_digest(load_file(str(a.output/'refined.safetensors')))==ref.state_digest(decoded),'saved refined decode exact')
        exact=all(saved[k]==v for k,v in actual.items())
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact new refinement baseline')


if __name__=='__main__':main()
