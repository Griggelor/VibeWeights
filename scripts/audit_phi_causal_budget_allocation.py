"""Post-hoc equal-displacement causal allocation on original saved practice data.
Continuous linear objective only; BF16/ridge realization is a surrogate.
No native inference, new saved weights, training or held/validation access.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
import audit_phi_causal_material_svd as verified
check=verified.check;eq=verified.eq;norm=verified.norm;bf=verified.bf
MODES=('allocated','aggregate-raw','renorm-mean-request')
def allocate(h,H,g,mask,keys,budget):
    check(len(h)==len(H)==len(g)==len(mask)==len(keys) and mask.dtype==np.bool_ and h.shape==g.shape and budget>0 and all(np.isfinite(v).all() for v in (h,H,g)),'finite fixed prompt-only allocation ABI')
    groups={};features={}
    for i,k in enumerate(keys):groups.setdefault(k,[]).append(i);features.setdefault(H[i].tobytes(),[]).append(i)
    check(list(groups.values())==list(features.values()),'exact causal prefix/feature partition')
    groups=list(groups.values());gd=g.astype(np.float64);m=np.array([len(idx) for idx in groups],dtype=np.float64)
    for idx in groups:check(all(eq(h[i],h[idx[0]]) and mask[i]==mask[idx[0]] for i in idx),'identical native state and prompt eligibility')
    means=np.array([-gd[idx].mean(axis=0) if mask[idx[0]] else np.zeros(h.shape[1]) for idx in groups])
    n=np.linalg.norm(means,axis=1);radius=.0625*np.array([norm(h[idx[0]]) if mask[idx[0]] else 0 for idx in groups]);radius=np.where(n>0,radius,0.)
    check(np.any(n>0) and budget*budget<=float(np.dot(m,radius*radius)),'feasible original realized budget')
    unit=means/np.maximum(n[:,None],1e-300);lo=0.;hi=float(np.max(radius/np.maximum(n,1e-300)))
    for _ in range(64):
        mid=(lo+hi)*.5;size=np.minimum(radius,mid*n)
        if float(np.dot(m,size*size))<=budget*budget:lo=mid
        else:hi=mid
    size=np.minimum(radius,lo*n);d=np.zeros(h.shape,dtype=np.float64)
    for idx,x,z in zip(groups,unit,size,strict=True):d[idx]=x*z
    check(not np.any(d[~mask]) and abs(norm(d)-budget)<=1e-10*budget and np.all(np.linalg.norm(d,axis=1)<=.0625*np.linalg.norm(h.astype(np.float64),axis=1)+1e-12),'exact continuous feasible allocation')
    # KKT: unsaturated classes equal scalar times mean negative gradient;
    # saturated classes use their row radius. Equal-state multiplicity is
    # already included in the global L2 constraint, not in the mean direction.
    return d,dict(classes=len(groups),saturated=int(np.count_nonzero((lo*n>=radius)&(radius>0))),continuous_norm=norm(d),continuous_linear_prediction=float((gd*d).sum()),multiplier_scale=lo)
def realize(H,h,W):
    X=H.astype(np.float64);hd=h.astype(np.float64)
    p=(X@W.astype(np.float64).T).astype(np.float32);pd=p.astype(np.float64)
    scale=np.minimum(1,.125*np.linalg.norm(hd,axis=-1,keepdims=True)/np.maximum(np.linalg.norm(pd,axis=-1,keepdims=True),1e-12))
    d=(pd*scale).astype(np.float32);q=np.where(d==0,h,bf(h+d))
    return q.astype(np.float64)-hd
def match(H,h,g,W,budget):
    check(norm(realize(H,h,(W.astype(np.float64)*2.).astype(np.float32)))>=budget,'fixed norm matching bracket')
    lo=0.;hi=2.
    for _ in range(24):
        mid=(lo+hi)*.5;d=realize(H,h,(W.astype(np.float64)*mid).astype(np.float32))
        if norm(d)<=budget:lo=mid
        else:hi=mid
    d=realize(H,h,(W.astype(np.float64)*lo).astype(np.float32));n=norm(d)
    check(n<=budget and (budget-n)/budget<1e-4 and np.all(np.linalg.norm(d,axis=1)<=.125*np.linalg.norm(h.astype(np.float64),axis=1)+1e-12),'matched realized norm and unchanged physical cap')
    return dict(norm=n,relative_budget_gap=(budget-n)/budget,scale=lo,linear_prediction=float((g.astype(np.float64)*d).sum()),physical_cap=True)
def audit(folder):
    # Revalidate the exact dev456 material and independent SVD reconstruction.
    independent=verified.audit(folder)
    prior=verified.prior;prior.PINS[verified.ORIGINAL]=verified.ORIGINAL_SHA;prior.PINS[verified.MATERIAL]=verified.MATERIAL_SHA
    r,a,hr=prior.load(folder,verified.ORIGINAL,False);s,b,sr=prior.load(folder,verified.MATERIAL,True)
    check(hr==independent['original'] and sr==independent['material'],'exact verified dependency receipts')
    out={}
    for arm in r['arms']:
        name=arm['arm'];tags=['construct.'+v['row']+'.'+v['word'] for v in arm['construction']]
        H,h,g=(np.concatenate([a[t+'.'+k][0] for t in tags]) for k in ('features','base.native','gradient'))
        keys=[];mask=[]
        for v in arm['construction']:
            ids=r['prompt_tokens'][v['row']]+r['targets'][v['word']][:1];keys.extend(tuple(ids[:i+1]) for i in range(len(ids)));mask.extend(i<len(ids)-1 for i in range(len(ids)))
        mask=np.array(mask,dtype=bool);orig=b[name+'.original.realized'].astype(np.float64)-h.astype(np.float64);budget=norm(orig);pred=float((g.astype(np.float64)*orig).sum())
        check(budget==independent['arms'][name]['original']['realized_displacement'] and pred==independent['arms'][name]['original']['linear_prediction'] and len(H)==120,'exact original budget and prediction')
        d,ideal=allocate(h,H,g,mask,keys,budget);check(ideal['classes']==45,'fixed causal classes')
        G=bf(h+d.astype(np.float32))-h;check(not np.any(G[~mask]),'zero label-position target')
        X=H.astype(np.float64);W=(X.T@np.linalg.solve(X@X.T+arm['ridge']*np.eye(len(X)),G.astype(np.float64))).T.astype(np.float32)
        modes={}
        for mode in MODES:
            w=W if mode=='allocated' else b[name+'.'+mode+'.weight']
            m=match(H,h,g,w,budget);m['linear_prediction_gain_fraction']=m['linear_prediction']/pred-1;modes[mode]=m
        out[name]=dict(original=dict(norm=budget,linear_prediction=pred),continuous=ideal,modes=modes,allocated_relative_goal_error=norm(X@W.astype(np.float64).T-G)/norm(G))
    return dict(contract='dev460-causal-budget-allocation-v1',scope='post-hoc-fixed-practice-equal-norm-surrogate-only',original=hr,material=sr,arms=out,continuous_iterations=64,realized_norm_matching_iterations=24,construction_fraction=.5,physical_fraction=.125,model_reexecution=False,gradient_reexecution=False,new_native_loss=False,new_weights_saved=False,held_model_read=False,validation_model_read=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
