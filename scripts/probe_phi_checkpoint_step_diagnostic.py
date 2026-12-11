"""dev412: diagnose the first failed resumed update without continuing training."""
import argparse,os,math
from pathlib import Path
import probe_phi_segmented_recovery as recovery
import probe_phi_profile_matched_learning as old
from probe_native_bootstrap_comparison import load_candidate,model_hash,dump,read,sha_file
CONTRACT='dev412-phi-checkpoint-step17-diagnostic-v1'
RECOVERY_CORE='97e01bd286e52de650e2bd0c4916a324993e4efc'
BOUNDARY='888ffb83b82525eaa2f25b3bb21be159fb486029'
CHECKPOINT_REPORT='c0673f705b92c64b634c1af49937f80ddb2c30e06eed31928f592046de653842'
CHECKPOINT_FILE='6ba771986c8a50dc98c2382768d49607b0c8362e018e194aa89e7f5aa0ac537e'
CHECKPOINT_STATE='3cb3ffa9c3bd82de672d5ca97d76732e763c60523f02772735f9302b6e1dfa13'
REPLICAS=('one','two')
require=recovery.require
def check_core():
    require(recovery.blob(Path(recovery.__file__))==RECOVERY_CORE and recovery.blob(Path(old.__file__))==recovery.CORE
        and sha_file(old.MANIFEST)==recovery.MANIFEST,'exact original activated source')
def differences(expected,actual,path=''):
    if type(expected)!=type(actual):return [dict(field=path,expected=expected,actual=actual)]
    if isinstance(expected,dict):
        if set(expected)!=set(actual):return [dict(field=path,expected=expected,actual=actual)]
        return [v for k in sorted(expected) for v in differences(expected[k],actual[k],path+'.'+k if path else k)]
    if isinstance(expected,list):
        if len(expected)!=len(actual):return [dict(field=path,expected=expected,actual=actual)]
        return [v for i,(a,b) in enumerate(zip(expected,actual)) for v in differences(a,b,path+'['+str(i)+']')]
    return [] if expected==actual else [dict(field=path,expected=expected,actual=actual)]
def checkpoint_receipt(checkpoint,partial):
    p=partial/'progress.json'
    require({x.name for x in partial.iterdir()}=={'progress.json'} and sha_file(p)==recovery.PROGRESS,'exact interrupted original')
    orig=read(p)
    require(orig['contract']==old.CONTRACT and orig['status']=='FAILED' and orig['training_steps']==len(orig['steps'])==28
        and orig['method']=='contrastive' and orig['arm']=='b-control' and orig['prerequisites_sha256']==recovery.MANIFEST
        and not orig['held_model_read'] and not orig['admission'],'exact original scope')
    require(sha_file(checkpoint/'checkpoint.json')==CHECKPOINT_REPORT and sha_file(checkpoint/'checkpoint.safetensors')==CHECKPOINT_FILE,
        'exact independently audited checkpoint files')
    return orig
def execute(a):
    import torch
    from safetensors.torch import load_file,save_file
    import vibeweights.native_local_training as boundary
    from probe_phi_bf16_native_transport import logit_dtype
    check_core()
    require(recovery.blob(Path(boundary.__file__))==BOUNDARY and torch.__version__=='2.10.0+cpu','exact original native boundary')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);orig=checkpoint_receipt(a.checkpoint,a.interrupted)
    require(orig['source']==b['source'] and orig['cohort']==old.task.COHORT
        and orig['initial_adapter_sha256']==b['initial_adapter_sha256'],'exact original source/task')
    torch.set_num_threads(2);torch.manual_seed(old.task.SEED)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);dtype=logit_dtype(model,tok)
    adapter=old.task.adapter(info['hidden_size'])
    require(model_hash(adapter)==b['initial_adapter_sha256'],'exact original initialization')
    tokens=old.task.target_tokens(tok,info);require(tokens==b['target_tokens'],'exact targets')
    parts=old.task.preflight()
    practice={row['id']:list(old.encode(tok,row['prompt'])) for row in parts['practice']}
    require(practice==b['practice_tokens'],'exact practice binding')
    state=load_file(str(a.checkpoint/'checkpoint.safetensors'))
    def state_hash(f):
        adapter.load_state_dict(load_file(str(f)),strict=True)
        return model_hash(adapter)
    cp=recovery.read_checkpoint(a.checkpoint,orig['steps'],state_hash)
    require(cp['state_sha256']==CHECKPOINT_STATE==orig['steps'][16]['before'],'exact checkpoint/step17')
    require({k:v for k,v in cp['progress'].items() if k not in ('steps','training_steps')}==
        {k:v for k,v in orig.items() if k not in ('steps','training_steps')},'exact original metadata')
    epoch,row=old.schedule(parts['practice'])[16];pos,neg=old.targets(row,'b-control')
    expected=orig['steps'][16]
    require((row['id'],epoch,pos,neg,tokens[pos],tokens[neg])==
        (expected['row'],expected['epoch'],expected['positive'],expected['negative'],expected['target_tokens'],expected['wrong_tokens']),
        'exact step17 target binding')
    cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(contract=CONTRACT,status='IN_PROGRESS',replica=a.replica,cpu_model=cpu,profile=old.profile.PROFILE,
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        backend_config=torch.__config__.show(),source=b['source'],manifest_sha256=pin,checkpoint_state_sha256=CHECKPOINT_STATE,
        checkpoint_report_sha256=CHECKPOINT_REPORT,original_progress_sha256=recovery.PROGRESS,expected=expected,
        practice_tokens=practice[row['id']],trials=[],held_model_read=False,training_continued=False,admission=False)
    dump(a.output/'report.json',report)
    for i in range(2):
        # Reset exact saved adapter, fresh boundary; no chained updates.
        adapter.load_state_dict(state,strict=True)
        require(adapter.training and model_hash(adapter)==CHECKPOINT_STATE,'exact incoming adapter')
        native=boundary.NativeLocalTrainingBoundary(model,adapter,**old.model_args(model,info,dtype))
        rec=native.contrastive_step(tuple(practice[row['id']]),tuple(tokens[pos]),tuple(tokens[neg]),
            learning_rate=old.task.LR,max_grad_norm=old.task.CLIP,contrast_weight=old.task.CONTRAST_WEIGHT,margin=old.task.MARGIN)
        actual=dict(row=row['id'],epoch=epoch,positive=pos,negative=neg,target_tokens=list(tokens[pos]),wrong_tokens=list(tokens[neg]),
            before=CHECKPOINT_STATE,after=model_hash(adapter),receipt=rec)
        f=a.output/f'trial-{i}.safetensors';save_file(adapter.state_dict(),str(f))
        report['trials'].append(dict(index=i,step=actual,file_sha256=sha_file(f),differences=differences(expected,actual),
            exact_historical_step=actual==expected))
        dump(a.output/'report.json',report)
        require(rec['steps']==1 and rec['source_parameters_updated']==0 and actual['after']!=CHECKPOINT_STATE,'actual local-only diagnostic update')
        print('diagnostic step17 trial',i,'exact',actual==expected,flush=True)
    require(model_hash(model)==info['state_sha256'],'frozen source')
    report.update(status='COMPLETED',same_process_exact=report['trials'][0]['step']==report['trials'][1]['step'],
        source_unchanged=True,diagnostic_updates=2)
    dump(a.output/'report.json',report)
