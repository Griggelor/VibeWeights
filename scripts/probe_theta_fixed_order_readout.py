"""dev403: prospective fixed-order native adapter projection reference, not production."""
import argparse,os,math
from pathlib import Path
import probe_theta_native_readout_trace as old
CONTRACT='dev403-fixed-order-native-readout-v1'
PINS={'one':'cc21cb3b3cf87f90189ac23256a48c786b07e0fa9730ca4df57a8d1757c0b410',
      'two':'6f6cb8fb941f3195426a276b6b952b300eb459dfec3299ff5831051a324d7104',
      'aggregate':'97eb354c61dc6ac555b778f0b774652d2cf478d27ddaa821fb401e08567132e5'}
LIMIT=2e-5 # prospective relative L2 bound to each native historical output; exact new-profile parity separately
FRESH=((40301,3),(40302,17))
def pair_sum(z):
    import torch
    # Fixed adjacent binary reduction tree. No BLAS/GEMM reduction or torch.sum.
    while z.shape[-1]>1:
        if z.shape[-1]%2:z=torch.cat((z,torch.zeros_like(z[...,:1])),dim=-1)
        z=z[...,0::2]+z[...,1::2]
    return z[...,0]
def dots(a,b,bias=None):
    import torch
    old.require(a.ndim==b.ndim==2 and a.shape[-1]==b.shape[-1] and a.shape[-1]>0,'aligned matrix ABI')
    old.require(a.dtype==b.dtype==torch.float32 and a.device.type==b.device.type=='cpu','explicit FP32 CPU input')
    aa,bb=a.double(),b.double()
    out=torch.empty((a.shape[0],b.shape[0]),dtype=torch.float32)
    for i in range(0,a.shape[0],8):
        for j in range(0,b.shape[0],32):
            z=pair_sum(aa[i:i+8,None,:]*bb[None,j:j+32,:])
            if bias is not None:z=z+bias[j:j+32].double()
            out[i:i+8,j:j+32]=z.float()
    return out
def linear(x,m):return dots(x.reshape(-1,x.shape[-1]),m.weight,m.bias).reshape(*x.shape[:-1],m.out_features)
def mm(a,b):
    import torch
    return torch.stack([dots(x,y.transpose(0,1)) for x,y in zip(a,b)])
def reference(m,source,target):
    import torch
    # Deliberately only change projection/dot-product arithmetic; if later
    # operations remain platform-dependent, preserve that negative result.
    def normalize(x):
        z=x.detach().double()
        return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
    src=normalize(source);cur=normalize(target)
    q=linear(cur,m.query);k=linear(src,m.key);v=linear(src,m.value)
    n=source.shape[1];mask=torch.ones((n,n),dtype=torch.bool).tril()
    scores=mm(q,k.transpose(-1,-2))/math.sqrt(m.width)
    attn=scores.masked_fill(~mask,float('-inf')).softmax(-1)
    context=mm(attn,v)
    mix=linear(torch.cat((q,context+m.instruction),-1),m.mix)
    hidden=torch.tanh(mix);unbounded=linear(hidden,m.output)
    cap=target.detach().double().norm(dim=-1,keepdim=True)*m.max_fraction
    scale=torch.minimum(torch.ones_like(cap),cap/unbounded.double().norm(dim=-1,keepdim=True).clamp_min(1e-12))
    delta=(unbounded.double()*scale).float()
    return dict(zip(old.ORDER,(source,target,src,cur,q,k,v,scores,attn,context,mix,hidden,unbounded,cap,scale,delta)))
def metric(a,b):
    import torch
    d=a.double()-b.double();n=float(a.double().norm())
    old.require(n>0 and bool(torch.isfinite(d).all()),'finite nonzero reference')
    return dict(relative_l2=float(d.norm())/n,max_abs=float(d.abs().max()),exact=torch.equal(a,b))
def dependencies(folder):
    old.require({p.name for p in folder.iterdir()}==set(PINS),'exact dev402 artifact set')
    for k in PINS:old.require(old.sha(folder/k/'report.json')==PINS[k],'exact dev402 report '+k)
    a,x=old.load_trace(folder/'one','one');b,y=old.load_trace(folder/'two','two');g=old.read(folder/'aggregate'/'report.json')
    old.require(g['distinct_cpu_models'] and not g['all_delta_exact'] and not g['decoder_profile_qualified']
        and not g['admission'] and g['receipts']=={k:PINS[k] for k in ('one','two')},'independently audited negative profile')
    return a,b,x,y
