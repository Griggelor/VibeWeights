"""Separate conditional FP32 forward-error audit; original dev433 gate remains immutable."""
import argparse,hashlib,json,math,os,subprocess,tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import audit_phi_output_reachability as original
import audit_phi_fresh_matched_epoch as train

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev434-fp32-forward-bound.json'
CONTRACT='dev434-independent-fp32-forward-bound-v1'
SOURCE='37f19d949b65aed1b1a8b1ddecfbf1423df04987'
require=original.require

def check_sources():
    b=Path(original.__file__).read_bytes()
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==SOURCE,'exact immutable dev433 auditor')
    original.sources()

def gamma(k,u):
    require(type(k) is int and k>0 and 0<k*u<1,'rounding bound domain')
    return k*u/(1-k*u)

def forward_bound(actual,features,weight,h):
    """Conditional standard full-precision FP32 dot product error envelope.

    FP32 products are exactly representable in FP64. Bound FP64 reduction
    error and allow up to 2n+2 FP32 rounding operations and conservative
    underflow/FTZ allowance. No reduced-precision products are assumed.
    Fail closed if inactive clipping cannot be certified.
    """
    require(actual.dtype==features.dtype==weight.dtype==np.float32 and h.dtype==np.float64
        and features.ndim==3 and weight.ndim==2 and h.shape==actual.shape
        and features.shape[:2]==actual.shape[:2] and weight.shape==(actual.shape[-1],features.shape[-1]),'exact FP32 projection ABI')
    require(all(np.isfinite(v).all() for v in (actual,features,weight,h)),'finite operands')
    tiny=float(np.finfo(np.float32).tiny)
    require(all(((v==0)|(np.abs(v)>=tiny)).all() for v in (features,weight)),'no nonzero subnormal operand')
    n=features.shape[-1];dim=actual.shape[-1];g32=gamma(2*n+2,2**-24);g64=gamma(2*n+2,2**-53)
    f=features.astype(np.float64);w=weight.astype(np.float64)
    ref=f@w.T;abs_sum=np.abs(f)@np.abs(w).T
    upper=np.nextafter(abs_sum/(1-g64),np.inf)
    require(np.isfinite(upper).all() and (upper*(1+g32)<float(np.finfo(np.float32).max)).all(),'no FP32 overflow envelope')
    # One tiny-normal allowance per operation, conservative even with FTZ.
    bound=np.nextafter((g32+g64)*upper+(2*n+2)*tiny/(1-(2*n+2)*2**-24),np.inf)
    deviation=np.abs(actual.astype(np.float64)-ref)
    # Bound exact raw projection norm above and native cap below, including
    # FP64 sum/sqrt rounding. Strong sufficient condition; not a new cap.
    gn=gamma(2*dim+4,2**-53)
    up=np.nextafter(original.norm(np.abs(ref)+bound,-1)*(1+4*gn),np.inf)
    low=np.nextafter(original.norm(h,-1)*original.CAP*(1-4*gn),-np.inf)
    inactive=bool((up<low).all())
    old=original.fp32_projection(features,weight,h)
    old_abs=np.abs(actual.astype(np.float64)-old.astype(np.float64))
    old_rel=float(original.norm(actual.astype(np.float64)-old.astype(np.float64))/max(float(original.norm(old.astype(np.float64))),1e-12))
    old_bad=int(np.count_nonzero(old_abs>2e-7+3e-5*np.abs(old.astype(np.float64))))
    bad=int(np.count_nonzero(deviation>bound))
    return dict(width=n,coordinates=int(actual.size),gamma_fp32=g32,all_cap_inactive_by_bound=inactive,
        conditional_dot_bound_pass=inactive and bad==0,conditional_bound_violations=bad,
        max_bound_ratio=float(np.max(deviation/bound)),max_abs_fp64_error=float(deviation.max()),
        original_elementwise_violations=old_bad,original_relative_l2=old_rel,
        original_approximate_check_pass=old_bad==0 and old_rel<=3e-5)

def gate(p):
    require(p['contract']==CONTRACT and p['run']==original.RUN and p['head']==original.HEAD
        and type(p['enabled']) is bool and p['model_reexecution'] is False
        and p['historical_gate_waived'] is False and p['admission'] is False,'separate bounded audit scope')
    if not p['enabled']:
        require(p['index'] is None and p['original_audit_attempt'] is None,'disabled without pins');return False
    original.index_records(p['index']);a=p['original_audit_attempt']
    require(set(a)=={'run','head','conclusion'} and type(a['run']) is int and a['run']>0
        and a['run']!=original.RUN and isinstance(a['head'],str) and len(a['head'])==40
        and all(c in '0123456789abcdef' for c in a['head']) and a['conclusion'] in ('success','failure'),'exact separate original dev433 attempt')
    return True

