"""dev398: isolate first actual Theta decoder SDPA on captured Q/K/V."""
import argparse
import gc
import hashlib
import inspect
from pathlib import Path
import probe_theta_avx2_all_arm_portability as old
import probe_theta_module_dispatch_trace as trace
from probe_native_bootstrap_comparison import read,dump,require,sha_file,tensor_hash

CONTRACT='dev398-theta-native-sdpa-isolation-v1'
TRACE_PIN='4cd0840c712dc7869990edcfdaad59e2bd7dcbd96f31262eaf4242e84934f867'
SOURCE_BLOB='0aecdae1b1c93178dc3789fba0aaf483dfc0ec5f'
ARM='b'
MODULE='autoencoder.decoder.transformer.transformer.0.attn'
REPLICAS=('one','two')
KEYS=('q','k','v','default','default_repeat','math','math_repeat')

def prior(folder):
    p=folder/'report.json'
    require(set(x.name for x in folder.iterdir())=={'report.json'} and sha_file(p)==TRACE_PIN,'exact audited dev395 trace aggregate')
    r=read(p);d=r['trace_comparison']['first_difference']
    require(r['contract']==trace.CONTRACT and r['status']=='COMPLETED' and r['arm']==ARM
        and not r['decoded_states_exact'] and r['distinct_cpu_models']
        and d['index']==24 and d['same_module_phase']
        and d['one']['module']==d['two']['module']==MODULE+'.c_proj'
        and d['one']['phase']==d['two']['phase']=='input'
        and not r['root_cause_proven'] and not r['portability_qualified']
        and not r['historical_gate_waived'] and not r['admission'] and r['training_steps']==0,
        'actual first observed divergence before output projection')
    return r

def blob(p):
    data=Path(p).read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def metric(x,y):
    import torch
    require(x.shape==y.shape and x.dtype==y.dtype,'tensor ABI')
    a=x.double();b=y.double();d=a-b
    return dict(exact=torch.equal(x,y),unequal=int((x!=y).sum()),max_abs=float(d.abs().max()),
        rms=float(d.square().mean().sqrt()),relative_l2=float(d.norm()/a.norm()) if bool(a.norm()>0) else None)

def capture(snapshot,bundle,qualification,negative,replica,out):
    import torch
    from torch.nn import functional as F
    from torch.nn.attention import sdpa_kernel,SDPBackend
    from safetensors.torch import save_file
    import theta.model.gpt_transformer as upstream
    prior(negative);old.profile.verify_profile()
    require(blob(inspect.getfile(upstream))==SOURCE_BLOB,'exact upstream attention source blob')
    # Only first native decoder self-attention; stop at its output projection input.
    # This is deliberately not a full decode or a recovered weight candidate.
    class Captured(Exception):pass
    loaded=[];handles=[];active=[False];data={};layout={};projection=[]
    orig_load=old.size.load;orig_sdpa=F.scaled_dot_product_attention
    def before(_m,_args):
        require(not active[0] and not data,'single first decoder attention call')
        active[0]=True
    def sdpa(q,k,v,*args,**kwargs):
        if not active[0]:return orig_sdpa(q,k,v,*args,**kwargs)
        require(not data and not args and not kwargs,'pinned native unmasked noncausal SDPA call')
        require(q.shape==k.shape==v.shape and q.dtype==k.dtype==v.dtype==torch.bfloat16
            and q.ndim==4 and q.shape[0]==1 and q.shape[2]==2048,'actual first full-window tensor ABI')
        for n,t in zip(('q','k','v'),(q,k,v)):
            # Preserve live views and original stride layout for backend comparison.
            data[n]=t.detach();layout[n]=list(t.stride())
        y=orig_sdpa(q,k,v)
        data['default']=y.detach();layout['default']=list(y.stride())
        return y
    def stop(_m,args):
        require(active[0] and set(data)=={'q','k','v','default'} and len(args)==1,'first native SDPA observed')
        y=data['default'];expected=y.transpose(1,2).contiguous().view(1,2048,-1)
        require(torch.equal(args[0],expected),'exact projection input from observed SDPA output')
        projection.append(tensor_hash(args[0]))
        active[0]=False
        raise Captured()
    def load(*a,**k):
        p=orig_load(*a,**k);loaded.append(p)
        module=dict(p.model.named_modules())[MODULE]
        require(isinstance(module,upstream.SelfAttention),'actual first decoder attention')
        handles.extend((module.register_forward_pre_hook(before),module.c_proj.register_forward_pre_hook(stop)))
        return p
    try:
        old.size.load=load;F.scaled_dot_product_attention=sdpa
        try:old.decode(snapshot,bundle,qualification,replica,out/'not-produced',ARM)
        except Captured:pass
        else:raise RuntimeError('first actual SDPA capture did not interrupt decoder')
    finally:
        F.scaled_dot_product_attention=orig_sdpa;old.size.load=orig_load
        for h in handles:h.remove()
    require(len(loaded)==1 and len(projection)==1 and set(data)=={'q','k','v','default'},'exact one captured first call')
    require(old.ref.state_digest(loaded[0].model.state_dict())==old.bundle.THETA_STATE,'unchanged frozen Theta')
    del handles,loaded;gc.collect()
    q,k,v=[data[n] for n in ('q','k','v')]
    with torch.inference_mode():
        data['default_repeat']=orig_sdpa(q,k,v)
        with sdpa_kernel(SDPBackend.MATH):
            data['math']=orig_sdpa(q,k,v)
            data['math_repeat']=orig_sdpa(q,k,v)
    require(set(data)==set(KEYS) and all(t.shape==q.shape and t.dtype==q.dtype and bool(torch.isfinite(t).all()) for t in data.values()),'finite complete actual tensors')
    require(torch.equal(data['default'],data['default_repeat']) and torch.equal(data['math'],data['math_repeat']),'same-process repeated actual SDPA')
    out.mkdir(parents=True,exist_ok=False)
    f=out/'sdpa.safetensors'
    save_file({k:t.contiguous().clone() for k,t in data.items()},str(f))
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,replica=replica,profile=old.profile.PROFILE,
        upstream_blob=SOURCE_BLOB,trace_pin=TRACE_PIN,theta_state_sha256=old.bundle.THETA_STATE,
        bundle_manifest_sha256=old.MANIFESTS[ARM],input_layout=layout,
        tensor_hashes={k:tensor_hash(t) for k,t in data.items()},file_sha256=sha_file(f),
        projection_input_sha256=projection[0],same_process_default_exact=True,same_process_math_exact=True,
        default_vs_math=metric(data['default'],data['math']),backend=old.diagnostic.cpu_receipt(),
        full_decoder_executed=False,root_cause_proven=False,portability_qualified=False,
        historical_gate_waived=False,training_steps=0,admission=False))

