"""Prospective native comparison of immutable causal joint-gradient materials.
All modes use identical cap-aware native readout. No refit or held inference.
"""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
import numpy as np
import probe_phi_native_cap_aware_readout as cap
from probe_phi_native_cap_aware_readout import original,old,dense,suffix,core,train,require
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev457-native-causal-joint-comparison.json'
CONTRACT='dev457-native-causal-joint-comparison-v1'
ARMS=('a','b','a-control','b-control')
MODES=('original','aggregate-raw','renorm-mean-request')
PINS={'scripts/probe_phi_native_cap_aware_readout.py':'c0da1dddf7e1be81b40cf80f7553b8fec9180557','scripts/audit_phi_causal_joint_gradient.py':'96c71ba4d0bf9793d40534a8fd83039c9ae73647','scripts/probe_phi_joint_multiprompt_fit.py':'5793a591c54595d8db13cea01831dee3bb24a1ce'}
ORIGINAL=dict(run=49133968556,head='e806376cc95fc0fc0f37a27e7f7794d2a33b70f8',id=16689231705,name='phi-joint-multiprompt-fit',zip_sha256='dcf2f6d76bb6550f0ffc5a02df8eefefe76ccf2995930c37c82cbf3dce4c741b')
SURROGATE=dict(run=49151739905,head='3bdbaca4568a57a2a8d59c1c617107b0394a8eb2',id=16691094324,name='phi-saved-causal-joint-gradient',zip_sha256='dbfc9f77f1ccb5c9f8d7c4d9a795a1b4096eb308e917a401324515a32f5d5421')
def check_plan(p):
    require(set(p)=={'contract','qualified','arms','modes','original','surrogate','native','audit','fraction','iterations','admission'} and p['contract']==CONTRACT and p['arms']==list(ARMS) and p['modes']==list(MODES) and p['original']==ORIGINAL and p['surrogate']==SURROGATE and p['fraction']==.125 and p['iterations']==20 and p['admission'] is False and type(p['qualified']) is bool,'fixed prospective scope')
    if not p['qualified']:
        require(p['native'] is p['audit'] is None,'disabled without final evidence');return False
    for k,n in (('native','phi-native-cap-aware-readout'),('audit','phi-independent-native-cap-audit')):
        v=p[k]
        require(isinstance(v,dict) and set(v)==set(ORIGINAL) and v['name']==n and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and train.digest(v['zip_sha256']) and isinstance(v['head'],str) and len(v['head'])==40 and all(c in '0123456789abcdef' for c in v['head']),'exact final native evidence')
    require(p['native']['run']==49148680564 and p['native']['head']=='d737ba58a2b1d9a65721d6adc5532d595f2e7599','fixed original native run')
    return True
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact helper '+path)
    original.split_rows();p=core.read(PLAN);return p,check_plan(p)
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: exact dev453 and dev454 final evidence required')
    for k in ('original','surrogate','native','audit'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            require(sum(x['id']==v['id'] and x['name']==v['name'] and x['digest']=='sha256:'+v['zip_sha256'] and not x['expired'] for x in items)==1,'exact original API artifact')
        get_zip(v['id'],v['zip_sha256'],folder/f'{k}.zip')
def load_material(folder,pin,key,load_arrays):
    from safetensors.torch import load
    from probe_native_bootstrap_comparison import tensor_hash
    cold=key!='surrogate'
    with train.checked_zip(folder/f'{key}.zip',pin['zip_sha256']) as z:
        require(set(z.namelist())==({'report.json','raw.safetensors','cold.json'} if cold else {'report.json','raw.safetensors'}),'exact material members')
        rb=z.read('report.json');r=json.loads(rb)
        if load_arrays:
            raw=z.read('raw.safetensors');digest=train.sha(raw);a=load(raw);del raw
            require(set(a)==set(r['raw_tensor_hashes']) and all(tensor_hash(v)==r['raw_tensor_hashes'][k] for k,v in a.items()),'exact all saved tensor hashes')
        else:
            with z.open('raw.safetensors') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
            a=None
        require(r['raw_sha256']==digest,'exact raw bytes')
        cb=z.read('cold.json') if cold else None
        receipt=dict(report_sha256=train.sha(rb),raw_sha256=digest,cold_sha256=None if cb is None else train.sha(cb),tensor_count=len(r['raw_tensor_hashes']))
        if cold:require(json.loads(cb)==dict(cold_exact=True,report_sha256=receipt['report_sha256'],raw_sha256=digest,actual=r,training_steps=0),'strict final cold receipt')
    return r,a,receipt
def dependencies(folder):
    import torch
    p,enabled=check();require(enabled,'BLOCKED: exact final qualification')
    require({x.name for x in folder.iterdir()}=={'original.zip','surrogate.zip','native.zip','audit.zip'},'exact staged originals')
    h,ha,hr=load_material(folder,p['original'],'original',True)
    s,sa,sr=load_material(folder,p['surrogate'],'surrogate',True)
    n,_,nr=load_material(folder,p['native'],'native',False)
    require(h['contract']=='dev448-joint-multiprompt-fit-v1' and hr['tensor_count']==1339 and h['transient_fit_count']==4 and not h['admission'],'exact original fits')
    require(s['contract']=='dev456-saved-causal-joint-gradient-v1' and s['original']==hr and sr['tensor_count']==48 and s['hypothetical_weights'] and not any(s[k] for k in ('new_native_loss','model_reexecution','gradient_reexecution','held_model_read','validation_model_read','admission')),'exact hypothetical materials')
    require(n['contract']=='dev453-native-cap-aware-readout-v1' and n['original_receipt']==hr and n['source']==h['source'] and n['transient_fit_count']==0 and n['all_transient_states_discarded'] and n['training_steps']==n['retained_training_updates']==0 and not n['admission'],'exact native cap-aware qualification')
    with train.checked_zip(folder/'audit.zip',p['audit']['zip_sha256']) as z:
        require(z.namelist()==['audit.json'],'exact final audit member');a=train.j(z,'audit.json')
        require(a['contract']=='dev454-independent-native-cap-audit-v1' and a['scope']=='final' and a['final']==nr and a['original']==hr and a['counts']['states']==5 and a['counts']['readouts']==144 and a['counts']['repair_prefixes']==128 and a['counts']['actual_cap_pass']==229 and not a['admission'],'exact final independent native qualification')
    require([v['arm'] for v in h['arms']]==[v['arm'] for v in n['arms']]==list(ARMS) and set(s['arms'])==set(ARMS),'all four fixed worlds')
    weights={}
    for arm in ARMS:
        require(set(s['arms'][arm])==set(MODES),'all three fixed construction modes')
        for mode in MODES:
            w=sa[f'{arm}.{mode}.weight'];require(w.dtype==torch.float32 and w.shape==(3072,64) and torch.isfinite(w).all() and s['arms'][arm][mode]['physical_cap'],'exact finite saved weight')
            weights[arm,mode]=w
        require(torch.equal(weights[arm,'original'],ha[f'fit.{arm}.fitted_output_weight']),'unchanged original material')
    return h,ha,s,n,weights,dict(original=hr,surrogate=sr,native=nr)
def measure_teacher(boundary,adapter,ids,target,base,raw,key):
    import torch
    calls=[];handle=adapter.register_forward_hook(cap.repair_hook(calls))
    try:
        d,z,ok,H,p=original.observed_preflight(adapter,base)
        require(len(calls)==1 and ok and torch.equal(calls[0][1],d) and torch.equal(calls[0][2],z),'actual teacher-forced repaired preflight')
        c=dense.measure_fit(boundary,adapter,ids,tuple(target),base,d,z)
        require(len(calls)==2 and all(torch.equal(x,y) for x,y in zip(calls[0],calls[1],strict=True)),'exact actual repeated teacher repair')
        suffix.save_capture(raw,key+'.actual',c)
        raw[key+'.features']=H;raw[key+'.projected']=p
        raw[key+'.unrepaired_delta'],raw[key+'.delta'],raw[key+'.realized'],raw[key+'.scale'],safe=calls[0]
        raw[key+'.safe']=safe.to(torch.int8)
        return dict(target=list(target),loss=c['loss'],baseline_loss=base['loss'],loss_delta=c['loss']-base['loss'],teacher_forced_top1=c['logits'].argmax(dim=-1).tolist(),changed_rows=int((~safe).sum()),rows=int(safe.numel()))
    finally:handle.remove()
def execute(a):
    import torch
    from safetensors.torch import save_file
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_same_host_sequence_fit import capture_repeat_exact
    h,ha,s,n,weights,receipt=dependencies(a.materials);source=h['source'];arm=a.arm
    require(arm in ARMS and os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','fixed offline arm')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(np.__version__=='2.3.5' and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()) and os.environ.get('OPENBLAS_NUM_THREADS')=='1','explicit profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE and b['source']==source,'exact source dependencies')
    m,t,info=load_candidate('phi',offline=True,expected=source);require(info==source,'exact frozen source')
    targets=old.task.target_tokens(t,info);require(targets==b['target_tokens']==h['targets']==n['targets'],'fixed label ABI')
    args=old.model_args(m,info,logit_dtype(m,t));zero=old.task.adapter(info['hidden_size']);initial=model_hash(zero)
    require(initial==b['initial_adapter_sha256']==h['initial_state']==n['initial_state'] and all(torch.equal(v,ha['initial.'+k]) for k,v in zero.state_dict().items()),'exact seven initial tensors')
    zb=NativeLocalTrainingBoundary(m,zero,**args);fit,transfer=original.split_rows();rows=fit+transfer;ids={v['id']:tuple(old.encode(t,v['prompt'])) for v in rows}
    require({k:list(v) for k,v in ids.items()}==b['practice_tokens']==h['prompt_tokens']==n['prompt_tokens'],'exact original practice tokens')
    oa=next(v for v in h['arms'] if v['arm']==arm);na=next(v for v in n['arms'] if v['arm']==arm)
    require(oa['eligible'] and [v['row'] for v in oa['rows']]==[v['row'] for v in na['rows']]==list(ids),'exact historical arm and order')
    raw={};pre={};teacher={};comparisons={};w0=zero.output.weight.detach().clone()
    for k,v in zero.state_dict().items():raw['initial.'+k]=v.detach().contiguous().clone()
    # All twelve weight matrices already authenticated before the first current prompt.
    for mode in MODES:raw['weight.'+mode]=weights[arm,mode]
    for row,v in zip(rows,oa['rows'],strict=True):
        k=row['id'];p=ids[k];base,H=dense.observe_features(zb,zero,p,(info['eos'][0],));again,G=dense.observe_features(zb,zero,p,(info['eos'][0],))
        require(capture_repeat_exact(base,H,again,G),'exact repeated prompt features')
        suffix.save_capture(raw,'readout.'+k+'.base',base);suffix.save_capture(raw,'readout.'+k+'.repeat',again);raw['readout.'+k+'.features']=H;raw['readout.'+k+'.features_repeat']=G;pre[k]=base
        comparisons[k]={x:torch.equal(base[x],ha['readout.'+k+'.base.'+x]) for x in ('native','delta','original','actual','source','logits')};comparisons[k]['features']=torch.equal(H,ha['readout.'+k+'.features'])
        if v['assigned_fit_target'] is not None:
            target=tuple(v['assigned_fit_target']);base,H=dense.observe_features(zb,zero,p,target);again,G=dense.observe_features(zb,zero,p,target)
            require(capture_repeat_exact(base,H,again,G),'exact repeated full teacher features')
            suffix.save_capture(raw,'teacher.'+k+'.base',base);suffix.save_capture(raw,'teacher.'+k+'.repeat',again);raw['teacher.'+k+'.features']=H;raw['teacher.'+k+'.features_repeat']=G;teacher[k]=base
    require(list(teacher)==list(h['fit_ids']),'only four fixed teacher-forced fit prompts')
    baselines={v['id']:cap.readout(zero,zb,zero,zb,ids[v['id']],pre[v['id']],info['eos'],raw,'baseline.'+v['id'],'original') for v in rows}
    modes=[]
    for mode in MODES:
        key='mode.'+mode;adapter=old.task.adapter(info['hidden_size']);require(model_hash(adapter)==initial,'matched original initialization')
        with torch.no_grad():adapter.output.weight.copy_(weights[arm,mode])
        state=model_hash(adapter)
        if mode=='original':require(state==oa['fit_state_sha256']==na['fit_state_sha256'],'exact original full fitted state')
        boundary=NativeLocalTrainingBoundary(m,adapter,**args);out=[]
        for row,v,nv in zip(rows,oa['rows'],na['rows'],strict=True):
            k=row['id'];sem=v['semantic_target'];assigned=v['assigned_fit_target']
            require(all(v[x]==nv[x] for x in ('row','scope','semantic_target','assigned_fit_target')),'exact original target binding')
            g=cap.readout(zero,zb,adapter,boundary,ids[k],pre[k],info['eos'],raw,key+'.'+k,'repaired')
            teach=None if assigned is None else measure_teacher(boundary,adapter,ids[k],assigned,teacher[k],raw,key+'.teacher.'+k)
            out.append(dict(row=k,scope=v['scope'],semantic_target=sem,assigned_fit_target=assigned,greedy=g,semantic_exact=original.classify(g['tokens'],sem,info['eos'],g['blocked_reason']),assigned_fit_exact=None if assigned is None else original.classify(g['tokens'],assigned,info['eos'],g['blocked_reason']),teacher=teach,historical_repaired_exact={x:g[x]==nv['controls']['repaired'][x] for x in g} if mode=='original' else None))
        require(model_hash(adapter)==state,'immutable fitted state')
        with torch.no_grad():adapter.output.weight.copy_(w0)
        require(model_hash(adapter)==initial and model_hash(zero)==initial,'exact rollback')
        modes.append(dict(mode=mode,state_sha256=state,rows=out,linear_prediction=s['arms'][arm][mode]['linear_prediction_by_prompt'],actual_teacher_loss_delta=sum(v['teacher']['loss_delta'] for v in out if v['teacher'] is not None)))
        del adapter,boundary
    require(model_hash(m)==source['state_sha256'],'frozen source unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),torch=torch.__version__,numpy=np.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,source=source,environment=env,qualification_plan_sha256=core.sha(PLAN),materials=receipt,raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},initial_state=initial,fit_ids=h['fit_ids'],readout_ids=h['readout_ids'],prompt_tokens=h['prompt_tokens'],targets=targets,historical_prompt_capture=comparisons,baseline=baselines,modes=modes,fraction=.125,iterations=20,transient_fit_count=0,all_transient_states_discarded=True,training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False))
def cold(a):
    r=core.read(a.output/'report.json')
    with tempfile.TemporaryDirectory() as d:
        args=argparse.Namespace(**vars(a));args.output=Path(d)/'cold';execute(args);n=core.read(args.output/'report.json');raw=core.sha(args.output/'raw.safetensors')
        same=r==n and raw==core.sha(a.output/'raw.safetensors');core.dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=core.sha(a.output/'report.json'),raw_sha256=raw,actual=n,training_steps=0));require(same,'strict same-host exact cold')
