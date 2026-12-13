"""Independent saved-array check of fixed Phi dev441/dev442 experiments.
No model/tokenizer replay, no admission, no training or selection.
"""
import argparse, hashlib, json, struct, zipfile
from pathlib import Path
import numpy as np
import torch

PINS={
16672077962:'a5d7c50785533c0649ec12bc3d2b20e3f95029141e3cfd7be3ada88468a1964f',
16669873976:'eb920ad80eabf036b5bbcdb140879b0337cfd9517b31cfa6b1f88b39ca36d0a6',
16669376351:'00eea187dd9fc09576ad91f23b6f16b7d95b63ce39000bbcb0b48a8fe6865151',
16667998790:'1611f37977978e9f3dd5caa269ff968654bb37417d4ec4975de9e1684abe164d',
16646188187:'bfb9a0a3c749bb3918696a3e1681f906346fdb6271aac0072c6b123363fd5b82',
16640259285:'4edd2bae81d02a440eaefc6ae509cf8c23c1ceecad36fc03ef20eb2d459b2e68'}

def check(ok,msg):
    if not ok: raise RuntimeError(msg)

def sha(x): return hashlib.sha256(x).hexdigest()

def load(folder,id,pre=False):
    p=folder/f'github-actions-artifact-{id}.zip'
    with p.open('rb') as f: check(hashlib.file_digest(f,'sha256').hexdigest()==PINS[id],f'outer digest {id}')
    with zipfile.ZipFile(p) as z:
        names=z.namelist(); check(len(names)==len(set(names)) and set(names)==({'report.json','raw.safetensors'} if pre else {'report.json','raw.safetensors','cold.json'}),f'members {id}')
        check(z.testzip() is None,f'CRC {id}')
        report=z.read('report.json'); raw=z.read('raw.safetensors'); r=json.loads(report)
        check(r['raw_sha256']==sha(raw),f'raw digest {id}')
        if not pre:
            cold=z.read('cold.json'); check(json.loads(cold)==dict(actual=r,cold_exact=True,report_sha256=sha(report),raw_sha256=sha(raw),training_steps=0),f'cold {id}')
    n=struct.unpack_from('<Q',raw)[0]; h=json.loads(raw[8:8+n]); body=memoryview(raw)[8+n:]
    check(set(h)==set(r['raw_tensor_hashes']),f'tensor keys {id}')
    out={}; intervals=[]
    for k,v in h.items():
        a,b=v['data_offsets']; shape=v['shape']; typ=v['dtype']; dt,td={'BF16':('<u2','torch.bfloat16'),'F32':('<f4','torch.float32'),'I64':('<i8','torch.int64'),'F64':('<f8','torch.float64'),'I8':('i1','torch.int8')}[typ]
        check(0<=a<=b<=len(body) and b-a==int(np.prod(shape))*np.dtype(dt).itemsize,f'range {k}'); intervals.append((a,b))
        hh=hashlib.sha256(); hh.update(td.encode()); hh.update(json.dumps(shape).encode()); hh.update(body[a:b]); check(hh.hexdigest()==r['raw_tensor_hashes'][k],f'tensor hash {k}')
        ar=np.frombuffer(body[a:b],dtype=dt).reshape(shape)
        out[k]=(ar.astype(np.uint32)<<16).view(np.float32) if typ=='BF16' else ar
    end=0
    for a,b in sorted(intervals): check(a==end,'tensor range coverage'); end=b
    check(end==len(body),'tensor trailing bytes')
    return r,out,{'report_sha256':sha(report),'raw_sha256':sha(raw),'cold_sha256':None if pre else sha(cold),'tensor_count':len(h)}

def eq(a,b): return np.array_equal(a,b)
def close(a,b): return abs(a-b)<=1e-10*max(1,abs(b))
def norm(a): return float(np.linalg.norm(a.astype(np.float64).ravel()))
def cap(h,q): return bool(np.all(np.linalg.norm(q.astype(np.float64)-h,axis=-1)<=.125*np.linalg.norm(h.astype(np.float64),axis=-1)+1e-12))
def bf(a):
    u=a.astype(np.float32).view(np.uint32); return ((u+np.uint32(0x7fff)+((u>>16)&1))&np.uint32(0xffff0000)).view(np.float32)

def metrics(l,t,rival,m):
    check(l.shape==(2,200064) and np.isfinite(l).all(),'aligned logits ABI')
    x,e=l.astype(np.float64); a,b=t; y=x.copy(); y[a]=-np.inf; er=e.copy(); er[b]=-np.inf
    p=lambda v,i: float(np.exp(v[i]-v.max())/np.exp(v-v.max()).sum())
    v=dict(top_token=int(x.argmax()),target_rank_min=1+int((x>x[a]).sum()),target_ties=int((x==x[a]).sum()),target_probability=p(x,a),target_log_probability=float(np.log(p(x,a))),best_rival=int(y.argmax()),best_rival_gap=float(y.max()-x[a]),fixed_rival_gap=float(x[rival]-x[a]),target_top1=int(x.argmax())==a,eos_top_token=int(e.argmax()),eos_target_rank_min=1+int((e>e[b]).sum()),eos_target_ties=int((e==e[b]).sum()),eos_probability=p(e,b),eos_rival_gap=float(er.max()-e[b]),eos_top1=int(e.argmax())==b,both_teacher_forced_top1=int(x.argmax())==a and int(e.argmax())==b)
    for k,z in v.items(): check(close(z,m[k]) if isinstance(z,float) else z==m[k],f'metric {k}: {z} != {m[k]}')
    return v

