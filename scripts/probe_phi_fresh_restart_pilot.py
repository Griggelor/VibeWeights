"""dev414: bounded fresh-lineage same-host process restart feasibility, no held inference."""
import argparse,os,tempfile
from pathlib import Path
import probe_phi_step17_gradient_trace as failed
import probe_phi_profile_matched_learning as old
from probe_native_bootstrap_comparison import load_candidate,model_hash,read,dump,sha_file
require=failed.require
CONTRACT='dev414-fresh-two-step-restart-pilot-v1'
CORE='11ca86790f51c35eabe2f2bf71d19062b02db741'
FAILED_REPORT='e9ddef3f6f0f50cf8d3c4a69291b62d6d003608b93efe8a280b8bb0ccaf06da2'
ARM='b-control'
METHODS=('ce','contrastive')
def context():
    import torch
    return dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE)
def check_failure(folder):
    p=folder/'gradient-report.json'
    require(sha_file(p)==FAILED_REPORT,'exact independently audited failed recovery evidence')
    q=read(p)
    require(q['contract']==failed.CONTRACT and q['status']=='COMPLETED' and q['actual_matches_prior']
        and q['observer_exact'] and not q['old_clip_only_matches_historical'] and not q['fsum_clip_only_matches_historical']
        and not q['historical_raw_gradient_available'] and not q['training_continued'] and not q['admission'],
        'historical recovery remains unqualified')
def persist(folder,adapter,metadata):
    from safetensors.torch import save_file
    require(not folder.exists(),'immutable checkpoint destination')
    folder.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent,prefix='.pending-') as d:
        tmp=Path(d)/'record';tmp.mkdir()
        f=tmp/'state.safetensors';save_file(adapter.state_dict(),str(f))
        q=dict(metadata,file_sha256=sha_file(f),state_sha256=model_hash(adapter))
        dump(tmp/'receipt.json',q)
        # Re-read complete checkpoint before exposing it; no partially written
        # directory is accepted by the restore path.
        require(read(tmp/'receipt.json')==q and sha_file(f)==q['file_sha256'],'checkpoint write/readback')
        for p in (f,tmp/'receipt.json'):
            # Windows FlushFileBuffers requires a writable handle. Do not
            # suppress sync errors or publish the incomplete checkpoint.
            with p.open('r+b') as h:
                h.flush()
                os.fsync(h.fileno())
        os.rename(tmp,folder)
    return q
def restore(folder,adapter,metadata):
    from safetensors.torch import load_file
    require({p.name for p in folder.iterdir()}=={'state.safetensors','receipt.json'},'exact checkpoint member set')
    r=read(folder/'receipt.json');f=folder/'state.safetensors'
    require({k:v for k,v in r.items() if k not in ('file_sha256','state_sha256','steps')}==metadata
        and sha_file(f)==r['file_sha256'],'exact checkpoint metadata and file')
    adapter.load_state_dict(load_file(str(f)),strict=True)
    require(model_hash(adapter)==r['state_sha256'] and len(r['steps'])==metadata['step_count']
        and r['steps'][-1]['after']==r['state_sha256'],'exact checkpoint tensor state and update chain')
    return r
def prepare_run(a):
    import torch
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_bf16_native_transport import logit_dtype
    failed.check()
    require(failed.prev.recovery.blob(Path(old.__file__))==CORE,'exact original training source')
    check_failure(a.failed)
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport)
    torch.set_num_threads(2);torch.manual_seed(old.task.SEED)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);dtype=logit_dtype(model,tok)
    adapter=old.task.adapter(info['hidden_size']);init=model_hash(adapter)
    require(init==b['initial_adapter_sha256'],'fresh exact initial state, not recovered material')
    tokens=old.task.target_tokens(tok,info);require(tokens==b['target_tokens'],'exact target ABI')
    practice={row['id']:list(old.encode(tok,row['prompt'])) for row in old.task.preflight()['practice']}
    require(practice==b['practice_tokens'],'exact practice token binding')
    schedule=old.schedule(old.task.cohort('practice'))[:2]
    require(len(schedule)==2,'fixed two practice steps')
    common=dict(contract=CONTRACT,method=a.method,arm=ARM,cohort=old.task.COHORT,source=info,
        initial_adapter_sha256=init,original_profile_manifest_sha256=pin,environment=context(),
        historical_recovery=False,held_model_read=False,assessment_authorized=False,admission=False)
    if a.phase=='resume':
        require(a.checkpoint is not None,'explicit fresh first checkpoint')
        r=restore(a.checkpoint,adapter,dict(common,step_count=1))
        steps=list(r['steps']);start=1
    else:
        require(a.checkpoint is None,'fresh initial path')
        steps=[];start=0
    boundary=NativeLocalTrainingBoundary(model,adapter,**old.model_args(model,info,dtype))
    for i,(epoch,row) in enumerate(schedule[start:],start):
        pos,neg=old.targets(row,ARM);positive=tuple(tokens[pos]);negative=tuple(tokens[neg])
        before=model_hash(adapter)
        require(before==(steps[-1]['after'] if steps else init),'exact incoming local chain')
        kw=dict(learning_rate=old.task.LR,max_grad_norm=old.task.CLIP)
        if a.method=='ce':rec=boundary.step(tuple(practice[row['id']]),positive,**kw)
        else:rec=boundary.contrastive_step(tuple(practice[row['id']]),positive,negative,
            contrast_weight=old.task.CONTRAST_WEIGHT,margin=old.task.MARGIN,**kw)
        after=model_hash(adapter)
        require(rec['steps']==1 and rec['source_parameters_updated']==0 and before!=after,'actual local-only update')
        steps.append(dict(row=row['id'],epoch=epoch,positive=pos,negative=neg,target_tokens=list(positive),
            wrong_tokens=list(negative),before=before,after=after,receipt=rec))
        persist(a.output/f'step-{i+1}',adapter,dict(common,step_count=i+1,steps=list(steps)))
        print(a.phase,a.method,i+1,flush=True)
    require(model_hash(model)==info['state_sha256'],'frozen source')
    dump(a.output/'done.json',dict(common,status='COMPLETED',phase=a.phase,steps=steps,source_unchanged=True))
