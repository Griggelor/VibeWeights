"""Exploratory fixed-practice causal joint gradient construction from saved arrays.
No new model or gradient execution; first-order surrogate, not native loss.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import audit_phi_causal_prefix_targets as conflict
import audit_phi_greedy_saved_arrays as prior
check=prior.check;eq=prior.eq;norm=prior.norm
MODES=('original','aggregate-raw','renorm-mean-request')
def lengths(x):return np.linalg.norm(x.astype(np.float64),axis=-1,keepdims=True)
def rounded(h,d):return np.where(d==0,h,prior.bf(h+d))
def compatible_targets(H,h,g,requested,mask,keys):
    check(H.ndim==2 and h.shape==g.shape==requested.shape and H.shape[0]==len(h)==len(mask)==len(keys) and mask.dtype==np.bool_ and not np.any(requested[~mask]) and all(x.dtype==np.float32 and np.isfinite(x).all() for x in (H,h,g,requested)),'fixed prompt-only ABI')
    classes=conflict.groups([x.tobytes() for x in H])
    check(classes==conflict.groups(keys),'exact shared prefix partition')
    masked=g.copy();masked[~mask]=0
    out={m:np.empty_like(h) for m in MODES[1:]}
    for idx in classes:
        base=h[idx[0]]
        check(all(eq(h[i],base) for i in idx) and len(set(mask[idx]))==1,'identical native state and prompt eligibility in class')
        for mode,directions in (('aggregate-raw',-masked),('renorm-mean-request',requested)):
            v=directions[idx].astype(np.float64).sum(axis=0)
            d=(v/max(float(np.linalg.norm(v)),1e-300)*.0625*lengths(base)).astype(np.float32)
            goal=rounded(base,d)-base
            out[mode][idx]=goal
    check(all(not np.any(v[~mask]) and prior.cap(h,rounded(h,v)) for v in out.values()),'no teacher-forced suffix target; unchanged original cap')
    return out,classes
def fit(H,G,ridge):
    H=H.astype(np.float64)
    return (H.T@np.linalg.solve(H@H.T+ridge*np.eye(len(H)),G.astype(np.float64))).T.astype(np.float32)
def measure(H,W,h,g,G,mask,sizes):
    projected=(H.astype(np.float64)@W.astype(np.float64).T).astype(np.float32)
    d=(projected.astype(np.float64)*np.minimum(1,.125*lengths(h)/np.maximum(lengths(projected),1e-12))).astype(np.float32)
    q=rounded(h,d);disp=q.astype(np.float64)-h.astype(np.float64)
    v=(g.astype(np.float64)*disp).sum(axis=-1);cut=np.cumsum([0]+sizes)
    result=dict(relative_goal_error=norm(H.astype(np.float64)@W.astype(np.float64).T-G)/norm(G),goal_l2=norm(G),weight_l2=norm(W),surrogate_displacement_l2=norm(disp),teacher_forced_suffix_realized_l2=norm(disp[~mask]),physical_cap=prior.cap(h,q),linear_prediction_by_prompt=[float(v[cut[i]:cut[i+1]].sum()) for i in range(len(sizes))],linear_prediction_total=float(v.sum()))
    return result,dict(goal=G,weight=W,delta=d,realized=q)
def audit(folder):
    # Reuse the independently checked original collision analysis, not a model.
    c=conflict.audit(folder)
    prior.PINS[conflict.ORIGINAL]=conflict.ORIGINAL_SHA;r,a,receipt=prior.load(folder,conflict.ORIGINAL,False)
    check(receipt==c['original'],'exact original geometry receipt')
    result={};raw={}
    for arm in r['arms']:
        name=arm['arm'];tags=['construct.'+v['row']+'.'+v['word'] for v in arm['construction']]
        H,h,g,req=(np.concatenate([a[t+'.'+s][0] for t in tags]) for s in ('features','base.native','gradient','requested'))
        sizes=[];keys=[];mask=[]
        for v in arm['construction']:
            ids=r['prompt_tokens'][v['row']]+r['targets'][v['word']][:1]
            sizes.append(len(ids));keys.extend(tuple(ids[:i+1]) for i in range(len(ids)));mask.extend(i<len(ids)-1 for i in range(len(ids)))
        mask=np.asarray(mask,dtype=np.bool_)
        G=a['fit.'+name+'.requested_goal'];W=a['fit.'+name+'.fitted_output_weight']
        check(not np.any(a['original_output_weight']) and not np.any(G[~mask]),'original zero initialization and prompt-only goal')
        compatible,classes=compatible_targets(H,h,g,req,mask,keys)
        check(len(classes)==c['arms'][name]['distinct_prefixes']==45 and len(H)==120,'fixed original geometry')
        modes={}
        for mode in MODES:
            target=G if mode=='original' else compatible[mode]
            weight=W if mode=='original' else fit(H,target,arm['ridge'])
            if mode=='original':check(norm(fit(H,G,arm['ridge'])-W)/max(norm(W),1e-20)<1e-6,'original ridge reconstruction')
            m,arrays=measure(H,weight,h,g,target,mask,sizes);modes[mode]=m
            for k,v in arrays.items():raw[name+'.'+mode+'.'+k]=np.ascontiguousarray(v)
        result[name]=modes
    return dict(contract='dev456-saved-causal-joint-gradient-v1',scope='post-hoc-fixed-practice-saved-gradient-only',original=receipt,collision_audit=c,arms=result,construction_fraction=.5,ridge_rule='unchanged-original-per-arm',model_reexecution=False,gradient_reexecution=False,tokenizer_reexecution=False,hypothetical_weights=True,new_native_loss=False,held_model_read=False,validation_model_read=False,training_steps=0,admission=False),raw
def main():
    from safetensors.numpy import save_file
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);r,raw=audit(a.folder);path=a.output/'raw.safetensors'
    save_file(dict(sorted(raw.items())),str(path));r['raw_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    r['raw_tensor_hashes']={k:prior.sha(b'torch.float32'+json.dumps(list(v.shape)).encode()+v.tobytes()) for k,v in sorted(raw.items())}
    (a.output/'report.json').write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
