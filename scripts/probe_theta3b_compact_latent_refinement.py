"""dev361: explicit compact-window Theta-3B weight-only refinement.
Not full-window parity, not a waiver of dev353/354/357.
"""
import argparse
import os
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_trained_reference_retention as trained
import probe_theta_latent_competence_refinement as prior
import probe_theta_size_reconstruction as size
import probe_theta3b_fresh_retention as fresh
import probe_theta3b_weight_refinement as optimize

CONTRACT='dev361-theta3b-compact-weight-refinement-v1'
COHORT={'validation':dict(seed=36101,noise=.08,brightness=.12,occlusion=5),
        'held':dict(seed=36102,noise=.10,brightness=.16,occlusion=6)}
PER_CLASS=30
require=ref.require


def compact_window(window):
    import torch
    from theta.windowing import Window
    rows=window.mask.any(-1)
    n=int(rows.sum())
    require(rows.ndim==1 and 0<n<=256 and n<rows.numel()
        and bool(rows[:n].all()) and not bool(rows[n:].any()),'bounded contiguous valid prefix')
    require(all(v.shape[0]==rows.numel() for v in window.signals.values()),'window signal row ABI')
    compact=Window(window.tokens[:n],window.mask[:n],window.pos[:n],
        {k:v[:n] for k,v in window.signals.items()})
    require(int(compact.mask.sum())==int(window.mask.sum()),'exact valid weight count')
    return compact


def data(split):
    import torch
    require(split in COHORT,'fresh split')
    c=COHORT[split];rng=torch.Generator().manual_seed(c['seed'])
    y=torch.arange(10).repeat_interleave(PER_CLASS)
    x=torch.tensor(trained.PALETTE,dtype=torch.float32)[y,:,None,None].expand(-1,-1,16,16).clone()
    x+=torch.rand((len(y),1,1,1),generator=rng)*c['brightness']-c['brightness']/2
    x+=torch.randn(x.shape,generator=rng)*c['noise']
    o=c['occlusion']
    for i in range(len(y)):
        a,b=torch.randint(0,17-o,(2,),generator=rng).tolist()
        x[i,:,a:a+o,b:b+o]=torch.rand((3,1,1),generator=rng)
    order=torch.randperm(len(y),generator=rng)
    return x.clamp(0,1)[order],y[order]


def material_state(state):
    return {k:v.detach().cpu().contiguous().clone() for k,v in state.items()}


