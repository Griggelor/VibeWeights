"""Fixed complete sequence direct objective diagnostic with actual greedy two-token readout."""
import argparse,hashlib,json,math,os,tempfile
from pathlib import Path
from unittest.mock import patch
import probe_phi_saved_fit_functional as suffix
import probe_phi_representable_residual as direct
import probe_phi_native_loss_direction as fixed
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as train
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev441-complete-sequence-objective.json'
CONTRACT='dev441-complete-sequence-objective-v1'
RUN=49039494944
HEAD='c72f46090128e389f77cf20f18bd6a884627659d'
ORIGINAL=dict(run=RUN,head=HEAD,id=16646188187,zip_sha256='bfb9a0a3c749bb3918696a3e1681f906346fdb6271aac0072c6b123363fd5b82',name='phi-absolute-token-objective')
PINS={'scripts/probe_phi_absolute_token_objective.py':'b8e9b4c70f2a6217db49ed168eb7cf3d9d692452',
      'scripts/audit_phi_absolute_objective.py':'7a79a49915c343a058e74b8e0aae06f926157ab9',
      'scripts/probe_phi_saved_fit_functional.py':'79b0fbabe9d9b3d55bc2b1b524a36a5a9671d3d5','scripts/audit_phi_saved_fit_functional.py':'1f37e9a5ff7574e8850cb5173d437067f4879664'}
OBJECTIVES=('complete-ce','eos-ce','balanced-token-direction')
ARMS=('descent','ascent','rolled')
FRACTIONS=(.25,.5,.75)
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def gate(p):
    require(p['contract']==CONTRACT and p['original']==ORIGINAL and type(p['qualified']) is bool and p['fitting_authorized'] is False and p['retained_training_authorized'] is False and p['admission'] is False,'fixed scope')
    if not p['qualified']:
        require(p['independent_audit'] is None,'disabled without independent audit');return False
    a=p['independent_audit']
    require(set(a)=={'run','head','id','zip_sha256','name'} and type(a['run']) is int and a['run']>0 and a['run']!=RUN and type(a['id']) is int and a['id']>0 and train.digest(a['zip_sha256']) and isinstance(a['head'],str) and len(a['head'])==40 and all(c in '0123456789abcdef' for c in a['head']) and a['name']=='phi-independent-absolute-objective-audit','exact independent audit pin')
    return True
def check():
    for path,pin in PINS.items():
        b=(ROOT/path).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact original source '+path)
    direct.check();p=core.read(PLAN);return p,gate(p)
def stage(folder):
    from stage_phi_frozen_assessment import fetch,get_zip
    p,enabled=check();require(enabled,'BLOCKED: exact dev440 audit required')
    direct.stage(folder)
    for k in ('original','independent_audit'):
        v=p[k]
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'api.json';fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}",f);run=core.read(f)
            require(run['id']==v['run'] and run['head_sha']==v['head'] and run['status']=='completed' and run['conclusion']=='success','exact completed evidence run')
            fetch(f"/repos/Griggelor/VibeWeights/actions/runs/{v['run']}/artifacts?per_page=100",f);items=core.read(f)['artifacts']
            matches=[x for x in items if x['id']==v['id']]
            require(len(matches)==1 and matches[0]['name']==v['name'] and matches[0]['digest']=='sha256:'+v['zip_sha256'] and not matches[0]['expired'],'exact live API artifact')
        get_zip(v['id'],v['zip_sha256'],folder.parent/'sequence-evidence'/f'{k}.zip')
def dependencies(folder):
    p,enabled=check();require(enabled,'BLOCKED: exact dev440 audit required')
    f=folder.parent/'sequence-evidence';require({x.name for x in f.iterdir()}=={'original.zip','independent_audit.zip'},'exact staged evidence')
    with train.checked_zip(f/'original.zip',ORIGINAL['zip_sha256']) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'},'exact original members')
        report=z.read('report.json');raw=z.read('raw.safetensors');cold=z.read('cold.json');r=json.loads(report)
        require(json.loads(cold)==dict(cold_exact=True,report_sha256=train.sha(report),raw_sha256=train.sha(raw),actual=r,training_steps=0),'strict original cold')
    with train.checked_zip(f/'independent_audit.zip',p['independent_audit']['zip_sha256']) as z:
        require(set(z.namelist())=={'audit.json'},'exact independent audit members')
        a=train.j(z,'audit.json')
        require(a['contract']=='dev440-independent-absolute-objective-audit-v1' and a['status']=='COMPLETED' and a['run']==RUN and a['head']==HEAD and a['report_sha256']==train.sha(report) and a['raw_sha256']==train.sha(raw) and a['cold_sha256']==train.sha(cold) and a['raw_tensors']==124 and a['exact_ce_receipts']==38 and a['exact_numpy_candidate_arrays']==36 and a['exact_numpy_requested_arrays']==36 and a['strict_cold'] and not a['model_reexecution'] and not a['admission'],'exact independent qualification')
    require(r['contract']=='dev439-absolute-token-objective-v1' and r['complete_fixed_grid'] and r['retained_training_updates']==0 and not r['admission'],'original scope')
    return r,raw
