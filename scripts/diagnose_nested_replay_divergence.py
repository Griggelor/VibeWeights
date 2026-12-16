"""Capture the first actual strict replay failure without changing the verifier.
Only numerical transition fields and identities are emitted, never private text.
"""
import argparse,json,math,platform,sys
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.social_all_active_replay import audit
from vibeweights.social_joint_head_replay import audit as joint_audit
from audit_joint_publication_fit_original import review_world,WORLDS
from audit_publication_score_geometry import PINS

def transition_snapshot(local):
    u,e=local.get("u"),local.get("expected")
    key=(local.get("o"),local.get("p"),local.get("rev",-1)+1)
    stored=local.get("heads",{}).get(key)
    result=dict(episode=local.get("ep"),owner=key[0],peer=key[1],revision=key[2],
                head_policy=local.get("policy"))
    if not isinstance(u,dict) or not isinstance(e,dict) or stored is None:return result
    result["different_receipt_fields"]=sorted(k for k in set(u)|set(e) if u.get(k)!=e.get(k))
    result["scalar_fields"]={k:dict(original=u.get(k),recomputed=e.get(k),
              absolute_error=abs(u[k]-e[k])) for k in ("before","after")
              if type(u.get(k)) in (int,float) and type(e.get(k)) in (int,float)}
    x=torch.tensor(stored[2],dtype=torch.float32)
    y=torch.tensor(local["weights"],dtype=torch.float32)
    result["stored_sha256"]=stored[3];result["recomputed_sha256"]=local["digest"]
    result["stored_ancestry_exact"]=stored[:2]==(local["ep"],local["prior"])
    result["weight_shape_exact"]=x.shape==y.shape
    if x.shape==y.shape and x.numel()>0:
        diff=(x.double()-y.double()).abs()
        result["weight_numeric_exact"]=bool(torch.equal(x,y))
        result["weight_bit_mismatches"]=int((x.view(torch.int32)!=y.view(torch.int32)).sum())
        result["weight_max_abs_difference"]=float(diff.max())
        result["weight_relative_l2"]=float(diff.norm()/x.double().norm()) if float(x.double().norm())>0 else None
    return result

def joint_snapshot(local):
    """Adapt only exact numerical locals of the nested original auditor."""
    kind=local["kind"];o=local["o"];rev=local["rev"]
    row=local["heads"][kind].get((o,rev+1))
    v=dict(local,heads={(o,"",rev+1):row},p="",policy="stratified" if kind=="publication" and local["stratified"] else "online-sgd")
    result=transition_snapshot(v);result["kind"]=kind
    result["fit_receipt_different_fields"]=sorted(k for k in set(local["u"].get("fit",{}))|set(local["expected"].get("fit",{}))
        if local["u"].get("fit",{}).get(k)!=local["expected"].get("fit",{}).get(k))
    # Independently report the native dot and binary64 summation. No acceptance
    # of archived weights or scalar values, and no private feature values emitted.
    x=local["x"]
    result["dot_diagnostic"]={}
    for field,w in (("before",local["w"]),("after",local["new"])):
        terms=[float(a)*float(b) for a,b in zip(w.tolist(),x.tolist(),strict=True)]
        result["dot_diagnostic"][field]=dict(native=float(w@x),binary64=math.fsum(terms),
            original=local["u"][field],absolute_product_sum=math.fsum(abs(t) for t in terms))
    return result

def attempt(path,world,portable):
    failure=None
    def trace(frame,event,arg):
        nonlocal failure
        if frame.f_code in (audit.__code__,joint_audit.__code__) and event=="exception" and isinstance(arg[1],ContractError) and failure is None:
            failure=dict(line=frame.f_lineno,error=str(arg[1]),audit_module=frame.f_globals.get("__name__"))
            if "activation/invitation weight" in str(arg[1]) or "activation/invitation weights" in str(arg[1]):
                failure["transition"]=transition_snapshot(frame.f_locals)
            elif frame.f_code is joint_audit.__code__ and "weight transition" in str(arg[1]):
                failure["transition"]=joint_snapshot(frame.f_locals)
        return trace
    prior=sys.gettrace()
    try:
        # Instrument the actual existing verifier. No changes to its checks,
        # no acceptance of stored weights as a replacement for recomputation.
        sys.settrace(trace)
        r=review_world(path,PINS[world],world,portable=portable)
    except ContractError as e:
        return dict(passed=False,error=str(e),first_replay_failure=failure)
    finally:sys.settrace(prior)
    diffs={}
    if portable:
        for arm,v in r["arms"].items():
            f=v["full_replay"]
            diffs[arm]=dict(exact_score_replay=f["exact_score_replay"],
                activation_invitation=f["activation_invitation_score_differences"],
                publication_reception=f["publication_reception_score_differences"])
    return dict(passed=True,portable_scalar_differences=diffs,report_sha256=r["report_sha256"])

def main():
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--threads",type=int,choices=(1,2),required=True);a=p.parse_args()
    torch.set_num_threads(a.threads);torch.set_num_interop_threads(1)
    result=dict(contract="dev666-nested-replay-divergence-v1",status="DIAGNOSTIC_COMPLETED",
        environment=dict(torch=torch.__version__,platform=platform.platform(),processor=platform.processor(),
            threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
            cpu_capability=torch.backends.cpu.get_cpu_capability(),torch_config=torch.__config__.show()),
        attempts={},original_strict_failures_preserved=True,historical_strict_gate_changed=False,
        private_text_classified=False,weight_tolerance=False,admission=False)
    for k in WORLDS:
        result["attempts"][k]=dict(strict=attempt(getattr(a,k),k,False),
                                  portable_scalar=attempt(getattr(a,k),k,True))
    result["both_strict_passed"]=all(v["strict"]["passed"] for v in result["attempts"].values())
    result["both_portable_passed"]=all(v["portable_scalar"]["passed"] for v in result["attempts"].values())
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    # Successful job means diagnostic was captured, not scientific qualification.
if __name__=="__main__":main()
