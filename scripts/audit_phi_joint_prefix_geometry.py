"""Saved-feature-only joint prefix/full ridge diagnostic; no native inference."""
import argparse,json
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
PRE=16677924820
PRE_SHA='c269c613a7953f525392d202c93b80bac66b4792a52454641bc2033429fd6349'
AUDIT_SHA='f7515fdbaec7bca20a3c567380bfbefe98d8ad3570b86ea66228f3dc78315b2a'
check=prior.check;norm=prior.norm;eq=prior.eq;cap=prior.cap

def fit(H,W,G):
    H=H.astype(np.float64);G=G.astype(np.float64);W=W.astype(np.float64)
    gram=H@H.T;ridge=.001*float(np.diag(gram).mean())
    update=(H.T@np.linalg.solve(gram+ridge*np.eye(len(H)),G-H@W.T)).T.astype(np.float32)
    return W.astype(np.float32)+update,ridge

def predict(H,W,h):
    # FP64 projection from recorded features, rounded to FP32 before original physical scaling.
    raw=(H.astype(np.float64)@W.astype(np.float64).T).astype(np.float32)
    v=raw.astype(np.float64);lim=.125*np.linalg.norm(h.astype(np.float64),axis=-1,keepdims=True)
    scale=np.minimum(1.,lim/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12))
    d=(v*scale).astype(np.float32)
    return np.where(d==0,h,prior.bf(h+d))

def goal(h,y,d,q):return np.where(q!=y,q.astype(np.float64)-h.astype(np.float64),d.astype(np.float64))
def stats(z,y,q,h):
    want=q.astype(np.float64)-y;got=z.astype(np.float64)-y
    mask=want!=0;check(norm(want)>0,'nonzero target')
    return dict(relative_error=norm(got-want)/norm(want),selected_exact=float(np.mean(got[mask]==want[mask])),selected_direction=float(np.mean(np.sign(got[mask])==np.sign(want[mask]))),cap=cap(h,z))
def shape_stats(H):
    H=H.astype(np.float64);s=np.linalg.svd(H,compute_uv=False)
    ridge=.001*float(np.mean(np.sum(H*H,axis=1)))
    return dict(rows=H.shape[0],columns=H.shape[1],rank=int(np.linalg.matrix_rank(H)),singular_max=float(s[0]),singular_min=float(s[-1]),ridge=ridge,effective_dof=float(np.sum(s*s/(s*s+ridge))))
def audit(folder):
    import zipfile,hashlib
    prior.PINS[PRE]=PRE_SHA;r,a,p=prior.load(folder,PRE,True)
    with zipfile.ZipFile(folder/'github-actions-artifact-16678807324.zip') as z:
        check(z.testzip() is None and z.namelist()==['audit.json'],'prior audit members');b=z.read('audit.json')
    check(prior.sha(b)==AUDIT_SHA,'exact prior independent audit');u=json.loads(b)
    check(u['scope']=='pre-cold' and u['pre']==p and u['counts']==dict(ce=110,ridge=54,cast=108,greedy=108,repeat=28,cap=162),'exact original pre-cold audit receipt')
    check(r['complete_fixed_grid'] and r['transient_fit_count']==54 and not r['admission'] and r['training_steps']==r['retained_training_updates']==0,'fixed original scope')
    cases=[]
    for c in r['cases']:
        tag=f"step{c['step']}";n=len(c['prompt_tokens']);H=a[tag+'.features'][0];P=a[tag+'.prefix_features'][0];W=a[tag+'.original_output_weight']
        h,y,d=(a[tag+'.base.'+k][0] for k in ('native','actual','delta'));ph,py,pd=(a[tag+'.prefix_base.'+k][0] for k in ('native','actual','delta'))
        check(c['eligible'] and H.shape==(n+1,64) and P.shape==(n,64),'fixed feature ABI')
        both=np.concatenate([H,P]);rows=[]
        check([(x['objective'],x['arm'],x['fraction']) for x in c['rows']]==[(o,arm,f) for o in ('complete-ce','eos-ce','balanced-token-direction') for arm in ('descent','ascent','rolled') for f in (.25,.5,.75)],'fixed full grid')
        for rec in c['rows']:
            o,arm,f=rec['objective'],rec['arm'],rec['fraction'];k=f'{tag}.{o}.{arm}.{int(f*100)}';q=a[k+'.direct.realized'][0]
            # Shape-local counterfactual: transfer displacement, not absolute historical hidden state.
            displacement=q[:n].astype(np.float64)-y[:n].astype(np.float64)
            pq=np.where(displacement==0,py,prior.bf((py.astype(np.float64)+displacement).astype(np.float32)))
            G=goal(h,y,d,q);PG=goal(ph,py,pd,pq)
            orig=a[k+'.fitted_output_weight'];reconstructed,_=fit(H,W,G)
            check(norm(reconstructed-orig)/max(norm(orig),1e-20)<1e-6,'original full-only fit reconstruction')
            joint,ridge=fit(both,W,np.concatenate([G,PG]))
            duplicate,dridge=fit(np.concatenate([H,H[:n]]),W,np.concatenate([G,G[:n]]))
            z,pz=a[k+'.fitted.realized'][0],a[k+'.prefix.realized'][0]
            predicted,predicted_p=predict(H,orig,h),predict(P,orig,ph)
            jz,jpz=predict(H,joint,h),predict(P,joint,ph)
            dz,dpz=predict(H,duplicate,h),predict(P,duplicate,ph)
            rows.append(dict(objective=o,arm=arm,fraction=f,original_native_full=stats(z,y,q,h),original_native_prefix=stats(pz,py,pq,ph),original_surrogate_full=stats(predicted,y,q,h),original_surrogate_prefix=stats(predicted_p,py,pq,ph),joint_surrogate_full=stats(jz,y,q,h),joint_surrogate_prefix=stats(jpz,py,pq,ph),duplicate_surrogate_full=stats(dz,y,q,h),duplicate_surrogate_prefix=stats(dpz,py,pq,ph),joint_duplicate_weight_relative_difference=norm(joint-duplicate)/max(norm(duplicate),1e-20),duplicate_ridge=dridge,target_prefix_cap=cap(ph,pq),original_surrogate_native_full_mismatch=norm(predicted-z)/norm(q-y),original_surrogate_native_prefix_mismatch=norm(predicted_p-pz)/norm(pq-py),weight_relative_difference=norm(joint-orig)/max(norm(orig),1e-20),joint_ridge=ridge,original_greedy_exact=rec['greedy']['exact_target']))
        cases.append(dict(step=c['step'],full=shape_stats(H),prefix=shape_stats(P),joint=shape_stats(both),prefix_feature_relative_difference=norm(P-H[:n])/norm(H[:n]),rows=rows))
    return dict(contract='dev450-saved-joint-prefix-geometry-v1',original=p,independent_audit_sha256=AUDIT_SHA,cases=cases,fixed_rows=54,scope='pre-cold-saved-features-only',native_model_reexecution=False,tokenizer_reexecution=False,training_steps=0,retained_updates=0,held_model_read=False,validation_model_read=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
