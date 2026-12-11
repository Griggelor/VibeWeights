"""dev402: isolate native readout divergence on exact dev400 restored adapter."""
import argparse,hashlib,json,math,os
from pathlib import Path
CONTRACT='dev402-native-only-readout-trace-v1'
PINS={'one':'8602b44e816fb1b2d13dc05cbc118cf7f9a31dcbea61a1d116d01176d0f590e3',
      'two':'487654778c0837b241256a816303251b2d3b297fe8a270136026f31da7542a72',
      'aggregate':'12cd33246ea69c725f912cf113ac1efa865f822599a8bb4fd62f825314fa75c4'}
STATE='10c939a900fb5f47b5fe92eaeee0ad744ce80da9ffb6ce846d89919b46f326f3'
FILE='0c58e7c5cc8996875a11837b75685036e47563266abfd88615f8d8f13992031b'
CORE='7681f1265fade4a15b8a610d1afaba1c083507b6'
PROFILE={'OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','MKL_CBWR':'AVX2','MKL_DYNAMIC':'FALSE','OMP_DYNAMIC':'FALSE',
         'ATEN_CPU_CAPABILITY':'avx2','ONEDNN_MAX_CPU_ISA':'AVX2','DNNL_MAX_CPU_ISA':'AVX2'}
CASES=tuple((s,n) for s in (37901,37902) for n in (1,8,32))
ORDER=('source','target','src','cur','q','k','v','scores','attn','context','mix','hidden','unbounded','cap','scale','delta')
def require(x,msg):
    if not x:raise RuntimeError(msg)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_bytes())
def dump(f,r):f.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n',encoding='utf-8')
def blob(f):
    b=f.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def vector(t):
    import torch
    t=t.detach().cpu().contiguous()
    return hashlib.sha256(str(t.dtype).encode()+b'\0'+repr(tuple(t.shape)).encode()+b'\0'+t.view(torch.uint8).numpy().tobytes()).hexdigest()
def state_hash(state):
    h=hashlib.sha256()
    for name,t in sorted(state.items()):h.update(name.encode()+b'\0'+vector(t).encode()+b'\0')
    return h.hexdigest()
def trace(m,source,target):
    # Diagnostic mirror, not a production substitute; require exact real-forward output.
    import torch
    def normalize(x):
        z=x.detach().double()
        return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
    src=normalize(source);cur=normalize(target)
    q=m.query(cur);k=m.key(src);v=m.value(src)
    n=source.shape[1];mask=torch.ones((n,n),dtype=torch.bool,device=source.device).tril()
    scores=(q@k.transpose(-1,-2))/math.sqrt(m.width)
    attn=scores.masked_fill(~mask,float('-inf')).softmax(-1)
    context=attn@v
    mix=m.mix(torch.cat((q,context+m.instruction),-1))
    hidden=torch.tanh(mix);unbounded=m.output(hidden)
    cap=target.detach().double().norm(dim=-1,keepdim=True)*m.max_fraction
    scale=torch.minimum(torch.ones_like(cap),cap/unbounded.double().norm(dim=-1,keepdim=True).clamp_min(1e-12))
    delta=(unbounded.double()*scale).float()
    return {k:v for k,v in zip(ORDER,(source,target,src,cur,q,k,v,scores,attn,context,mix,hidden,unbounded,cap,scale,delta))}
def first_difference(x,y):
    return next((k for k in ORDER if x[k]!=y[k]),None)
def prior(folder):
    require(set(p.name for p in folder.iterdir())==set(PINS),'exact dev400 evidence directories')
    reports={}
    for name in PINS:
        p=folder/name/'report.json';require(sha(p)==PINS[name],'exact original report '+name);reports[name]=read(p)
    g=reports['aggregate']
    require(g['contract']=='dev400-theta-fp64-attention-decoder-v1' and g['exact'] and g['distinct_cpu_models']
        and not g['readout_exact'] and not g['cross_cpu_decoder_profile_pass']
        and g['states']=={'one':STATE,'two':STATE} and g['receipts']=={k:PINS[k] for k in ('one','two')}
        and not g['admission'],'preserved failed overall gate')
    for name in ('one','two'):
        f=folder/name/'restored.safetensors'
        require(sha(f)==FILE==reports[name]['restored_file_sha256'] and reports[name]['restored_state_sha256']==STATE,
            'exact saved material '+name)
    require((folder/'one'/'restored.safetensors').read_bytes()==(folder/'two'/'restored.safetensors').read_bytes(),'actual byte identity')
    return reports