def run(folder,weights,replica,out):
    import torch,importlib.util
    from safetensors.torch import load_file,save_file
    import vibeweights.causal_instruction as core
    old.require(importlib.util.find_spec('theta') is None and old.blob(Path(core.__file__))==old.CORE,'unchanged native core, no Theta')
    old.require(all(os.environ.get(k)==v for k,v in old.PROFILE.items()) and torch.__version__=='2.14.1+cpu'
        and torch.backends.cpu.get_cpu_capability()=='AVX2','explicit profile')
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.backends.mkldnn.enabled=False
    a,b,x,y=dependencies(folder)
    f=weights/'restored.safetensors';old.require(old.sha(f)==old.FILE and old.sha(weights/'report.json')==old.PINS['one'],'exact dev400 saved material')
    s=load_file(str(f));old.require(old.state_hash(s)==old.STATE,'exact restored state')
    torch.manual_seed(343);m=core.CausalInstructionAdapter(3072,width=64,max_fraction=.125).eval().requires_grad_(False);m.load_state_dict(s,strict=True)
    records=[];raw={}
    with torch.inference_mode():
        for i,(seed,n) in enumerate((*old.CASES,*FRESH)):
            if i<len(old.CASES):
                src,tgt=x[f'{i}.source'],x[f'{i}.target'];old.require(torch.equal(src,y[f'{i}.source']) and torch.equal(tgt,y[f'{i}.target']),'exact prior inputs')
            else:
                rng=torch.Generator().manual_seed(seed);src=torch.randn(2,n,3072,generator=rng);tgt=torch.randn(2,n,3072,generator=rng)
            z=reference(m,src,tgt);repeat=reference(m,src,tgt)
            old.require(all(torch.equal(z[k],repeat[k]) and bool(torch.isfinite(z[k]).all()) for k in old.ORDER),'exact finite same-process reference')
            native=m(src,tgt)
            fidelity={'native':metric(native,z['delta'])}
            if i<len(old.CASES):fidelity.update(one=metric(x[f'{i}.delta'],z['delta']),two=metric(y[f'{i}.delta'],z['delta']))
            old.require(all(v['relative_l2']<=LIMIT for v in fidelity.values()),'prospective numeric fidelity bound')
            raw[f'{i}.native']=native.contiguous().clone()
            for k,v in z.items():raw[f'{i}.{k}']=v.contiguous().clone()
            records.append(dict(seed=seed,length=n,fresh=i>=len(old.CASES),hashes={k:old.vector(v) for k,v in z.items()},native_hash=old.vector(native),fidelity=fidelity,same_process_exact=True))
    old.require(old.state_hash(m.state_dict())==old.STATE,'unchanged frozen native state')
    cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    out.mkdir(parents=True,exist_ok=False);f=out/'trace.safetensors';save_file(raw,str(f))
    old.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',replica=replica,cpu_model=cpu,profile=old.PROFILE,state_sha256=old.STATE,
        prior_pins=PINS,cases=records,raw_sha256=old.sha(f),fidelity_limit=LIMIT,historical_gate_waived=False,training_steps=0,admission=False))
def load(folder,name):
    import torch
    from safetensors.torch import load_file
    r=old.read(folder/'report.json');f=folder/'trace.safetensors'
    old.require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['replica']==name and r['state_sha256']==old.STATE
        and r['profile']==old.PROFILE and r['prior_pins']==PINS and r['fidelity_limit']==LIMIT
        and r['raw_sha256']==old.sha(f) and not r['admission'] and not r['historical_gate_waived'],'exact new receipt')
    s=load_file(str(f));cases=(*old.CASES,*FRESH)
    old.require(set(s)=={f'{i}.{k}' for i in range(len(cases)) for k in (*old.ORDER,'native')} and [(c['seed'],c['length']) for c in r['cases']]==list(cases),'complete raw cases')
    for i,c in enumerate(r['cases']):
        old.require(c['same_process_exact'] and c['hashes']=={k:old.vector(s[f'{i}.{k}']) for k in old.ORDER}
            and c['native_hash']==old.vector(s[f'{i}.native']) and c['fidelity']['native']==metric(s[f'{i}.native'],s[f'{i}.delta'])
            and all(v['relative_l2']<=LIMIT for v in c['fidelity'].values()),'raw tensor and native fidelity binding')
    return r,s
def aggregate(folder,out):
    import torch
    a,x=load(folder/'one','one');b,y=load(folder/'two','two')
    result=[]
    for i,(seed,n) in enumerate((*old.CASES,*FRESH)):
        diff=[k for k in old.ORDER if not torch.equal(x[f'{i}.{k}'],y[f'{i}.{k}'])]
        old.require('source' not in diff and 'target' not in diff,'identical actual inputs')
        result.append(dict(seed=seed,length=n,different_stages=diff,first_difference=diff[0] if diff else None,
            delta=metric(x[f'{i}.delta'],y[f'{i}.delta'])))
    distinct=a['cpu_model']!=b['cpu_model'];exact=all(not v['different_stages'] for v in result)
    out.mkdir(parents=True,exist_ok=False)
    old.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',cpu_models=[a['cpu_model'],b['cpu_model']],distinct_cpu_models=distinct,
        receipts={k:old.sha(folder/k/'report.json') for k in ('one','two')},state_sha256=old.STATE,prior_pins=PINS,
        cases=result,all_stages_exact=exact,prospective_profile_pass=exact and distinct,historical_gate_waived=False,
        semantic_gain_pass=False,assimilation_pass=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','aggregate'))
    p.add_argument('--material',type=Path,required=True);p.add_argument('--weights',type=Path);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--replica',choices=('one','two'));a=p.parse_args()
    if a.phase=='run':old.require(a.weights is not None and a.replica is not None,'explicit inputs');run(a.material,a.weights,a.replica,a.output)
    else:aggregate(a.material,a.output)
if __name__=='__main__':main()
