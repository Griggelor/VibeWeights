"""Independent saved-array audit of dev444's blocked fits, no model execution."""
import argparse,json
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
PINS={16675712952:'d05385c90d474969d4b5d4b48a5e3a42d707fb4efdc22862c98dde78baf8b158',16675718710:'252f38b819ece5448d8e99881c4c4f860941db2a5557597fcde9a8be503074b1'}
check=prior.check

def compare(x,y):
    check(x.shape==y.shape and np.isfinite(x).all() and np.isfinite(y).all(),'finite equal shape')
    dx=x.astype(np.float64)-y.astype(np.float64)
    return dict(exact=bool(np.array_equal(x,y)),changed=int(np.count_nonzero(dx)),count=x.size,max_abs=float(np.abs(dx).max()),relative_l2=float(np.linalg.norm(dx)/np.linalg.norm(y.astype(np.float64))))

def solve(H,w,h,y,d,q):
    H=H.astype(np.float64);w=w.astype(np.float64)
    goal=np.where(q!=y,q.astype(np.float64)-h.astype(np.float64),d.astype(np.float64))
    gram=H@H.T;ridge=.001*np.diag(gram).mean();check(ridge>0,'nondegenerate fixed ridge')
    update=(H.T@np.linalg.solve(gram+ridge*np.eye(len(H)),goal-H@w.T)).T.astype(np.float32)
    return (w.astype(np.float32)+update).astype(np.float32),goal

def audit(folder):
    prior.PINS.update(PINS)
    r,a,p=prior.load(folder,16675712952);rp,ap,pp=prior.load(folder,16675718710,True)
    check(r==rp and p['report_sha256']==pp['report_sha256'] and p['raw_sha256']==pp['raw_sha256'],'exact pre/final pair')
    seq,s,sp=prior.load(folder,16672077962);feat,f,fp=prior.load(folder,16640259285);dense,d,dp=prior.load(folder,16669376351)
    check(r['contract']=='dev444-sequence-dense-fit-v1' and r['status']=='COMPLETED' and not r['complete_fixed_grid'] and r['transient_fit_count']==r['retained_training_updates']==r['training_steps']==0 and not r['admission'],'original blocked scope')
    check(r['source']==seq['source']==feat['source']==dense['source'],'same source')
    results=[]
    for c,oc,fc,dc in zip(r['cases'],seq['cases'],feat['cases'],dense['cases'],strict=True):
        tag=f"step{c['step']}";check(not c['eligible'] and not c['rows'] and all(c[k]==oc[k]==dc[k] for k in ('step','row','incoming_state','prompt_tokens','target_tokens','fixed_rival')) and c['incoming_state']==fc['incoming_state'],'fixed blocked case')
        checks={k:bool(np.array_equal(a[tag+'.base.'+k],s[tag+'.base.'+k])) for k in ('native','delta','actual','source','logits')}
        H=a[tag+'.features'][0];old=f[tag+'.positive.features'][0];w=a[tag+'.original_output_weight'];check(np.array_equal(old,d[tag+'.features'][0]),'historical feature corroboration')
        checks.update(feature_exact=bool(np.array_equal(H,old)),weight_exact=bool(np.array_equal(w,f[tag+'.original_output_weight'])))
        check(checks==c['historical_comparison'] and all(checks[k] for k in ('native','actual','source','logits','weight_exact')) and not checks['feature_exact'],'exact historical gate failure')
        h=a[tag+'.base.native'][0];y=a[tag+'.base.actual'][0];delta=a[tag+'.base.delta'][0];old_delta=d[tag+'.base.delta'][0]
        expected=[(o,arm,fr) for o in ('complete-ce','eos-ce','balanced-token-direction') for arm in ('descent','ascent','rolled') for fr in (.25,.5,.75)]
        check([(x['objective'],x['arm'],x['fraction']) for x in oc['rows']]==expected,'all original fixed rows')
        rows=[]
        for o,arm,fr in expected:
            k=f'{tag}.{o}.{arm}.{int(100*fr)}';q=s[k+'.candidate'][0];check(prior.cap(h,q),'original candidate cap')
            wl,goal=solve(H,w,h,y,delta,q);wh,gh=solve(old,w,h,y,old_delta,q)
            # Float64 diagnostic projections, not actual native FP32 matmul or BF16 realization.
            pred=H.astype(np.float64)@wl.astype(np.float64).T;cross=H.astype(np.float64)@wh.astype(np.float64).T
            denom=np.linalg.norm(goal);check(denom>0,'nonzero goal')
            rows.append(dict(objective=o,arm=arm,fraction=fr,local_relative_goal_error=float(np.linalg.norm(pred-goal)/denom),historical_on_local_relative_goal_error=float(np.linalg.norm(cross-goal)/denom),weight_relative_difference=compare(wl,wh)['relative_l2'],goal_relative_difference=compare(goal,gh)['relative_l2']))
        n=len(c['prompt_tokens']);results.append(dict(step=c['step'],feature=compare(H,old),prefix_feature=compare(H[:n],a[tag+'.prefix_features'][0]),checks=checks,rows=rows))
    return dict(contract='dev445-feature-portability-audit-v1',final=p,pre=pp,sequence=sp,feature=fp,dense=dp,original_gate_failed=True,original_fits=0,hypothetical_fits=54,model_reexecution=False,native_projection_reexecution=False,training_steps=0,admission=False,cases=results)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
