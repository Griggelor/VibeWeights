"""Prospective shared output projection across four fixed practice prompts.
No held/validation inference, retained update, tuning or admission.
"""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
import numpy as np
import probe_phi_profile_matched_learning as old
import probe_phi_complete_sequence_objective as seq
import probe_phi_saved_fit_functional as suffix
import probe_phi_dense_fit_functional as dense
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as train
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev448-joint-multiprompt-fit.json'
CONTRACT='dev448-joint-multiprompt-fit-v1'
FIT_IDS=tuple(f'practice-0-{i}' for i in range(4))
ARMS=('a','b','a-control','b-control')
FRACTION=.5
RIDGE=.001
PINS={'scripts/probe_phi_format_bound_semantic_baseline.py':'7642c69ec28a66b96a3b3e4cf2f87331bb000e15','scripts/probe_phi_same_host_sequence_fit.py':'6eed0749f33245dc9d83f7800aee598d12f6ebad','scripts/audit_phi_same_host_sequence.py':'264f9619e6967c6ba681e9f490d5ac2ea174e354','scripts/probe_phi_dense_fit_functional.py':'a6ead71fa22b353ace9e4eb89cbd4f98c607221f'}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def split_rows():
    rows=old.task.preflight()['practice']
    fit=[r for r in rows if r['id'] in FIT_IDS];transfer=[r for r in rows if r['id'] not in FIT_IDS]
    require(tuple(r['id'] for r in fit)==FIT_IDS and len(transfer)==12 and len({r['noun'] for r in fit})==4,'fixed practice-only split')
    require(all(sum(old.targets(r,k)[0]==w for r in fit)==2 for k in ARMS for w in old.task.WORDS),'balanced fit targets')
    require(sum(r['labels']['a']!=r['controls']['a'] for r in fit)==2,'matched identity corruption')
    return fit,transfer
def scope(r,fit):
    if r['id'] in FIT_IDS:return 'fit'
    return 'new-template' if r['noun'] in {v['noun'] for v in fit} else 'new-practice-identity'
