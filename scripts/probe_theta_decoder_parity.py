"""dev354: teacher-independent readout after bounded functional refinement of a Theta reconstruction."""
import argparse
import os
from pathlib import Path
import probe_theta_reference_roundtrip as ref
import probe_theta_source_compatibility as discovery
import probe_theta_trained_reference_retention as original
from probe_theta_latent_functional_learning import normalized_step

CONTRACT='dev354-theta-decoder-parity-recovery-v1'
PINS={'latents.safetensors':'743f143285816b2966efa648d01419c4b4e0afd1e852669a6173ca1e387480d6',
'lape.safetensors':'311681602019e86aedefc51ff577991faa9180fbc15d302b4cb94ff650c4eede',
'original.safetensors':'7c8d84a056b55608a777fbc143c804521a6f3632b004b3289060a04fe5863bd3',
'preheld.json':'d16c2ff3d3878617f6a050e2aef91b538b94fe4cf07765569ca66eda2a1bbf79',
'reconstructed.safetensors':'39f5a4eb4d198f0ba4d99626b7ba6abe95da6dc9e6964100ed431c8abd52b257',
'report.json':'247e3b99c5eba2a71d89536bbad0650d5d0a81d1730bfeea74f1312602c51b5f',
'training.json':'43b918610cc9d24616f04e4262fd98ae1426a83a46a721d7d32947cfc6230f2a',
'cold.json':'3f59d62c77934086524d55bd6c2a1fd808ae4f6e69b063f8c82b84c2678e3238'}
STEPS=8
FRACTION=.02
TEMPERATURE=2.
SEEDS={'practice':35301,'validation':35302,'held':35303}
COUNTS={'practice':32,'validation':20,'held':20}
ARMS=('latent','direct','latent-corrupt','direct-corrupt')
require=ref.require


def dependency(prior):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in prior.iterdir())==set(PINS),'prior exact file set')
    for n,h in PINS.items():require(discovery.sha(prior/n)==h,'prior pin '+n)
    r=discovery.read(prior/'report.json');c=discovery.read(prior/'cold.json')
    require(r['contract']==original.CONTRACT and r['status']=='COMPLETED'
        and r['source_and_theta_unchanged'] and r['gates']['original_gate']
        and not r['gates']['bounded_retention_gate'] and not r['admission']
        and c['cold_exact'] and c['training_steps']==0
        and c['report_sha256']==PINS['report.json']
        and all(r[k]==v for k,v in c['actual'].items()),'prior negative retention evidence')
    s=original.load_material(load_file(str(prior/'original.safetensors')))
    w=original.load_material(load_file(str(prior/'reconstructed.safetensors')))
    z=load_file(str(prior/'latents.safetensors'))
    v=load_file(str(prior/'lape.safetensors'))
    require(ref.state_digest(s.state_dict())==r['original_state_sha256']
        and ref.state_digest(w.state_dict())==r['reconstructed_state_sha256']
        and set(z)=={'window_000'} and z['window_000'].shape==(2048,128)
        and ref.vector_digest(z['window_000'])==r['latent_sha256']
        and set(v)==set(original.SCHEMA)
        and all(ref.vector_digest(x)==r['lape'][k]['sha256'] for k,x in v.items())
        and bool(torch.isfinite(z['window_000']).all()),'exact prior material')
    return r,s,w,z['window_000'],v


def data(split):
    import torch
    require(split in SEEDS,'fresh split')
    rng=torch.Generator().manual_seed(SEEDS[split])
    y=torch.arange(10).repeat_interleave(COUNTS[split])
    x=torch.tensor(original.PALETTE,dtype=torch.float32)[y,:,None,None].expand(-1,-1,16,16).clone()
    x+=torch.rand((len(y),1,1,1),generator=rng)*.12-.06
    x+=torch.randn(x.shape,generator=rng)*.08
    for i in range(len(y)):
        a,b=torch.randint(0,12,(2,),generator=rng).tolist()
        x[i,:,a:a+5,b:b+5]=torch.rand((3,1,1),generator=rng)
    x=x.clamp(0,1)
    order=torch.randperm(len(y),generator=rng)
    return x[order],y[order]


def pack(state):
    import torch
    require(set(state)==set(original.SCHEMA),'direct pack keys')
    return torch.cat([state[k].reshape(-1) for k in original.SCHEMA])


def unpack(vector):
    import math
    out={};offset=0
    for k,shape in original.SCHEMA.items():
        count=math.prod(shape)
        out[k]=vector[offset:offset+count].reshape(shape)
        offset+=count
    require(vector.ndim==1 and offset==vector.numel(),'direct pack length')
    return out