def metrics(logits,target,rival):
    import torch
    require(logits.dtype==torch.bfloat16 and logits.ndim==2 and 0<=target<logits.shape[1] and 0<=rival<logits.shape[1] and rival!=target,'first token ABI')
    x=logits[0].double();require(torch.isfinite(x).all(),'finite logits')
    y=x.clone();y[target]=-torch.inf;best=int(y.argmax())
    return dict(top_token=int(x.argmax()),target_rank_min=1+int((x>x[target]).sum()),target_ties=int((x==x[target]).sum()),target_log_probability=float(x[target]-x.logsumexp(0)),target_probability=float((x[target]-x.logsumexp(0)).exp()),best_rival=best,best_rival_gap=float(y[best]-x[target]),fixed_rival_gap=float(x[rival]-x[target]),target_top1=int(x.argmax())==target)
def gradient(boundary,ids,target,base,objective,rival):
    import torch
    import vibeweights.native_local_training as m
    ce=m.F.cross_entropy;calls=[]
    require(objective in ('first-token-ce','eos-ce','complete-ce') and len(target)==2,'fixed two-token loss')
    def loss(logits,y):
        require(torch.equal(logits.detach(),base['logits'].float()) and y.tolist()==list(target),'exact baseline aligned logits in gradient')
        calls.append(True)
        if objective=='first-token-ce':return ce(logits[:1],y[:1])
        if objective=='eos-ce':return ce(logits[1:],y[1:])
        return ce(logits,y)
    with patch.object(m.F,'cross_entropy',side_effect=loss):
        h,d,y,g,f,v=direct.capture(boundary,ids,target)
    require(len(calls)==2 and all(torch.equal(a,b) for a,b in zip((h,d,y),(base['native'],base['delta'],base['actual']))) and f==base['fraction'],'exact gradient/no-grad native boundary')
    require(torch.isfinite(g).all() and int((g[:,:len(ids)]!=0).sum())>0,'nonzero prompt gradient')
    if objective=='first-token-ce':require(not bool((g[:,len(ids):]!=0).any()),'first-token causal gradient scope')
    return g,v
def balanced(first,eos):
    import torch
    def unit(v):
        x=v.double();n=x.norm(dim=-1,keepdim=True)
        return torch.where(n>0,x/n.clamp_min(1e-300),torch.zeros_like(x))
    return (unit(first)+unit(eos)).to(torch.bfloat16).contiguous()
def sequence_metrics(logits,target,rival):
    import torch
    require(len(target)==2 and logits.shape[0]==2,'two aligned output positions')
    result=metrics(logits,target[0],rival)
    e=logits[1].double();wanted=target[1];r=e.clone();r[wanted]=-torch.inf
    result.update(eos_top_token=int(e.argmax()),eos_target_rank_min=1+int((e>e[wanted]).sum()),eos_target_ties=int((e==e[wanted]).sum()),eos_probability=float((e[wanted]-e.logsumexp(0)).exp()),eos_rival_gap=float(r.max()-e[wanted]),eos_top1=int(e.argmax())==wanted)
    result['both_teacher_forced_top1']=result['target_top1'] and result['eos_top1']
    return result
def prefix_equal(base,short,n):
    import torch
    return base['fraction']==short['fraction'] and all(torch.equal(base[k][:,:n],short[k][:,:n]) for k in ('native','actual','source'))
