"""dev399: explicit FP64 attention arithmetic on exact saved actual Theta Q/K/V."""
import argparse
import hashlib
import math
import os
from pathlib import Path
import probe_theta_native_sdpa_isolation as old
from probe_native_bootstrap_comparison import read,dump,require,sha_file,tensor_hash

CONTRACT='dev399-theta-sdpa-reference-arithmetic-v1'
AGG='496f9431316dab2057f4facdccd0c3904728bdc429176877cca41f272e1a2fdd'
PINS={'one':'a39eac00fcae4bfefd9c73ee395d3ae678be18d3e95e5bf01998d6eb1be5670e',
      'two':'5b6fadbc23bcd88481c43dc10bb4df7834c0635031251680a5dbad10e7104fbd'}
PROFILE={'ATEN_CPU_CAPABILITY':'avx2','ONEDNN_MAX_CPU_ISA':'AVX2',
         'DNNL_MAX_CPU_ISA':'AVX2','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1',
         'MKL_CBWR':'AVX2','MKL_DYNAMIC':'FALSE','OMP_DYNAMIC':'FALSE'}
BLOCK=128
BOUND=.002
REPLICAS=('one','two')

def dependency(folder,aggregate):
    import torch
    from safetensors.torch import load_file
    p=aggregate/'report.json';require(sha_file(p)==AGG,'exact independently audited dev398 aggregate')
    a=read(p)
    require(a['contract']==old.CONTRACT and a['status']=='COMPLETED'
        and a['actual_sdpa_divergence_localized'] and a['inputs_exact'] and a['distinct_cpu_models']
        and not a['math_backend_exact_on_observed_inputs'] and a['receipts']==PINS
        and not a['portability_qualified'] and not a['admission'],'preserve actual negative')
    data={};reports={}
    for name in REPLICAS:
        d=folder/name;r=read(d/'report.json')
        require(set(p.name for p in d.iterdir())=={'report.json','sdpa.safetensors'}
            and sha_file(d/'report.json')==PINS[name] and r['replica']==name
            and sha_file(d/'sdpa.safetensors')==r['file_sha256'],'exact raw prior receipt')
        s=load_file(str(d/'sdpa.safetensors'))
        require(set(s)==set(old.KEYS) and {k:tensor_hash(t) for k,t in s.items()}==r['tensor_hashes']
            and torch.equal(s['default'],s['default_repeat']) and torch.equal(s['math'],s['math_repeat']),
            'exact saved actual tensors')
        reports[name]=r;data[name]=s
    x,y=data['one'],data['two']
    require(all(torch.equal(x[k],y[k]) for k in ('q','k','v'))
        and reports['one']['input_layout']==reports['two']['input_layout']
        and not torch.equal(x['default'],y['default']) and not torch.equal(x['math'],y['math'])
        and list(x['q'].shape)==[1,24,2048,128] and x['q'].dtype==torch.bfloat16,
        'exact actual QKV and negative outputs')
    return data

def reference(q,k,v,block=BLOCK):
    import torch
    require(q.shape==k.shape==v.shape and q.ndim==4 and q.dtype==k.dtype==v.dtype,'input ABI')
    B,H,T,D=q.shape
    out=torch.empty(q.shape,dtype=torch.float64)
    receipts=[]
    with torch.inference_mode():
        for b in range(B):
            for h in range(H):
                qh=q[b,h].double().contiguous()
                kh=k[b,h].double().contiguous()
                vh=v[b,h].double().contiguous()
                for start in range(0,T,block):
                    z=qh[start:start+block]@kh.T
                    scaled=z*(1./math.sqrt(D))
                    shifted=scaled-scaled.max(-1,keepdim=True).values
                    e=shifted.exp();den=e.sum(-1,keepdim=True);p=e/den
                    result=p@vh
                    require(bool(torch.isfinite(result).all()),'finite reference')
                    out[b,h,start:start+block]=result
                    receipts.append(dict(b=b,h=h,start=start,rows=result.shape[0],
                        qk=tensor_hash(z),scaled=tensor_hash(scaled),shifted=tensor_hash(shifted),
                        exp=tensor_hash(e),denominator=tensor_hash(den),probability=tensor_hash(p),
                        pv=tensor_hash(result),rounded=tensor_hash(result.to(q.dtype))))
    return out,receipts