def decoder(pipe,state,signals):
    import torch
    from theta.windowing import Window,to_state_dict
    windows=pipe.prepare_state(state,signals)
    require(len(windows)==1,'fixed one-window model')
    w=windows[0]
    active=w.mask.any(-1).unsqueeze(-1).expand(2048,128).clone()
    require(0<int(active[:,0].sum())<2048,'valid tokens')
    def decode(z):
        require(z.shape==(2048,128),'latent shape')
        raw=pipe.model.decode(torch.stack([z]),torch.stack([w.pos]),
            signals={k:torch.stack([v]) for k,v in w.signals.items()},batch_size=1)
        return to_state_dict([Window(raw[0],w.mask,w.pos)],state,pipe.tokenizer)
    return decode,active


def native_forward(model,state,x):
    from torch.func import functional_call
    return functional_call(model,state,(x,),strict=True)


def objective(logits,target):
    import torch
    import torch.nn.functional as F
    require(logits.shape==target.shape and logits.ndim==2 and logits.shape[1]==10
        and bool(torch.isfinite(logits).all()) and bool(torch.isfinite(target).all()),'distillation ABI')
    return F.kl_div(F.log_softmax(logits/TEMPERATURE,dim=-1),
        F.softmax(target/TEMPERATURE,dim=-1),reduction='batchmean')*TEMPERATURE**2


def train(model,decode,active,z0,w0,x,target):
    import torch
    require(not target.requires_grad and not x.requires_grad,'frozen teacher receipts')
    params={k:(z0 if k.startswith('latent') else w0).detach().clone().requires_grad_(True) for k in ARMS}
    scales={'latent':float(z0[active].double().norm())*FRACTION,
        'direct':float(w0.double().norm())*FRACTION}
    receipts={k:[] for k in ARMS}
    for i in range(STEPS):
        for k,p in params.items():
            kind='latent' if k.startswith('latent') else 'direct'
            state=decode(p) if kind=='latent' else unpack(p)
            wanted=target.roll(1,dims=-1) if k.endswith('-corrupt') else target
            loss=objective(native_forward(model,state,x),wanted)
            receipts[k].append(normalized_step(p,loss,scales[kind],active if kind=='latent' else None))
        print('step',i+1,{k:v[-1]['pre_loss'] for k,v in receipts.items()},flush=True)
    material={}
    for k,p in params.items():
        p=p.detach().clone()
        if k.startswith('latent'):
            require(torch.equal(p[~active],z0[~active]),'inactive latent mutation')
            material[k+'.z']=p
            with torch.no_grad():state=decode(p)
        else:
            state=unpack(p)
        for n,t in state.items():
            material[k+'.'+n]=t.detach().cpu().contiguous().clone()
    return material,receipts,scales


def assess(model,split):
    import torch
    import torch.nn.functional as F
    x,y=data(split)
    with torch.no_grad():out=model(x)
    require(out.shape==(len(y),10) and bool(torch.isfinite(out).all()),'native readout')
    pred=out.argmax(-1)
    return dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),
        output_sha256=ref.vector_digest(out),predicted=pred.tolist(),labels=y.tolist(),
        correct=int((pred==y).sum()),rows=len(y),accuracy=int((pred==y).sum())/len(y),
        loss=float(F.cross_entropy(out,y)))


def gates(results):
    def passes(k,s):
        a=s[k]['accuracy'];b=s['initial']['accuracy'];o=s['original']['accuracy'];c=s[k+'-corrupt']['accuracy']
        return o>=.95 and a>=.90 and o-a<=.05+1e-12 and a-b>=.05-1e-12 and a-c>=.10-1e-12
    return {k:all(passes(k,results[s]) for s in ('validation','held')) for k in ('latent','direct')}


def parity_receipt(expected,public,differentiable):
    import torch
    require(set(expected)==set(public)==set(differentiable),'parity keys')
    rows={}
    for k in expected:
        a,b,c=expected[k],public[k],differentiable[k]
        require(a.shape==b.shape==c.shape and a.dtype==b.dtype==c.dtype,'parity ABI')
        rows[k]=dict(public_equal=torch.equal(a,b),differentiable_equal=torch.equal(a,c),
            public_vs_differentiable=torch.equal(b,c),
            public_max_abs=float((a.double()-b.double()).abs().max()),
            differentiable_max_abs=float((a.double()-c.double()).abs().max()),
            public_vs_differentiable_max_abs=float((b.double()-c.double()).abs().max()))
    return dict(expected_hash=ref.state_digest(expected),public_hash=ref.state_digest(public),
        differentiable_hash=ref.state_digest(differentiable),rows=rows,
        passed=all(v['public_equal'] and v['differentiable_equal'] for v in rows.values()))


