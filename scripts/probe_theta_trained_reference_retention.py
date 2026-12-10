"""dev352: bounded learned reference competence retention after Theta reconstruction."""
import argparse
import os
from pathlib import Path
import probe_theta_reference_roundtrip as ref
import probe_theta_source_compatibility as discovery

CONTRACT='dev352-theta-trained-reference-retention-v1'
SCHEMA={'fc.0.weight':(16,3,3,3),'fc.0.bias':(16,),
        'fc.2.weight':(32,16,3,3),'fc.2.bias':(32,),
        'fc.4.weight':(32,32,3,3),'fc.4.bias':(32,),
        'fc.8.weight':(10,32),'fc.8.bias':(10,)}
SEED=352
STEPS=256
LR=.003
BATCH=64
SEEDS={'practice':35201,'validation':35202,'held':35203}
PER_CLASS={'practice':64,'validation':20,'held':20}
# Fixed colors; labels never included in image or inference call.
PALETTE=((.15,.15,.85),(.15,.85,.15),(.85,.15,.15),(.85,.85,.15),
         (.85,.15,.85),(.15,.85,.85),(.15,.15,.15),(.85,.85,.85),
         (.50,.15,.50),(.15,.50,.50))
MIN_ORIGINAL=.95
MIN_RECON=.90
MAX_DROP=.05
require=ref.require


def make_model():
    import torch
    from torch import nn
    torch.manual_seed(SEED)
    m=nn.Module()
    # Exact upstream SmallCNN state names and dimensions; local training task differs.
    m.add_module('fc',nn.Sequential(nn.Conv2d(3,16,3,stride=2),nn.ReLU(),
        nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.Conv2d(32,32,3,padding=1),
        nn.ReLU(),nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Linear(32,10)))
    m.forward=m.fc.forward
    require({k:tuple(v.shape) for k,v in m.state_dict().items()}==SCHEMA,'exact reference schema')
    return m


def data(split):
    import torch
    require(split in SEEDS,'split name')
    rng=torch.Generator().manual_seed(SEEDS[split])
    y=torch.arange(10).repeat_interleave(PER_CLASS[split])
    p=torch.tensor(PALETTE,dtype=torch.float32)[y,:,None,None]
    x=p.expand(-1,-1,16,16).clone()
    # Independent brightness, pixel noise and random occluding square.
    x+=torch.rand((len(y),1,1,1),generator=rng)*.12-.06
    x+=torch.randn(x.shape,generator=rng)*.08
    for i in range(len(y)):
        a,b=torch.randint(0,12,(2,),generator=rng).tolist()
        x[i,:,a:a+5,b:b+5]=torch.rand((3,1,1),generator=rng)
    x=x.clamp(0,1)
    order=torch.randperm(len(y),generator=rng)
    return x[order],y[order]


def fit(m,x,y):
    import torch
    import torch.nn.functional as F
    rng=torch.Generator().manual_seed(SEED+1)
    optimizer=torch.optim.Adam(m.parameters(),lr=LR)
    records=[]
    m.train()
    for i in range(STEPS):
        ids=torch.randperm(len(y),generator=rng)[:BATCH]
        optimizer.zero_grad(set_to_none=True)
        loss=F.cross_entropy(m(x[ids]),y[ids])
        require(bool(torch.isfinite(loss)),'finite training loss')
        loss.backward()
        require(all(p.grad is not None and bool(torch.isfinite(p.grad).all()) for p in m.parameters()),'finite gradient')
        optimizer.step()
        records.append(dict(step=i+1,loss=float(loss.detach()),batch_ids_sha256=ref.vector_digest(ids)))
    return m.eval().requires_grad_(False),records


def assess(m,split):
    import torch
    import torch.nn.functional as F
    x,y=data(split)
    with torch.no_grad():logits=m(x)
    require(logits.shape==(len(y),10) and bool(torch.isfinite(logits).all()),'classifier logits')
    pred=logits.argmax(-1)
    return dict(input_sha256=ref.vector_digest(x),target_sha256=ref.vector_digest(y),
        output_sha256=ref.vector_digest(logits),predicted=pred.tolist(),labels=y.tolist(),
        correct=int((pred==y).sum()),rows=len(y),accuracy=float((pred==y).sum())/len(y),
        loss=float(F.cross_entropy(logits,y)))


