"""dev351: matched functional fitting through frozen Theta, bounded reference only."""
import argparse
import os
from pathlib import Path
import probe_theta_reference_roundtrip as ref
import probe_theta_source_compatibility as discovery

CONTRACT='dev351-theta-latent-functional-learning-v1'
PINS={'lape.safetensors':'536df5f69e5f2081bd4f47dbf4634e05f63b55191b63265057232eef2200ca90',
'reconstructed.safetensors':'2cabe95b1a279fd0b8379f004cd239c228f5271e503e872aa70dc5f18c96807b',
'latents.safetensors':'67f521e0ed10276736cdc4c83a0524b3dcd8a1bb7c17588d321982988be3e239',
'report.json':'4b7bb9d5886a44ad39b2079e1f169f12e49e8bb836473cd2de63fe7cc2e9ad10',
'source.safetensors':'4e7091bdb66497016de4bf238311c7f9201138e10bdca366f33b158fd188cb18',
'cold.json':'e95e144063bc7d167cfc59924c7ea8d0e6b4d0e7e8a3d487d2c467108404dbd5'}
STEPS=4
STEP_FRACTION=.02
SEEDS={'practice':35101,'validation':35102,'held':35103}
require=ref.require


def dependency(prior):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in prior.iterdir())==set(PINS),'prior exact file set')
    for n,h in PINS.items():require(discovery.sha(prior/n)==h,'prior pin '+n)
    r=discovery.read(prior/'report.json');c=discovery.read(prior/'cold.json')
    require(r['contract']==ref.CONTRACT and r['status']=='COMPLETED'
        and r['source_and_theta_unchanged'] and r['reference_only']
        and not r['admission'] and r['training_steps']==0
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==PINS['report.json'],
        'prior exact reference evidence')
    source=load_file(str(prior/'source.safetensors'))
    decoded=load_file(str(prior/'reconstructed.safetensors'))
    latent=load_file(str(prior/'latents.safetensors'))
    lape=load_file(str(prior/'lape.safetensors'))
    ref.validate(source,decoded)
    require(set(latent)=={'window_000'} and set(lape)=={'lape'}
        and latent['window_000'].shape==(2048,128)
        and bool(torch.isfinite(latent['window_000']).all())
        and ref.state_digest(source)==r['source_state_sha256']
        and ref.state_digest(decoded)==r['reconstructed_state_sha256']
        and ref.state_digest(latent)==r['latent_state_sha256']
        and ref.vector_digest(lape['lape'])==r['lape']['sha256'],'prior material binding')
    return r,source,decoded,latent['window_000'],lape['lape']


def make_data(source,split):
    import torch
    import torch.nn.functional as F
    require(split in SEEDS,'split')
    rng=torch.Generator().manual_seed(SEEDS[split])
    x=torch.randn(8,3,16,16,generator=rng)
    y=F.conv2d(x,source,stride=2,padding=3)
    return x,y


def unpack(raw,mask,shape):
    """Single exact reference tensor; preserve autograd through valid tokens."""
    import math
    import torch
    require(raw.ndim==3 and raw.shape[0]==1 and raw.shape[1:]==mask.shape
        and mask.dtype==torch.bool and int(mask.sum())==math.prod(shape),'single-window mask ABI')
    return raw[0][mask].reshape(shape)


def functional_loss(weight,x,y):
    import torch.nn.functional as F
    return (F.conv2d(x,weight,stride=2,padding=3)-y).square().mean()


def normalized_step(parameter,loss,scale,active=None):
    """One bounded gradient step; no validation feedback or optimizer state."""
    import math
    import torch
    require(parameter.is_leaf and parameter.requires_grad and loss.ndim==0
        and bool(torch.isfinite(loss)) and math.isfinite(scale) and scale>0,'step ABI')
    grad,=torch.autograd.grad(loss,parameter)
    if active is not None:
        require(active.dtype==torch.bool and active.shape==parameter.shape,'active mask')
        grad=torch.where(active,grad,0.)
    norm=float(grad.double().norm())
    require(math.isfinite(norm) and norm>0,'nonzero finite task gradient')
    before=parameter.detach().clone()
    with torch.no_grad():parameter.add_(grad,alpha=-scale/norm)
    actual=float((parameter.detach().double()-before.double()).norm())
    require(bool(torch.isfinite(parameter).all()) and 0<actual<=scale*(1+1e-5),'bounded realized update')
    if active is not None:require(torch.equal(parameter.detach()[~active],before[~active]),'inactive latent mutation')
    return dict(pre_loss=float(loss.detach()),gradient_norm=norm,update_norm=actual,
                before_sha256=ref.vector_digest(before),after_sha256=ref.vector_digest(parameter))


def decoder(pipe,source,vec):
    import torch
    windows=pipe.prepare_state(source,{ref.KEY:vec})
    require(len(windows)==1,'single exact window')
    w=windows[0]
    active=w.mask.any(-1).unsqueeze(-1).expand(2048,128).clone()
    require(int(active[:,0].sum())==64,'fixed valid-token count')
    def decode(z):
        require(z.shape==(2048,128),'latent shape')
        raw=pipe.model.decode(z.unsqueeze(0),w.pos,
            signals={k:v.unsqueeze(0) for k,v in w.signals.items()},batch_size=1)
        return unpack(raw,w.mask,ref.SHAPE)
    return decode,active


