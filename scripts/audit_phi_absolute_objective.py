"""Independent saved-array audit of dev439. No model or tokenizer execution."""
import hashlib,json,math,os,subprocess,tempfile,zipfile
from pathlib import Path
import numpy as np
import audit_phi_saved_fit_functional as prev
ROOT=Path(__file__).resolve().parents[1]
RUN=49039494944
HEAD='c72f46090128e389f77cf20f18bd6a884627659d'
CONTRACT='dev440-independent-absolute-objective-audit-v1'
PINS={16646188187:'bfb9a0a3c749bb3918696a3e1681f906346fdb6271aac0072c6b123363fd5b82',16645048359:'0db365dd13881f6742bfa8f27bac86231c88f46c4d62a621a56f75e370fc171e',16643225648:'37dbb6762e8f941e4b99a5d4122d557a10a14ec5088c1b182a0158514b558874',16644496841:'3f15337d0df41a78cd0eba32cd7855478cdc362d51d9f13e6a3c79f76e3a7c9d'}
SOURCE_PINS={'scripts/probe_phi_absolute_token_objective.py':'b8e9b4c70f2a6217db49ed168eb7cf3d9d692452','evidence/v08-dev439-absolute-token-objective.json':'63be09215b77f82d6a169159a66c5dc97523f4dd','scripts/audit_phi_saved_fit_functional.py':'1f37e9a5ff7574e8850cb5173d437067f4879664'}
require=prev.require;sha=prev.sha;bf=prev.bf;round_bf=prev.round_bf;eq=prev.eq
def sources():
    for k,v in SOURCE_PINS.items():
        b=(ROOT/k).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==v,'exact source '+k)
def read(folder,i):
    p=folder/f'github-actions-artifact-{i}.zip'
    with p.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==PINS[i],'exact outer SHA')
    with zipfile.ZipFile(p) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'ZIP CRC and unique members')
        return {k:z.read(k) for k in z.namelist()}
