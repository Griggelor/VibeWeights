"""Independent SVD readback of dev456 immutable hypothetical material.

Numerical cross-check of saved goals, matrices, BF16 realization and linear
predictions, not native loss or new model inference. No held/validation access.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
ORIGINAL=16689231705
ORIGINAL_SHA='dcf2f6d76bb6550f0ffc5a02df8eefefe76ccf2995930c37c82cbf3dce4c741b'
MATERIAL=16691094324
MATERIAL_SHA='dbfc9f77f1ccb5c9f8d7c4d9a795a1b4096eb308e917a401324515a32f5d5421'
ARMS=('a','b','a-control','b-control')
MODES=('original','aggregate-raw','renorm-mean-request')
check=prior.check;eq=prior.eq
def norm(x):return float(np.linalg.norm(x.astype(np.float64).ravel()))
def bf(x):
    u=x.astype(np.float32).view(np.uint32)
    return ((u+np.uint32(0x7fff)+((u>>16)&1))&np.uint32(0xffff0000)).view(np.float32)
def svd_fit(H,G,ridge):
    check(H.ndim==G.ndim==2 and len(H)==len(G) and ridge>0 and np.isfinite(H).all() and np.isfinite(G).all(),'finite ridge ABI')
    X=H.astype(np.float64);Y=G.astype(np.float64);u,s,vt=np.linalg.svd(X,full_matrices=False)
    return ((vt.T*(s/(s*s+ridge)))@(u.T@Y)).T.astype(np.float32)
def compatible(h,H,g,req,mask,keys,mode):
    check(mode in MODES[1:] and h.shape==g.shape==req.shape and len(h)==len(H)==len(keys)==len(mask) and mask.dtype==np.bool_ and not np.any(req[~mask]),'fixed prompt-only ABI')
    groups={}
    for i,k in enumerate(keys):groups.setdefault(k,[]).append(i)
    feature_groups={}
    for i,x in enumerate(H):feature_groups.setdefault(x.tobytes(),[]).append(i)
    check(list(groups.values())==list(feature_groups.values()),'exact feature/prefix partition')
    result=np.empty_like(h)
    for idx in groups.values():
        k=idx[0]
        check(all(eq(H[i],H[k]) and eq(h[i],h[k]) and mask[i]==mask[k] for i in idx),'identical native and eligibility')
        direction=(-g[idx] if mode=='aggregate-raw' else req[idx]).astype(np.float64).sum(axis=0) if mask[k] else np.zeros(h.shape[1],dtype=np.float64)
        delta=(direction/max(norm(direction),1e-300)*.0625*norm(h[k])).astype(np.float32)
        result[idx]=bf(h[k]+delta)-h[k]
    check(not np.any(result[~mask]),'no label-position target')
    return result,len(groups)
def verify(H,h,g,G,W,d,q,ridge,sizes,receipt):
    X=H.astype(np.float64);Y=G.astype(np.float64);w=svd_fit(H,G,ridge)
    rel=norm(w-W)/max(norm(W),1e-30);check(rel<1e-6,'independent SVD relative weight check')
    res=X@W.astype(np.float64).T-Y
    station=X.T@res+ridge*W.astype(np.float64).T
    p=(X@W.astype(np.float64).T).astype(np.float32);hd=h.astype(np.float64);pd=p.astype(np.float64)
    scale=np.minimum(1,.125*np.linalg.norm(hd,axis=-1,keepdims=True)/np.maximum(np.linalg.norm(pd,axis=-1,keepdims=True),1e-12))
    delta=(pd*scale).astype(np.float32)
    check(eq(d,delta) and eq(q,np.where(d==0,h,bf(h+d))),'exact surrogate projection/scale/BF16')
    disp=q.astype(np.float64)-hd
    check(np.all(np.linalg.norm(disp,axis=-1)<=.125*np.linalg.norm(hd,axis=-1)+1e-12),'original physical cap')
    v=(g.astype(np.float64)*disp).sum(axis=-1);pred=float(v.sum());cut=np.cumsum([0]+sizes);by_prompt=[float(v[cut[i]:cut[i+1]].sum()) for i in range(len(sizes))]
    check(abs(pred-receipt['linear_prediction_total'])<1e-10 and all(abs(x-y)<1e-10 for x,y in zip(by_prompt,receipt['linear_prediction_by_prompt'],strict=True)) and receipt['physical_cap'],'exact saved linear prediction')
    check(abs(norm(disp)-receipt['surrogate_displacement_l2'])<1e-8 and abs(norm(W)-receipt['weight_l2'])<1e-8 and abs(norm(res)/norm(G)-receipt['relative_goal_error'])<1e-10,'original saved geometry metrics')
    return dict(svd_weight_exact=eq(w,W),relative_svd_weight_error=rel,relative_stationarity=norm(station)/max(norm(X.T@Y),1e-30),linear_prediction=pred,linear_prediction_by_prompt=by_prompt,linear_prediction_per_displacement=pred/norm(disp),linear_prediction_per_weight=pred/norm(W),realized_displacement=norm(disp),weight_norm=norm(W),cap=True)
def audit(folder):
    prior.PINS[ORIGINAL]=ORIGINAL_SHA;prior.PINS[MATERIAL]=MATERIAL_SHA
    r,a,hr=prior.load(folder,ORIGINAL,False);s,b,sr=prior.load(folder,MATERIAL,True)
    check(r['contract']=='dev448-joint-multiprompt-fit-v1' and r['status']=='COMPLETED' and r['transient_fit_count']==4 and hr['tensor_count']==1339 and not r['admission'],'exact original completed fits')
    check(s['contract']=='dev456-saved-causal-joint-gradient-v1' and s['original']==hr and sr['tensor_count']==48 and s['construction_fraction']==.5 and s['hypothetical_weights'] and not any(s[k] for k in ('new_native_loss','model_reexecution','gradient_reexecution','held_model_read','validation_model_read','admission')),'exact fixed hypothetical material')
    check([v['arm'] for v in r['arms']]==list(ARMS) and set(s['arms'])==set(ARMS),'all worlds')
    out={};used=set()
    for arm in r['arms']:
        name=arm['arm'];tags=['construct.'+v['row']+'.'+v['word'] for v in arm['construction']]
        H,h,g,req=(np.concatenate([a[t+'.'+k][0] for t in tags]) for k in ('features','base.native','gradient','requested'))
        keys=[];mask=[];sizes=[]
        for v in arm['construction']:
            ids=r['prompt_tokens'][v['row']]+r['targets'][v['word']][:1];sizes.append(len(ids));keys.extend(tuple(ids[:i+1]) for i in range(len(ids)));mask.extend(i<len(ids)-1 for i in range(len(ids)))
        mask=np.array(mask,dtype=bool);check(len(H)==120 and len(set(keys))==45,'fixed causal geometry');out[name]={}
        for mode in MODES:
            tag=name+'.'+mode;names=[tag+'.'+k for k in ('goal','weight','delta','realized')];used.update(names);G,W,d,q=(b[k] for k in names)
            if mode=='original':check(eq(G,a['fit.'+name+'.requested_goal']) and eq(W,a['fit.'+name+'.fitted_output_weight']),'exact unchanged original material')
            else:
                target,n=compatible(h,H,g,req,mask,keys,mode);check(n==45 and eq(G,target),'exact independent class-consistent target')
            check(not np.any(G[~mask]),'prompt-only target')
            out[name][mode]=verify(H,h,g,G,W,d,q,arm['ridge'],sizes,s['arms'][name][mode])
    check(set(b)==used and len(used)==48,'complete material tensor coverage')
    comparisons={}
    for name,m in out.items():
        o=m['original'];n=m['aggregate-raw'];c=m['renorm-mean-request']
        comparisons[name]=dict(displacement_change_fraction=n['realized_displacement']/o['realized_displacement']-1,linear_efficiency_change_fraction=n['linear_prediction_per_displacement']/o['linear_prediction_per_displacement']-1,matched_control_prediction_gain_fraction=n['linear_prediction']/c['linear_prediction']-1)
    return dict(contract='dev459-independent-causal-material-svd-v1',scope='post-hoc-fixed-practice-saved-material-only',original=hr,material=sr,arms=out,comparisons=comparisons,checks=dict(weights=12,exact_new_targets=8,projection_and_bf16=12,linear_predictions=48,raw_material_tensors=48,original_tensors=1339),max_relative_svd_weight_error=max(v['relative_svd_weight_error'] for m in out.values() for v in m.values()),model_reexecution=False,gradient_reexecution=False,new_native_loss=False,new_weights_saved=False,held_model_read=False,validation_model_read=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
