"""dev413: observe actual weighted gradients; counterfactual arithmetic is diagnostic only."""
import argparse,math
from pathlib import Path
from unittest.mock import patch
import probe_phi_checkpoint_step_diagnostic as prev
core=prev.old;require=prev.require
CONTRACT='dev413-phi-step17-gradient-trace-v1'
CORE='afe2758995dea672ba95be2ddf0c005f4d884dd3'
AGG='fcdce3bca692e56ff60271dbebc757a0b4d3ebd9a7c774f912239278c1e93dc5'
REPORTS={'one':'73f69afcc18c73ee497c9da298e15aeb004c0e9c713a55f99b254cc40d0cfebe','two':'c3203d0a7f2858778887094043de4d25bbca17ab9b29751af6381d453e125699'}
STATE='48375fee5be50e85f7535e15542c0bc545847abc3d7bb48bb8f86eea2dc1d385'
def check():
    prev.check_core()
    require(prev.recovery.blob(Path(prev.__file__))==CORE,'exact dev412 diagnostic')
def state_hash(tensors):
    import hashlib
    from probe_native_bootstrap_comparison import tensor_hash
    h=hashlib.sha256()
    for k,v in sorted(tensors.items()):h.update(k.encode()+b'\0'+tensor_hash(v).encode()+b'\0')
    return h.hexdigest()
def native_norm(grads):
    return math.sqrt(sum(float(g.double().square().sum()) for g in grads))
def accurate_norm(grads):
    # FP32 squared in FP64 is exact (including subnormal FP32 values);
    # fsum minimizes reduction error, not a change to the actual training path.
    return math.sqrt(math.fsum(float(v) for g in grads for v in g.double().square().reshape(-1).tolist()))
def sum_error_bound(n,norm):
    # Conservative standard IEEE binary64 positive sum bound for n terms,
    # including summing partial tensors and rounding sqrt. Two independent sums.
    u=2.**-53
    gamma=(n+16)*u/(1-(n+16)*u)
    return 2*norm*(gamma+4*u)
def updated(before,combined,lr,scale):
    import torch
    with torch.no_grad():return {k:v.clone().add_(combined[k],alpha=-float(lr)*float(scale)) for k,v in before.items()}
def observe(boundary,original,args,kwargs):
    import torch
    adapter=boundary._adapter
    before={k:v.detach().clone() for k,v in adapter.named_parameters()}
    require(state_hash(before)==prev.CHECKPOINT_STATE,'exact incoming adapter')
    names=tuple(before);calls=[];grad=torch.autograd.grad
    def capture(*a,**kw):
        g=grad(*a,**kw)
        calls.append(tuple(v.detach().clone() for v in g))
        return g
    with patch.object(torch.autograd,'grad',capture):
        rec=original(boundary,*args,**kwargs)
    require(len(calls)==3 and len(calls[0])==2 and len(calls[1])==len(calls[2])==len(names),'actual coefficient and weighted gradient calls')
    cp,cn=calls[0];gp=dict(zip(names,calls[1]));gn=dict(zip(names,calls[2]))
    require(float(-cn)==rec['contrast_coefficient'] and all(g.dtype==torch.float32 and torch.isfinite(g).all() for g in (*gp.values(),*gn.values())),'actual coefficient and FP32 gradients')
    combined={k:gp[k]+gn[k] for k in names}
    norm=native_norm(combined.values());require(norm==rec['gradient_norm'],'exact original norm calculation')
    scale=min(1.,kwargs['max_grad_norm']/norm);require(scale==rec['clip_scale'],'exact clipping calculation')
    after={k:v.detach().clone() for k,v in adapter.named_parameters()}
    replay=updated(before,combined,kwargs['learning_rate'],scale)
    require(all(torch.equal(after[k],replay[k]) for k in names),'exact actual update from captured gradients')
    return rec,before,gp,gn,combined,after,(cp,cn)