def setup(path,prior_dir,full_dir):
    import torch
    from theta.windowing import Window,to_state_dict
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(361);torch.use_deterministic_algorithms(True)
    r,source,_,_,stored_lape=prior.dependency(prior_dir)
    source_hash=ref.state_digest(source.state_dict())
    full,full_receipt=fresh.dependency(full_dir,'3B',source_hash)
    spec=size.specification('3B');pipe=size.load(path,spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    signals,lape=trained.authentic_vectors(path)
    require(set(signals)==set(stored_lape) and all(torch.equal(v,stored_lape[k]) for k,v in signals.items()),'authentic exact LAPE')
    source_state=source.state_dict()
    windows=pipe.prepare_state(source_state,signals)
    require(len(windows)==1,'single source window')
    full_rows=windows[0].tokens.shape[0]
    w=compact_window(windows[0]);n=w.tokens.shape[0]
    with torch.no_grad():
        encoded=pipe.model.encode([w.tokens],[w.pos],signals=[w.signals],batch_size=1)
    require(len(encoded)==1 and encoded[0].shape==(n,128) and bool(torch.isfinite(encoded[0]).all()),'compact native latent ABI')
    z0=encoded[0].detach().cpu().float().contiguous().clone()
    def raw(z):
        require(z.shape==z0.shape and z.dtype==torch.float32,'compact FP32 latent master')
        return pipe.model.decode(z.unsqueeze(0),w.pos.unsqueeze(0),
            signals={k:v.unsqueeze(0) for k,v in w.signals.items()},batch_size=1)[0]
    def material(z):
        return to_state_dict([Window(raw(z),w.mask,w.pos)],source_state,pipe.tokenizer)
    with torch.no_grad():initial=material_state(material(z0))
    trained.load_material(initial)
    # No claim of compact/full equivalence; the historical full candidate is a separate control.
    return dict(pipe=pipe,before=before,source=source,source_hash=source_hash,full=full,
        full_receipt=full_receipt,z0=z0,initial=initial,raw=raw,material=material,
        target=w.tokens,mask=w.mask,active=torch.ones_like(z0,dtype=torch.bool),
        full_rows=full_rows,compact_rows=n,lape=lape)


def finish(ctx,z):
    import torch
    with torch.no_grad():
        decoded=material_state(ctx['material'](z))
        a=float(optimize.objective(ctx['raw'](ctx['z0']),ctx['target'],ctx['mask']))
        b=float(optimize.objective(ctx['raw'](z),ctx['target'],ctx['mask']))
    models={'original':ctx['source'],'full_window':ctx['full'],
        'compact_initial':trained.load_material(ctx['initial']),'compact_refined':trained.load_material(decoded)}
    results={}
    for split in COHORT:
        x,y=data(split)
        results[split]=dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),
            labels=y.tolist(),arms={k:fresh.evaluate(m,x,y) for k,m in models.items()})
    require(len({v['input_sha256'] for v in results.values()})==2,'distinct new cohorts')
    require(ref.state_digest(ctx['source'].state_dict())==ctx['source_hash']
        and ref.state_digest(ctx['full'].state_dict())==ctx['full_receipt']['state_sha256']
        and ref.state_digest(ctx['pipe'].model.state_dict())==ctx['before']
        and all(p.grad is None and not p.requires_grad for p in ctx['pipe'].model.parameters()),'frozen sources and Theta')
    def retains(arms,k):
        o=arms['original']['accuracy'];v=arms[k]['accuracy']
        return o>=.95 and v>=.90 and o-v<=.05+1e-12
    gates=dict(weight_improved=b<a,
        compact_initial_retention=all(retains(v['arms'],'compact_initial') for v in results.values()),
        compact_refined_retention=all(retains(v['arms'],'compact_refined') for v in results.values()),
        full_window_retention=all(retains(v['arms'],'full_window') for v in results.values()),
        compact_nonregression=all(v['arms']['compact_refined']['accuracy']>=v['arms']['compact_initial']['accuracy'] for v in results.values()))
    report=dict(contract=CONTRACT,status='COMPLETED',revision=size.specification('3B')['revision'],
        device='cpu',precision='bf16',torch=torch.__version__,theta_state_sha256=ctx['before'],
        theta_parameters=sum(p.numel() for p in ctx['pipe'].model.parameters()),
        source_state_sha256=ctx['source_hash'],full_candidate_pins=ctx['full_receipt'],lape=ctx['lape'],
        full_window_rows=ctx['full_rows'],compact_window_rows=ctx['compact_rows'],
        initial_state_sha256=ref.state_digest(ctx['initial']),refined_state_sha256=ref.state_digest(decoded),
        initial_latent_sha256=ref.vector_digest(ctx['z0']),refined_latent_sha256=ref.vector_digest(z),
        initial_weight_objective=a,refined_weight_objective=b,results=results,gates=gates,
        source_and_theta_unchanged=True,original_training_data_used=False,full_window_parity_claimed=False,
        historical_exact_parity_waived=False,synthetic_reference_only=True,admission=False,assimilation_pass=False,semantic_gain_pass=False)
    return report,decoded


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','full','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    import torch
    from safetensors.torch import save_file,load_file
    snap=discovery.read(a.snapshot_file)
    require(snap['variant']=='3B' and snap['revision']==size.specification('3B')['revision'],'prepared exact 3B')
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    ctx=setup(Path(snap['path']),a.prior,a.full)
    files=('initial.safetensors','initial-latent.safetensors','refined.safetensors','refined-latent.safetensors')
    if a.phase=='run':
        z,steps=optimize.refine(ctx['raw'],ctx['z0'],ctx['target'],ctx['mask'],ctx['active'])
        with torch.no_grad():decoded=material_state(ctx['material'](z))
        for n,state in zip(files,(ctx['initial'],{'z':ctx['z0']},decoded,{'z':z})):
            save_file(material_state(state),str(a.output/n))
        pre=dict(contract=CONTRACT,training_steps=optimize.STEPS,steps=steps,lr=optimize.LR,
            weight_target_sha256=ref.vector_digest(ctx['target']),weight_mask_sha256=ref.vector_digest(ctx['mask']),
            material_sha256={n:discovery.sha(a.output/n) for n in files},original_training_data_used=False)
        discovery.dump(a.output/'preheld.json',pre)
        r,_=finish(ctx,z)
        r.update(training_steps=optimize.STEPS,preheld_sha256=discovery.sha(a.output/'preheld.json'))
        discovery.dump(a.output/'report.json',r)
    else:
        saved=discovery.read(a.output/'report.json');pre=discovery.read(a.output/'preheld.json')
        require(saved['contract']==CONTRACT and saved['preheld_sha256']==discovery.sha(a.output/'preheld.json')
            and set(pre['material_sha256'])==set(files),'cold preheld binding')
        for n,h in pre['material_sha256'].items():require(discovery.sha(a.output/n)==h,'exact file hash')
        require(torch.equal(load_file(str(a.output/'initial-latent.safetensors'))['z'],ctx['z0'])
            and ref.state_digest(load_file(str(a.output/'initial.safetensors')))==ref.state_digest(ctx['initial']),'cold compact baseline exact')
        z=load_file(str(a.output/'refined-latent.safetensors'))['z']
        actual,decoded=finish(ctx,z)
        require(ref.state_digest(load_file(str(a.output/'refined.safetensors')))==ref.state_digest(decoded),'cold saved latent decode')
        exact=all(saved[k]==v for k,v in actual.items())
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact compact refinement')


if __name__=='__main__':main()