def run(folder,replica,out):
    import torch
    from safetensors.torch import load_file,save_file
    import vibeweights.causal_instruction as core
    import importlib.util
    require(blob(Path(core.__file__))==CORE and importlib.util.find_spec('theta') is None,'exact native core; no Theta installed')
    require(all(os.environ.get(k)==v for k,v in PROFILE.items()) and torch.__version__=='2.14.1+cpu'
        and torch.backends.cpu.get_cpu_capability()=='AVX2','explicit original arithmetic profile')
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.backends.mkldnn.enabled=False
    reports=prior(folder);s=load_file(str(folder/'one'/'restored.safetensors'))
    require(state_hash(s)==STATE,'actual saved state')
    torch.manual_seed(343);m=core.CausalInstructionAdapter(3072,width=64,max_fraction=.125).eval().requires_grad_(False)
    m.load_state_dict(s,strict=True)
    cases=[];raw={}
    with torch.inference_mode():
        for seed in (37901,37902):
            rng=torch.Generator().manual_seed(seed)
            for n in (1,8,32):
                x=torch.randn(2,n,3072,generator=rng);y=torch.randn(2,n,3072,generator=rng)
                i=len(cases);a=trace(m,x,y);b=trace(m,x,y);native=m(x,y)
                require(torch.equal(native,a['delta']) and all(torch.equal(a[k],b[k]) for k in ORDER),'exact within-process native/trace replay')
                hashes={k:vector(v) for k,v in a.items()}
                require(all(hashes['source']==reports[z]['readout'][i]['source_sha256'] and
                    hashes['target']==reports[z]['readout'][i]['target_sha256'] for z in ('one','two')),'exact original readout input hashes')
                require(all(torch.isfinite(v).all() for v in a.values()),'finite stages')
                for k,v in a.items():raw[f'{i}.{k}']=v.contiguous().clone()
                cases.append(dict(seed=seed,length=n,hashes=hashes,native_trace_exact=True,
                    historical_delta_match={z:hashes['delta']==reports[z]['readout'][i]['delta_sha256'] for z in ('one','two')}))
    require(state_hash(m.state_dict())==STATE,'frozen native state')
    cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    out.mkdir(parents=True,exist_ok=False);f=out/'trace.safetensors';save_file(raw,str(f))
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',replica=replica,cpu_model=cpu,torch=torch.__version__,profile=PROFILE,
        state_sha256=STATE,prior_pins=PINS,cases=cases,raw_sha256=sha(f),theta_installed=False,training_steps=0,admission=False))
def load_trace(folder,name):
    import torch
    from safetensors.torch import load_file
    require({p.name for p in folder.iterdir()}=={'report.json','trace.safetensors'},'exact trace members')
    r=read(folder/'report.json');f=folder/'trace.safetensors'
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['replica']==name and r['state_sha256']==STATE
        and r['prior_pins']==PINS and r['profile']==PROFILE and r['torch']=='2.14.1+cpu' and not r['theta_installed']
        and r['training_steps']==0 and not r['admission'] and r['raw_sha256']==sha(f),'exact trace metadata')
    s=load_file(str(f));require(set(s)=={f'{i}.{k}' for i in range(len(CASES)) for k in ORDER},'complete raw stages')
    require([(c['seed'],c['length']) for c in r['cases']]==list(CASES),'fixed cases')
    for i,c in enumerate(r['cases']):
        require(c['native_trace_exact'] and c['hashes']=={k:vector(s[f'{i}.{k}']) for k in ORDER},'raw tensor hashes')
        require(all(torch.isfinite(s[f'{i}.{k}']).all() for k in ORDER),'finite raw stages')
    return r,s
def aggregate(folder,out):
    import torch
    a,x=load_trace(folder/'one','one');b,y=load_trace(folder/'two','two')
    results=[]
    for i,(seed,n) in enumerate(CASES):
        stages={}
        for k in ORDER:
            v,w=x[f'{i}.{k}'],y[f'{i}.{k}']
            require(v.shape==w.shape and v.dtype==w.dtype,'same ABI')
            d=v.double()-w.double();norm=float(v.double().norm())
            stages[k]=dict(exact=torch.equal(v,w),different=int((v!=w).sum()),max_abs=float(d.abs().max()),relative_l2=float(d.norm())/norm if norm else None)
        first=first_difference(a['cases'][i]['hashes'],b['cases'][i]['hashes'])
        require(stages['source']['exact'] and stages['target']['exact'],'exact inputs')
        results.append(dict(seed=seed,length=n,first_difference=first,stages=stages))
    distinct=a['cpu_model']!=b['cpu_model']
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',state_sha256=STATE,prior_pins=PINS,
        receipts={k:sha(folder/k/'report.json') for k in ('one','two')},cpu_models=[a['cpu_model'],b['cpu_model']],
        distinct_cpu_models=distinct,cases=results,all_delta_exact=all(r['stages']['delta']['exact'] for r in results),
        historical_gate_waived=False,decoder_profile_qualified=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','aggregate'))
    p.add_argument('--material',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--replica',choices=('one','two'))
    a=p.parse_args()
    if a.phase=='run':require(a.replica is not None,'replica');run(a.material,a.replica,a.output)
    else:aggregate(a.material,a.output)
if __name__=='__main__':main()
