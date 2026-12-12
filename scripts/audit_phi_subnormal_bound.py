"""dev436 independent subnormal-aware consistency diagnostic. dev433 and dev434 remain FAIL."""
import argparse,hashlib,json,math,os,subprocess,tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import audit_phi_output_reachability as original
import audit_phi_fp32_forward_bound as previous
import audit_phi_fresh_matched_epoch as train

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev436-subnormal-bound.json'
CONTRACT='dev436-independent-subnormal-bound-v1'
SOURCE='37f19d949b65aed1b1a8b1ddecfbf1423df04987'
require=original.require

def check_sources():
    b=Path(original.__file__).read_bytes()
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==SOURCE,'exact immutable dev433 auditor')
    original.sources()
    b=Path(previous.__file__).read_bytes()
    require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='b3cb387b667b378b07296964427d36f1f31b0881','exact immutable dev434 auditor')

def gamma(k,u):
    require(type(k) is int and k>0 and 0<k*u<1,'rounding bound domain')
    return k*u/(1-k*u)

def decode(v):
    # Decode subnormal binary32 operands from raw bits, without relying
    # on whether an executing CPU flushes subnormal FP32 conversions.
    bits=np.ascontiguousarray(v).view(np.uint32)
    sub=((bits&0x7f800000)==0)&((bits&0x007fffff)!=0)
    exact=np.where(sub,np.where(bits>>31,-1.,1.)*(bits&0x007fffff).astype(np.float64)*2**-149,v.astype(np.float64))
    return exact,sub

def forward_bound(actual,features,weight,h):
    """Conditional standard full-precision FP32 dot envelope, with DAZ/FTZ allowance.
    All finite FP32 operands have exactly representable FP64 products.
    Bound missing terms if either subnormal input is treated as zero;
    double-count terms if both are subnormal (conservative).
    No claim about actual kernel or hardware rounding mode.
    """
    require(actual.dtype==features.dtype==weight.dtype==np.float32 and h.dtype==np.float64
        and features.ndim==3 and weight.ndim==2 and h.shape==actual.shape
        and features.shape[:2]==actual.shape[:2] and weight.shape==(actual.shape[-1],features.shape[-1]),'exact FP32 projection ABI')
    require(all(np.isfinite(v).all() for v in (actual,features,weight,h)),'finite operands')
    n=features.shape[-1];dim=actual.shape[-1];k=2*n+2
    g32=gamma(k,2**-24);g64=gamma(k,2**-53);tiny=2**-126
    f,fs=decode(features);w,ws=decode(weight);obs,ds=decode(actual)
    af=np.abs(f);aw=np.abs(w);ref=f@w.T
    upper=np.nextafter((af@aw.T)/(1-g64),np.inf)
    lost=np.nextafter((np.where(fs,af,0.)@aw.T+af@np.where(ws,aw,0.).T)/(1-2*g64),np.inf)
    require(np.isfinite(upper).all() and (upper*(1+g32)<float(np.finfo(np.float32).max)).all(),'no FP32 overflow envelope')
    bound=np.nextafter(((g32+g64)*upper+lost+k*tiny/(1-k*2**-24))*(1+8*2**-53),np.inf)
    deviation=np.abs(obs-ref)
    gn=gamma(2*dim+4,2**-53)
    up=np.nextafter(original.norm(np.abs(ref)+bound,-1)*(1+4*gn),np.inf)
    low=np.nextafter(original.norm(h,-1)*original.CAP*(1-4*gn),-np.inf)
    inactive=bool(((up<low)&(low>=1e-12)).all())
    old=original.fp32_projection(features,weight,h)
    old_abs=np.abs(obs-old.astype(np.float64))
    old_rel=float(original.norm(obs-old.astype(np.float64))/max(float(original.norm(old.astype(np.float64))),1e-12))
    old_bad=int(np.count_nonzero(old_abs>2e-7+3e-5*np.abs(old.astype(np.float64))))
    bad=int(np.count_nonzero(deviation>bound))
    return dict(width=n,coordinates=int(actual.size),gamma_fp32=g32,all_cap_inactive_by_bound=inactive,
        conditional_dot_bound_pass=inactive and bad==0,conditional_bound_violations=bad,
        max_bound_ratio=float(np.max(deviation/bound)),max_abs_fp64_error=float(deviation.max()),
        subnormal_features=int(fs.sum()),subnormal_weights=int(ws.sum()),subnormal_outputs=int(ds.sum()),
        max_possible_daz_loss=float(lost.max()),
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
        previous_bound_attempt=dict(run=49031311942,head='197b152c4d7e66561cb9cd9dbed46b01e14a2c52',conclusion='failure'),
        previous_bound_success_claim=False,subnormal_aware=True,
        conditional_daz_ftz_envelope=True,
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
    v=json.loads(api(f'repos/{repo}/actions/runs/49031311942'))
    require(v['head_sha']=='197b152c4d7e66561cb9cd9dbed46b01e14a2c52' and v['status']=='completed' and v['conclusion']=='failure' and v['name']=='ABA dev434 independent FP32 forward bound','exact previous failed audit')
    jobs=json.loads(api(f'repos/{repo}/actions/runs/49031311942/jobs?per_page=100'))
    require(any(s['name']=='Separate conditional FP32 forward-error bound audit' and s['conclusion']=='failure' for j in jobs['jobs'] for s in j.get('steps',[])),'previous actual failure preserved')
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
        result=audit(folder,idx,a);out=Path('independent-subnormal-bound');out.mkdir()
        (out/'audit.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        (out/'index.json').write_text(json.dumps(idx,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        print(json.dumps(result,sort_keys=True,allow_nan=False))
def main():
    q=argparse.ArgumentParser();q.add_argument('--check',action='store_true');a=q.parse_args()
    check_sources();p=json.loads(PLAN.read_text())
    if a.check:print('enabled='+str(gate(p)).lower())
    else:run(p)
if __name__=='__main__':main()
