"""dev421: same-host CE first-step interop diagnostic, separate from active dev417."""
import argparse
import hashlib
import json
import math
import os
import platform
from pathlib import Path
from unittest.mock import patch

CONTRACT='dev421-phi-first-update-interop-v1'
ROOT=Path(__file__).resolve().parents[1]
PROFILE='5aa430a492b340bc116e22ebfcb28cc9c73fcabb9e8f8c43130d04d3f4825108'
STUDY='ac4935f51b7d0a875c5c7cf021ec72cc8dab64eeb96920240d2387df3fec4a4c'
CORE='11ca86790f51c35eabe2f2bf71d19062b02db741'
BOUNDARY='888ffb83b82525eaa2f25b3bb21be159fb486029'
INTEROPS=(2,4)
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):return sha(p.read_bytes())
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,r):p.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def measure(a,b):
    import numpy as np
    require(a.dtype==b.dtype==np.float32 and a.shape==b.shape and a.size>0
        and np.isfinite(a).all() and np.isfinite(b).all(),'matching finite FP32 arrays')
    diff=a.astype('f8')-b.astype('f8')
    return dict(elements=int(a.size),differing=int(np.count_nonzero(a.view('u4')!=b.view('u4'))),
        max_abs=float(np.max(np.abs(diff))))
def check_sources():
    require(blob(ROOT/'scripts/probe_phi_profile_matched_learning.py')==CORE
        and blob(ROOT/'src/vibeweights/native_local_training.py')==BOUNDARY
        and file_sha(ROOT/'evidence/v08-dev417-fresh-matched-epoch.json')==STUDY,
        'exact active study training source and manifest')
def run(a):
    import torch
    from safetensors.torch import save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    check_sources()
    torch.set_num_threads(2);torch.set_num_interop_threads(a.interop)
    require(torch.get_num_threads()==2 and torch.get_num_interop_threads()==a.interop,'actual controlled threads')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport)
    require(pin==PROFILE,'qualified original profile')
    torch.manual_seed(old.task.SEED)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    dtype=logit_dtype(model,tok)
    schedule=old.schedule(old.task.cohort('practice'))
    epoch,row=schedule[0]
    pos,neg=old.targets(row,'a')
    require((epoch,row['id'],pos,neg)==(0,'practice-0-0','red','blue')
        and old.targets(row,'b-control')==(pos,neg),'same first shared practice target')
    ids=tuple(old.encode(tok,row['prompt']))
    tokens=old.task.target_tokens(tok,info)
    require(list(ids)==b['practice_tokens'][row['id']] and tokens==b['target_tokens'],'exact practice token ABI')
    environment=dict(cpu_model=next(l.split(':',1)[1].strip()
        for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,python=platform.python_version(),machine=platform.machine(),
        capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        torch_config_sha256=sha(torch.__config__.show().encode()),
        runner_name=os.environ.get('RUNNER_NAME'),job_id=os.environ.get('GITHUB_JOB'))
    require(environment['capability']=='AVX2','actual AVX2 dispatch')
    trials=[];raw={}
    for observed in (False,True):
        adapter=old.task.adapter(info['hidden_size'])
        require(model_hash(adapter)==b['initial_adapter_sha256'],'fresh exact initial state')
        before={k:v.detach().clone() for k,v in adapter.named_parameters()}
        boundary=NativeLocalTrainingBoundary(model,adapter,**old.model_args(model,info,dtype))
        kwargs=dict(learning_rate=old.task.LR,max_grad_norm=old.task.CLIP)
        calls=[]
        original=torch.autograd.grad
        def observer(*args,**kw):
            g=original(*args,**kw);calls.append(tuple(v.detach().clone() for v in g));return g
        if observed:
            with patch.object(torch.autograd,'grad',observer):
                receipt=boundary.step(ids,tuple(tokens[pos]),**kwargs)
        else:
            receipt=boundary.step(ids,tuple(tokens[pos]),**kwargs)
        require(receipt['steps']==1 and receipt['source_parameters_updated']==0,'actual local-only diagnostic update')
        after={k:v.detach().clone() for k,v in adapter.named_parameters()}
        trial=dict(observed=observed,receipt=receipt,before=b['initial_adapter_sha256'],after=model_hash(adapter))
        trials.append(trial)
        if observed:
            require(len(calls)==1 and len(calls[0])==len(before),'exact actual CE gradient call')
            grads=dict(zip(before,calls[0]))
            require(all(g.dtype==torch.float32 and torch.isfinite(g).all() for g in grads.values()),'actual finite gradients')
            norm=math.sqrt(sum(float(g.double().square().sum()) for g in grads.values()))
            scale=min(1.,old.task.CLIP/norm)
            require(norm==receipt['gradient_norm'] and scale==receipt['clip_scale'],'exact observed norm and clipping')
            with torch.no_grad():
                require(all(torch.equal(before[k].clone().add_(grads[k],alpha=-old.task.LR*scale),after[k])
                    for k in before),'exact replay of actual update')
            for tag,tensors in (('before',before),('gradient',grads),('after',after)):
                raw.update({tag+'.'+k:v.contiguous().clone() for k,v in tensors.items()})
            n=sum(g.numel() for g in grads.values())
            require(n==794752,'complete adapter gradient elements')
            fsum=math.sqrt(math.fsum(v for g in grads.values() for v in g.double().square().reshape(-1).tolist()))
    require(model_hash(model)==info['state_sha256'],'frozen source')
    repeat_exact=all(trials[0][k]==trials[1][k] for k in ('before','after','receipt'))
    a.output.mkdir(parents=True,exist_ok=False)
    f=a.output/'raw.safetensors';save_file(raw,str(f))
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',environment=environment,source=info,
        prior_profile_sha256=pin,study_manifest_sha256=STUDY,initial_state=b['initial_adapter_sha256'],
        row=row['id'],prompt_tokens=list(ids),target_tokens=tokens[pos],trials=trials,observer_exact=repeat_exact,
        raw_sha256=file_sha(f),raw_hashes={k:tensor_hash(v) for k,v in raw.items()},gradient_elements=n,
        fsum_norm=fsum,diagnostic_updates=2,study_continued=False,held_model_read=False,assessment_authorized=False,admission=False))