def execute(folder,aggregate,replica,out):
    import torch
    from safetensors.torch import save_file
    require(all(os.environ.get(k)==v for k,v in PROFILE.items())
        and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.backends.mkl.is_available()
        and os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1',
        'explicit single-thread reference environment')
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True);torch.backends.mkldnn.enabled=False
    data=dependency(folder,aggregate);x=data['one']
    r,stages=reference(x['q'],x['k'],x['v'])
    second,repeat=reference(x['q'],x['k'],x['v'])
    rounded=r.to(x['q'].dtype)
    require(torch.equal(r,second) and stages==repeat,'exact within-process FP64 arithmetic repeat')
    metrics={name:{k:old.metric(data[name][k],rounded) for k in ('default','math')} for name in REPLICAS}
    within=all(v['relative_l2'] is not None and v['relative_l2']<=BOUND for ms in metrics.values() for v in ms.values())
    out.mkdir(parents=True,exist_ok=False);f=out/'reference.safetensors'
    save_file({'fp64':r.contiguous(),'bf16':rounded.contiguous()},str(f))
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',replica=replica,
        profile=PROFILE,aggregate_sha256=AGG,prior_pins=PINS,block=BLOCK,
        input_hashes={k:tensor_hash(x[k]) for k in ('q','k','v')},stages=stages,
        fp64_sha256=tensor_hash(r),bf16_sha256=tensor_hash(rounded),file_sha256=sha_file(f),
        same_process_exact=True,metrics=metrics,relative_l2_bound=BOUND,within_reference_bound=within,
        backend=old.old.diagnostic.cpu_receipt(),theta_loaded=False,model_executed=False,
        historical_gate_waived=False,portability_qualified=False,training_steps=0,admission=False))

def aggregate(folder,out):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both fixed replicas')
    reports={};states={}
    for name in REPLICAS:
        d=folder/name;r=read(d/'report.json')
        require(set(p.name for p in d.iterdir())=={'report.json','reference.safetensors'}
            and r['contract']==CONTRACT and r['status']=='COMPLETED' and r['replica']==name
            and r['profile']==PROFILE and r['aggregate_sha256']==AGG and r['prior_pins']==PINS
            and r['block']==BLOCK and r['same_process_exact'] and len(r['stages'])==24*16
            and r['relative_l2_bound']==BOUND and r['backend']['threads']==1
            and r['backend']['capability']=='AVX2' and not r['backend']['mkldnn_enabled']
            and not r['theta_loaded'] and not r['model_executed'] and not r['historical_gate_waived']
            and not r['portability_qualified'] and not r['admission'] and r['training_steps']==0
            and sha_file(d/'reference.safetensors')==r['file_sha256'],'exact reference receipt')
        s=load_file(str(d/'reference.safetensors'))
        require(set(s)=={'fp64','bf16'} and tensor_hash(s['fp64'])==r['fp64_sha256']
            and tensor_hash(s['bf16'])==r['bf16_sha256'] and torch.equal(s['fp64'].bfloat16(),s['bf16']),
            'actual saved reference and exact rounding')
        reports[name]=r;states[name]=s
    a,b=reports['one'],reports['two'];require(a['input_hashes']==b['input_hashes'],'same actual inputs')
    keys=('qk','scaled','shifted','exp','denominator','probability','pv','rounded')
    counts={k:0 for k in keys};first=None
    for x,y in zip(a['stages'],b['stages']):
        require(all(x[k]==y[k] for k in ('b','h','start','rows')),'same block order')
        for k in keys:
            counts[k]+=int(x[k]!=y[k])
            if first is None and x[k]!=y[k]:first=dict(head=x['h'],start=x['start'],stage=k)
    metrics={k:old.metric(states['one'][k],states['two'][k]) for k in ('fp64','bf16')}
    distinct=a['backend']['cpu']['model name']!=b['backend']['cpu']['model name']
    bounded=a['within_reference_bound'] and b['within_reference_bound']
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',profile=PROFILE,aggregate_sha256=AGG,
        receipts={k:sha_file(folder/k/'report.json') for k in REPLICAS},
        backends={k:r['backend'] for k,r in reports.items()},stage_different_blocks=counts,
        first_observed_stage_difference=first,output_comparisons=metrics,distinct_cpu_models=distinct,
        within_reference_bound=bounded,
        bounded_bf16_reference_exact=distinct and bounded and metrics['bf16']['exact'],
        theta_loaded=False,model_executed=False,full_decoder_qualified=False,
        historical_gate_waived=False,portability_qualified=False,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('prior','aggregate','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args();require(a.output is not None,'explicit output')
    if a.phase=='run':execute(a.prior,a.aggregate,a.replica,a.output)
    else:aggregate(a.material,a.output)
if __name__=='__main__':main()
