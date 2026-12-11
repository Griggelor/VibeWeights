"""dev410: isolate actual-input reference residual divergence without loading Phi or Theta."""
import argparse,math,os,importlib.util
from pathlib import Path
import probe_phi_actual_cross_vendor as prev
core=prev.core;fixed=core.fixed;old=core.old
CONTRACT='dev410-actual-input-readout-stage-trace-v1'
CORE='1a1d95f76fa8c9b168a34eb86a6bf240d77ec3d8'
AGG='35c6addcc3b5f196a66c6e334433aac7fd5073a861ef51cbab01da92b8690b9e'
PINS={'intel':'dfc87179d9ace1e4f1fc097b79c4a953e316680cdc9c87a6e24ccb700bdf6b2e',
      'amd':'26b9c585c4df7941cba9108ddbfe64fd75760977b7ced9c02102fb9c42748e90'}
RAW={'intel':'8902602684302469529d5a4356af70c6108a3c367d2cddf4497b3f9a01ae3dba',
     'amd':'55309205593d1e5c1e2203a41147eee233a1bc92507718ee34b48cdd3672822d'}
REPLICAS=('r1','r2','r3')
require=core.require
def check_core():
    prev.check_core();core.cross.core()
    require(old.blob(Path(prev.__file__))==CORE,'exact dev409 source')
def pinned(folder):
    import torch
    require({p.name for p in folder.iterdir()}=={'intel','amd','aggregate'},'exact historical evidence set')
    g=folder/'aggregate'/'report.json';require(core.sha_file(g)==AGG,'exact dev409 aggregate')
    q=core.read(g);require(q['contract']==prev.CONTRACT and q['status']=='COMPLETED'
        and q['vendors']==['amd','intel'] and not q['actual_first_logit_cross_vendor_pass']
        and not q['full_sequence_qualified'] and not q['admission'] and not q['historical_gate_waived']
        and q['reference_report_sha256']==PINS['intel'] and q['results']['r1']['report_sha256']==PINS['amd'],
        'preserve historical failed strict gate')
    states={}
    for vendor,replica in [('intel','one'),('amd','r1')]:
        f=folder/vendor;require(core.sha_file(f/'report.json')==PINS[vendor]
            and core.sha_file(f/'raw.safetensors')==RAW[vendor],'exact historical raw archive')
        r,x=prev.load(f,replica)
        require(core.cross.vendor(r['cpu_model'])==vendor,'actual historical vendor')
        states[vendor]=x
    x,y=states.values()
    for i in range(len(core.PROMPTS)):
        require(all(torch.equal(x[f'{i}.{k}'],y[f'{i}.{k}']) for k in ('source','target','logits.base','logits.reference'))
            and not torch.equal(x[f'{i}.reference_delta'],y[f'{i}.reference_delta']),'actual input/logit identity and residual mismatch')
    return states
def run(folder,weights,replica,out):
    import torch
    from safetensors.torch import load_file,save_file
    import vibeweights.causal_instruction as native
    check_core();core.profile.verify_profile()
    require(torch.__version__=='2.10.0+cpu' and old.blob(Path(native.__file__))==old.CORE
        and importlib.util.find_spec('theta') is None,'unchanged original native core and profile')
    torch.set_num_threads(2);torch.manual_seed(405)
    hist=pinned(folder);f=weights/'restored.safetensors'
    require(core.sha_file(f)==old.FILE and core.sha_file(weights/'report.json')==old.PINS['one'],'exact dev400 saved weights')
    s=load_file(str(f));require(old.state_hash(s)==old.STATE,'actual tensor state')
    m=native.CausalInstructionAdapter(3072,width=64,max_fraction=.125).eval().requires_grad_(False);m.load_state_dict(s,strict=True)
    raw={};cases=[]
    with torch.inference_mode():
        for i,prompt in enumerate(core.PROMPTS):
            x,y=(hist['intel'][f'{i}.{k}'] for k in ('source','target'))
            a=fixed.reference(m,x,y);b=fixed.reference(m,x,y)
            require(tuple(a)==old.ORDER and all(torch.equal(a[k],b[k]) and torch.isfinite(a[k]).all() for k in old.ORDER),'exact finite same-process trace')
            native_delta=m(x,y)
            err=core.error(native_delta,a['delta'])
            require(err['exact'] or err['relative_l2']<=fixed.LIMIT,'unchanged diagnostic fidelity bound')
            raw[f'{i}.native_delta']=native_delta.contiguous().clone()
            for k,v in a.items():raw[f'{i}.{k}']=v.contiguous().clone()
            cases.append(dict(id=i,prompt=prompt,hashes={k:old.vector(v) for k,v in a.items()},
                native_sha256=old.vector(native_delta),error=err,same_process_exact=True,
                historical_reference_match={v:torch.equal(a['delta'],t[f'{i}.reference_delta']) for v,t in hist.items()},
                historical_native_match={v:torch.equal(native_delta,t[f'{i}.native_delta']) for v,t in hist.items()}))
    require(old.state_hash(m.state_dict())==old.STATE,'frozen actual weights')
    cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    out.mkdir(parents=True,exist_ok=False);file=out/'trace.safetensors';save_file(raw,str(file))
    core.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',replica=replica,cpu_model=cpu,profile=core.profile.PROFILE,
        torch=torch.__version__,state_sha256=old.STATE,prior_aggregate=AGG,prior_pins=PINS,cases=cases,raw_sha256=core.sha_file(file),
        phi_model_loaded=False,theta_executed=False,training_steps=0,admission=False))