def authentic_vectors(path):
    import torch
    from safetensors import safe_open
    rows=discovery.read(path/'preprocessing/lape_index.json')
    index=discovery.index_rows(rows)
    names={k:discovery.layer_name(k,v) for k,v in SCHEMA.items()}
    require(all(v in index for v in names.values()),'all eight authentic bundled LAPE keys')
    positions={k:rows.index(v) for k,v in names.items()}
    with safe_open(str(path/'preprocessing/lape.safetensors'),framework='pt',device='cpu') as f:
        require(set(f.keys())=={'embeddings'},'bundle tensor set')
        v=f.get_slice('embeddings')
        require(tuple(v.get_shape())==(len(rows),512),'bundle shape')
        signals={k:v[i:i+1].squeeze(0).clone() for k,i in positions.items()}
    require(all(x.shape==(512,) and bool(torch.isfinite(x).all()) and float(x.float().norm())>0 for x in signals.values()),'finite authentic vectors')
    return signals,{k:dict(key=names[k],row=i,sha256=ref.vector_digest(signals[k])) for k,i in positions.items()}


def load_material(state):
    import torch
    m=make_model()
    require(set(state)==set(SCHEMA) and all(tuple(state[k].shape)==v and state[k].dtype==torch.float32 and bool(torch.isfinite(state[k]).all())
        for k,v in SCHEMA.items()),'material schema')
    m.load_state_dict(state,strict=True)
    return m.eval().requires_grad_(False)


def result_gate(results):
    val,held=(results[k] for k in ('validation','held'))
    def check(s):
        return s['original']['accuracy']>=MIN_ORIGINAL and s['reconstructed']['accuracy']>=MIN_RECON and (
            s['original']['accuracy']-s['reconstructed']['accuracy']<=MAX_DROP+1e-12)
    return dict(original_gate=all(s['original']['accuracy']>=MIN_ORIGINAL for s in (val,held)),
        bounded_retention_gate=check(val) and check(held),minimum_original=MIN_ORIGINAL,
        minimum_reconstructed=MIN_RECON,maximum_drop=MAX_DROP)


def evaluate(original,recon):
    import torch
    initial=make_model().eval().requires_grad_(False)
    zero=load_material({k:torch.zeros_like(v) for k,v in initial.state_dict().items()})
    results={s:{k:assess(m,s) for k,m in (('original',original),('reconstructed',recon),
        ('initial',initial),('zero',zero))} for s in SEEDS}
    require(len({v['original']['input_sha256'] for v in results.values()})==3,'disjoint cohorts')
    require(all(len({a['input_sha256'] for a in v.values()})==1 and len({a['target_sha256'] for a in v.values()})==1
        for v in results.values()),'matched cohorts')
    return results


def setup(path):
    import torch
    torch.set_num_threads(2);torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    pipe=ref.load(path)
    return pipe,ref.state_digest(pipe.model.state_dict())


def reconstruct(pipe,original,signals):
    import torch
    enc=pipe.encode(original,lape=signals,batch_size=1)
    require(len(enc.latents)==1 and enc.latents[0].shape==(2048,128)
        and bool(torch.isfinite(enc.latents[0]).all()),'latent ABI')
    z=enc.latents[0].detach().cpu().contiguous().clone()
    state=pipe.decode(enc,lape=signals,batch_size=1).state_dict
    return load_material(state),z