def gate(p):
    require(set(p)=={'contract','fit_ids','arms','fraction','ridge_relative','qualified','original','independent_audit','retained_training_authorized','admission'} and p['contract']==CONTRACT and p['fit_ids']==list(FIT_IDS) and p['arms']==list(ARMS) and p['fraction']==FRACTION and p['ridge_relative']==RIDGE and type(p['qualified']) is bool and p['retained_training_authorized'] is False and p['admission'] is False,'fixed prospective scope')
    if not p['qualified']:
        require(p['original'] is None and p['independent_audit'] is None,'disabled without final evidence');return False
    for k,name in (('original','phi-same-host-sequence-fit'),('independent_audit','phi-independent-same-host-audit')):
        v=p[k]
        require(isinstance(v,dict) and set(v)=={'run','head','id','zip_sha256','name'} and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and train.digest(v['zip_sha256']) and isinstance(v['head'],str) and len(v['head'])==40 and all(c in '0123456789abcdef' for c in v['head']) and v['name']==name,'exact final evidence pin')
    require(p['original']['run']==49114405422 and p['original']['head']=='8c06327093593bde78e2599a2ce49580444d9950' and p['independent_audit']['run']!=p['original']['run'],'exact original run')
    return True
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'immutable helper '+path)
    split_rows();p=core.read(PLAN);return p,gate(p)
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: exact dev446 final and dev447 final audit required')
    for k in ('original','independent_audit'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            require(sum(x['id']==v['id'] and x['name']==v['name'] and x['digest']=='sha256:'+v['zip_sha256'] and not x['expired'] for x in items)==1,'exact live API artifact')
        get_zip(v['id'],v['zip_sha256'],folder/f'{k}.zip')
def dependencies(folder):
    p,enabled=check();require(enabled,'BLOCKED: exact final audit required')
    require({x.name for x in folder.iterdir()}=={'original.zip','independent_audit.zip'},'exact staged evidence set')
    with train.checked_zip(folder/'original.zip',p['original']['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact final original members')
        report=z.read('report.json');raw=z.read('raw.safetensors');cold=z.read('cold.json');r=json.loads(report)
        receipt=dict(report_sha256=train.sha(report),raw_sha256=train.sha(raw),cold_sha256=train.sha(cold),tensor_count=len(r['raw_tensor_hashes']))
        require(r['raw_sha256']==receipt['raw_sha256'] and json.loads(cold)==dict(cold_exact=True,report_sha256=receipt['report_sha256'],raw_sha256=receipt['raw_sha256'],actual=r,training_steps=0),'strict final cold')
        del raw
    require(r['contract']=='dev446-same-host-sequence-fit-v1' and r['complete_fixed_grid'] and r['transient_fit_count']==54 and r['training_steps']==r['retained_training_updates']==0 and not r['admission'] and len(r['cases'])==2 and all(c['full_repeat_exact'] and c['prefix_repeat_exact'] for c in r['cases']),'final bounded original scope')
    rows=[v for c in r['cases'] for v in c['rows']]
    require(sum(v['greedy']['exact_target'] for v in rows if v['arm']=='descent')==11 and not any(v['greedy']['exact_target'] for v in rows if v['arm']!='descent'),'exact observed original result')
    with train.checked_zip(folder/'independent_audit.zip',p['independent_audit']['zip_sha256']) as z:
        require(set(z.namelist())=={'audit.json'},'exact final audit members');a=train.j(z,'audit.json')
        require(a['contract']=='dev446-independent-same-host-saved-array-audit-v1' and a['scope']=='final' and a['final']==receipt and a['counts']==dict(ce=110,ridge=54,cast=108,greedy=108,repeat=28,cap=162) and not a['model_reexecution'] and not a['admission'],'exact independent final receipt')
    return r['source']
def joint_fit(cases,w):
    require(len(cases)==4,'all four fixed construction examples')
    # No per-example weight changes: concatenate all actual local feature rows.
    H,h,y,d,q=(np.concatenate([c[k] for c in cases],axis=0) for k in ('H','h','y','d','q'))
    return dense.fit(H,w,h,y,d,q)
def classify(tokens,target,eos,reason):
    return reason is None and tokens==list(target) and bool(tokens and tokens[-1] in eos)
def observed_preflight(adapter,base):
    # Capture actual projection input and unscaled FP32 output without another model pass.
    values=[]
    def hook(_m,x,y):
        require(len(x)==1,'one output projection input')
        values.append((x[0].detach().contiguous().clone(),y.detach().contiguous().clone()))
    h=adapter.output.register_forward_hook(hook)
    try:d,z,ok=dense.preflight(adapter,base)
    finally:h.remove()
    require(len(values)==1,'one actual projection call')
    return d,z,ok,*values[0]
def free_readout(zero,zb,adapter,boundary,ids,prefix,eos,raw,key):
    """Two genuinely generated tokens; EOS label only supplies a one-position loss ABI."""
    tokens=[];reason=None;prefixes=[]
    for i in range(2):
        base=prefix if i==0 else suffix.observe_loss(zb,zero,ids+tuple(tokens),(eos[0],))
        if i==1:suffix.save_capture(raw,key+'.second.base',base)
        prefixes.append(list(ids+tuple(tokens)))
        d,z,ok,H,projected=observed_preflight(adapter,base);tag=key+('.first' if i==0 else '.second')
        raw[tag+'.features']=H;raw[tag+'.projected']=projected
        raw[tag+'.delta']=d;raw[tag+'.realized']=z
        if not ok:reason='first-cap' if i==0 else 'second-cap';break
        c=dense.measure_fit(boundary,adapter,ids+tuple(tokens),(eos[0],),base,d,z)
        raw[tag+'.logits']=c['logits'];tokens.append(int(c['logits'][0].argmax()))
        if tokens[-1] in eos:break
    return dict(tokens=tokens,terminated=bool(tokens and tokens[-1] in eos),blocked_reason=reason,prefixes=prefixes)
def execute(a):
    import torch
    from safetensors.torch import save_file
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_same_host_sequence_fit import capture_repeat_exact
    source=dependencies(a.materials)
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(np.__version__=='2.3.5' and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()) and os.environ.get('OPENBLAS_NUM_THREADS')=='1','explicit profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE and b['source']==source,'exact original profile and source')
    m,t,info=load_candidate('phi',offline=True,expected=source);require(info==source,'exact source')
    targets=old.task.target_tokens(t,info);require(targets==b['target_tokens'] and all(len(v)==2 and v[1] in info['eos'] for v in targets.values()),'fixed label/EOS ABI')
    args=old.model_args(m,info,logit_dtype(m,t));zero=old.task.adapter(info['hidden_size']);initial=model_hash(zero);require(initial==b['initial_adapter_sha256'],'exact initial adapter');zb=NativeLocalTrainingBoundary(m,zero,**args)
    fit,transfer=split_rows();rows=fit+transfer;ids={r['id']:tuple(old.encode(t,r['prompt'])) for r in rows};require({k:list(v) for k,v in ids.items()}==b['practice_tokens'],'exact all practice tokens')
    raw={};construction={};pre={}
    w0=zero.output.weight.detach().clone();raw['original_output_weight']=w0
    for k,v in zero.state_dict().items():raw['initial.'+k]=v.detach().contiguous().clone()
    # Fit only the four construction prompts. Both label worlds captured at the same frozen initial state.
    for r in fit:
        row=r['id'];p=ids[row]
        for word in old.task.WORDS:
            target=tuple(targets[word]);key=f'construct.{row}.{word}';base,H=dense.observe_features(zb,zero,p,target);again,G=dense.observe_features(zb,zero,p,target)
            suffix.save_capture(raw,key+'.base',base);suffix.save_capture(raw,key+'.repeat',again);raw[key+'.features']=H;raw[key+'.features_repeat']=G
            require(capture_repeat_exact(base,H,again,G),'exact local full feature repeat')
            x=base['logits'][0].float().clone();x[target[0]]=-torch.inf;rival=int(x.argmax())
            g,value=seq.gradient(zb,p,target,base,'complete-ce',rival)
            req,q,rec=seq.candidate(base['native'],base['actual'],g,len(p),base['fraction'],'descent',FRACTION)
            raw[key+'.gradient']=g;raw[key+'.requested']=req;raw[key+'.candidate']=q
            dm=None
            if rec['cap_pass']:
                c=suffix.observe_loss(zb,zero,p,target,expected=(base['native'],base['delta'],base['actual']),replacement=q)
                require(torch.equal(c['actual'],q) and torch.equal(c['source'],base['source']),'exact direct target')
                raw[key+'.direct.logits']=c['logits'];dm=dict(loss=c['loss'],loss_delta=c['loss']-base['loss'],metrics=seq.sequence_metrics(c['logits'],target,rival))
            construction[(row,word)]=dict(H=H[0].numpy(),h=base['native'][0].float().numpy(),y=base['actual'][0].float().numpy(),d=base['delta'][0].numpy(),q=q[0].float().numpy(),receipt=dict(row=row,word=word,cap=rec,objective_value=value,baseline_loss=base['loss'],direct=dm))
        require(model_hash(zero)==initial,'original construction state unchanged')
    # Compute and bind every shared weight matrix before any readout-only prompt is observed.
    fitted={}
    for arm in ARMS:
        examples=[construction[(r['id'],old.targets(r,arm)[0])] for r in fit]
        if all(x['receipt']['cap']['cap_pass'] for x in examples):
            w,update,ridge,goal=joint_fit(examples,w0.numpy());key='fit.'+arm
            raw[key+'.weight_displacement']=torch.from_numpy(update.copy());raw[key+'.fitted_output_weight']=torch.from_numpy(w.copy());raw[key+'.requested_goal']=torch.from_numpy(goal.copy())
            fitted[arm]=(w,ridge,len(goal))
    # Only now observe the readout-only prompts, after all four weight matrices are fixed.
    for r in rows:
        k=r['id'];p=ids[k];base,H=dense.observe_features(zb,zero,p,(info['eos'][0],));again,G=dense.observe_features(zb,zero,p,(info['eos'][0],));require(capture_repeat_exact(base,H,again,G),'exact prompt-only feature repeat')
        suffix.save_capture(raw,'readout.'+k+'.base',base);suffix.save_capture(raw,'readout.'+k+'.repeat',again);raw['readout.'+k+'.features']=H;raw['readout.'+k+'.features_repeat']=G;pre[k]=base
    baselines={r['id']:free_readout(zero,zb,zero,zb,ids[r['id']],pre[r['id']],info['eos'],raw,'baseline.'+r['id']) for r in rows}
    results=[]
    for arm in ARMS:
        examples=[construction[(r['id'],old.targets(r,arm)[0])] for r in fit];assigned=[x['receipt'] for x in examples]
        result=dict(arm=arm,construction=assigned,eligible=all(x['cap']['cap_pass'] for x in assigned),rows=[])
        if result['eligible']:
            w,ridge,feature_rows=fitted[arm];key='fit.'+arm
            adapter=old.task.adapter(info['hidden_size']);require(model_hash(adapter)==initial,'matched original initialization')
            with torch.no_grad():adapter.output.weight.copy_(torch.from_numpy(w))
            state=model_hash(adapter);boundary=NativeLocalTrainingBoundary(m,adapter,**args)
            result.update(fit_state_sha256=state,ridge=ridge,feature_rows=feature_rows,weight_change_l2=float((adapter.output.weight.detach().double()-w0.double()).norm()))
            for r in rows:
                k=r['id'];readout=free_readout(zero,zb,adapter,boundary,ids[k],pre[k],info['eos'],raw,key+'.'+k)
                semantic=targets[r['labels'][arm[0]]];assigned_target=targets[old.targets(r,arm)[0]] if k in FIT_IDS else None
                result['rows'].append(dict(row=k,scope=scope(r,fit),semantic_target=semantic,assigned_fit_target=assigned_target,greedy=readout,semantic_exact=classify(readout['tokens'],semantic,info['eos'],readout['blocked_reason']),assigned_fit_exact=None if assigned_target is None else classify(readout['tokens'],assigned_target,info['eos'],readout['blocked_reason'])))
            require(model_hash(adapter)==state,'fit state unchanged during all readouts')
            with torch.no_grad():adapter.output.weight.copy_(w0)
            require(model_hash(adapter)==initial,'exact transient rollback');del adapter,boundary
        require(model_hash(zero)==initial,'original adapter unchanged');results.append(result)
    require(model_hash(m)==info['state_sha256'],'frozen source unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),torch=torch.__version__,numpy=np.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,qualification_plan_sha256=core.sha(PLAN),raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},initial_state=initial,all_fits_fixed_before_readout=True,initial_adapter_tensors=7,fit_ids=list(FIT_IDS),readout_ids=[r['id'] for r in rows],prompt_tokens={k:list(v) for k,v in ids.items()},targets=targets,construction=[construction[(r['id'],w)]['receipt'] for r in fit for w in old.task.WORDS],baseline=baselines,arms=results,fraction=FRACTION,ridge_relative=RIDGE,transient_fit_count=sum(r['eligible'] for r in results),all_transient_states_discarded=True,training_steps=0,retained_training_updates=0,validation_model_read=False,held_model_read=False,semantic_gain_pass=False,admission=False))
def cold(a):
    original=core.read(a.output/'report.json')
    with tempfile.TemporaryDirectory() as d:
        args=argparse.Namespace(**vars(a));args.output=Path(d)/'cold';execute(args);new=core.read(args.output/'report.json');raw=core.sha(args.output/'raw.safetensors')
        same=new==original and raw==core.sha(a.output/'raw.safetensors');core.dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=core.sha(a.output/'report.json'),raw_sha256=raw,actual=new,training_steps=0));require(same,'strict same-host exact cold')
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('check','stage','run','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':print('qualified='+str(check()[1]).lower())
    elif a.phase=='stage':stage(a.materials)
    elif a.phase=='run':execute(a)
    else:cold(a)
if __name__=='__main__':main()