def summarize(reports):
    require([r['arm'] for r in reports]==list(ARMS),'all four arm reports')
    ref=reports[0]
    for r in reports:
        require(r['contract']==CONTRACT and r['status']=='COMPLETED' and all(r[k]==ref[k] for k in ('source','materials','initial_state','fit_ids','readout_ids','prompt_tokens','targets','qualification_plan_sha256','fraction','iterations')) and r['all_transient_states_discarded'] and r['transient_fit_count']==r['training_steps']==r['retained_training_updates']==0 and not any(r[k] for k in ('held_model_read','validation_model_read','semantic_gain_pass','admission')),'fixed matched arm scope')
        require([m['mode'] for m in r['modes']]==list(MODES) and all([v['row'] for v in m['rows']]==ref['readout_ids'] for m in r['modes']),'complete fixed modes and rows')
        for m in r['modes']:
            require([v['row'] for v in m['rows'] if v['teacher'] is not None]==ref['fit_ids'] and all(math.isfinite(v['teacher']['loss_delta']) for v in m['rows'] if v['teacher'] is not None) and m['actual_teacher_loss_delta']==sum(v['teacher']['loss_delta'] for v in m['rows'] if v['teacher'] is not None),'exact fixed teacher loss aggregation')
            for v in m['rows']:
                g=v['greedy'];require(g['blocked_reason'] is None and v['semantic_exact']==original.classify(g['tokens'],v['semantic_target'],ref['source']['eos'],g['blocked_reason']) and v['assigned_fit_exact']==(None if v['assigned_fit_target'] is None else original.classify(g['tokens'],v['assigned_fit_target'],ref['source']['eos'],g['blocked_reason'])),'exact repaired native classification')
    out={}
    for i,mode in enumerate(MODES):
        arms={r['arm']:{v['row']:v for v in r['modes'][i]['rows']} for r in reports}
        scopes={}
        for scope in ('fit','new-template','new-practice-identity'):
            keys=[k for k in ref['readout_ids'] if arms['a'][k]['scope']==scope]
            require(all(arms[a][k]['scope']==scope for a in ARMS for k in keys),'matched scopes')
            scopes[scope]=dict(total=len(keys),learned_pair=sum(all(arms[a][k]['semantic_exact'] for a in ('a','b')) for k in keys),control_pair=sum(all(arms[a][k]['semantic_exact'] for a in ('a-control','b-control')) for k in keys),per_arm={a:sum(arms[a][k]['semantic_exact'] for k in keys) for a in ARMS})
        out[mode]=dict(scopes=scopes,teacher_loss_delta={r['arm']:r['modes'][i]['actual_teacher_loss_delta'] for r in reports},assigned_fit_exact={a:sum(v['assigned_fit_exact'] is True for v in arms[a].values()) for a in ARMS})
    return out