def setup(path,prior,diagnostic_path):
    import torch
    torch.set_num_threads(2);torch.manual_seed(353)
    torch.use_deterministic_algorithms(True)
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    r,source,initial,z0,v=dependency(prior)
    pipe=ref.load(path);before=ref.state_digest(pipe.model.state_dict())
    require(before==r['theta_state_sha256'],'exact frozen theta')
    actual,_=original.authentic_vectors(path)
    require(set(actual)==set(v) and all(torch.equal(actual[k],x) for k,x in v.items()),'authentic bundle binding')
    decode,active=decoder(pipe,source.state_dict(),v)
    from theta.pipeline_weight_space import EncodedModel
    public=pipe.decode(EncodedModel(latents=[z0],state_dict=source.state_dict()),lape=v,batch_size=1).state_dict
    with torch.no_grad():initial_decoded=decode(z0)
    receipt=parity_receipt(initial.state_dict(),public,initial_decoded)
    receipt['source_state_order']=list(source.state_dict())
    receipt['training_steps']=0
    receipt['admission']=False
    discovery.dump(diagnostic_path,receipt)
    require(receipt['passed'],'exact public and differentiable reconstruction parity')
    require(ref.state_digest(unpack(pack(initial.state_dict())))==ref.state_digest(initial.state_dict()),'direct packing parity')
    return pipe,before,source,initial,z0,decode,active


def finish(pipe,before,source,initial,z0,decode,active,material,source_hash,initial_hash):
    import torch
    models={'original':source,'initial':initial}
    expected={k+'.'+n for k in ARMS for n in original.SCHEMA}|{k+'.z' for k in ARMS if k.startswith('latent')}
    require(set(material)==expected,'exact final material set')
    for k in ARMS:
        state={n:material[k+'.'+n] for n in original.SCHEMA}
        if k.startswith('latent'):
            z=material[k+'.z']
            require(torch.equal(z[~active],z0[~active]),'saved inactive coordinates')
            with torch.no_grad():w=decode(z)
            require(ref.state_digest(w)==ref.state_digest(state),'saved latent decode exact')
        models[k]=original.load_material(state)
    results={s:{k:assess(m,s) for k,m in models.items()} for s in SEEDS}
    require(len({v['original']['input_sha256'] for v in results.values()})==3 and
        all(len({a['input_sha256'] for a in v.values()})==1 and len({a['target_sha256'] for a in v.values()})==1 for v in results.values()),'fresh matched readout')
    require(ref.state_digest(source.state_dict())==source_hash and ref.state_digest(initial.state_dict())==initial_hash
        and ref.state_digest(pipe.model.state_dict())==before and all(p.grad is None and not p.requires_grad for p in pipe.model.parameters()),'frozen original and theta')
    return dict(theta_state_sha256=before,original_state_sha256=source_hash,initial_state_sha256=initial_hash,
        material_state_sha256=ref.state_digest(material),active_latent_elements=int(active.sum()),
        direct_elements=pack(initial.state_dict()).numel(),results=results,bounded_recovery_gates=gates(results),
        source_and_theta_unchanged=True,admission=False,assimilation_pass=False,semantic_gain_pass=False,
        synthetic_reference_only=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    import torch
    from safetensors.torch import save_file,load_file
    path=Path(a.snapshot_file.read_text(encoding='utf-8').strip())
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    pipe,before,source,initial,z0,decode,active=setup(path,a.prior,a.output/('parity.json' if a.phase=='run' else 'cold-parity.json'))
    source_hash=ref.state_digest(source.state_dict());initial_hash=ref.state_digest(initial.state_dict())
    if a.phase=='run':
        x,_=data('practice')  # Labels not passed to either optimizer.
        with torch.no_grad():target=source(x).detach()
        m,steps,scales=train(initial,decode,active,z0,pack(initial.state_dict()),x,target)
        save_file(m,str(a.output/'material.safetensors'))
        discovery.dump(a.output/'preheld.json',dict(contract=CONTRACT,training_steps=STEPS*len(ARMS),
            steps=steps,step_scales=scales,step_fraction=FRACTION,temperature=TEMPERATURE,
            practice_input_sha256=ref.vector_digest(x),teacher_output_sha256=ref.vector_digest(target),
            corrupted_teacher_output_sha256=ref.vector_digest(target.roll(1,dims=-1)),
            labels_used_in_training=False,material_sha256=discovery.sha(a.output/'material.safetensors')))
        report=dict(contract=CONTRACT,status='COMPLETED',training_steps=STEPS*len(ARMS),
            preheld_sha256=discovery.sha(a.output/'preheld.json'),parity_sha256=discovery.sha(a.output/'parity.json'),prior_pins=PINS,
            **finish(pipe,before,source,initial,z0,decode,active,m,source_hash,initial_hash))
        discovery.dump(a.output/'report.json',report)
    else:
        saved=discovery.read(a.output/'report.json');pre=discovery.read(a.output/'preheld.json')
        require(saved['contract']==CONTRACT and saved['preheld_sha256']==discovery.sha(a.output/'preheld.json')
            and pre['material_sha256']==discovery.sha(a.output/'material.safetensors'),'cold pins')
        require(saved['parity_sha256']==discovery.sha(a.output/'parity.json')==discovery.sha(a.output/'cold-parity.json'),'cold parity receipt exact')
        m=load_file(str(a.output/'material.safetensors'))
        actual=finish(pipe,before,source,initial,z0,decode,active,m,source_hash,initial_hash)
        exact=all(saved[k]==v for k,v in actual.items())
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact refinement')


if __name__=='__main__':main()