def aggregate(folder,out):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both fixed independent replicas')
    reports={};states={}
    for name in REPLICAS:
        d=folder/name;r=read(d/'report.json')
        require(set(p.name for p in d.iterdir())=={'report.json','sdpa.safetensors'}
            and r['contract']==CONTRACT and r['status']=='COMPLETED' and r['arm']==ARM and r['replica']==name
            and r['profile']==old.profile.PROFILE and r['trace_pin']==TRACE_PIN and r['upstream_blob']==SOURCE_BLOB
            and r['theta_state_sha256']==old.bundle.THETA_STATE and r['bundle_manifest_sha256']==old.MANIFESTS[ARM]
            and r['same_process_default_exact'] and r['same_process_math_exact']
            and not r['full_decoder_executed'] and not r['root_cause_proven'] and not r['portability_qualified']
            and not r['historical_gate_waived'] and not r['admission'] and r['training_steps']==0
            and sha_file(d/'sdpa.safetensors')==r['file_sha256'],'exact actual SDPA receipt')
        s=load_file(str(d/'sdpa.safetensors'))
        require(set(s)==set(KEYS) and {k:tensor_hash(v) for k,v in s.items()}==r['tensor_hashes']
            and torch.equal(s['default'],s['default_repeat']) and torch.equal(s['math'],s['math_repeat'])
            and tensor_hash(s['default'].transpose(1,2).contiguous().view(1,2048,-1))==r['projection_input_sha256'],
            'raw tensor binding')
        states[name]=s;reports[name]=r
    x,y=states['one'],states['two']
    comparisons={k:metric(x[k],y[k]) for k in KEYS}
    inputs_exact=all(comparisons[k]['exact'] for k in ('q','k','v')) and reports['one']['input_layout']==reports['two']['input_layout']
    distinct=reports['one']['backend']['cpu']['model name']!=reports['two']['backend']['cpu']['model name']
    localized=inputs_exact and not comparisons['default']['exact'] and distinct
    math_exact=inputs_exact and comparisons['math']['exact'] and distinct
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,trace_pin=TRACE_PIN,upstream_blob=SOURCE_BLOB,
        receipts={k:sha_file(folder/k/'report.json') for k in REPLICAS},backends={k:r['backend'] for k,r in reports.items()},
        comparisons=comparisons,inputs_exact=inputs_exact,distinct_cpu_models=distinct,
        actual_sdpa_divergence_localized=localized,math_backend_exact_on_observed_inputs=math_exact,
        full_decoder_executed=False,root_cause_proven=False,portability_qualified=False,
        historical_gate_waived=False,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('capture','aggregate'))
    for k in ('snapshot-file','bundle','prior','negative','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args();require(a.output is not None,'explicit output')
    if a.phase=='capture':
        require(all(v is not None for v in (a.snapshot_file,a.bundle,a.prior,a.negative,a.replica)),'explicit capture dependencies')
        capture(a.snapshot_file,a.bundle,a.prior,a.negative,a.replica,a.output)
    else:
        require(a.material is not None,'explicit aggregate material');aggregate(a.material,a.output)
if __name__=='__main__':main()