def ce(l,t): return float(torch.nn.functional.cross_entropy(torch.from_numpy(l.copy()),torch.tensor(t)))
def greedy(a,k,g,t,eos):
    tokens=[]
    for i in ('first','second'):
        name=f'{k}.greedy.{i}.logits'
        if name in a:
            x=a[name]; check(x.shape==(1,200064) and np.isfinite(x).all(),'greedy ABI'); tokens.append(int(x[0].argmax()))
    check(tokens==g['tokens'],'greedy argmax'); check(bool(tokens and tokens[-1] in eos)==g['terminated'],'EOS termination'); check((g['blocked_reason'] is None and tokens==t and tokens[-1] in eos)==g['exact_target'],'greedy exact')
    return tokens

def audit(folder):
    torch.set_num_threads(2); torch.set_num_interop_threads(1)
    check(torch.__version__=='2.10.0+cpu' and torch.backends.cpu.get_cpu_capability()=='AVX2','CE profile')
    prior,orig,op=load(folder,16646188187); feature,fa,fp=load(folder,16640259285)
    result={'contract':'dev443-independent-greedy-saved-array-audit-v1','source_original':op,'source_feature':fp,'model_reexecution':False,'tokenizer_reexecution':False,'training_steps':0,'admission':False,'studies':{}}
    for dev,final,pre in ((441,16672077962,16669873976),(442,16669376351,16667998790)):
        r,a,p=load(folder,final); rp,ap,pp=load(folder,pre,True); check(r==rp and p['report_sha256']==pp['report_sha256'] and p['raw_sha256']==pp['raw_sha256'],'pre/final exact bytes'); del ap,rp
        check(r['source']==prior['source']==feature['source'] and r['complete_fixed_grid'] and not r['admission'] and r['retained_training_updates']==r['training_steps']==0,'scope')
        out={'final':p,'pre':pp,'case_results':[],'ce_exact':0,'greedy_receipts':0,'cap_receipts':0,'fixed_grid_rows':0,'max_ce_error':0.,'source_base_exact':0}
        for c,oc,fc in zip(r['cases'],prior['cases'],feature['cases'],strict=True):
            tag=f"step{c['step']}"; t=c['target_tokens']; n=len(c['prompt_tokens']); rival=c['fixed_rival']; check(c['eligible'] and all(c['historical_comparison'][k] for k in ('native','actual','source','logits')) and all(c[k]==oc[k] for k in ('step','row','target_tokens','prompt_tokens','incoming_state','fixed_rival')),'fixed case')
            for k in ('native','delta','actual','source','logits'): same=eq(a[tag+'.base.'+k],orig[tag+'.base.'+k]); check(same==c['historical_comparison'][k],'historical comparison receipt'); out['source_base_exact']+=int(same)
            h,y,d=a[tag+'.base.native'],a[tag+'.base.actual'],a[tag+'.base.delta']; base=a[tag+'.base.logits']; metrics(base,t,rival,c['baseline']); check(ce(base,t)==c['baseline_loss'],'baseline CE'); out['ce_exact']+=1
            prefix={k:dict(equal=eq(a[tag+'.base.'+k][:,:n],a[tag+'.prefix_base.'+k]),changed=int(np.count_nonzero(a[tag+'.base.'+k][:,:n]!=a[tag+'.prefix_base.'+k])),max_abs=float(np.max(np.abs(a[tag+'.base.'+k][:,:n]-a[tag+'.prefix_base.'+k])))) for k in ('native','actual','source')}
            if dev==441: check(all(v['equal'] for v in prefix.values())==c['greedy_prefix_exact'],'prefix parity')
            else:
                check(eq(a[tag+'.features'],fa[tag+'.positive.features']) and eq(a[tag+'.original_output_weight'],fa[tag+'.original_output_weight']),'feature and weight exact')
            objectives=('complete-ce','eos-ce','balanced-token-direction') if dev==441 else ('first-token-ce','fixed-rival-gap')
            check([(x['objective'],x['arm'],x['fraction']) for x in c['rows']]==[(o,arm,f) for o in objectives for arm in ('descent','ascent','rolled') for f in (.25,.5,.75)],'fixed grid')
            rows=[]
            for x in c['rows']:
                obj,arm,f=x['objective'],x['arm'],x['fraction']; k=f'{tag}.{obj}.{arm}.{int(100*f)}'; m=x['measurement']; g=m['greedy'] if dev==441 else x['greedy']; l=a[k+('.logits' if dev==441 else '.fitted.logits')]
                v=metrics(l,t,rival,m); loss=ce(l,t); error=abs(loss-m['complete_continuation_loss']); out['max_ce_error']=max(error,out['max_ce_error']); check(error==0 and loss-c['baseline_loss']==m['loss_delta'],'exact CE'); out['ce_exact']+=1
                q=a[k+('.candidate' if dev==441 else '.fitted.realized')]; check(cap(h,q),'original .125 physical upper cap'); out['cap_receipts']+=1
                if dev==441:
                    req=a[k+'.requested']; grad=a[f'{tag}.{obj}.gradient'].astype(np.float64); z=q.astype(np.float64)-y; rec=x['intervention']; check(not np.any(req[:,n:]) and eq(q[:,n:],y[:,n:]) and eq(np.where(req==0,y,bf(y+req)),q),'direct prompt-only BF16 realization'); check(int(np.count_nonzero(z))==rec['changed'] and close(norm(req),rec['requested_l2']) and close(norm(z),rec['realized_displacement_l2']) and close(float((grad*z).sum()),rec['linear_prediction']) and rec['cap_pass'],'intervention receipt')
                    if k+'.greedy.first.realized' in a: check(cap(a[tag+'.prefix_base.native'],a[k+'.greedy.first.realized']) and eq(a[k+'.greedy.first.realized'],q[:,:n]),'greedy prompt cap and candidate'); out['cap_receipts']+=1
                    if k+'.greedy.second.realized' in a:
                        fresh=a[k+'.greedy.second.baseline.actual']; actual=a[k+'.greedy.second.realized']; check(cap(a[k+'.greedy.second.baseline.native'],actual) and eq(actual[:,:n],q[:,:n]) and eq(actual[:,n:],fresh[:,n:]),'greedy second cap and causal replacement'); out['cap_receipts']+=1
                else:
                    ocrow=next(z for z in oc['rows'] if (z['objective'],z['arm'],z['fraction'])==(obj,arm,f)); check(x['original_direct_measurement']==ocrow['measurement'],'original direct receipt')
                    target=orig[k+'.candidate']; w=a[tag+'.original_output_weight']; update=a[k+'.weight_displacement']; fitted=a[k+'.fitted_output_weight']; check(eq(w+update,fitted),'fitted output state arithmetic')
                    H=a[tag+'.features'][0].astype(np.float64); gram=H@H.T; ridge=.001*float(np.diag(gram).mean()); goal=np.where(target[0]!=y[0],target[0].astype(np.float64)-h[0],d[0].astype(np.float64)); check(eq(goal.astype(np.float32),a[k+'.requested_goal']),'exact ridge goal'); expect=(H.T@np.linalg.solve(gram+ridge*np.eye(len(H)),goal-H@w.astype(np.float64).T)).T.astype(np.float32)
                    check(close(ridge,x['reachability']['ridge']),'ridge'); update_rel=norm(expect-update)/norm(update); check(update_rel<1e-6,'ridge numerical consistency (not exact)')
                    disp=q.astype(np.float64)-y; want=target.astype(np.float64)-y; mask=want!=0; rec=x['reachability']; vals=dict(relative_full_error=norm(disp-want)/norm(want),cosine=float((disp*want).sum())/(norm(disp)*norm(want)),selected_direction_fraction=float(np.mean(np.sign(disp[mask])==np.sign(want[mask]))),selected_exact_fraction=float(np.mean(disp[mask]==want[mask])),nonprompt_changed=int(np.count_nonzero(disp[:,n:])),weight_change_l2=norm(fitted.astype(np.float64)-w))
                    for kk,vv in vals.items(): check(close(vv,rec[kk]),f'reachability {kk}')
                    check(rec['cap_pass'] and cap(a[tag+'.prefix_base.native'],a[k+'.prefix.realized']),'fit prompt cap'); out['cap_receipts']+=1
                    if k+'.greedy.second.logits' in a: check(eq(a[k+'.greedy.second.logits'][0],l[1]),'second logit parity')
                tokens=greedy(a,k,g,t,r['source']['eos']); out['greedy_receipts']+=1; out['fixed_grid_rows']+=1
                rows.append(dict(objective=obj,arm=arm,fraction=f,greedy=tokens,exact=g['exact_target'],blocked=g['blocked_reason'],first_teacher_forced=v['target_top1'],both_teacher_forced=v['both_teacher_forced_top1'],first_greedy=bool(tokens and tokens[0]==t[0]),**({'ridge_update_relative_error':update_rel} if dev==442 else {})))
            out['case_results'].append(dict(step=c['step'],prefix=prefix,rows=rows))
        result['studies'][str(dev)]=out
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--folder',type=Path,required=True); p.add_argument('--output',type=Path,required=True); a=p.parse_args(); r=audit(a.folder); a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
