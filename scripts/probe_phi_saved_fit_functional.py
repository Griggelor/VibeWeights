"""dev437 distinct prospective functional diagnostic; dev435 remains disabled on original gate."""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
from unittest.mock import patch
import probe_phi_output_reachability as reach
import probe_phi_representable_residual as direct
import probe_phi_native_loss_direction as fixed
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as train
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev437-saved-fit-functional.json'
CONTRACT='dev437-saved-fit-functional-v1'
RUN=49026120618
HEAD='7143fa3b50fb478bddb51906a56b21584d791b34'
PINS={'scripts/probe_phi_fitted_output_suffix.py':'27dcf3a379874d59173ec5cdcc33126c560d2edd',
      'scripts/audit_phi_subnormal_bound.py':'406b245ad2042e9ccdad8e58d6e6c79781e81de0',
      'scripts/probe_phi_output_reachability.py':'eeef60df2b884d481280c9d4fec13db513d8ff67',
      'scripts/audit_phi_fp32_forward_bound.py':'b3cb387b667b378b07296964427d36f1f31b0881'}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def gate(p):
    require(p['contract']==CONTRACT and p['run']==RUN and p['head']==HEAD and type(p['qualified']) is bool
        and p['fit_authorized'] is False and p['retained_training_authorized'] is False and p['admission'] is False,'fixed diagnostic scope')
    if not p['qualified']:
        require(p['original_final'] is None and p['independent_bound_audit'] is None,'disabled without pins');return False
    for k in ('original_final','independent_bound_audit'):
        v=p[k]
        require(set(v)=={'run','head','id','zip_sha256','name'} and type(v['run']) is int and v['run']>0
            and type(v['id']) is int and v['id']>0 and train.digest(v['zip_sha256'])
            and isinstance(v['head'],str) and len(v['head'])==40 and all(c in '0123456789abcdef' for c in v['head']),'exact artifact pin')
    d,a=p['original_final'],p['independent_bound_audit']
    require(d['run']==RUN and d['head']==HEAD and d['name']=='phi-output-reachability'
        and a['name']=='phi-independent-subnormal-bound' and a['run']!=d['run'] and a['id']!=d['id'],'separate exact original and bound audit')
    return True
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact original source '+path)
    reach.check();p=core.read(PLAN);return p,gate(p)
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: exact independent dev436 audit required')
    reach.stage(folder)
    for k in ('original_final','independent_bound_audit'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            matches=[x for x in items if x['id']==v['id']]
            require(len(matches)==1 and matches[0]['name']==v['name'] and matches[0]['digest']=='sha256:'+v['zip_sha256'] and not matches[0]['expired'],'exact live API artifact')
        get_zip(v['id'],v['zip_sha256'],folder.parent/'suffix-evidence'/f'{k}.zip')
def dependencies(folder):
    p,enabled=check();require(enabled,'BLOCKED: exact independent dev436 audit required')
    _,direct_report,direct_raw=reach.dependencies(folder)
    f=folder.parent/'suffix-evidence';require({x.name for x in f.iterdir()}=={'original_final.zip','independent_bound_audit.zip'},'exact staged evidence')
    with train.checked_zip(f/'original_final.zip',p['original_final']['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact original members')
        report=z.read('report.json');raw=z.read('raw.safetensors');cold=z.read('cold.json');r=json.loads(report)
        require(json.loads(cold)==dict(cold_exact=True,report_sha256=train.sha(report),raw_sha256=train.sha(raw),actual=r,training_steps=0),'strict original cold')
    with train.checked_zip(f/'independent_bound_audit.zip',p['independent_bound_audit']['zip_sha256']) as z:
        require(set(z.namelist())=={'audit.json','index.json'},'exact independent audit members')
        a=train.j(z,'audit.json');idx=train.j(z,'index.json')
        require(a['contract']=='dev436-independent-subnormal-bound-v1' and a['status']=='COMPLETED'
            and a['run']==RUN and a['head']==HEAD and a['report_sha256']==train.sha(report)
            and a['raw_sha256']==train.sha(raw) and a['cold_sha256']==train.sha(cold)
            and a['raw_tensors']==192 and a['fit_count']==18 and len(a['projection_checks'])==40
            and a['strict_cold_exact'] and a['saved_evidence_only'] and a['conditional_fp32_error_bound_pass']
            and a['conditional_daz_ftz_envelope'] and a['subnormal_aware']
            and all(q['conditional_dot_bound_pass'] and q['all_cap_inactive_by_bound'] for q in a['projection_checks'])
            and a['original_audit_attempt']==dict(run=49031128940,head='07457a80671becaa1edbfcad3cbfaa6c1b53d8ab',conclusion='failure')
            and a['previous_bound_attempt']==dict(run=49031311942,head='197b152c4d7e66561cb9cd9dbed46b01e14a2c52',conclusion='failure')
            and not a['original_audit_success_claim'] and not a['previous_bound_success_claim']
            and not a['historical_gate_waived'] and not a['admission'],'exact independent conditional audit and retained failures')
        require(idx['run_id']==RUN and idx['head_sha']==HEAD and idx['conclusion']=='success'
            and any(v['id']==p['original_final']['id'] and v['digest']=='sha256:'+p['original_final']['zip_sha256'] and v['name']==p['original_final']['name'] for v in idx['artifacts']),'audit binds original artifact')
    require(r['contract']==reach.CONTRACT and r['status']=='COMPLETED' and r['source']==direct_report['source']
        and r['training_steps']==r['retained_training_updates']==0 and r['all_projection_fits_discarded']
        and not r['fitted_native_suffix_measured'] and not r['admission'],'original fixed diagnostic scope')
    return p,r,raw,direct_report
def cap(h,q,f):
    import torch
    require(h.shape==q.shape and h.dtype==q.dtype==torch.bfloat16 and 0<f<=.125 and torch.isfinite(h).all() and torch.isfinite(q).all(),'exact native cap ABI')
    return bool(((q.double()-h.double()).norm(dim=-1)<=h.double().norm(dim=-1)*f+1e-12).all())
def observe_loss(boundary,adapter,ids,target,expected=None,replacement=None):
    """Actual no-grad native loss; save exact aligned logits, not inferred surrogate."""
    import torch
    import vibeweights.native_local_training as m
    from vibeweights.native_cached_language import _native_residual
    calls=[];loss_calls=[];inputs=[]
    ce=m.F.cross_entropy
    def take_inputs(_m,x):
        require(len(x)==2,'actual adapter inputs')
        inputs.append(tuple(v.detach().contiguous().clone() for v in x))
    def observe(h,d,f):
        y=_native_residual(h,d,f)
        if expected is not None:
            require(all(torch.equal(v,w) for v,w in zip((h,d,y),expected)),'actual preflight/native boundary exact')
        q=y if replacement is None else replacement
        require(cap(h,q,f),'actual realized native cap')
        calls.append((h.detach().contiguous().clone(),d.detach().contiguous().clone(),y.detach().contiguous().clone(),q.detach().contiguous().clone(),f))
        return q
    def observe_ce(logits,y,*args,**kw):
        require(not args and not kw and logits.dtype==torch.float32 and logits.ndim==2
            and y.dtype==torch.int64 and y.tolist()==list(target) and torch.isfinite(logits).all(),'exact aligned actual CE input')
        bf=logits.to(torch.bfloat16).contiguous()
        require(torch.equal(bf.float(),logits),'loss logits are exact native BF16 values')
        loss_calls.append(bf);return ce(logits,y)
    x,y=boundary._sequence(ids,target)
    require(boundary._lock.acquire(blocking=False),'exact native lease')
    h=adapter.register_forward_pre_hook(take_inputs)
    try:
        boundary._binding()
        with patch.object(m,'_native_residual',side_effect=observe),patch.object(m.F,'cross_entropy',side_effect=observe_ce):
            loss,realized=boundary._loss(x,y,len(ids),gradient=False)
        require(len(calls)==len(loss_calls)==len(inputs)==1 and math.isfinite(float(loss)),'one exact native loss')
        native,delta,original,actual,f=calls[0]
        require(torch.equal(inputs[0][1],native.float()) and realized==float((actual.double()-native.double()).norm(dim=-1).max()),'actual native input and realized norm')
        boundary._binding()
    finally:h.remove();boundary._lock.release()
    return dict(native=native,delta=delta,original=original,actual=actual,source=inputs[0][0],logits=loss_calls[0],fraction=f,loss=float(loss),realized=realized)
def save_capture(raw,key,c):
    for k in ('native','delta','original','actual','source','logits'):raw[key+'.'+k]=c[k]
def margin(rows,kind):
    p=rows['positive'].get(kind);n=rows['negative'].get(kind)
    if p is None or n is None:return None
    return n['loss_delta']-p['loss_delta']
def execute(a):
    plan,oldreport,oldraw,prior=dependencies(a.materials)
    import torch
    from safetensors.torch import load_file,load,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    review,_=direct.check()
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1
        and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),'explicit same-host profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'] and info==prior['source']==oldreport['source'],'exact source and target ABI')
    args=old.model_args(model,info,logit_dtype(model,tok));saved=load(oldraw);raw={};cases=[]
    for (step,row,pos,neg,material,history),oldcase,priorcase in zip(fixed.case_inputs(a.materials,review,b,old),oldreport['cases'],prior['cases']):
        adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==history['before']==oldcase['incoming_state']==priorcase['incoming_state']
            and step==oldcase['step']==priorcase['step'] and row['id']==oldcase['row']==priorcase['row'],'exact fixed incoming state')
        ids=tuple(old.encode(tok,row['prompt']));require(list(ids)==b['practice_tokens'][row['id']]==oldcase['prompt_tokens']==priorcase['prompt_tokens'],'exact practice prompt')
        n=len(ids);tag=f'step{step}';boundary=NativeLocalTrainingBoundary(model,adapter,**args)
        w0=adapter.output.weight.detach().clone()
        require(torch.equal(w0,saved[tag+'.original_output_weight']),'exact original projection')
        base={};compat={}
        for name,w in (('positive',pos),('negative',neg)):
            c=observe_loss(boundary,adapter,ids,tuple(targets[w]));base[name]=c;save_capture(raw,f'{tag}.{name}.base',c)
            compat[name]=dict(native=torch.equal(c['native'],saved[f'{tag}.{name}.native']),
                delta=torch.equal(c['delta'],saved[f'{tag}.{name}.delta']),
                realized=torch.equal(c['actual'],saved[f'{tag}.{name}.realized']),
                source=torch.equal(c['source'],saved[f'{tag}.{name}.source_input']),
                loss_equals_dev430=c['loss']==priorcase['rows'][0]['targets'][name]['loss_before'])
        eligible=all(v['native'] and v['realized'] and v['source'] for v in compat.values())
        rows=[]
        require([(v['arm'],v['ulps']) for v in oldcase['rows']]==[(v,u) for v in direct.ARMS for u in direct.ULPS],'full exact original grid')
        if eligible:
            for rec in oldcase['rows']:
                arm,u=rec['arm'],rec['ulps'];key=f'{tag}.{arm}.{u}';require(rec['fit_performed'] and rec['direct_cap_pass'],'exact saved feasible fit')
                metrics={}
                for name,w in (('positive',pos),('negative',neg)):
                    c=base[name];q=saved[f'{key}.{name}.target'];require(cap(c['native'],q,c['fraction']),'exact saved direct target cap')
                    z=observe_loss(boundary,adapter,ids,tuple(targets[w]),expected=(c['native'],c['delta'],c['actual']),replacement=q)
                    save_capture(raw,f'{key}.{name}.direct',z)
                    metrics[name]=dict(direct=dict(loss=z['loss'],loss_delta=z['loss']-c['loss'],realized=z['realized']),fitted=None)
                try:
                    w=saved[key+'.fitted_output_weight'];require(w.shape==w0.shape and w.dtype==torch.float32 and torch.isfinite(w).all(),'exact saved fit weight')
                    with torch.no_grad():adapter.output.weight.copy_(w)
                    fitted_hash=model_hash(adapter)
                    for name,word in (('positive',pos),('negative',neg)):
                        c=base[name];withheld=saved[f'{key}.{name}.realized']
                        with torch.no_grad():delta=adapter(c['source'],c['native'].float()).contiguous()
                        q=torch.where(delta==0,c['native'],(c['native'].float()+delta).to(torch.bfloat16))
                        allowed=cap(c['native'],q,c['fraction']);raw[f'{key}.{name}.preflight.delta']=delta;raw[f'{key}.{name}.preflight.realized']=q
                        metrics[name]['fit_cap_pass']=allowed
                        metrics[name]['historical_fitted_realized_exact']=torch.equal(q,withheld)
                        metrics[name]['historical_fitted_delta_exact']=torch.equal(delta,saved[f'{key}.{name}.delta'])
                        if allowed:
                            z=observe_loss(boundary,adapter,ids,tuple(targets[word]),expected=(c['native'],delta,q))
                            require(torch.equal(z['source'],c['source']),'exact fitted causal source')
                            save_capture(raw,f'{key}.{name}.fitted',z)
                            metrics[name]['fitted']=dict(loss=z['loss'],loss_delta=z['loss']-c['loss'],realized=z['realized'])
                    require(model_hash(adapter)==fitted_hash,'exact transient fitted state')
                finally:
                    with torch.no_grad():adapter.output.weight.copy_(w0)
                require(model_hash(adapter)==history['before'],'transient fit discarded')
                rows.append(dict(arm=arm,ulps=u,fit_state_sha256=fitted_hash,targets=metrics,
                    direct_margin_delta=margin(metrics,'direct'),fitted_margin_delta=margin(metrics,'fitted')))
        require(model_hash(adapter)==history['before'],'original local state unchanged')
        cases.append(dict(step=step,row=row['id'],incoming_state=history['before'],prompt_tokens=list(ids),
            positive=pos,negative=neg,target_tokens={name:targets[w] for name,w in (('positive',pos),('negative',neg))},
            baseline={k:dict(loss=v['loss'],realized=v['realized']) for k,v in base.items()},
            historical_boundary_comparison=compat,eligible_for_fixed_grid=eligible,rows=rows))
        print('native suffix case',step,'eligible',eligible,flush=True)
    require(model_hash(model)==info['state_sha256'],'original model unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,cases=cases,
        qualification_plan_sha256=core.sha(PLAN),raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},
        fitting_steps=0,training_steps=0,retained_training_updates=0,all_transient_states_discarded=True,
        complete_fixed_grid=all(c['eligible_for_fixed_grid'] and len(c['rows'])==9 and all(v['fit_cap_pass'] for r in c['rows'] for v in r['targets'].values()) for c in cases),
        held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,historical_cause_proven=False))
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
