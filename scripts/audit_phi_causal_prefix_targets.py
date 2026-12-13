"""Read-only causal prefix target collision analysis of complete dev448.
Identical feature rows imply identical linear projection for any shared output matrix.
No new model or held inference; post hoc fixed original practice geometry.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
ORIGINAL=16689231705
ORIGINAL_SHA='dcf2f6d76bb6550f0ffc5a02df8eefefe76ccf2995930c37c82cbf3dce4c741b'
AUDIT=16690209536
AUDIT_SHA='f305db9afa1b7a590c5fd1ea8a1b55724b28c4bd81f6de13d65c1ff5a7985541'
AUDIT_MEMBER='85433429875b2ce5737d20a7223cbdd9e24678f75fed44684e787e7586370a3f'
ARMS=('a','b','a-control','b-control')
FIT=tuple(f'practice-0-{i}' for i in range(4))
check=prior.check;norm=prior.norm;eq=prior.eq
def groups(keys):
    d={}
    for i,k in enumerate(keys):d.setdefault(k,[]).append(i)
    return list(d.values())
def geometry(H,G,W,keys,ridge):
    check(H.ndim==G.ndim==W.ndim==2 and len(H)==len(G)==len(keys) and H.shape[1]==W.shape[1] and G.shape[1]==W.shape[0] and all(np.isfinite(x).all() for x in (H,G,W)) and norm(G)>0 and ridge>0,'finite aligned geometry')
    H,G,W=(x.astype(np.float64) for x in (H,G,W))
    feature_groups=groups([x.tobytes() for x in H]);prefix_groups=groups(keys)
    check(feature_groups==prefix_groups,'exact prefix/feature partition')
    # Orthogonal projection onto functions constant on each identical-input class.
    mean=np.empty_like(G)
    for idx in feature_groups:mean[idx]=G[idx].mean(axis=0)
    conflict=G-mean;pred=H@W.T;remainder=pred-mean
    total=norm(G);floor=norm(conflict)/total;err=norm(pred-G)/total;extra=norm(remainder)/total
    check(abs(err*err-floor*floor-extra*extra)<=1e-10,'Pythagorean exact collision/error decomposition')
    u,s,_=np.linalg.svd(H,full_matrices=False);rank=int(np.linalg.matrix_rank(H))
    ls_floor=norm(G-u[:,:rank]@(u[:,:rank].T@G))/total
    check(rank==len(feature_groups) and abs(ls_floor-floor)<=1e-10,'collision bound attained by rank-complete distinct rows')
    shared=[i for idx in feature_groups if len(idx)>1 for i in idx];single=[i for idx in feature_groups if len(idx)==1 for i in idx]
    return dict(rows=len(H),width=H.shape[1],distinct_prefixes=len(prefix_groups),rank=rank,shared_rows=len(shared),unique_rows=len(single),shared_groups=sum(len(x)>1 for x in feature_groups),largest_group=max(map(len,feature_groups)),relative_collision_floor=floor,relative_ridge_error=err,relative_reachable_error=extra,relative_svd_floor=ls_floor,collision_squared_error_share=floor*floor/max(err*err,1e-300),condition_nonzero=float(s[0]/s[rank-1]),smallest_nonzero_singular=float(s[rank-1]),largest_discarded_singular=float(s[rank]) if rank<len(s) else None,effective_ridge_dof=float(np.sum(s*s/(s*s+ridge))),shared_target_energy_fraction=norm(G[shared])**2/total**2,unique_target_energy_fraction=norm(G[single])**2/total**2)
def audit(folder):
    prior.PINS[ORIGINAL]=ORIGINAL_SHA;r,a,receipt=prior.load(folder,ORIGINAL,False)
    p=folder/f'github-actions-artifact-{AUDIT}.zip'
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==AUDIT_SHA,'exact independent audit ZIP')
    with zipfile.ZipFile(p) as z:
        check(z.namelist()==['audit.json'] and z.testzip() is None,'exact audit member');b=z.read('audit.json')
    check(prior.sha(b)==AUDIT_MEMBER,'exact audit member hash');ind=json.loads(b)
    check(ind['scope']=='final' and ind['final']==receipt and ind['counts']['ridge']==4 and ind['raw_tensors']==1339 and not ind['admission'],'exact independent original evidence')
    check(r['contract']=='dev448-joint-multiprompt-fit-v1' and r['status']=='COMPLETED' and r['fit_ids']==list(FIT) and r['transient_fit_count']==4 and r['training_steps']==r['retained_training_updates']==0 and not any(r[k] for k in ('held_model_read','validation_model_read','admission')),'fixed original practice scope')
    check([x['arm'] for x in r['arms']]==list(ARMS),'all four worlds')
    out={}
    for arm in r['arms']:
        name=arm['arm'];k='fit.'+name
        check(arm['eligible'] and [x['row'] for x in arm['construction']]==list(FIT),'fixed original construction order')
        features=[];keys=[];goals=[]
        for c in arm['construction']:
            tag='construct.'+c['row']+'.'+c['word'];H=a[tag+'.features'][0]
            ids=r['prompt_tokens'][c['row']]+r['targets'][c['word']][:1]
            check(H.shape==(len(ids),64),'exact teacher-forced prefix ABI')
            features.append(H);keys.extend(tuple(ids[:i+1]) for i in range(len(ids)))
            h,y,d,q=(a[tag+'.'+s][0].astype(np.float64) for s in ('base.native','base.actual','base.delta','candidate'))
            goals.append(np.where(q!=y,q-h,d).astype(np.float32))
        G=a[k+'.requested_goal'];check(eq(G,np.concatenate(goals)),'exact original requested goal')
        H=np.concatenate(features);v=geometry(H,G,a[k+'.fitted_output_weight'],keys,arm['ridge'])
        check(v['rows']==120 and v['rank']==ind['arms'][name]['feature_rank'] and abs(v['relative_ridge_error']-ind['arms'][name]['goal_relative_error'])<1e-10,'independently audited original fit geometry')
        out[name]=v
    return dict(contract='dev455-causal-prefix-target-consistency-v1',scope='post-hoc-fixed-practice-saved-features-only',original=receipt,independent_audit_sha256=AUDIT_MEMBER,arms=out,model_reexecution=False,tokenizer_reexecution=False,new_weights_fitted=False,held_model_read=False,validation_model_read=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
