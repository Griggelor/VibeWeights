"""Same-host observed-feature sequence fit with paired native direct and adapter measurements."""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
import numpy as np
import probe_phi_complete_sequence_objective as seq
import probe_phi_saved_fit_functional as suffix
import probe_phi_representable_residual as direct
import probe_phi_native_loss_direction as fixed
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as train
import probe_phi_dense_fit_functional as dense
import probe_phi_sequence_dense_fit as original444
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev446-same-host-sequence-fit.json'
CONTRACT='dev446-same-host-sequence-fit-v1'
RIDGE=dense.RIDGE
ORIGINAL=dict(run=49113247291,head='c08fcd8217e16aada7f39116b580dd6bffd76d06',id=16675712952,zip_sha256='d05385c90d474969d4b5d4b48a5e3a42d707fb4efdc22862c98dde78baf8b158',name='phi-sequence-dense-fit')
PINS={'scripts/probe_phi_sequence_dense_fit.py':'3052362bdf5ca581919d7c25601239e79f9a299a','scripts/audit_phi_feature_portability.py':'e5dd0d347c169a707ec654ec66954306c77a2292'}
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def gate(p):
    require(set(p)=={'contract','original','qualified','independent_audit','retained_training_authorized','admission'} and p['contract']==CONTRACT and p['original']==ORIGINAL and type(p['qualified']) is bool and p['retained_training_authorized'] is False and p['admission'] is False,'fixed scope')
    if not p['qualified']:
        require(p['independent_audit'] is None,'disabled without independent audit');return False
    a=p['independent_audit']
    require(isinstance(a,dict) and set(a)=={'run','head','id','zip_sha256','name'} and type(a['run']) is int and a['run']>0 and a['run']!=ORIGINAL['run'] and type(a['id']) is int and a['id']>0 and train.digest(a['zip_sha256']) and isinstance(a['head'],str) and len(a['head'])==40 and all(c in '0123456789abcdef' for c in a['head']) and a['name']=='phi-independent-feature-portability-audit','exact independent audit identity')
    return True
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact helper '+path)
    original444.check();p=core.read(PLAN);return p,gate(p)
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: exact dev445 independent audit required')
    original444.stage(folder)
    for k in ('original','independent_audit'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            require(sum(x['id']==v['id'] and x['name']==v['name'] and x['digest']=='sha256:'+v['zip_sha256'] and not x['expired'] for x in items)==1,'exact live API artifact')
        get_zip(v['id'],v['zip_sha256'],folder.parent/'same-host-fit-evidence'/f'{k}.zip')
def dependencies(folder):
    p,enabled=check();require(enabled,'BLOCKED: exact dev445 independent audit required')
    r,rb,o,ob=original444.dependencies(folder)
    f=folder.parent/'same-host-fit-evidence';require({x.name for x in f.iterdir()}=={'original.zip','independent_audit.zip'},'exact staged evidence')
    with train.checked_zip(f/'original.zip',ORIGINAL['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact original members')
        report=z.read('report.json');raw=z.read('raw.safetensors');cold=z.read('cold.json');old=json.loads(report)
        require(json.loads(cold)==dict(cold_exact=True,report_sha256=train.sha(report),raw_sha256=train.sha(raw),actual=old,training_steps=0),'strict original cold')
    require(old['contract']=='dev444-sequence-dense-fit-v1' and old['source']==r['source'] and not old['complete_fixed_grid'] and old['transient_fit_count']==old['training_steps']==old['retained_training_updates']==0 and not old['admission'] and len(old['cases'])==2 and all(not c['eligible'] and not c['rows'] and not c['historical_comparison']['feature_exact'] for c in old['cases']),'preserve original blocked evidence')
    with train.checked_zip(f/'independent_audit.zip',p['independent_audit']['zip_sha256']) as z:
        require(set(z.namelist())=={'audit.json'},'exact independent audit members')
        a=train.j(z,'audit.json')
        require(a['contract']=='dev445-feature-portability-audit-v1' and a['original_gate_failed'] is True and a['original_fits']==0 and a['hypothetical_fits']==54 and not a['model_reexecution'] and not a['native_projection_reexecution'] and a['training_steps']==0 and not a['admission'],'read-only independent audit')
        require(a['final']==dict(report_sha256=train.sha(report),raw_sha256=train.sha(raw),cold_sha256=train.sha(cold),tensor_count=30) and a['sequence']['raw_sha256']==train.sha(rb) and a['feature']['raw_sha256']==train.sha(ob),'exact independent source receipt')
        require(len(a['cases'])==2 and [c['step'] for c in a['cases']]==[1,16] and all(c['checks']==v['historical_comparison'] and len(c['rows'])==27 for c,v in zip(a['cases'],old['cases'],strict=True)),'both original negative gates audited')
    return r,rb,o,ob
fit=dense.fit
observe_features=dense.observe_features
preflight=dense.preflight
measure_fit=dense.measure_fit
displacement_metrics=dense.displacement_metrics
def capture_repeat_exact(a,H,b,G):
    import torch
    return (a['loss']==b['loss'] and a['fraction']==b['fraction'] and torch.isfinite(H).all().item() and torch.equal(H,G) and all(torch.equal(a[k],b[k]) for k in ('native','delta','original','actual','source','logits')))
def eligible_local(comparisons,full_repeat,prefix_repeat,loss,expected_loss):
    # Different prospective hypothesis. Historical feature equality is a recorded
    # diagnostic, never a substitute for exact current-host observations.
    return all(comparisons[k] is True for k in ('native','actual','source','logits','weight_exact')) and full_repeat is True and prefix_repeat is True and loss==expected_loss
def execute(a):
    require(check()[1],'BLOCKED: exact dev445 independent audit required')
    import torch
    from safetensors.torch import load_file,load,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    r,rb,o,ob=dependencies(a.materials);review,_=direct.check();previous=direct.evidence(a.materials)
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(np.__version__=='2.3.5' and torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()) and os.environ.get('OPENBLAS_NUM_THREADS')=='1','explicit profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'] and info==previous['source']==r['source']==o['source'],'exact source and target ABI')
    args=old.model_args(model,info,logit_dtype(model,tok));saved=load(rb);features=load(ob);del rb,ob
    raw={};cases=[]
    for (step,row,pos,neg,material,history),oc,fc in zip(fixed.case_inputs(a.materials,review,b,old),r['cases'],o['cases'],strict=True):
        adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==history['before']==oc['incoming_state']==fc['incoming_state'] and step==oc['step']==fc['step'] and row['id']==oc['row']==fc['row'],'exact fixed incoming state')
        ids=tuple(old.encode(tok,row['prompt']));target=tuple(targets[pos]);n=len(ids);tag=f'step{step}'
        require(list(ids)==b['practice_tokens'][row['id']]==oc['prompt_tokens']==fc['prompt_tokens'] and list(target)==oc['target_tokens'] and len(target)==2 and target[1] in info['eos'],'exact fixed prompt/target')
        boundary=NativeLocalTrainingBoundary(model,adapter,**args);base,H=observe_features(boundary,adapter,ids,target);prefix,pH=observe_features(boundary,adapter,ids,target[:1])
        suffix.save_capture(raw,tag+'.base',base);suffix.save_capture(raw,tag+'.prefix_base',prefix);raw[tag+'.features']=H;raw[tag+'.prefix_features']=pH
        again,G=observe_features(boundary,adapter,ids,target);p_again,pG=observe_features(boundary,adapter,ids,target[:1])
        suffix.save_capture(raw,tag+'.base_repeat',again);suffix.save_capture(raw,tag+'.prefix_repeat',p_again);raw[tag+'.features_repeat']=G;raw[tag+'.prefix_features_repeat']=pG
        full_repeat=capture_repeat_exact(base,H,again,G);prefix_repeat=capture_repeat_exact(prefix,pH,p_again,pG)
        w0=adapter.output.weight.detach().clone();raw[tag+'.original_output_weight']=w0
        comparisons={k:torch.equal(base[k],saved[tag+'.base.'+k]) for k in ('native','delta','actual','source','logits')}
        comparisons.update(feature_exact=torch.equal(H,features[tag+'.positive.features']),weight_exact=torch.equal(w0,features[tag+'.original_output_weight']))
        eligible=eligible_local(comparisons,full_repeat,prefix_repeat,base['loss'],oc['baseline_loss'])
        rival=oc['fixed_rival'];rows=[]
        if eligible:
            require([(v['objective'],v['arm'],v['fraction']) for v in oc['rows']]==[(ob,arm,f) for ob in seq.OBJECTIVES for arm in seq.ARMS for f in seq.FRACTIONS],'complete fixed original grid')
            for rec in oc['rows']:
                obj,arm,fr=rec['objective'],rec['arm'],rec['fraction'];key=f'{tag}.{obj}.{arm}.{int(100*fr)}';q=saved[key+'.candidate']
                require(rec['intervention']['cap_pass'] and suffix.cap(base['native'],q,base['fraction']),'exact original feasible target')
                same=suffix.observe_loss(boundary,adapter,ids,target,expected=(base['native'],base['delta'],base['actual']),replacement=q)
                require(torch.equal(same['actual'],q) and torch.equal(same['source'],base['source']),'exact direct target and source on current host')
                raw[key+'.direct.logits']=same['logits'];raw[key+'.direct.realized']=same['actual']
                direct_measurement=seq.sequence_metrics(same['logits'],target,rival);direct_measurement.update(complete_continuation_loss=same['loss'],loss_delta=same['loss']-base['loss'],greedy=seq.greedy(boundary,adapter,ids,target,base,q,prefix,info['eos'],raw,key+'.direct'))
                require(model_hash(adapter)==history['before'],'direct intervention leaves original weights unchanged')
                w,update,ridge,goal=fit(H[0].numpy(),w0.numpy(),base['native'][0].float().numpy(),base['actual'][0].float().numpy(),base['delta'][0].numpy(),q[0].float().numpy())
                raw[key+'.weight_displacement']=torch.from_numpy(update.copy());raw[key+'.fitted_output_weight']=torch.from_numpy(w.copy());raw[key+'.requested_goal']=torch.from_numpy(goal.copy())
                try:
                    with torch.no_grad():adapter.output.weight.copy_(torch.from_numpy(w))
                    fit_hash=model_hash(adapter);d,z,cap=preflight(adapter,base);raw[key+'.fitted.delta']=d;raw[key+'.fitted.realized']=z
                    m=displacement_metrics(base['actual'],q,z,n);m.update(cap_pass=cap,ridge=ridge,weight_change_l2=float((adapter.output.weight.detach().double()-w0.double()).norm()))
                    measurement=None;greedy=dict(tokens=[],terminated=False,exact_target=False,blocked_reason=None)
                    if cap:
                        c=measure_fit(boundary,adapter,ids,target,base,d,z);raw[key+'.fitted.logits']=c['logits']
                        measurement=seq.sequence_metrics(c['logits'],target,rival);measurement.update(complete_continuation_loss=c['loss'],loss_delta=c['loss']-base['loss'])
                    pd,pz,pcap=preflight(adapter,prefix);raw[key+'.prefix.delta']=pd;raw[key+'.prefix.realized']=pz
                    if pcap:
                        first=measure_fit(boundary,adapter,ids,target[:1],prefix,pd,pz);raw[key+'.greedy.first.logits']=first['logits'];token=int(first['logits'][0].argmax());greedy['tokens']=[token];greedy['terminated']=token in info['eos']
                        if token!=target[0]:greedy['blocked_reason']='wrong-first-token'
                        elif not cap:greedy['blocked_reason']='second-cap'
                        else:
                            second=measure_fit(boundary,adapter,ids+(token,),target[1:],base,d,z);raw[key+'.greedy.second.logits']=second['logits']
                            require(torch.equal(second['logits'][0],c['logits'][1]),'exact actual second-prefix logit parity')
                            greedy['tokens'].append(int(second['logits'][0].argmax()));greedy['terminated']=greedy['tokens'][-1] in info['eos'];greedy['exact_target']=greedy['tokens']==list(target) and greedy['terminated']
                    else:greedy['blocked_reason']='first-cap'
                    require(model_hash(adapter)==fit_hash,'exact transient fitted state')
                finally:
                    with torch.no_grad():adapter.output.weight.copy_(w0)
                require(model_hash(adapter)==history['before'],'transient fit discarded')
                rows.append(dict(objective=obj,arm=arm,fraction=fr,fit_state_sha256=fit_hash,reachability=m,measurement=measurement,greedy=greedy,original_direct_measurement=rec['measurement'],same_host_direct_measurement=direct_measurement))
        require(model_hash(adapter)==history['before'],'original local state unchanged')
        cases.append(dict(step=step,row=row['id'],incoming_state=history['before'],prompt_tokens=list(ids),target_tokens=list(target),fixed_rival=rival,baseline=seq.sequence_metrics(base['logits'],target,rival),baseline_loss=base['loss'],historical_comparison=comparisons,full_repeat_exact=full_repeat,prefix_repeat_exact=prefix_repeat,eligible=eligible,rows=rows))
        print('same host sequence fit case',step,'eligible',eligible,'rows',len(rows),flush=True)
    require(model_hash(model)==info['state_sha256'],'original model unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,numpy=np.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,cases=cases,qualification_plan_sha256=core.sha(PLAN),raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},ridge_relative=RIDGE,historical_feature_exact_required=False,current_feature_repeat_required=True,paired_same_host_direct=True,complete_fixed_grid=all(c['eligible'] and len(c['rows'])==27 for c in cases),transient_fit_count=sum(len(c['rows']) for c in cases),training_steps=0,retained_training_updates=0,all_transient_states_discarded=True,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,historical_cause_proven=False))
def cold(a):
    f=a.output/'report.json';original=core.read(f)
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)/'cold';args=argparse.Namespace(**vars(a));args.output=dest
        execute(args);new=core.read(dest/'report.json');raw=core.sha(dest/'raw.safetensors')
        same=new==original and raw==core.sha(a.output/'raw.safetensors')
        core.dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=core.sha(f),raw_sha256=raw,actual=new,training_steps=0))
        require(same,'strict same-host exact cold')
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('check','stage','run','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':print('qualified='+str(check()[1]).lower())
    elif a.phase=='stage':stage(a.materials)
    elif a.phase=='run':execute(a)
    else:cold(a)
if __name__=='__main__':main()