def run(a):
    import torch
    from safetensors.torch import save_file
    import vibeweights.native_local_training as native
    check()
    require(core.sha_file(a.prior/'aggregate'/'report.json')==AGG,'exact independently audited dev412 aggregate')
    g=core.read(a.prior/'aggregate'/'report.json')
    require(g['contract']==prev.CONTRACT and g['status']=='COMPLETED' and g['receipts']==REPORTS
        and g['cross_host_differences']==[] and all(g['same_process_exact'].values())
        and all(not x for v in g['exact_historical_step'].values() for x in v)
        and not g['training_continued'] and not g['held_model_read'] and not g['admission'],'preserved historical mismatch')
    for k,h in REPORTS.items():
        require(core.sha_file(a.prior/k/'report.json')==h,'exact prior replica')
        q=prev.load(a.prior/k,k,a.interrupted)
        require(all(t['step']['after']==STATE for t in q['trials']),'exact prior post-state')
    orig=prev.checkpoint_receipt(a.checkpoint,a.interrupted);historical=orig['steps'][16]
    seen=[];original=native.NativeLocalTrainingBoundary.contrastive_step
    def wrapper(self,*args,**kwargs):
        if not seen:
            seen.append(None);return original(self,*args,**kwargs)
        require(len(seen)==1,'only second reset trial instrumented')
        trace=observe(self,original,args,kwargs);seen.append(trace);return trace[0]
    with patch.object(native.NativeLocalTrainingBoundary,'contrastive_step',wrapper):
        prev.execute(a)
    report=core.read(a.output/'report.json')
    require(len(seen)==2 and seen[1] is not None and report['same_process_exact'],'observer does not alter actual update')
    rec,before,gp,gn,combined,after,coeff=seen[1]
    require(rec==report['trials'][1]['step']['receipt'] and state_hash(after)==report['trials'][1]['step']['after'],'actual observed step binding')
    n=sum(v.numel() for v in combined.values());accurate=accurate_norm(combined.values());actual=rec['gradient_norm']
    bound=sum_error_bound(n,max(actual,historical['receipt']['gradient_norm']))
    error=abs(actual-historical['receipt']['gradient_norm'])
    # Diagnostic counterfactuals on detached tensors only. Never load these
    # states into an adapter, resume training, or use them for evaluation.
    historical_clip=historical['receipt']['clip_scale']
    counter=updated(before,combined,core.task.LR,historical_clip)
    fsum_clip=min(1.,core.task.CLIP/accurate)
    fsum_counter=updated(before,combined,core.task.LR,fsum_clip)
    raw={}
    for tag,m in [('before',before),('positive',gp),('negative',gn),('combined',combined),('actual_after',after),('old_clip_only',counter),('fsum_clip_only',fsum_counter)]:
        for k,v in m.items():raw[tag+'.'+k]=v.contiguous().clone()
    raw['coefficient.positive']=coeff[0].contiguous().clone()
    raw['coefficient.negative']=coeff[1].contiguous().clone()
    f=a.output/'gradient-trace.safetensors';save_file(raw,str(f))
    core.dump(a.output/'gradient-report.json',dict(contract=CONTRACT,status='COMPLETED',cpu_model=report['cpu_model'],
        prior_aggregate=AGG,prior_reports=REPORTS,diagnostic_report_sha256=core.sha_file(a.output/'report.json'),
        raw_sha256=core.sha_file(f),checkpoint_state=prev.CHECKPOINT_STATE,actual_state=state_hash(after),
        historical_state=historical['after'],prior_actual_state=STATE,
        actual_matches_prior=state_hash(after)==STATE,observer_exact=True,
        historical_norm=historical['receipt']['gradient_norm'],actual_norm=actual,fsum_norm=accurate,
        gradient_elements=n,norm_difference=error,conservative_two_sum_error_bound=bound,
        difference_exceeds_identical_gradient_fp64_sum_bound=error>bound,
        old_clip_only_state=state_hash(counter),old_clip_only_matches_historical=state_hash(counter)==historical['after'],
        fsum_clip_only_state=state_hash(fsum_counter),fsum_clip_only_matches_historical=state_hash(fsum_counter)==historical['after'],
        historical_raw_gradient_available=False,counterfactuals_loaded_into_model=False,
        diagnostic_updates=2,training_continued=False,held_model_read=False,assessment_authorized=False,admission=False))
def main():
    p=argparse.ArgumentParser()
    for k in ('baseline','diagnostic','transport','interrupted','checkpoint','prior','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();a.replica='trace'
    try:run(a)
    except BaseException as e:
        a.output.mkdir(parents=True,exist_ok=True)
        core.dump(a.output/'failure.json',dict(contract=CONTRACT,status='FAILED',error_type=type(e).__name__,error=str(e),admission=False));raise
if __name__=='__main__':main()