def load(folder,name):
    import torch
    from safetensors.torch import load_file
    f=folder/'trace.safetensors';r=core.read(folder/'report.json')
    require({p.name for p in folder.iterdir()}=={'report.json','trace.safetensors'} and r['contract']==CONTRACT
        and r['status']=='COMPLETED' and r['replica']==name and r['profile']==core.profile.PROFILE and r['torch']=='2.10.0+cpu'
        and r['state_sha256']==old.STATE and r['prior_aggregate']==AGG and r['prior_pins']==PINS
        and r['raw_sha256']==core.sha_file(f) and not r['phi_model_loaded'] and not r['theta_executed']
        and r['training_steps']==0 and not r['admission'],'exact trace receipt')
    s=load_file(str(f));require(set(s)=={f'{i}.{k}' for i in range(len(core.PROMPTS)) for k in (*old.ORDER,'native_delta')},'complete raw trace')
    require([c['prompt'] for c in r['cases']]==list(core.PROMPTS),'fixed actual prompts')
    for i,c in enumerate(r['cases']):
        require(c['id']==i and c['same_process_exact'] and c['hashes']=={k:old.vector(s[f'{i}.{k}']) for k in old.ORDER}
            and c['native_sha256']==old.vector(s[f'{i}.native_delta']) and all(torch.isfinite(s[f'{i}.{k}']).all() for k in (*old.ORDER,'native_delta')),'raw stage tensor binding')
        prev.metric_match(core.error(s[f'{i}.native_delta'],s[f'{i}.delta']),c['error'])
    return r,s
def aggregate(folder,prior,out):
    import torch
    from itertools import combinations
    check_core();hist=pinned(prior)
    require({p.name for p in folder.iterdir()}==set(REPLICAS),'all predetermined hosts')
    loaded={k:load(folder/k,k) for k in REPLICAS}
    hosts={k:r['cpu_model'] for k,(r,s) in loaded.items()};historical={}
    for k,(r,s) in loaded.items():
        historical[k]=[]
        for i,c in enumerate(r['cases']):
            require(all(torch.equal(s[f'{i}.{n}'],hist['intel'][f'{i}.{n}']) for n in ('source','target')),'exact actual inputs')
            match={v:torch.equal(s[f'{i}.delta'],x[f'{i}.reference_delta']) for v,x in hist.items()}
            native_match={v:torch.equal(s[f'{i}.native_delta'],x[f'{i}.native_delta']) for v,x in hist.items()}
            require(match==c['historical_reference_match'] and native_match==c['historical_native_match'],'actual historical comparison')
            historical[k].append(dict(id=i,reference_match=match,native_match=native_match))
    pairs={}
    for k,j in combinations(REPLICAS,2):
        a,b=loaded[k][1],loaded[j][1];rows=[]
        for i in range(len(core.PROMPTS)):
            diff=[n for n in old.ORDER if not torch.equal(a[f'{i}.{n}'],b[f'{i}.{n}'])]
            require('source' not in diff and 'target' not in diff,'same input')
            rows.append(dict(id=i,first_difference=diff[0] if diff else None,different_stages=diff,
                delta_error=core.error(a[f'{i}.delta'],b[f'{i}.delta'])))
        pairs[k+'__'+j]=rows
    out.mkdir(parents=True,exist_ok=False)
    core.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',prior_aggregate=AGG,prior_pins=PINS,state_sha256=old.STATE,
        cpu_models=hosts,vendors=sorted(set(map(core.cross.vendor,hosts.values()))),historical=historical,pairs=pairs,
        receipts={k:core.sha_file(folder/k/'report.json') for k in REPLICAS},historical_gate_waived=False,
        repaired_profile_qualified=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('material','prior','weights','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS);a=p.parse_args()
    if a.phase=='run':
        try:run(a.prior,a.weights,a.replica,a.output)
        except Exception as exc:
            a.output.mkdir(parents=True,exist_ok=True)
            core.dump(a.output/'failure.json',dict(contract=CONTRACT,status='FAILED',error_type=type(exc).__name__,error=str(exc),admission=False));raise
    else:aggregate(a.material,a.prior,a.output)
if __name__=='__main__':main()