def greedy(boundary,adapter,ids,target,base,q,prefix_base,eos_ids,raw,key):
    """Actual greedy continuation, labels are readout-only. No oracle next-token input."""
    import torch
    n=len(ids);tokens=[];reason=None
    if not prefix_equal(base,prefix_base,n):reason='prefix-boundary-mismatch'
    else:
        first=q[:,:n].contiguous()
        if not suffix.cap(prefix_base['native'],first,prefix_base['fraction']):reason='prefix-cap'
        else:
            c=suffix.observe_loss(boundary,adapter,ids,(target[0],),expected=(prefix_base['native'],prefix_base['delta'],prefix_base['actual']),replacement=first)
            raw[key+'.greedy.first.logits']=c['logits'];raw[key+'.greedy.first.realized']=c['actual']
            tokens.append(int(c['logits'][0].argmax()))
            if tokens[0] not in eos_ids:
                fresh=suffix.observe_loss(boundary,adapter,ids+(tokens[0],),(target[1],))
                for k in ('native','delta','actual','source','logits'):raw[key+'.greedy.second.baseline.'+k]=fresh[k]
                if not prefix_equal(base,fresh,n):reason='generated-prefix-boundary-mismatch'
                else:
                    replacement=fresh['actual'].clone();replacement[:,:n]=first
                    if not suffix.cap(fresh['native'],replacement,fresh['fraction']):reason='generated-prefix-cap'
                    else:
                        z=suffix.observe_loss(boundary,adapter,ids+(tokens[0],),(target[1],),expected=(fresh['native'],fresh['delta'],fresh['actual']),replacement=replacement)
                        raw[key+'.greedy.second.logits']=z['logits'];raw[key+'.greedy.second.realized']=z['actual']
                        tokens.append(int(z['logits'][0].argmax()))
    return dict(tokens=tokens,terminated=bool(tokens and tokens[-1] in eos_ids),blocked_reason=reason,exact_target=reason is None and tokens==list(target) and tokens[-1] in eos_ids)