def aggregate(a):
    import torch
    from safetensors.torch import load_file
    from itertools import chain
    live=read(a.live/'done.json');res=read(a.resume/'done.json')
    require(live['contract']==res['contract']==CONTRACT and live['method']==res['method']==a.method
        and live['phase']=='live' and res['phase']=='resume' and live['status']==res['status']=='COMPLETED'
        and live['source_unchanged'] and res['source_unchanged']
        and not any(live[k] or res[k] for k in ('historical_recovery','held_model_read','assessment_authorized','admission')),
        'two complete fresh process receipts')
    require({k:v for k,v in live.items() if k not in ('phase','steps')}=={k:v for k,v in res.items() if k not in ('phase','steps')},'same actual host and scope')
    steps=live['steps'];require(len(steps)==len(res['steps'])==2 and steps[0]['before']==live['initial_adapter_sha256']
        and steps[0]['after']==steps[1]['before'],'exact fresh schedule chain')
    def load(folder,done,n):
        rr=read(folder/'receipt.json');f=folder/'state.safetensors'
        require({p.name for p in folder.iterdir()}=={'state.safetensors','receipt.json'} and rr['step_count']==n
            and rr['steps']==done['steps'][:n] and rr['file_sha256']==sha_file(f),'exact fresh persisted receipt')
        require(all(rr[k]==v for k,v in done.items() if k not in ('phase','status','steps','source_unchanged')),'exact checkpoint metadata')
        t=load_file(str(f));require(failed.state_hash(t)==rr['state_sha256']==rr['steps'][-1]['after']
            and all(torch.isfinite(v).all() for v in t.values()),'actual frozen tensor state')
        return rr,t
    p,_=load(a.live/'step-1',live,1);x,s=load(a.live/'step-2',live,2);y,t=load(a.resume/'step-2',res,2)
    require(res['steps'][0]==p['steps'][0],'unchanged first checkpoint')
    exact=live['steps']==res['steps'] and set(s)==set(t) and all(torch.equal(s[k],t[k]) for k in s)
    a.output.mkdir(parents=True,exist_ok=False)
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',method=a.method,arm=ARM,environment=live['environment'],
        first_checkpoint_sha256=sha_file(a.live/'step-1'/'receipt.json'),live_final_state=x['state_sha256'],resumed_final_state=y['state_sha256'],
        live_report_sha256=sha_file(a.live/'done.json'),resumed_report_sha256=sha_file(a.resume/'done.json'),
        fresh_two_step_process_restart_exact=exact,actual_updates=3,original_study_recovered=False,
        historical_gate_waived=False,full_training_profile_qualified=False,held_model_read=False,assessment_authorized=False,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('live','resume','aggregate'))
    p.add_argument('--method',required=True,choices=METHODS)
    for k in ('baseline','diagnostic','transport','failed','checkpoint','live','resume','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='aggregate':aggregate(a)
    else:
        try:prepare_run(a)
        except BaseException as e:
            a.output.mkdir(parents=True,exist_ok=True);dump(a.output/'failure.json',dict(contract=CONTRACT,status='FAILED',error_type=type(e).__name__,error=str(e),admission=False));raise
if __name__=='__main__':main()