def load(folder,interop):
    import numpy as np
    from safetensors.numpy import load_file
    require(set(p.name for p in folder.iterdir())=={'report.json','raw.safetensors'},'exact diagnostic members')
    r=read(folder/'report.json');f=folder/'raw.safetensors'
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['environment']['interop_threads']==interop
        and r['study_manifest_sha256']==STUDY and r['prior_profile_sha256']==PROFILE and r['diagnostic_updates']==2
        and not any(r[k] for k in ('study_continued','held_model_read','assessment_authorized','admission'))
        and file_sha(f)==r['raw_sha256'],'exact diagnostic scope and raw file')
    t=load_file(str(f));require(set(t)==set(r['raw_hashes']) and len(t)==21,'all 21 raw tensors')
    for k,v in t.items():
        require(v.dtype==np.float32 and np.isfinite(v).all()
            and sha(b'torch.float32'+json.dumps(list(v.shape)).encode()+v.tobytes())==r['raw_hashes'][k],'raw tensor hash')
    for tag in ('before','after'):
        h=hashlib.sha256()
        for k in sorted(x for x in t if x.startswith(tag+'.')):
            h.update(k[len(tag)+1:].encode()+b'\0'+r['raw_hashes'][k].encode()+b'\0')
        require(h.hexdigest()==r['trials'][1][tag],'actual observed state binding')
    return r,t
def aggregate(a):
    x,xt=load(a.folder/'interop2',2);y,yt=load(a.folder/'interop4',4)
    require({k:v for k,v in x['environment'].items() if k!='interop_threads'}==
        {k:v for k,v in y['environment'].items() if k!='interop_threads'},'same recorded runner and backend')
    require(all(x[k]==y[k] for k in ('source','initial_state','row','prompt_tokens','target_tokens','prior_profile_sha256')),
        'same exact incoming source and task')
    require(set(xt)==set(yt),'complete comparison tensors')
    metrics={k:measure(xt[k],yt[k]) for k in xt}
    require(all(v['differing']==0 for k,v in metrics.items() if k.startswith('before.')),'exact incoming adapter bytes')
    exact=lambda tag:all(v['differing']==0 for k,v in metrics.items() if k.startswith(tag+'.'))
    a.output.mkdir(parents=True,exist_ok=False)
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',reports={str(i):file_sha(a.folder/f'interop{i}'/'report.json') for i in INTEROPS},
        environments=[x['environment'],y['environment']],observer_exact=[x['observer_exact'],y['observer_exact']],
        gradient_exact=exact('gradient'),update_exact=exact('after'),metrics=metrics,
        interop_only_comparison_qualified=x['observer_exact'] and y['observer_exact'],
        diagnostic_updates=4,full_training_profile_qualified=False,study_continued=False,
        historical_cause_proven=False,held_model_read=False,assessment_authorized=False,admission=False))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','aggregate'))
    p.add_argument('--interop',type=int,choices=INTEROPS)
    for k in ('baseline','diagnostic','transport','folder','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    require(a.output is not None,'explicit output')
    if a.phase=='run':
        require(a.interop is not None and all(getattr(a,k) is not None for k in ('baseline','diagnostic','transport')),'explicit inputs')
        run(a)
    else:
        require(a.folder is not None,'explicit result folder');aggregate(a)
if __name__=='__main__':main()