def candidate(h,y,g,n,f,arm,fraction):
    import torch
    require(h.shape==y.shape==g.shape and h.dtype==y.dtype==g.dtype==torch.bfloat16 and 0<n<=h.shape[1] and arm in ARMS and fraction in FRACTIONS,'fixed intervention ABI')
    # The per-token triangle-inequality budget is a sufficient bound, not a cap waiver.
    residual=(y.double()-h.double()).norm(dim=-1,keepdim=True);room=(h.double().norm(dim=-1,keepdim=True)*f-residual).clamp_min(0)
    v=g.double()
    if arm=='descent':v=-v
    elif arm=='rolled':v=-v.roll(shifts=h.shape[-1]//2+1,dims=-1)
    norm=v.norm(dim=-1,keepdim=True);req=torch.where(norm>0,v/norm.clamp_min(1e-300)*room*fraction,torch.zeros_like(v)).float()
    req[:,n:]=0
    q=torch.where(req==0,y,(y.float()+req).to(torch.bfloat16)).contiguous()
    displacement=q.double()-y.double()
    require(torch.isfinite(q).all() and torch.isfinite(req).all() and torch.equal(q[:,n:],y[:,n:]),'finite prompt-only realized intervention')
    return req.contiguous(),q,dict(cap_pass=suffix.cap(h,q,f),changed=int((displacement!=0).sum()),requested_l2=float(req.double().norm()),realized_displacement_l2=float(displacement.norm()),linear_prediction=float((g.double()*displacement).sum()))

def execute(a):
    oldreport,oldraw=dependencies(a.materials)
    previous=direct.evidence(a.materials);review,_=direct.check()
    import torch
    from safetensors.torch import load_file,load,save_file
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2 and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),'explicit same-host profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE,'original profile')
    model,tok,info=load_candidate('phi',offline=True,expected=b['source']);targets=old.task.target_tokens(tok,info)
    require(targets==b['target_tokens'] and info==previous['source']==oldreport['source'],'exact source and target ABI')
    args=old.model_args(model,info,logit_dtype(model,tok));saved=load(oldraw);del oldraw
    raw={};cases=[]
    for (step,row,pos,neg,material,history),oc in zip(fixed.case_inputs(a.materials,review,b,old),oldreport['cases']):
        adapter=old.task.adapter(info['hidden_size'])
        if material is not None:
            with tempfile.TemporaryDirectory() as d:
                f=Path(d)/'state.safetensors';f.write_bytes(material);adapter.load_state_dict(load_file(str(f)),strict=True)
        require(model_hash(adapter)==history['before']==oc['incoming_state'] and step==oc['step'] and row['id']==oc['row'],'exact fixed incoming state')
        ids=tuple(old.encode(tok,row['prompt']));require(list(ids)==b['practice_tokens'][row['id']]==oc['prompt_tokens'],'exact practice prompt')
        n=len(ids);tag=f'step{step}';target=tuple(targets[pos]);require(list(target)==oc['target_tokens'] and len(target)==2 and target[1] in info['eos'],'exact target sequence and EOS')
        boundary=NativeLocalTrainingBoundary(model,adapter,**args)
        base=suffix.observe_loss(boundary,adapter,ids,target);suffix.save_capture(raw,tag+'.base',base)
        comparisons={k:torch.equal(base[k],saved[tag+'.base.'+k]) for k in ('native','delta','actual','source','logits')}
        eligible=all(comparisons[k] for k in ('native','actual','source','logits')) and base['loss']==oc['baseline_loss']
        x=base['logits'][0].float().clone();x[target[0]]=-torch.inf;rival=int(x.argmax())
        baseline=sequence_metrics(base['logits'],target,rival);rows=[];objectives={}
        prefix_base=suffix.observe_loss(boundary,adapter,ids,(target[0],));suffix.save_capture(raw,tag+'.prefix_base',prefix_base)
        greedy_prefix_exact=prefix_equal(base,prefix_base,n)
        if eligible:
            require(not baseline['target_top1'],'original incorrect first token')
            first,first_value=gradient(boundary,ids,target,base,'first-token-ce',rival)
            eos,eos_value=gradient(boundary,ids,target,base,'eos-ce',rival)
            complete,complete_value=gradient(boundary,ids,target,base,'complete-ce',rival)
            raw[tag+'.first-token-ce.gradient']=first
            first_exact=torch.equal(first,saved[tag+'.first-token-ce.gradient'])
            objectives=dict(first_token_ce=first_value,eos_ce=eos_value,complete_ce=complete_value,first_gradient_historical_exact=first_exact,balanced_is_direction_only=True)
            for objective,g in zip(OBJECTIVES,(complete,eos,balanced(first,eos))):
                raw[f'{tag}.{objective}.gradient']=g
                for arm in ARMS:
                    for fraction in FRACTIONS:
                        key=f'{tag}.{objective}.{arm}.{int(100*fraction)}'
                        req,q,rec=candidate(base['native'],base['actual'],g,n,base['fraction'],arm,fraction)
                        raw[key+'.requested']=req;raw[key+'.candidate']=q
                        m=None
                        if rec['cap_pass']:
                            c=suffix.observe_loss(boundary,adapter,ids,target,expected=(base['native'],base['delta'],base['actual']),replacement=q)
                            require(torch.equal(c['source'],base['source']) and torch.equal(c['actual'],q),'exact actual direct intervention')
                            raw[key+'.logits']=c['logits']
                            m=sequence_metrics(c['logits'],target,rival)
                            m['greedy']=greedy(boundary,adapter,ids,target,base,q,prefix_base,info['eos'],raw,key)
                            m.update(complete_continuation_loss=c['loss'],loss_delta=c['loss']-base['loss'],realized_max=c['realized'])
                        rows.append(dict(objective=objective,arm=arm,fraction=fraction,intervention=rec,measurement=m))
        require(model_hash(adapter)==history['before'],'original local state unchanged')
        cases.append(dict(step=step,row=row['id'],incoming_state=history['before'],prompt_tokens=list(ids),target_tokens=list(target),fixed_rival=rival,baseline=baseline,baseline_loss=base['loss'],historical_comparison=comparisons,eligible=eligible,greedy_prefix_exact=greedy_prefix_exact,objective_values=objectives,rows=rows))
        print('absolute objective case',step,'eligible',eligible,'rows',len(rows),flush=True)
    require(model_hash(model)==info['state_sha256'],'original model unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),profile=old.profile.PROFILE,
        capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,environment=env,cases=cases,qualification_plan_sha256=core.sha(PLAN),raw_sha256=core.sha(f),raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},objectives=list(OBJECTIVES),arms=list(ARMS),fractions=list(FRACTIONS),complete_fixed_grid=all(c['eligible'] and len(c['rows'])==27 for c in cases),fitting_steps=0,training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,historical_cause_proven=False))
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