def audit(folder,idx,attempt):
    check_sources();records=[]
    def projection(d,f,w,h):
        q=forward_bound(d,f,w,h);records.append(q)
        require(q['conditional_dot_bound_pass'],'conditional FP32 dot bound or inactive cap failed')
        # Preserve independent global norm criterion, report original
        # elementwise failures separately; never label original gate PASS.
        require(q['original_relative_l2']<=3e-5,'original global norm criterion')
        return q['original_relative_l2']
    # Reuse all exact non-projection checks from unchanged dev433. This
    # separate audit replaces only the approximate GEMM consistency check
    # for its own result, not dev433 or any scientific gate.
    with patch.object(original,'projection_check',side_effect=projection):
        result=original.audit(folder,idx)
    require(result['raw_tensors']==192 and result['fit_count']==18 and len(records)==40
        and result['strict_cold_exact'] and result['saved_evidence_only'] and not result['admission'],'complete original grid and exact nonprojection checks')
    result['contract']=CONTRACT
    result.update(original_audit_attempt=attempt,original_audit_success_claim=False,
        historical_gate_waived=False,conditional_fp32_error_bound_pass=True,
        assumes_standard_full_precision_fp32_dot=True,original_elementwise_check_pass=all(v['original_approximate_check_pass'] for v in records),
        original_elementwise_violations=sum(v['original_elementwise_violations'] for v in records),
        projection_checks=records,original_projection_check_replaced_in_this_diagnostic_only=True,
        model_reexecution=False,admission=False)
    return result

def run(p):
    require(gate(p),'explicit activation required');idx=p['index'];records=original.index_records(idx);a=p['original_audit_attempt'];api=original.api
    repo=original.REPO
    live=json.loads(api(f'repos/{repo}/actions/runs/{original.RUN}'))
    require(live['id']==original.RUN and live['head_sha']==original.HEAD and live['status']=='completed' and live['conclusion']=='success','exact completed dev432')
    v=json.loads(api(f"repos/{repo}/actions/runs/{a['run']}"))
    require(v['id']==a['run'] and v['head_sha']==a['head'] and v['status']=='completed' and v['conclusion']==a['conclusion']
        and v['name']=='ABA dev433 independent output reachability audit','exact original dev433 attempt, no substituted run')
    jobs=json.loads(api(f"repos/{repo}/actions/runs/{a['run']}/jobs?per_page=100"))
    require(any(s['name']=='Independent authenticated original saved-data audit' and s['status']=='completed'
        and s['conclusion']==a['conclusion'] for j in jobs['jobs'] for s in j.get('steps',[])),'original actual audit attempted, not disabled fixture')
    meta=json.loads(api(f'repos/{repo}/actions/runs/{original.RUN}/artifacts?per_page=100'))
    require(meta['total_count']==len(meta['artifacts'])==2,'complete live artifact set')
    found=original.index_records(dict(run_id=original.RUN,head_sha=original.HEAD,conclusion='success',
        artifacts=[{k:v[k] for k in ('id','name','digest','expired')} for v in meta['artifacts']]))
    require(records==found,'exact reviewed original artifact index')
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        for id,digest in [(v['id'],v['digest'][7:]) for v in records.values()]+[(16522982341,train.BASE_ZIP),(original.DIRECT_ID,original.DIRECT_SHA),(original.SEGMENT_ID,original.SEGMENT_SHA)]:
            f=folder/f'github-actions-artifact-{id}.zip';f.write_bytes(api(f'repos/{repo}/actions/artifacts/{id}/zip'))
            with train.checked_zip(f,digest):pass
        result=audit(folder,idx,a);out=Path('independent-fp32-forward-bound');out.mkdir()
        (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        (out/'index.json').write_text(json.dumps(idx,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        print(json.dumps(result,sort_keys=True,allow_nan=False))
def main():
    q=argparse.ArgumentParser();q.add_argument('--check',action='store_true');a=q.parse_args()
    check_sources();p=json.loads(PLAN.read_text())
    if a.check:print('enabled='+str(gate(p)).lower())
    else:run(p)
if __name__=='__main__':main()