def aggregate(folder,output):
    p,enabled=check();require(enabled,'exact active plan')
    require({x.name for x in folder.iterdir()}=={f'dev457-{a}-{s}' for a in ARMS for s in ('pre-cold','final')},'all eight original shard directories')
    reports=[];receipts={}
    for arm in ARMS:
        pre=folder/f'dev457-{arm}-pre-cold';final=folder/f'dev457-{arm}-final'
        require({x.name for x in pre.iterdir()}=={'report.json','raw.safetensors'} and {x.name for x in final.iterdir()}=={'report.json','raw.safetensors','cold.json'},'exact shard members')
        r=core.read(pre/'report.json');rs=core.sha(pre/'report.json');raw=core.sha(pre/'raw.safetensors')
        require(r['arm']==arm and r['qualification_plan_sha256']==core.sha(PLAN) and r['raw_sha256']==raw and rs==core.sha(final/'report.json') and raw==core.sha(final/'raw.safetensors') and core.read(final/'cold.json')==dict(cold_exact=True,report_sha256=rs,raw_sha256=raw,actual=r,training_steps=0),'exact same-host pre/final pair')
        reports.append(r);receipts[arm]=dict(report_sha256=rs,raw_sha256=raw,cold_sha256=core.sha(final/'cold.json'),tensor_count=len(r['raw_tensor_hashes']))
    result=summarize(reports);output.mkdir(parents=True,exist_ok=False);core.dump(output/'report.json',dict(contract='dev457-native-causal-joint-aggregate-v1',status='COMPLETED',qualification_plan_sha256=core.sha(PLAN),source=reports[0]['source'],materials=reports[0]['materials'],receipts=receipts,modes=result,per_shard_same_host_cold_exact=True,single_host_study=False,profiles={r['arm']:r['environment'] for r in reports},training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,admission=False))
def main():
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','stage','run','cold','aggregate'));q.add_argument('--arm',choices=ARMS)
    for k in ('baseline','diagnostic','transport','materials','output','shards'):q.add_argument('--'+k,type=Path)
    a=q.parse_args()
    if a.phase=='check':print('qualified='+str(check()[1]).lower())
    elif a.phase=='stage':stage(a.materials)
    elif a.phase=='run':execute(a)
    elif a.phase=='cold':cold(a)
    else:aggregate(a.shards,a.output)
if __name__=='__main__':main()