def assess(source,weights):
    import torch
    import torch.nn.functional as F
    out={}
    for split in SEEDS:
        x,y=make_data(source,split)
        out[split]=dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),arms={})
        for name,w in weights.items():
            ref.validate({ref.KEY:source},{ref.KEY:w})
            with torch.no_grad():actual=F.conv2d(x,w,stride=2,padding=3)
            out[split]['arms'][name]=dict(output_sha256=ref.vector_digest(actual),metrics=ref.metrics(y,actual))
    require(len({v['input_sha256'] for v in out.values()})==3,'distinct splits')
    return out


def train(decode,active,z0,w0,x,y):
    import torch
    latent=z0.detach().clone().requires_grad_(True)
    direct=w0.detach().clone().requires_grad_(True)
    # Match relative parameter-space displacement per step, not compute or LR.
    zscale=float(z0[active].double().norm())*STEP_FRACTION
    wscale=float(w0.double().norm())*STEP_FRACTION
    receipts={'latent':[],'direct':[]}
    for i in range(STEPS):
        receipts['latent'].append(normalized_step(latent,functional_loss(decode(latent),x,y),zscale,active))
        receipts['direct'].append(normalized_step(direct,functional_loss(direct,x,y),wscale))
        print('step',i+1,receipts['latent'][-1]['pre_loss'],receipts['direct'][-1]['pre_loss'],flush=True)
    require(torch.equal(latent.detach()[~active],z0[~active]),'padding frozen')
    with torch.no_grad():w=decode(latent)
    return dict(latent=latent.detach().clone(),latent_weight=w.detach().clone(),
        direct_weight=direct.detach().clone()),receipts,dict(latent=zscale,direct=wscale)


def setup(path,prior):
    import torch
    torch.set_num_threads(2);torch.manual_seed(351)
    torch.use_deterministic_algorithms(True)
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    r,s,w,z,v=dependency(prior)
    pipe=ref.load(path)
    before=ref.state_digest(pipe.model.state_dict())
    require(before==r['theta_state_sha256'],'exact frozen theta identity')
    authentic,_=ref.authentic_lape(path)
    require(torch.equal(authentic,v),'authentic bundled LAPE binding')
    decode,active=decoder(pipe,s,v)
    with torch.no_grad():initial=decode(z)
    require(torch.equal(initial,w[ref.KEY]),'differentiable decoder parity against actual dev348')
    return pipe,before,s[ref.KEY],w[ref.KEY],z,decode,active


def finish(pipe,before,source,w0,z0,decode,active,material):
    import torch
    require(torch.equal(material['latent'][~active],z0[~active]),'saved inactive latent')
    with torch.no_grad():derived=decode(material['latent'])
    require(torch.equal(derived,material['latent_weight']),'saved latent decode exact')
    require(ref.state_digest(pipe.model.state_dict())==before
        and all(p.grad is None and not p.requires_grad for p in pipe.model.parameters()),'theta immutable')
    weights={'original':source,'initial':w0,'latent':material['latent_weight'],'direct':material['direct_weight']}
    measurements=assess(source,weights)
    return dict(theta_state_sha256=before,source_sha256=ref.vector_digest(source),
        initial_sha256=ref.vector_digest(w0),initial_latent_sha256=ref.vector_digest(z0),
        active_latent_elements=int(active.sum()),direct_elements=w0.numel(),
        final_material_state_sha256=ref.state_digest(material),measurements=measurements,
        source_and_theta_unchanged=True,admission=False,assimilation_pass=False,semantic_gain_pass=False)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    from safetensors.torch import save_file,load_file
    path=Path(a.snapshot_file.read_text(encoding='utf-8').strip())
    pipe,before,source,w0,z0,decode,active=setup(path,a.prior)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        x,y=make_data(source,'practice')
        m,steps,scales=train(decode,active,z0,w0,x,y)
        save_file(m,str(a.output/'material.safetensors'))
        receipt=dict(contract=CONTRACT,training_steps=2*STEPS,steps=steps,step_scales=scales,
            step_fraction=STEP_FRACTION,practice_input_sha256=ref.vector_digest(x),practice_target_sha256=ref.vector_digest(y),
            material_sha256=discovery.sha(a.output/'material.safetensors'))
        # Freeze receipts and material before validation and held readout.
        discovery.dump(a.output/'preheld.json',receipt)
        report=dict(contract=CONTRACT,status='COMPLETED',prior_pins=PINS,training_steps=2*STEPS,
            preheld_sha256=discovery.sha(a.output/'preheld.json'),**finish(pipe,before,source,w0,z0,decode,active,m))
        discovery.dump(a.output/'report.json',report)
    else:
        saved=discovery.read(a.output/'report.json');receipt=discovery.read(a.output/'preheld.json')
        require(saved['contract']==CONTRACT and saved['preheld_sha256']==discovery.sha(a.output/'preheld.json')
            and receipt['material_sha256']==discovery.sha(a.output/'material.safetensors'),'cold pins')
        m=load_file(str(a.output/'material.safetensors'))
        actual=finish(pipe,before,source,w0,z0,decode,active,m)
        exact=all(saved[k]==v for k,v in actual.items())
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact functional recovery')


if __name__=='__main__':main()
