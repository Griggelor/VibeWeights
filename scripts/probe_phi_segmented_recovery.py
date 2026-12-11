"""dev401: recover only interrupted dev392 contrastive B-control, exact replay."""
import argparse,hashlib,json
from pathlib import Path
CONTRACT='dev401-phi-segmented-recovery-v1'
PROGRESS='ea7f93c7369f4caadbbe812d10791a7d7eeefcbce6de5b8bdb288b250bfef283'
MANIFEST='5aa430a492b340bc116e22ebfcb28cc9c73fcabb9e8f8c43130d04d3f4825108'
CORE='11ca86790f51c35eabe2f2bf71d19062b02db741'
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
    data=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def read(p):return json.loads(p.read_bytes())
def check_prefix(actual,original):
    require(len(actual)<=32 and len(original)==28,'fixed progress length')
    n=min(len(actual),len(original))
    require(actual[:n]==original[:n],'exact original interrupted update prefix')
def read_checkpoint(folder,original,hash_state):
    require({p.name for p in folder.iterdir()}=={'checkpoint.safetensors','checkpoint.json'},'exact checkpoint members')
    r=read(folder/'checkpoint.json')
    require(r['contract']==CONTRACT and r['status']=='CHECKPOINT' and r['progress_sha256']==PROGRESS
        and r['manifest_sha256']==MANIFEST and r['steps_completed']==16
        and len(r['progress']['steps'])==16 and r['progress']['training_steps']==16
        and r['progress']['status']=='FAILED' and r['progress']['method']=='contrastive'
        and r['progress']['arm']=='b-control' and not r['progress']['held_model_read'] and not r['progress']['admission']
        and r['file_sha256']==sha(folder/'checkpoint.safetensors'),'exact frozen checkpoint')
    check_prefix(r['progress']['steps'],original)
    require(hash_state(folder/'checkpoint.safetensors')==r['state_sha256']==r['progress']['steps'][-1]['after'],'actual checkpoint state')
    return r
def run(a):
    import torch
    from safetensors.torch import load_file,save_file
    import probe_phi_profile_matched_learning as old
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_bf16_native_transport import logit_dtype
    from probe_native_bootstrap_comparison import model_hash,load_candidate,dump
    task=old.task
    require(blob(Path(old.__file__))==CORE and sha(old.MANIFEST)==MANIFEST,'exact original activated source')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport)
    p=a.interrupted/'progress.json'
    require({x.name for x in a.interrupted.iterdir()}=={'progress.json'} and sha(p)==PROGRESS,'exact aborted progress')
    orig=read(p)
    require(orig['contract']==old.CONTRACT and orig['status']=='FAILED' and orig['method']=='contrastive'
        and orig['arm']=='b-control' and orig['training_steps']==len(orig['steps'])==28
        and orig['cohort']==task.COHORT and orig['source']==b['source'] and orig['prerequisites_sha256']==pin==MANIFEST
        and orig['initial_adapter_sha256']==b['initial_adapter_sha256'] and not orig['held_model_read'] and not orig['admission'],'exact original scope')
    torch.set_num_threads(2);torch.manual_seed(task.SEED)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);dtype=logit_dtype(model,tok)
    adapter=task.adapter(info['hidden_size'])
    init=model_hash(adapter)
    require(init==b['initial_adapter_sha256'],'exact initial state')
    tokens=task.target_tokens(tok,info)
    require(tokens==b['target_tokens'],'exact targets')
    parts=task.preflight()
    practice={row['id']:list(old.encode(tok,row['prompt'])) for row in parts['practice']}
    require(practice==b['practice_tokens'],'exact practice binding')
    if a.segment=='one':
        require(a.checkpoint is None,'no checkpoint for initial replay')
        r=dict(contract=old.CONTRACT,status='FAILED',cohort=task.COHORT,method='contrastive',arm='b-control',
            prerequisites_sha256=pin,source=b['source'],steps=[],training_steps=0,held_model_read=False,admission=False,
            initial_adapter_sha256=init)
        start,end=0,16
    else:
        require(a.checkpoint is not None,'explicit checkpoint')
        def hash_state(f):
            adapter.load_state_dict(load_file(str(f)),strict=True)
            return model_hash(adapter)
        cp=read_checkpoint(a.checkpoint,orig['steps'],hash_state)
        r=cp['progress']
        require({k:v for k,v in r.items() if k not in ('steps','training_steps')}==
            {k:v for k,v in orig.items() if k not in ('steps','training_steps')},'exact original progress metadata')
        start,end=16,32
    boundary=NativeLocalTrainingBoundary(model,adapter,**old.model_args(model,info,dtype))
    a.output.mkdir(parents=True,exist_ok=False)
    for epoch,row in old.schedule(parts['practice'])[start:end]:
        pos,neg=old.targets(row,'b-control');positive=tuple(tokens[pos]);negative=tuple(tokens[neg])
        before=model_hash(adapter)
        require(before==(r['steps'][-1]['after'] if r['steps'] else init),'exact incoming local state chain')
        rec=boundary.contrastive_step(tuple(practice[row['id']]),positive,negative,learning_rate=task.LR,
            max_grad_norm=task.CLIP,contrast_weight=task.CONTRAST_WEIGHT,margin=task.MARGIN)
        after=model_hash(adapter)
        require(rec['steps']==1 and rec['source_parameters_updated']==0 and before!=after,'actual local-only update')
        r['steps'].append(dict(row=row['id'],epoch=epoch,positive=pos,negative=neg,target_tokens=list(positive),
            wrong_tokens=list(negative),before=before,after=after,receipt=rec))
        r['training_steps']=len(r['steps'])
        check_prefix(r['steps'],orig['steps'])
        dump(a.output/'progress.json',r)
        print('exact recovery',a.segment,r['training_steps'],flush=True)
    require(r['training_steps']==end and model_hash(model)==info['state_sha256'],'exact frozen source')
    if a.segment=='one':
        f=a.output/'checkpoint.safetensors';save_file(adapter.state_dict(),str(f))
        dump(a.output/'checkpoint.json',dict(contract=CONTRACT,status='CHECKPOINT',progress_sha256=PROGRESS,
            manifest_sha256=pin,steps_completed=16,file_sha256=sha(f),state_sha256=model_hash(adapter),progress=r))
        (a.output/'progress.json').unlink()
    else:
        adapter.eval().requires_grad_(False)
        f=a.output/'adapter.safetensors';save_file(adapter.state_dict(),str(f))
        r.update(status='COMPLETED',source_unchanged=True,file_sha256=sha(f),state_sha256=model_hash(adapter))
        dump(a.output/'preheld.json',r)
        require(old.checked_receipt(a.output,b,pin,'contrastive','b-control')==r,'original complete frozen receipt contract')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--segment',required=True,choices=('one','two'))
    for k in ('baseline','diagnostic','transport','interrupted','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--checkpoint',type=Path)
    run(p.parse_args())
if __name__=='__main__':main()