def finish(pipe,before,original,recon,z,signals,lape):
    import torch
    from theta.pipeline_weight_space import EncodedModel
    source=original.state_dict();source_hash=ref.state_digest(source)
    decoded=pipe.decode(EncodedModel(latents=[z],state_dict=source),lape=signals,batch_size=1).state_dict
    require(ref.state_digest(decoded)==ref.state_digest(recon.state_dict()),'saved latent decode exact')
    results=evaluate(original,recon)
    require(ref.state_digest(source)==source_hash and ref.state_digest(pipe.model.state_dict())==before,'frozen material')
    return dict(theta_state_sha256=before,original_state_sha256=source_hash,
        reconstructed_state_sha256=ref.state_digest(recon.state_dict()),latent_sha256=ref.vector_digest(z),
        lape=lape,weight_metrics={k:ref.metrics(source[k],decoded[k]) for k in SCHEMA},
        results=results,gates=result_gate(results),source_and_theta_unchanged=True,
        admission=False,assimilation_pass=False,semantic_gain_pass=False,synthetic_reference_only=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    from safetensors.torch import save_file,load_file
    import torch
    path=Path(a.snapshot_file.read_text(encoding='utf-8').strip())
    pipe,before=setup(path)
    signals,lape=authentic_vectors(path)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        x,y=data('practice');original=make_model()
        initial=ref.state_digest(original.state_dict())
        original,steps=fit(original,x,y)
        source=original.state_dict()
        require(ref.state_digest(source)!=initial,'trained material changed')
        save_file({k:v.detach().contiguous().clone() for k,v in source.items()},str(a.output/'original.safetensors'))
        validation=assess(original,'validation')
        discovery.dump(a.output/'training.json',dict(contract=CONTRACT,training_steps=STEPS,steps=steps,
            seed=SEED,practice_input_sha256=ref.vector_digest(x),practice_target_sha256=ref.vector_digest(y),
            initial_state_sha256=initial,source_state_sha256=ref.state_digest(source),
            original_validation=validation,original_file_sha256=discovery.sha(a.output/'original.safetensors')))
        require(validation['accuracy']>=MIN_ORIGINAL,'original competence validation gate FAIL')
        recon,z=reconstruct(pipe,original,signals)
        save_file({k:v.detach().contiguous().clone() for k,v in recon.state_dict().items()},str(a.output/'reconstructed.safetensors'))
        save_file({'window_000':z},str(a.output/'latents.safetensors'))
        save_file({k:v.contiguous() for k,v in signals.items()},str(a.output/'lape.safetensors'))
        files={n:discovery.sha(a.output/n) for n in ('training.json','original.safetensors','reconstructed.safetensors','latents.safetensors','lape.safetensors')}
        discovery.dump(a.output/'preheld.json',dict(contract=CONTRACT,files=files,training_steps=STEPS))
        report=dict(contract=CONTRACT,status='COMPLETED',training_steps=STEPS,
            preheld_sha256=discovery.sha(a.output/'preheld.json'),**finish(pipe,before,original,recon,z,signals,lape))
        discovery.dump(a.output/'report.json',report)
    else:
        saved=discovery.read(a.output/'report.json');pre=discovery.read(a.output/'preheld.json')
        require(saved['contract']==CONTRACT and saved['preheld_sha256']==discovery.sha(a.output/'preheld.json'),'preheld pin')
        for n,h in pre['files'].items():require(discovery.sha(a.output/n)==h,'material pin '+n)
        original=load_material(load_file(str(a.output/'original.safetensors')))
        recon=load_material(load_file(str(a.output/'reconstructed.safetensors')))
        z=load_file(str(a.output/'latents.safetensors'))['window_000']
        vs=load_file(str(a.output/'lape.safetensors'))
        require(set(vs)==set(signals) and all(torch.equal(vs[k],v) for k,v in signals.items()),'authentic saved LAPE')
        recoded,z2=reconstruct(pipe,original,signals)
        require(torch.equal(z,z2) and ref.state_digest(recoded.state_dict())==ref.state_digest(recon.state_dict()),'exact reencode and reconstruct')
        actual=finish(pipe,before,original,recon,z,signals,lape)
        exact=all(saved[k]==v for k,v in actual.items())
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual))
        require(exact,'cold exact trained reference')


if __name__=='__main__':main()