def norm(x,axis=None,keepdims=False):return np.sqrt(np.sum(x*x,axis=axis,keepdims=keepdims,dtype=np.float64))
def close(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
def loss(v,target,torch):return float(torch.nn.functional.cross_entropy(torch.from_numpy(bf(v).copy()),torch.tensor(target)))
def metrics(v,target,rival):
    x=bf(v)[0].astype(np.float64);lp=float(x[target]-np.logaddexp.reduce(x));y=x.copy();y[target]=-np.inf;best=int(y.argmax())
    return dict(top_token=int(x.argmax()),target_rank_min=1+int((x>x[target]).sum()),target_ties=int((x==x[target]).sum()),target_log_probability=lp,target_probability=math.exp(lp),best_rival=best,best_rival_gap=float(y[best]-x[target]),fixed_rival_gap=float(x[rival]-x[target]),target_top1=int(x.argmax())==target)
def check_dict(calc,rec):
    require(set(calc)==set(rec),'exact receipt keys')
    for k,v in calc.items():require(close(v,rec[k]) if isinstance(v,float) else v==rec[k],'receipt '+k)
def dense(h,y,g,n,arm,fr):
    room=np.maximum(norm(h,axis=-1,keepdims=True)*.125-norm(y-h,axis=-1,keepdims=True),0.)
    u=-g if arm=='descent' else g if arm=='ascent' else -np.roll(g,3072//2+1,axis=-1)
    nn=norm(u,axis=-1,keepdims=True);req=np.where(nn>0,u/np.maximum(nn,1e-300)*room*fr,0).astype(np.float32);req[:,n:]=0
    return req
def audit(folder):
    sources()
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    require(torch.__version__=='2.10.0+cpu' and torch.backends.cpu.get_cpu_capability()=='AVX2','explicit original profile')
    f=read(folder,16646188187);p=read(folder,16645048359)
    require(set(p)=={'report.json','raw.safetensors'} and set(f)==set(p)|{'cold.json'} and all(p[k]==f[k] for k in p),'exact pre/final');del p
    r=json.loads(f['report.json']);require(sha(f['raw.safetensors'])==r['raw_sha256'] and json.loads(f['cold.json'])==dict(cold_exact=True,report_sha256=sha(f['report.json']),raw_sha256=r['raw_sha256'],actual=r,training_steps=0),'exact cold')
    require(r['contract']=='dev439-absolute-token-objective-v1' and r['status']=='COMPLETED' and r['complete_fixed_grid'] and not any(r[k] for k in ('admission','held_model_read','validation_model_read','semantic_gain_pass','historical_cause_proven','training_steps','fitting_steps','retained_training_updates')),'original scope')
    require(r['objectives']==['first-token-ce','fixed-rival-gap'] and r['arms']==['descent','ascent','rolled'] and r['fractions']==[.25,.5,.75] and [c['step'] for c in r['cases']]==[1,16],'exact fixed design')
    old=read(folder,16643225648);o=json.loads(old['report.json']);a=json.loads(read(folder,16644496841)['audit.json'])
    require(r['source']==o['source'] and a['report_sha256']==sha(old['report.json']) and a['raw_sha256']==sha(old['raw.safetensors']) and a['cold_sha256']==sha(old['cold.json']) and a['exact_avx2_loss_receipts']==76 and a['cold_exact'],'exact prior evidence')
    t,_=prev.parse(f['raw.safetensors'],r['raw_tensor_hashes']);prior,_=prev.parse(old['raw.safetensors'],o['raw_tensor_hashes']);used=set();count=0;exact_req=exact_q=0;out=[]
    def get(k,shape,dt):
        require(k in t and k not in used,'exact tensor use');used.add(k);v=t[k];require(v.shape==shape and v.dtype==np.dtype(dt),'exact expected shape and dtype');return v
    for c,oc in zip(r['cases'],o['cases']):
        step=c['step'];tag=f'step{step}';n=len(c['prompt_tokens']);target=c['target_tokens'];shape=(1,n+1,3072)
        require(c['eligible'] and c['row']==oc['row'] and c['incoming_state']==oc['incoming_state'] and c['prompt_tokens']==oc['prompt_tokens'] and target==oc['target_tokens']['positive'],'exact fixed inputs')
        v={k:get(tag+'.base.'+k,(2,200064) if k=='logits' else shape,'<f4' if k in ('source','delta') else '<u2') for k in ('native','delta','original','actual','source','logits')}
        h=bf(v['native']).astype(np.float64);y=bf(v['actual']).astype(np.float64)
        require(eq(v['actual'],v['original']) and eq(v['original'],np.where(v['delta']==0,v['native'],round_bf(bf(v['native'])+v['delta']))),'exact base cast')
        require(all(eq(v[k],prior[tag+'.positive.base.'+k])==c['historical_comparison'][k] for k in c['historical_comparison']) and all(c['historical_comparison'].values()),'exact historical comparison')
        rival=c['fixed_rival'];check_dict(metrics(v['logits'],target[0],rival),c['baseline'])
        require(rival==c['baseline']['best_rival'] and loss(v['logits'],target,torch)==c['baseline_loss'],'exact base loss');count+=1
        summary={'step':step,'baseline':c['baseline'],'rows':[]};gg={}
        for objective in r['objectives']:
            g=get(tag+'.'+objective+'.gradient',shape,'<u2');gd=bf(g).astype(np.float64)
            require(np.count_nonzero(gd[:,:n]) and not np.count_nonzero(gd[:,n:]),'recorded causal gradient scope');gg[objective]=gd
            obj=loss(v['logits'][:1],target[:1],torch) if objective=='first-token-ce' else float(bf(v['logits'])[0,rival]-bf(v['logits'])[0,target[0]])
            require(obj==c['objective_values'][objective],'exact objective value')
        require([(q['objective'],q['arm'],q['fraction']) for q in c['rows']]==[(o,a,f) for o in r['objectives'] for a in r['arms'] for f in r['fractions']],'complete grid')
        for q in c['rows']:
            obj,arm,fr=q['objective'],q['arm'],q['fraction'];g=gg[obj];key=f'{tag}.{obj}.{arm}.{int(100*fr)}';expected=dense(h,y,g,n,arm,fr)
            req=get(key+'.requested',shape,'<f4');cand=get(key+'.candidate',shape,'<u2');exact_req+=eq(req,expected)
            require(eq(req,expected),'exact independent NumPy requested array')
            exact_q+=eq(cand,np.where(expected==0,v['actual'],round_bf(bf(v['actual'])+expected)))
            require(eq(cand,np.where(req==0,v['actual'],round_bf(bf(v['actual'])+req))) and eq(cand[:,n:],v['actual'][:,n:]),'exact BF16 cast and causal scope')
            disp=bf(cand).astype(np.float64)-y;res=norm(bf(cand).astype(np.float64)-h,axis=-1);cap=bool(np.all(res<=norm(h,axis=-1)*.125+1e-12))
            check_dict(dict(cap_pass=cap,changed=int(np.count_nonzero(disp)),requested_l2=float(norm(req.astype(np.float64))),realized_displacement_l2=float(norm(disp)),linear_prediction=float(np.sum(g*disp))),q['intervention']);require(cap,'original physical cap')
            logits=get(key+'.logits',(2,200064),'<u2');m=metrics(logits,target[0],rival);ce=loss(logits,target,torch);count+=1
            m.update(complete_continuation_loss=ce,loss_delta=ce-c['baseline_loss'],realized_max=float(res.max()));check_dict(m,q['measurement'])
            e=bf(logits)[1].astype(np.float64);summary['rows'].append(dict(objective=obj,arm=arm,fraction=fr,**m,eos_top1=int(e.argmax())==target[1],eos_probability=float(np.exp(e[target[1]]-np.logaddexp.reduce(e)))))
        out.append(summary)
    require(used==set(t) and count==38 and len(t)==124 and exact_req==exact_q==36,'complete exact audit')
    return dict(contract=CONTRACT,status='COMPLETED',run=RUN,head=HEAD,raw_tensors=len(t),exact_ce_receipts=count,exact_numpy_requested_arrays=exact_req,exact_numpy_candidate_arrays=exact_q,strict_cold=True,report_sha256=sha(f['report.json']),raw_sha256=r['raw_sha256'],cold_sha256=sha(f['cold.json']),cases=out,gradient_reexecution=False,model_reexecution=False,admission=False)
def run():
    api=prev.api;repo=prev.REPO
    live=json.loads(api(f'repos/{repo}/actions/runs/{RUN}'));require(live['head_sha']==HEAD and live['status']=='completed' and live['conclusion']=='success','exact completed original run')
    meta=json.loads(api(f'repos/{repo}/actions/runs/{RUN}/artifacts?per_page=100'))
    require(meta['total_count']==len(meta['artifacts'])==2 and {x['id'] for x in meta['artifacts']}=={16646188187,16645048359} and all(x['digest']=='sha256:'+PINS[x['id']] and not x['expired'] for x in meta['artifacts']),'exact original pair')
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        for i in PINS:
            f=folder/f'github-actions-artifact-{i}.zip'
            with f.open('wb') as out:subprocess.run(['gh','api',f'repos/{repo}/actions/artifacts/{i}/zip'],stdout=out,check=True)
        result=audit(folder);out=Path('independent-absolute-objective-audit');out.mkdir()
        (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k!='cases'},sort_keys=True))
if __name__=='__main__':run()