def load(folder,name,partial):
    from safetensors.torch import load
    import torch,hashlib,json
    r=read(folder/'report.json')
    require({p.name for p in folder.iterdir()}=={'report.json','trial-0.safetensors','trial-1.safetensors'}
        and r['contract']==CONTRACT and r['status']=='COMPLETED' and r['replica']==name
        and r['profile']==old.profile.PROFILE and r['torch']=='2.10.0+cpu' and r['threads']==2
        and r['checkpoint_state_sha256']==CHECKPOINT_STATE and r['checkpoint_report_sha256']==CHECKPOINT_REPORT
        and r['manifest_sha256']==recovery.MANIFEST and r['original_progress_sha256']==recovery.PROGRESS
        and r['source_unchanged'] and r['diagnostic_updates']==2 and not r['held_model_read'] and not r['training_continued'] and not r['admission'],
        'exact diagnostic receipt')
    require(sha_file(partial/'progress.json')==recovery.PROGRESS and r['expected']==read(partial/'progress.json')['steps'][16],'original expected update')
    require(len(r['trials'])==2,'two independent reset trials')
    for i,v in enumerate(r['trials']):
        f=folder/f'trial-{i}.safetensors';s=load(f.read_bytes());h=hashlib.sha256()
        for k,t in sorted(s.items()):
            require(t.dtype==torch.float32 and bool(torch.isfinite(t).all()),'finite saved local tensor')
            z=t.contiguous();q=hashlib.sha256(str(z.dtype).encode()+json.dumps(list(z.shape)).encode()+z.reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()
            h.update(k.encode()+b'\0'+q.encode()+b'\0')
        step=v['step']
        require(v['index']==i and v['file_sha256']==sha_file(f) and h.hexdigest()==step['after']
            and step['before']==CHECKPOINT_STATE and step['receipt']['source_parameters_updated']==0
            and v['differences']==differences(r['expected'],step) and v['exact_historical_step']==(r['expected']==step),'raw diagnostic state/receipt binding')
    require(r['same_process_exact']==(r['trials'][0]['step']==r['trials'][1]['step']),'same-process comparison')
    return r
def aggregate(folder,partial,out):
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both prescribed diagnostic hosts')
    rows={k:load(folder/k,k,partial) for k in REPLICAS}
    a,b=rows.values()
    require(a['source']==b['source'] and a['practice_tokens']==b['practice_tokens'] and a['expected']==b['expected'],'same actual diagnostic inputs')
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',checkpoint_state_sha256=CHECKPOINT_STATE,
        original_progress_sha256=recovery.PROGRESS,cpu_models={k:v['cpu_model'] for k,v in rows.items()},
        receipts={k:sha_file(folder/k/'report.json') for k in REPLICAS},
        same_process_exact={k:v['same_process_exact'] for k,v in rows.items()},
        exact_historical_step={k:[t['exact_historical_step'] for t in v['trials']] for k,v in rows.items()},
        differing_fields={k:[[d['field'] for d in t['differences']] for t in v['trials']] for k,v in rows.items()},
        cross_host_differences=differences(a['trials'][0]['step'],b['trials'][0]['step']),
        training_continued=False,held_model_read=False,assessment_authorized=False,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('baseline','diagnostic','transport','interrupted','checkpoint','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS);a=p.parse_args()
    if a.phase=='run':
        try:execute(a)
        except BaseException as e:
            a.output.mkdir(parents=True,exist_ok=True)
            dump(a.output/'failure.json',dict(contract=CONTRACT,status='FAILED',error_type=type(e).__name__,error=str(e),admission=False))
            raise
    else:aggregate(a.material,a.interrupted,a.output)
if __name__=='__main__':main()
